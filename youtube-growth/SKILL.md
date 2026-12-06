---
name: youtube-growth
description: YouTube research and packaging coach. Finds trending topics and rising searches, picks and validates niches, generates video ideas, writes and checks titles, tags, descriptions and hashtags, briefs and reviews thumbnails, and flags SEO mistakes to avoid. Use this whenever someone asks what is trending on YouTube, what videos or topics to make, which niche to choose, how to title or tag a video, what a thumbnail should look like, why a video is not getting views, or what to avoid in YouTube SEO - even if they just say "help my channel grow" or paste a title and ask if it is good.
license: MIT
compatibility: Works in Claude Code, Claude.ai, Codex and other agents that read SKILL.md. Bundled script needs Python 3.8+ (standard library only). Live data needs internet access; a free YOUTUBE_API_KEY is optional.
---

# YouTube Growth

Help a creator decide **what to make** and **how to package it** so it gets found and clicked,
using live data where possible and saying plainly when something is a judgment call.

## How to work

1. **Get the context, cheaply.** You need: niche or topic, who the viewer is, country/language,
   long-form or Shorts, and roughly how big the channel is. If the person gave most of this,
   start. If the niche itself is missing and the request depends on it, ask one short question.
   Otherwise assume (US, English, long-form, small channel), say so in one line, and carry on.
   Channel size matters most: a 500-subscriber channel should chase specific, low-competition
   topics; a 500K channel can go broad.

2. **Pull real data before giving opinions.** Advice built on live searches and real videos is
   worth far more than generic tips. Use `scripts/yt.py` (below). If a command exits with code 2,
   the network or API is unavailable: use your web search tool for that step instead, or say what
   could not be checked. If other YouTube data tools are connected in this session (analytics,
   keyword or outlier tools), use them for numbers and use this skill for the method - but if
   a tool spends the person's credits or money, ask before using it.

3. **Never invent numbers.** No made-up search volumes, CTRs, RPMs or view predictions. Say
   where each number came from (autocomplete, API, a channel feed, web search) and label
   anything else as an estimate or a judgment. Drafts for a video that is not made yet need
   details only the creator has (a real price, chapter times): write those as obvious
   placeholders like `[your total]` rather than plausible-looking figures - `lint` flags any
   left unfilled.

4. **Give decisions, not menus.** Rank the options, recommend one, and explain why in a line.
   Finish with what to do next.

## The toolkit

Run from this skill's folder. Add `--json` to any command for structured output.

| Need | Command | Key? |
|---|---|---|
| What people search for | `python3 scripts/yt.py suggest "<seed>" --questions` (`--deep` for a-z expansion) | no |
| What is trending now | `python3 scripts/yt.py trending --region US [--category 20]` | optional |
| Who ranks, how hard to beat | `python3 scripts/yt.py search "<keyword>" [--days 90]` | yes |
| What works for a competitor | `python3 scripts/yt.py channel <@handle or any video URL from the channel>` | no |
| Check title/description/tags | `python3 scripts/yt.py lint --title "..." --tags "a,b" --keyword "..." [--thumb-text "..."] [--description-file f.txt]` | offline |
| Check a thumbnail file | `python3 scripts/yt.py thumb image.jpg --preview small.png` | offline |

Exit code 1 means bad input (for example a handle that does not exist); exit code 2 means the
network is blocked or the key is missing.

### Working without an API key

Without `YOUTUBE_API_KEY`, `search` is unavailable and `trending` shows Google's breakout
searches instead of trending videos (and ignores `--category`). Cover competition like this:

1. Web-search the keyword (for example `site:youtube.com cheap dorm meals`) to see which videos
   and channels show up. Web search gives titles and links but rarely views, dates or
   subscriber counts, so it cannot tell you how hard a topic is on its own.
2. Run `channel <video url>` on three to five of those results. That resolves each video's
   channel and returns real view counts, medians and over-performers. Prefer channels close to
   the creator's size and audience over the giants of the wider category.
3. Check the channel name and link the command prints. Guessed handles are unreliable - they
   can 404 or point at an unrelated account - so start from a video URL when you can.

Say clearly which conclusions rest on feed data and which are your read of search results.

### Free API key

Mention once, if the person will use this regularly, that a free key unlocks `search` and
trending videos; do not nag. Steps: Google Cloud Console > create a project > APIs & Services >
Library > enable "YouTube Data API v3" > Credentials > Create credentials > API key, then
`export YOUTUBE_API_KEY="..."`. Free quota is 10,000 units a day; a `search` costs about 102.

