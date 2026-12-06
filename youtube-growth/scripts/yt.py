#!/usr/bin/env python3
"""yt.py - free YouTube research toolkit for the youtube-growth skill.

Python standard library only. No account needed for most commands.

  suggest   YouTube autocomplete ideas for a seed keyword        (no key)
  trending  What is trending now                                 (key optional)
  search    Who ranks for a keyword and how hard it is to beat   (key required)
  channel   A channel's recent uploads, views and title habits   (no key)
  lint      Check a title / description / tags before publishing (offline)
  thumb     Check a thumbnail file against YouTube's specs       (offline)

Set YOUTUBE_API_KEY (free, from Google Cloud Console) to unlock `search`
and video-level `trending`. Add --json to any command for machine output.

Exit codes: 0 ok, 1 bad input (including a handle that does not exist),
2 network unavailable or API key missing (fall back to web search).
"""

import argparse
import json
import os
import re
import statistics
import struct
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timedelta, timezone

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0 Safari/537.36")
API = "https://www.googleapis.com/youtube/v3/"

# Common YouTube category ids (for `trending --category`).
CATEGORIES = {
    "1": "Film & Animation", "2": "Autos & Vehicles", "10": "Music",
    "15": "Pets & Animals", "17": "Sports", "19": "Travel & Events",
    "20": "Gaming", "22": "People & Blogs", "23": "Comedy",
    "24": "Entertainment", "25": "News & Politics", "26": "Howto & Style",
    "27": "Education", "28": "Science & Technology",
}

STOPWORDS = set("""a an and are as at be but by for from how i in is it my of on
or that the this to was what when where which who why with you your vs do does
did can will not no we our they their them his her its into out up about more
most new just than then so if all get got""".split())


class NetError(Exception):
    pass


class InputError(Exception):
    pass


class NotFound(InputError):
    pass


class KeyMissing(Exception):
    pass


KEY_HELP = ("needs a free YouTube Data API key in the YOUTUBE_API_KEY environment variable "
            "(setup steps are in SKILL.md under 'Free API key').")


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #

def fetch(url, timeout=25):
    """GET a URL and return (bytes, charset). Raises NetError with a plain reason."""
    host = urllib.parse.urlsplit(url).netloc
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept-Language": "en-US,en;q=0.8"})
    last = None
    for attempt in range(2):  # one retry for transient failures
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                charset = resp.headers.get_content_charset() or "utf-8"
                return resp.read(), charset
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise NotFound(f"not found (HTTP 404) at {host}")
            reason = ""
            try:
                body = e.read().decode("utf-8", "replace")
                if body.lstrip().startswith("{"):  # API errors are JSON; pages are not worth echoing
                    reason = json.loads(body).get("error", {}).get("message", "")
            except Exception:
                pass
            last = NetError(f"HTTP {e.code} from {host}" + (f": {reason}" if reason else ""))
            if e.code in (400, 401) or (e.code == 403 and reason):
                break  # bad request / bad key / quota: retrying will not help
        except Exception as e:  # URLError, timeout, proxy refusal, TLS...
            last = NetError(f"could not reach {host}: {e}")
        if attempt == 0:
            time.sleep(1.5)
    raise last


def api_key():
    return os.environ.get("YOUTUBE_API_KEY", "").strip()


def api_get(endpoint, **params):
    key = api_key()
    if not key:
        raise KeyMissing("this command " + KEY_HELP)
    params["key"] = key
    raw, _ = fetch(API + endpoint + "?" + urllib.parse.urlencode(params))
    return json.loads(raw.decode("utf-8"))


