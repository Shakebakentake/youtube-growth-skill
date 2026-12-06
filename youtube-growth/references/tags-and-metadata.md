# Tags, descriptions, hashtags and chapters

## How much each one matters

Roughly in this order: **the video itself** (do people keep watching, are they satisfied) >
**title + thumbnail** (do people click) > **description, captions, chapters** (help YouTube
understand and surface the video) > **hashtags** > **tags**.

Be honest with the creator about this. YouTube's own help page says tags play a minimal role
and are mostly useful when the topic is commonly misspelled. Spending an hour on tags is an
hour not spent on the title and thumbnail.

## Tags

- Limit: 500 characters in total (a tag with spaces costs two extra characters).
- Use 5-10: the exact target phrase first, then 2-3 close variations, common misspellings or
  alternate names, one or two broader topic tags, and the channel/series name.
- Every tag must describe this video. Unrelated popular tags (celebrity names, "viral",
  trending topics) are misleading metadata under YouTube's spam policy.
- Never paste tags into the description.
- Skip single generic words ("video", "funny", "new").

Example for a beginner sourdough video:
`sourdough bread for beginners, sourdough bread, sourdough starter, sour dough, how to make sourdough, bread baking, beginner baking`

## Description

Limit: 5,000 characters. Structure that works:

```
[Lines 1-2: what the viewer gets, in plain language, including the main phrase once.
 About 150 characters - this is what shows in search and under the video.]

[A short paragraph: who it is for, what is covered, anything needed to follow along.
 Use related phrases naturally - write it for a person.]

0:00 Hook / what you'll learn
1:20 First section
4:45 Second section
9:10 Result

[Links: the next video to watch, resources mentioned, gear, socials.]
[Disclosures: affiliate links, sponsorship.]

#hashtag1 #hashtag2 #hashtag3
```

- Do not open with a wall of links; the first lines are the pitch.
- Say the main phrase once or twice. Repeating it reads as stuffing and helps nothing.
- Unique per video. Identical boilerplate across every upload adds no information.
- 150-300 words of real text is plenty. Length for its own sake does nothing.
- Disclose paid promotion (also tick the box in Studio) and affiliate links.

## Chapters

For videos longer than about five minutes. YouTube shows them only if: the first timestamp is
`0:00`, there are at least three, they are in ascending order, and each is at least 10 seconds
long. Name chapters with the words people search ("Feeding the starter"), not "Part 2" - they
can appear as key moments in search results.

## Hashtags

- The first three in the description appear above the title; put them at the very end.
- 3-5 relevant ones is enough. More than 15 looks spammy; more than 60 and YouTube ignores
  them all.
- One broad (#baking), one or two specific (#sourdough), optionally one branded.
- Unrelated hashtags can get a video removed, like any other misleading metadata.
- For Shorts, hashtags help topic matching slightly; `#shorts` itself is no longer needed.

## Captions and language

- Upload or correct captions: accurate captions help YouTube understand the video and help
  viewers watching muted. Auto-captions are a starting point, not a finish.
- Say the main topic out loud in the first 30 seconds - it lands in the transcript.
- Set the video language. If a real share of viewers speak another language, add translated
  titles/descriptions, or an audio track if available.

## Other settings worth one minute

- Category and "made for kids" set correctly (wrongly marking a video as made for kids
  disables comments, notifications and personalised ads).
- Add the video to a playlist with a descriptive, searchable name.
- End screen and one pinned comment pointing to the next video - session watch time counts.
- Tick "altered or synthetic content" when realistic AI-generated or altered material is used.

## Check it

```
python3 scripts/yt.py lint --title "..." --keyword "..." --tags "a,b,c" --description-file description.txt
```

A clean result means the mechanics are right, not that the video is ready: `lint` cannot judge
whether the description is true or interesting. For a video that is not filmed yet, leave
`[bracketed placeholders]` for prices, timestamps and links - `lint` warns until they are filled.