Category ids for `trending`: 1 Film, 2 Autos, 10 Music, 15 Pets, 17 Sports, 19 Travel,
20 Gaming, 22 People & Blogs, 23 Comedy, 24 Entertainment, 25 News, 26 Howto & Style,
27 Education, 28 Science & Tech.

## Which path to take

Read only the reference file for the job in front of you.

| The person wants | Do this | Read |
|---|---|---|
| Trending topics, "what's hot" | Trends workflow | `references/trend-research.md` |
| Video ideas / topics for their channel | Ideas workflow | `references/trend-research.md` |
| A niche, or a check on their niche | Niche workflow | `references/niches.md` |
| Titles | Title workflow | `references/titles.md` |
| Tags, description, hashtags, chapters | Metadata workflow | `references/tags-and-metadata.md` |
| Thumbnail concept or review | Thumbnail workflow | `references/thumbnails.md` |
| What to avoid, "why no views", an SEO audit | Audit workflow | `references/seo-avoid.md` |
| A full package for one video | Title + thumbnail + metadata workflows, in that order | all three |

Requests often combine several of these ("give me ideas, package the best one, and tell me
what to avoid"). Chain them in this order - ideas, then title, thumbnail, metadata, then the
avoid list - reading each reference as you reach it, and deliver one answer rather than
separate reports.

### Trends workflow
Run `trending` for the region (and category if the niche maps to one), then `suggest` on the
two or three trends that fit the niche. Sort each trend into **spike** (days), **seasonal**
(returns yearly) or **rising** (months of growth), because the right response differs: spikes
only pay if the video ships within about 48 hours, rising topics are where small channels win.
Drop trends that do not fit the channel's audience - a trend video the existing audience
ignores teaches YouTube to stop recommending the channel.

Output: a ranked table - topic, type, evidence (the number and its source), fit for this
channel, a concrete video angle, and how fast they must publish.

### Ideas workflow
`suggest --questions` on the niche for demand, `channel` on 2-3 competitors for what already
over-performs, then `search` on the best candidates if a key is set. Favour ideas where demand
is visible **and** the ranking videos are old, off-target, or from small channels.

Output: one ranked table of about 10 ideas - working title, the evidence behind it, why this
channel can win it, format (long-form/Short), and a 1-5 score for demand, opening, fit and
durability. Mark the top 3 to make first, and mark any idea with no data behind it as an
untested hunch.

### Niche workflow
Score each candidate with the six-factor scorecard in `references/niches.md`, using `suggest`,
`trending` and `search`/`channel` for evidence. Be honest about weak niches - steering someone
away from a dead end is the most valuable thing this skill does.

Output: the scorecard table, a verdict per niche, the recommended niche narrowed to a specific
audience + promise, and the first 5 videos to test it.

### Title workflow
Find the target phrase with `suggest`, look at what ranking titles do with `search` or
`channel`, then write 8-10 titles across different angles (not ten rewordings of one). Run the
best three through `lint`. Recommend one, with a runner-up to A/B test.

### Metadata workflow
Write the description (payoff in the first 150 characters, natural language, chapters for
videos over ~5 minutes), 5-10 tags, and 3 hashtags. Run `lint` and fix anything it flags.
Tell the person the truth about tags: they matter very little, so this takes two minutes, not
twenty.

### Thumbnail workflow
For a concept: give 2-3 distinct concepts, each with subject, emotion or tension, text (four
words or fewer, different from the title), colours, and layout. For a review: run `thumb`,
look at the image yourself if you can view images (and at the `--preview` phone-size version),
then critique against the checklist. The thumbnail and title work as a pair - always review
them together (`lint --thumb-text` catches thumbnail text that repeats the title).

### Audit workflow
Run `lint` on what they have, `channel` on their own channel if they share it, then go through
`references/seo-avoid.md`. Separate **policy risks** (can get a video removed) from **things
that hurt performance**, and bring up a myth only when the person is acting on one. Lead with
the two or three fixes that matter most; a list of thirty equal-weight problems helps no one.

If there is nothing to audit yet (a new channel, or "what should I avoid?" asked in general),
pick the five or six items from the reference that are most likely to bite *this* creator -
given their niche, channel size and format - instead of reciting the whole list.

## Output style

Lead with the recommendation. Use a table when comparing options, short bullets otherwise.
Show the evidence next to each claim. Keep titles, tags and descriptions in copy-paste-ready
blocks. End with "Next steps": at most three actions, in order.

Be straight about what YouTube SEO can and cannot do: packaging and topic choice get the click;
the video itself has to keep the viewer. If the real problem is the content (retention), say so
rather than polishing metadata.