def human(n):
    if n is None:
        return "-"
    n = float(n)
    for unit, div in (("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if abs(n) >= div:
            return f"{n / div:.1f}{unit}"
    return str(int(n))


def parse_time(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def age_days(dt):
    return max((datetime.now(timezone.utc) - dt).total_seconds() / 86400, 0.04)


def iso_duration_seconds(d):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m:
        return 0
    days, h, mi, s = (int(x or 0) for x in m.groups())
    return days * 86400 + h * 3600 + mi * 60 + s


def clock(seconds):
    h, rem = divmod(int(seconds), 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def words(text):
    return [w for w in re.findall(r"[^\W_]+(?:'[^\W_]+)?", text.lower())
            if w not in STOPWORDS and len(w) > 1 and not w.isdigit()]


def local(tag):
    return tag.rsplit("}", 1)[-1]


def child_text(el, name):
    for c in el:
        if local(c.tag) == name:
            return (c.text or "").strip()
    return ""


def emit(args, data, text):
    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print(text)


def table(rows, headers):
    if not rows:
        return "(no rows)"
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/") for c in r) + " |")
    return "\n".join(out)


# --------------------------------------------------------------------------- #
# suggest
# --------------------------------------------------------------------------- #

QUESTION_PREFIXES = ["how to", "why", "what is", "best", "is", "can you"]
MODIFIERS = ["for beginners", "vs", "tutorial", "without", "mistakes", "ideas"]


def autocomplete(query, lang, region):
    url = "https://suggestqueries.google.com/complete/search?" + urllib.parse.urlencode(
        {"client": "firefox", "ds": "yt", "hl": lang, "gl": region, "q": query})
    raw, charset = fetch(url)
    try:
        data = json.loads(raw.decode(charset, "replace"))
    except ValueError:
        data = json.loads(raw.decode("latin-1"))
    return [s for s in data[1] if isinstance(s, str)]


def cmd_suggest(args):
    seed = args.seed.strip()
    if not seed:
        raise InputError("give a seed keyword")
    queries = [(seed, "base")]
    if args.questions or args.deep:
        queries += [(f"{p} {seed}", "question") for p in QUESTION_PREFIXES]
        queries += [(f"{seed} {m}", "modifier") for m in MODIFIERS]
    if args.deep:
        queries += [(f"{seed} {c}", "a-z") for c in "abcdefghijklmnopqrstuvwxyz"]

    seen, results, failures = {}, [], 0
    for q, kind in queries:
        try:
            for rank, s in enumerate(autocomplete(q, args.lang, args.region), 1):
                k = s.lower()
                if k == seed.lower():
                    continue
                if k not in seen:
                    seen[k] = {"suggestion": s, "from": q, "kind": kind, "rank": rank,
                               "words": len(s.split())}
                    results.append(seen[k])
        except NetError as e:
            failures += 1
            if failures == 1 and not results:
                first_error = e
    if not results:
        raise NetError(str(first_error) if failures else "autocomplete returned nothing")

    lines = [f"# YouTube autocomplete for \"{seed}\" ({args.region}/{args.lang})",
             f"{len(results)} unique suggestions from {len(queries)} queries.",
             "These are real searches viewers type; order within a query is popularity "
             "order, but there are no volumes here - do not invent any.", ""]
    for kind, title in (("base", "Direct"), ("question", "Questions"),
                        ("modifier", "Modifiers"), ("a-z", "A-Z expansion")):
        group = [r for r in results if r["kind"] == kind]
        if group:
            lines.append(f"## {title}")
            lines += [f"- {r['suggestion']}" for r in group]
            lines.append("")
    long_tail = [r["suggestion"] for r in results if r["words"] >= 4]
    if long_tail:
        lines.append(f"Long-tail (4+ words, usually easier to rank): {len(long_tail)} found.")
    emit(args, {"seed": seed, "region": args.region, "lang": args.lang,
                "suggestions": results}, "\n".join(lines))


# --------------------------------------------------------------------------- #
# trending
# --------------------------------------------------------------------------- #

def trending_api(args):
    params = dict(part="snippet,statistics,contentDetails", chart="mostPopular",
                  regionCode=args.region, maxResults=min(args.max, 50))
    if args.category:
        params["videoCategoryId"] = args.category
    data = api_get("videos", **params)
    vids = []
    for it in data.get("items", []):
        sn, st = it["snippet"], it.get("statistics", {})
        published = parse_time(sn["publishedAt"])
        views = int(st.get("viewCount", 0))
        hours = age_days(published) * 24
        vids.append({
            "title": sn["title"], "channel": sn["channelTitle"],
            "category": CATEGORIES.get(sn.get("categoryId", ""), sn.get("categoryId", "")),
            "views": views, "views_per_hour": round(views / hours),
            "hours_old": round(hours), "tags": sn.get("tags", [])[:15],
            "duration": clock(iso_duration_seconds(it["contentDetails"].get("duration"))),
            "url": f"https://www.youtube.com/watch?v={it['id']}",
        })
    return vids


def trending_searches(region):
    raw, _ = fetch(f"https://trends.google.com/trending/rss?geo={urllib.parse.quote(region)}")
    root = ET.fromstring(raw)
    items = []
    for item in root.iter():
        if local(item.tag) != "item":
            continue
        news = [child_text(n, "news_item_title") for n in item if local(n.tag) == "news_item"]
        items.append({"query": child_text(item, "title"),
                      "approx_traffic": child_text(item, "approx_traffic"),
                      "started": child_text(item, "pubDate"),
                      "context": [n for n in news if n][:2]})
    return items


def cmd_trending(args):
    source = args.source
    if source == "auto":
        source = "api" if api_key() else "trends"
    out = {"region": args.region, "source": source}
    lines = []
    if source == "trends" and args.category:
        out["warning"] = "--category was ignored: category charts " + KEY_HELP
        lines.append("Note: " + out["warning"] + "\n")
    if source == "api":
        vids = trending_api(args)
        vids.sort(key=lambda v: v["views_per_hour"], reverse=True)
        out["videos"] = vids
        cat = f", category {CATEGORIES.get(args.category, args.category)}" if args.category else ""
        lines.append(f"# Most popular YouTube videos right now ({args.region}{cat})")
        lines.append("Sorted by views per hour (velocity), not total views.\n")
        lines.append(table([[v["title"][:70], v["channel"][:22], v["category"],
                             human(v["views"]), human(v["views_per_hour"]),
                             v["hours_old"], v["duration"]] for v in vids],
                           ["Title", "Channel", "Category", "Views", "Views/hr", "Hrs old", "Len"]))
        cats = Counter(v["category"] for v in vids).most_common(6)
        tags = Counter(t.lower() for v in vids for t in v["tags"]).most_common(15)
        topic = Counter(w for v in vids for w in set(words(v["title"]))).most_common(15)
        out["top_categories"], out["top_tags"], out["top_title_words"] = cats, tags, topic
        lines.append("\nCategories: " + ", ".join(f"{c} ({n})" for c, n in cats))
        lines.append("Repeated title words: " + ", ".join(f"{w} ({n})" for w, n in topic if n > 1))
        lines.append("Repeated tags: " + ", ".join(f"{t} ({n})" for t, n in tags if n > 1))
    else:
        items = trending_searches(args.region)[:args.max]
        out["searches"] = items
        lines.append(f"# Trending searches right now ({args.region}, Google Trends)")
        lines.append("These are breakout Google searches, a lead indicator for YouTube demand. "
                     "They are not YouTube view counts.\n")
        lines.append(table([[i["query"], i["approx_traffic"], i["started"][:22],
                             "; ".join(i["context"])[:90]] for i in items],
                           ["Query", "Approx. searches", "Started", "Context"]))
        if not api_key():
            lines.append("\nTip: set YOUTUBE_API_KEY (free) to see the actual trending videos "
                         "with view velocity, categories and tags.")
    emit(args, out, "\n".join(lines))


# --------------------------------------------------------------------------- #
# search (competition scan)
# --------------------------------------------------------------------------- #

def cmd_search(args):
    if not api_key():
        raise KeyMissing(
            "`search` " + KEY_HELP + " Without one: web-search the keyword, then run "
            "`channel <video url>` on the channels that show up to get their real numbers.")
    params = dict(part="snippet", type="video", q=args.query, maxResults=min(args.max, 50),
                  order=args.order, regionCode=args.region, relevanceLanguage=args.lang)
    if args.days:
        after = datetime.now(timezone.utc) - timedelta(days=args.days)
        params["publishedAfter"] = after.strftime("%Y-%m-%dT%H:%M:%SZ")
    found = api_get("search", **params).get("items", [])
    ids = [i["id"]["videoId"] for i in found if i.get("id", {}).get("videoId")]
    if not ids:
        raise NetError("no videos found for that query")
    vdata = api_get("videos", part="snippet,statistics,contentDetails", id=",".join(ids))
    chan_ids = sorted({v["snippet"]["channelId"] for v in vdata.get("items", [])})
    subs = {}
    for i in range(0, len(chan_ids), 50):
        cdata = api_get("channels", part="statistics", id=",".join(chan_ids[i:i + 50]))
        for c in cdata.get("items", []):
            st = c.get("statistics", {})
            subs[c["id"]] = None if st.get("hiddenSubscriberCount") else int(st.get("subscriberCount", 0))

    by_id = {v["id"]: v for v in vdata.get("items", [])}
    q_words = set(words(args.query))
    rows = []
    for rank, vid in enumerate(ids, 1):
        v = by_id.get(vid)
        if not v:
            continue
        sn, st = v["snippet"], v.get("statistics", {})
        views = int(st.get("viewCount", 0))
        days = age_days(parse_time(sn["publishedAt"]))
        s = subs.get(sn["channelId"])
        secs = iso_duration_seconds(v["contentDetails"].get("duration"))
        t_words = set(words(sn["title"]))
        rows.append({
            "rank": rank, "title": sn["title"], "channel": sn["channelTitle"],
            "views": views, "subs": s, "days_old": round(days),
            "views_per_day": round(views / days),
            "views_to_subs": round(views / s, 2) if s else None,
            "duration": clock(secs), "likely_short": secs <= 60 or "#shorts" in
            (sn["title"] + sn.get("description", "")).lower(),
            "query_words_in_title": round(len(q_words & t_words) / len(q_words), 2) if q_words else None,
            "tags": sn.get("tags", [])[:12],
            "url": f"https://www.youtube.com/watch?v={vid}",
        })

    views = [r["views"] for r in rows]
    known = [r for r in rows if r["subs"] is not None]
    small = [r for r in known if r["subs"] < args.small]
    stale = [r for r in rows if r["days_old"] > 730]
    exact = [r for r in rows if (r["query_words_in_title"] or 0) >= 0.99]
    outliers = sorted([r for r in known if (r["views_to_subs"] or 0) >= 3 and r["views"] >= 5000],
                      key=lambda r: r["views_to_subs"], reverse=True)
    n = len(rows)
    summary = {
        "results": n, "median_views": int(statistics.median(views)),
        "small_channel_share": round(len(small) / max(len(known), 1), 2),
        "small_channel_threshold": args.small,
        "older_than_2y_share": round(len(stale) / n, 2),
        "exact_title_match_share": round(len(exact) / n, 2),
        "outliers": len(outliers),
    }
    # Opening score: small channels ranking + stale results + few exact-match titles.
    opening = (summary["small_channel_share"] * 50 + summary["older_than_2y_share"] * 25
               + (1 - summary["exact_title_match_share"]) * 25)
    summary["opening_score"] = round(opening)
    summary["verdict"] = ("open - small channels already rank here" if opening >= 55 else
                          "contested - winnable with a sharper angle" if opening >= 30 else
                          "crowded - big channels own this; go more specific")

    lines = [f"# Who ranks for \"{args.query}\" ({args.region}, order={args.order})", "",
             table([[r["rank"], r["title"][:60], r["channel"][:20], human(r["views"]),
                     human(r["subs"]), r["days_old"], human(r["views_per_day"]),
                     r["views_to_subs"] if r["views_to_subs"] is not None else "-",
                     r["duration"]] for r in rows],
                   ["#", "Title", "Channel", "Views", "Subs", "Days", "Views/day", "Views/subs", "Len"]),
             "", "## Read-out",
             f"- Median views of ranking videos: {human(summary['median_views'])} "
             "(a rough sign of demand, not a search volume)",
             f"- Channels under {human(args.small)} subs: {len(small)}/{len(known)}",
             f"- Results older than 2 years: {len(stale)}/{n}",
             f"- Titles containing every query word: {len(exact)}/{n}",
             f"- Opening score: {summary['opening_score']}/100 -> {summary['verdict']}"]
    if outliers:
        lines.append("\n## Outliers (views far above the channel's size - study these)")
        lines += [f"- {r['views_to_subs']}x  {r['title']}  ({r['channel']}, {human(r['views'])} views) {r['url']}"
                  for r in outliers[:8]]
    tags = Counter(t.lower() for r in rows for t in r["tags"]).most_common(15)
    if tags:
        lines.append("\nTags ranking videos share: " + ", ".join(f"{t} ({c})" for t, c in tags if c > 1))
    emit(args, {"query": args.query, "summary": summary, "videos": rows,
                "shared_tags": tags}, "\n".join(lines))


# --------------------------------------------------------------------------- #
# channel (keyless, via public RSS feed)
# --------------------------------------------------------------------------- #

def resolve_channel(ref):
    ref = ref.strip()
    m = re.search(r"(UC[\w-]{22})", ref)
    if m:
        return m.group(1)
    if ref.startswith("http"):
        url = ref
    else:
        url = "https://www.youtube.com/" + (ref if ref.startswith("@") else "@" + ref)
    vid = re.search(r"(?:[?&]v=|youtu\.be/|/shorts/|/live/|/embed/)([\w-]{11})", url)
    is_video = bool(vid)
    if is_video:  # Shorts/live/short links all have a normal watch page
        url = "https://www.youtube.com/watch?v=" + vid.group(1)
    try:
        raw, _ = fetch(url)
    except NotFound:
        raise NotFound(f"no channel or video at {url} - check the handle, or pass a video URL "
                       "from that channel, or its UC... id")
    page = raw.decode("utf-8", "replace")
    if is_video:  # the owner of the video, not a recommended video's channel
        pats = (r'"videoDetails":\{.{0,20000}?"channelId":"(UC[\w-]{22})"',
                r'<meta itemprop="channelId" content="(UC[\w-]{22})"',
                r'"ownerProfileUrl".{0,400}?"channelId":"(UC[\w-]{22})"')
    else:
        pats = (r'<link rel="canonical" href="https://www\.youtube\.com/channel/(UC[\w-]{22})"',
                r'"externalId":"(UC[\w-]{22})"', r'channel_id=(UC[\w-]{22})',
                r'"channelId":"(UC[\w-]{22})"')
    for pat in pats:
        m = re.search(pat, page, re.S)
        if m:
            return m.group(1)
    if is_video:  # last resort: the public oEmbed endpoint names the uploader
        try:
            raw, _ = fetch("https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(url, safe=""))
            author = json.loads(raw.decode("utf-8")).get("author_url", "")
            if author and not re.search(r"(watch\?|youtu\.be/)", author):
                return resolve_channel(author)
        except (NetError, InputError, ValueError):
            pass
    raise NetError(f"could not find a channel id at {url}; pass the UC... id directly "
                   "(Channel page > About > Share > Copy channel ID)")


def cmd_channel(args):
    cid = resolve_channel(args.channel)
    raw, _ = fetch(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}")
    root = ET.fromstring(raw)
    name = child_text(root, "title")
    vids = []
    for entry in root:
        if local(entry.tag) != "entry":
            continue
        link = next((c.get("href", "") for c in entry if local(c.tag) == "link"), "")
        views = likes = 0
        for el in entry.iter():
            if local(el.tag) == "statistics":
                views = int(el.get("views", 0))
            elif local(el.tag) == "starRating":
                likes = int(el.get("count", 0))
        published = parse_time(child_text(entry, "published"))
        days = age_days(published)
        title = child_text(entry, "title")
        vids.append({"title": title, "published": published.date().isoformat(),
                     "days_old": round(days, 1), "views": views, "likes": likes,
                     # under a day old there is no meaningful daily rate yet
                     "views_per_day": round(views / days) if days >= 1 else None,
                     "title_chars": len(title), "is_short": "/shorts/" in link, "url": link})
    if not vids:
        raise NetError("the channel feed has no public videos")

    def block(group, label):
        if not group:
            return None
        settled = [v for v in group if v["days_old"] >= 2] or group  # ignore uploads still climbing
        med = statistics.median(v["views"] for v in settled)
        for v in group:
            v["vs_median"] = round(v["views"] / med, 1) if med else None
        return {"type": label, "count": len(group), "median_views": int(med),
                "median_title_chars": int(statistics.median(v["title_chars"] for v in group))}

    longs = [v for v in vids if not v["is_short"]]
    shorts = [v for v in vids if v["is_short"]]
    stats = [b for b in (block(longs, "long-form"), block(shorts, "shorts")) if b]
    ages = sorted(v["days_old"] for v in vids)
    gaps = [b - a for a, b in zip(ages, ages[1:])]
    cadence = round(statistics.median(gaps), 1) if gaps else None  # median: bursts and long breaks do not skew it
    newest = round(ages[0])
    winners = sorted([v for v in vids if (v.get("vs_median") or 0) >= 1.5 and v["days_old"] >= 2],
                     key=lambda v: v["vs_median"], reverse=True)
    title_words = Counter(w for v in vids for w in set(words(v["title"]))).most_common(12)
    patterns = {
        "with_number": sum(bool(re.search(r"\d", v["title"])) for v in vids),
        "question": sum("?" in v["title"] for v in vids),
        "all_caps_word": sum(bool(re.search(r"\b[A-Z]{4,}\b", v["title"])) for v in vids),
        "brackets": sum(bool(re.search(r"[\(\[]", v["title"])) for v in vids),
    }

    lines = [f"# {name} - last {len(vids)} uploads",
             f"https://www.youtube.com/channel/{cid}  <- confirm this is the channel you meant; "
             "handles can point at old or unrelated accounts.",
             (f"Typical gap between uploads: {cadence} days. " if cadence is not None else "")
             + f"Most recent upload: {newest} days ago.", ""]
    for b in stats:
        lines.append(f"- {b['type']}: {b['count']} videos, median {human(b['median_views'])} views, "
                     f"median title length {b['median_title_chars']} chars")
    lines += ["", table([[v["published"], "Short" if v["is_short"] else "Long", v["title"][:64],
                          human(v["views"]),
                          human(v["views_per_day"]) if v["views_per_day"] is not None else "new",
                          v.get("vs_median", "-")]
                         for v in vids],
                        ["Date", "Type", "Title", "Views", "Views/day", "x median"])]
    if winners:
        lines.append("\n## Over-performers (1.5x+ the channel's own median for that format)")
        lines += [f"- {v['vs_median']}x  {v['title']}" for v in winners[:6]]
    lines.append(f"\nTitle habits: numbers {patterns['with_number']}/{len(vids)}, questions "
                 f"{patterns['question']}/{len(vids)}, CAPS word {patterns['all_caps_word']}/{len(vids)}, "
                 f"brackets {patterns['brackets']}/{len(vids)}")
    lines.append("Repeated title words: " + ", ".join(f"{w} ({c})" for w, c in title_words if c > 1))
    lines.append("\nNotes: medians ignore uploads under 2 days old. This feed has no subscriber "
                 "count - read it off the channel page if you need it.")
    emit(args, {"channel": name, "channel_id": cid, "channel_url": f"https://www.youtube.com/channel/{cid}",
                "median_gap_days": cadence, "days_since_last_upload": newest, "formats": stats,
                "title_patterns": patterns, "title_words": title_words, "videos": vids},
         "\n".join(lines))


# --------------------------------------------------------------------------- #
# lint (offline metadata checker)
# --------------------------------------------------------------------------- #

CLICKBAIT = ["you won't believe", "you wont believe", "gone wrong", "gone sexual",
             "not clickbait", "shocking", "must watch", "must see", "100% working",
             "100% real", "insane!!!", "exposed", "i almost died", "emotional"]
GENERIC_TAGS = {"video", "videos", "youtube", "viral", "trending", "funny", "new", "best",
                "vlog", "subscribe", "like", "fyp", "foryou", "shorts", "viral video"}
EMOJI = re.compile("[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF]")
HASHTAG = re.compile(r"(?<!\w)#[^\s#]+")
TIMESTAMP = re.compile(r"^\W{0,3}(?:(\d{1,2}):)?(\d{1,2}):(\d{2})\b", re.M)


def cmd_lint(args):
    title = (args.title or "").strip()
    desc = args.description or ""
    if args.description_file:
        with open(args.description_file, encoding="utf-8") as f:
            desc = f.read()
    tags = [t.strip() for t in (args.tags or "").split(",") if t.strip()]
    kw = (args.keyword or "").strip().lower()
    if not (title or desc or tags):
        raise InputError("give at least one of --title, --description, --tags")

    findings = []

    def add(level, area, msg):
        findings.append({"level": level, "area": area, "message": msg})

    # ---- title
    if title:
        n = len(title)
        letters = [c for c in title if c.isalpha()]
        caps_ratio = sum(c.isupper() for c in letters) / max(len(letters), 1)
        if n > 100:
            add("error", "title", f"{n} characters - YouTube's limit is 100.")
        elif n > 70:
            add("warn", "title", f"{n} characters - gets cut off around 60-70 on phones and in "
                "suggested videos. Put the hook in the first 50.")
        elif n < 20:
            add("warn", "title", f"Only {n} characters - probably too vague to earn a click or match a search.")
        else:
            add("ok", "title", f"Length {n} characters.")
        if "<" in title or ">" in title:
            add("error", "title", "Contains < or >, which YouTube rejects.")
        if caps_ratio > 0.6 and len(letters) > 8:
            add("warn", "title", "Mostly ALL CAPS - reads as shouting/spam. Capitalise one or two words at most.")
        if re.search(r"[!?]{3,}", title):
            add("warn", "title", "Stacked punctuation (!!! / ???) looks like spam.")
        if len(EMOJI.findall(title)) > 2:
            add("warn", "title", "More than two emoji - distracting and can truncate the title.")
        if len(HASHTAG.findall(title)) > 2:
            add("warn", "title", "More than two hashtags in the title wastes the space viewers read.")
        if re.match(r"\s*(ep(isode)?\.?|part|pt\.?|vlog|#)\s*#?\d+", title, re.I):
            add("warn", "title", "Starts with an episode/part number - new viewers get no reason to "
                "click. Lead with the hook, put the number at the end.")
        hits = [p for p in CLICKBAIT if p in title.lower()]
        if hits:
            add("warn", "title", f"Clickbait phrasing ({', '.join(hits)}) - only keep it if the video "
                "delivers exactly that in the first 30 seconds; broken promises tank retention.")
        if kw:
            pos = title.lower().find(kw)
            kw_words = set(words(kw))
            if pos == -1 and kw_words and kw_words <= set(words(title)):
                add("ok", "title", "All keyword words are present (not as an exact phrase - fine).")
            elif pos == -1:
                add("info", "title", f"Target keyword \"{kw}\" is not in the title. Fine for a "
                    "curiosity/browse-style title; for a search-led video, work it in.")
            elif pos > 40:
                add("warn", "title", "Keyword appears late - move it into the first 40 characters "
                    "so it survives truncation.")
            else:
                add("ok", "title", "Keyword is near the front.")
            if title.lower().count(kw) > 1:
                add("warn", "title", "Keyword repeated in the title - that is stuffing, say it once.")
        if re.search(r"\b20\d{2}\b", title):
            add("info", "title", "Contains a year - remember to update it, or it will look stale.")

        thumb_text = (getattr(args, "thumb_text", None) or "").strip()
        if thumb_text:
            tw, ttl = set(words(thumb_text)), set(words(title))
            if len(thumb_text.split()) > 4:
                add("warn", "thumbnail text", f"{len(thumb_text.split())} words - keep thumbnail "
                    "text to four or fewer so it reads at phone size.")
            if tw and len(tw & ttl) / len(tw) >= 0.6:
                add("warn", "thumbnail text", "Mostly repeats the title - they are seen together, "
                    "so let the thumbnail say something the title does not.")
            elif tw:
                add("ok", "thumbnail text", "Complements the title rather than repeating it.")

    # ---- description
    if desc:
        n = len(desc)
        blanks = re.findall(r"\[[^\]\n]{3,80}\]|\bXX+\b|\bTODO\b|\blorem ipsum\b", desc, re.I)
        if blanks:
            add("warn", "description", f"{len(blanks)} unfilled placeholder(s), e.g. {blanks[0]} - "
                "fill these in before publishing.")
        first = desc.strip()[:150]
        tagsd = HASHTAG.findall(desc)
        if n > 5000:
            add("error", "description", f"{n} characters - YouTube's limit is 5,000.")
        elif n < 200:
            add("warn", "description", f"Only {n} characters - add 2-3 sentences saying what the "
                "viewer gets, in natural language.")
        else:
            add("ok", "description", f"Length {n} characters.")
        if "<" in desc or ">" in desc:
            add("error", "description", "Contains < or >, which YouTube rejects.")
        if re.match(r"\s*(https?://|www\.)", desc):
            add("warn", "description", "Opens with a link - the first ~150 characters show in search "
                "and under the video; open with the payoff instead.")
        if kw and kw not in first.lower() and not set(words(kw)) <= set(words(first)):
            add("warn", "description", "Target keyword is missing from the first 150 characters.")
        if kw:
            wc = max(len(desc.split()), 1)
            density = desc.lower().count(kw) * len(kw.split()) / wc
            if desc.lower().count(kw) > 4 and density > 0.04:
                add("warn", "description", f"Keyword appears {desc.lower().count(kw)} times "
                    f"({density:.0%} of the text) - reads as stuffing.")
        if len(tagsd) > 60:
            add("error", "description", f"{len(tagsd)} hashtags - above 60 YouTube ignores all of them.")
        elif len(tagsd) > 15:
            add("warn", "description", f"{len(tagsd)} hashtags - only the first three show above the "
                "title; 3-5 relevant ones is plenty.")
        comma_lines = [l for l in desc.splitlines() if l.count(",") >= 8 and len(l.split()) < l.count(",") * 4]
        if comma_lines:
            add("warn", "description", "Looks like a comma-separated keyword dump - a list of tags in "
                "the description breaks YouTube's spam policy. Delete it.")
        stamps = [(int(h or 0) * 3600 + int(m) * 60 + int(s)) for h, m, s in TIMESTAMP.findall(desc)]
        if stamps:
            if stamps[0] != 0:
                add("warn", "description", "Chapters must start at 0:00 or YouTube will not show them.")
            if len(stamps) < 3:
                add("warn", "description", "Chapters need at least three timestamps.")
            if stamps != sorted(stamps):
                add("warn", "description", "Chapter timestamps are not in ascending order.")
            if any(b - a < 10 for a, b in zip(stamps, stamps[1:])):
                add("warn", "description", "Each chapter must be at least 10 seconds long.")
            if stamps[0] == 0 and len(stamps) >= 3 and stamps == sorted(stamps):
                add("ok", "description", f"{len(stamps)} chapters, valid format.")
        else:
            add("info", "description", "No chapters - for videos over ~5 minutes, timestamps add "
                "key moments in search.")

    # ---- tags
    if tags:
        total = sum(len(t) + (2 if " " in t else 0) for t in tags) + max(len(tags) - 1, 0)
        low = [t.lower() for t in tags]
        if total > 500:
            add("error", "tags", f"About {total} characters - YouTube's limit is 500 in total.")
        else:
            add("ok", "tags", f"{len(tags)} tags, about {total}/500 characters.")
        if len(tags) > 15:
            add("warn", "tags", "More than 15 tags dilutes the signal - 5-10 specific ones is enough.")
        dupes = [t for t, c in Counter(low).items() if c > 1]
        if dupes:
            add("warn", "tags", f"Duplicates: {', '.join(dupes)}.")
        generic = [t for t in low if t in GENERIC_TAGS]
        if generic:
            add("warn", "tags", f"Generic tags do nothing: {', '.join(generic)}.")
        if kw and low and low[0] != kw:
            add("info", "tags", "Put the exact target keyword as the first tag.")
        body = (title + " " + desc).lower()
        if title or desc:
            body_words = set(words(body))
            off = [t for t in tags if not (set(words(t)) & body_words)]
            if len(off) > len(tags) / 2:
                add("warn", "tags", "Most tags share no words with your title/description "
                    f"({', '.join(off[:5])}...). Unrelated tags count as misleading metadata.")

    penalty = {"error": 25, "warn": 8, "info": 0, "ok": 0}
    score = max(0, 100 - sum(penalty[f["level"]] for f in findings))
    icon = {"error": "ERROR", "warn": "WARN ", "info": "INFO ", "ok": "OK   "}
    lines = [f"# Metadata check - score {score}/100", ""]
    for area in ("title", "thumbnail text", "description", "tags"):
        group = [f for f in findings if f["area"] == area]
        if group:
            lines.append(f"## {area.capitalize()}")
            lines += [f"- {icon[f['level']]} {f['message']}" for f in group]
            lines.append("")
    lines.append("This checks mechanics only. It cannot judge whether the title is interesting - "
                 "that is still your call.")
    emit(args, {"score": score, "findings": findings}, "\n".join(lines))
    return 0


# --------------------------------------------------------------------------- #
# thumb (offline thumbnail spec check)
# --------------------------------------------------------------------------- #

def image_info(path):
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", data[16:24])
        return "PNG", w, h
    if data[:6] in (b"GIF87a", b"GIF89a"):
        w, h = struct.unpack("<HH", data[6:10])
        return "GIF", w, h
    if data[:2] == b"BM":
        w, h = struct.unpack("<ii", data[18:26])
        return "BMP", w, abs(h)
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "WEBP", None, None
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                i += 2
                continue
            seg = struct.unpack(">H", data[i + 2:i + 4])[0]
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return "JPEG", w, h
            i += 2 + seg
        return "JPEG", None, None
    return None, None, None


def cmd_thumb(args):
    path = args.image
    if not os.path.isfile(path):
        raise InputError(f"no such file: {path}")
    size = os.path.getsize(path)
    fmt, w, h = image_info(path)
    findings = []

    def add(level, msg):
        findings.append({"level": level, "message": msg})

    if fmt is None:
        add("error", "Not a recognised image. YouTube accepts JPG, PNG, GIF (non-animated).")
    elif fmt == "WEBP":
        add("error", "WebP is not accepted for custom thumbnails - export as JPG or PNG.")
    else:
        add("ok", f"Format {fmt}.")
    if w and h:
        ratio = w / h
        vertical = h > w
        if vertical:
            if abs(ratio - 9 / 16) > 0.02:
                add("warn", f"{w}x{h} is vertical but not 9:16 (Shorts thumbnails should be 9:16).")
            else:
                add("ok", f"{w}x{h}, 9:16 - a Shorts thumbnail.")
        elif abs(ratio - 16 / 9) > 0.02:
            add("warn", f"{w}x{h} is {ratio:.2f}:1, not 16:9 - YouTube will add bars or crop it.")
        else:
            add("ok", f"{w}x{h}, 16:9.")
        long_side = max(w, h)
        if min(w, h) < 360 or long_side < 640:
            add("error", "Below YouTube's 640px minimum width.")
        elif long_side < 1280:
            add("warn", "Under 1280x720 - will look soft on TVs and desktop. Export at 1280x720 or larger.")
    mb = size / 1_048_576
    if mb > 50:
        add("error", f"{mb:.1f} MB - over every YouTube limit.")
    elif mb > 2:
        add("warn", f"{mb:.1f} MB - over the classic 2 MB limit. Newer desktop uploads may accept "
            "larger files, but mobile and many accounts still reject them; compress to under 2 MB to be safe.")
    else:
        add("ok", f"{mb:.2f} MB.")

    visual, preview = None, None
    try:
        from PIL import Image, ImageStat  # optional
        im = Image.open(path).convert("RGB")
        g = im.convert("L")
        st = ImageStat.Stat(g)
        mean, std = st.mean[0], st.stddev[0]
        visual = {"brightness_0_255": round(mean), "contrast_stddev": round(std)}
        if std < 40:
            add("warn", f"Low contrast (spread {std:.0f}) - will blur into the feed at small sizes.")
        if mean < 55:
            add("warn", "Very dark overall - hard to read on phones in daylight and next to dark mode UI.")
        if w and h and w > h:
            bw, bh = im.size
            corner = g.crop((int(bw * 0.80), int(bh * 0.82), bw, bh))
            cs = ImageStat.Stat(corner)
            if cs.stddev[0] > 55:
                add("info", "Busy bottom-right corner - YouTube's duration badge covers this area; "
                    "keep text and faces out of it.")
        if args.preview:
            small = im.copy()
            small.thumbnail((168, 94) if (w or 1) >= (h or 1) else (94, 168))
            small.save(args.preview)
            preview = args.preview
            add("info", f"Wrote a phone-feed-size preview to {preview} - open it and check the "
                "text is still readable and the subject is still obvious.")
    except ImportError:
        add("info", "Install Pillow (`pip install pillow`) for contrast checks and a phone-size "
            "preview. Without it, view the image yourself at ~170px wide.")

    icon = {"error": "ERROR", "warn": "WARN ", "info": "INFO ", "ok": "OK   "}
    lines = [f"# Thumbnail check - {os.path.basename(path)}", ""]
    lines += [f"- {icon[f['level']]} {f['message']}" for f in findings]
    lines.append("\nSpecs only. Judge the design itself against references/thumbnails.md.")
    emit(args, {"file": path, "format": fmt, "width": w, "height": h, "bytes": size,
                "visual": visual, "preview": preview, "findings": findings}, "\n".join(lines))


# --------------------------------------------------------------------------- #
# cli
# --------------------------------------------------------------------------- #

def build_parser():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", help="machine-readable output")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("suggest", parents=[common], help="autocomplete keyword ideas")
    s.add_argument("seed")
    s.add_argument("--questions", action="store_true", help="add question and modifier variants")
    s.add_argument("--deep", action="store_true", help="questions + a-z expansion (about 40 requests)")
    s.add_argument("--region", default="US")
    s.add_argument("--lang", default="en")
    s.set_defaults(func=cmd_suggest)

    s = sub.add_parser("trending", parents=[common], help="what is trending now")
    s.add_argument("--region", default="US", help="two-letter country code")
    s.add_argument("--category", help="category id, e.g. 20 Gaming, 27 Education, 28 Sci & Tech")
    s.add_argument("--max", type=int, default=25)
    s.add_argument("--source", choices=["auto", "api", "trends"], default="auto",
                   help="api = trending videos (needs key); trends = Google trending searches")
    s.set_defaults(func=cmd_trending)

    s = sub.add_parser("search", parents=[common], help="competition scan for a keyword (needs key)")
    s.add_argument("query")
    s.add_argument("--max", type=int, default=15)
    s.add_argument("--days", type=int, help="only videos published in the last N days")
    s.add_argument("--order", choices=["relevance", "viewCount", "date"], default="relevance")
    s.add_argument("--region", default="US")
    s.add_argument("--lang", default="en")
    s.add_argument("--small", type=int, default=50000,
                   help="subscriber count under which a channel counts as small (default 50000)")
    s.set_defaults(func=cmd_search)

    s = sub.add_parser("channel", parents=[common], help="a channel's recent uploads (no key)")
    s.add_argument("channel", help="@handle, channel URL, UC... id, or the URL of any video from the channel")
    s.set_defaults(func=cmd_channel)

    s = sub.add_parser("lint", parents=[common], help="check title / description / tags")
    s.add_argument("--title")
    s.add_argument("--description")
    s.add_argument("--description-file")
    s.add_argument("--tags", help="comma-separated")
    s.add_argument("--keyword", help="the search phrase you want to rank for")
    s.add_argument("--thumb-text", help="the words on the thumbnail, to check against the title")
    s.set_defaults(func=cmd_lint)

    s = sub.add_parser("thumb", parents=[common], help="check a thumbnail file")
    s.add_argument("image")
    s.add_argument("--preview", help="write a phone-size preview PNG here (needs Pillow)")
    s.set_defaults(func=cmd_thumb)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)

    def fail(kind, message, code, hint=""):
        if args.json:  # keep stdout parseable even on failure
            print(json.dumps({"error": kind, "message": message, "hint": hint}, ensure_ascii=False))
        print(f"{kind}: {message}" + (f"\n{hint}" if hint else ""), file=sys.stderr)
        return code

    try:
        return args.func(args) or 0
    except InputError as e:
        return fail("input error", str(e), 1)
    except KeyMissing as e:
        return fail("api key missing", str(e), 2)
    except NetError as e:
        return fail("network problem", str(e), 2,
                    "Fallback: use web search for this step and say the information comes "
                    "from search results, not from this script.")


if __name__ == "__main__":
    sys.exit(main())
