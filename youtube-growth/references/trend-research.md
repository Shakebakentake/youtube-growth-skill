# Finding trending topics and video ideas

## Where the signal comes from

| Source | What it tells you | How to get it |
|---|---|---|
| YouTube autocomplete | What viewers type right now, in popularity order | `yt.py suggest "<seed>" --questions` |
| Most-popular chart | Which videos are gaining fastest in a country/category | `yt.py trending --region XX --category N` (needs key) |
| Google trending searches | Breakout searches, hours ahead of YouTube demand | `yt.py trending --source trends` |
| Competitor over-performers | Topics proven to work for this exact audience | `yt.py channel @handle` |
| Ranking results | Whether a topic is already owned | `yt.py search "<keyword>"` (needs key) |
| YouTube Charts / Google Trends site | Longer-term direction (set Google Trends to "YouTube Search") | web search / browser |
| The creator's own Studio | Analytics > Trends / Inspiration, and "what your audience watches" | ask the person to look |

YouTube removed its general Trending page in 2025 and replaced it with category charts, so
"what's trending" is now a per-category and per-audience question. Always ask "trending for
whom?" before answering.

If the scripts cannot reach the network, do the same steps with web search: search the niche
plus "this week", note which videos and channels appear, and say the information comes from
search results. Web search rarely shows views or dates, so feed the video links it finds into
`yt.py channel <video url>` to get real numbers. Without trend data, timing advice (seasonal
peaks, how long a spike will last) is your judgment - say so.

## Sort every trend into one of three types

- **Spike** - news, a release, a meme. Lives for days. Worth it only if the video can be
  published within about 48 hours and the channel is credibly about that subject.
- **Seasonal** - returns every year (exams, tax season, holidays, sports seasons, annual
  product launches). Publish 2-4 weeks before the peak so the video is indexed and has watch
  history when demand arrives.
- **Rising** - steady growth over months (a new tool, hobby, game, diet, technique). This is
  the best ground for small channels: demand is growing faster than the supply of good videos.

Evidence for the type: a Google-trends-only hit with huge traffic is a spike; autocomplete
suggestions containing a year or event name are spike/seasonal; a topic where the ranking
videos are all recent and from small channels is usually rising.

## The fit test (run it before recommending any trend)

1. Would this channel's existing viewers click it? If not, skip it - a trend video the
   audience ignores lowers the channel's performance with its own subscribers.
2. Can the creator add something (experience, a test, a comparison, a clearer explanation), or
   would it be the fortieth identical video?
3. Can it ship while the trend is alive?
4. Will it still get searched in six months? Prefer angles that turn a spike into evergreen
   ("what X means for Y" over "X just happened").

## Turning data into ideas

**The outlier method.** Look for videos doing several times what the channel normally gets:
the "x median" column in `channel` output, or "Views/subs" in `search` output. (`channel` has
no subscriber count - read it off the channel page if needed.) An outlier on a small channel
means the *topic and packaging* carried it, not the creator's fame - so it is repeatable.
Borrow the topic or format; never copy the title or thumbnail.

**The gap method.** In `search` output, a topic is open when small channels already rank,
results are more than two years old, or few titles actually match the query. The script's
"opening score" summarises this; treat it as a pointer, not a measurement.

**The question method.** `suggest --questions` returns the literal questions people ask. Each
one is a video whose title is already written by the audience.

**Idea angles to rotate through**, so a list is not ten versions of one video:
- beginner guide / mistakes to avoid
- comparison (X vs Y) / ranking / tier list
- personal experiment ("I tried X for 30 days")
- cost or time ("X on a $50 budget", "X in 10 minutes")
- myth-busting / "what nobody tells you"
- update ("X in 2027: what changed")
- case study / breakdown of someone else's result

## Ranking ideas

Score each idea 1-5 on: demand (evidence someone wants it), opening (can this channel rank or
get suggested), fit (audience + creator), and durability (search life). The scores are your
judgment, so say which evidence each rests on; they go in the same table as the ideas (the
format is in SKILL.md). An idea with no evidence behind it can still be listed, but mark it
"untested hunch".

## Shorts

Shorts trends move through sounds, formats and remixes rather than search. Use `channel` to see
which of a competitor's Shorts beat their Shorts median, keep the first second visually
arresting, and treat Shorts as a discovery layer that points to long-form on the same topic.
