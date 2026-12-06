# Titles

A title has two jobs: tell YouTube and the searcher what the video is about, and give a human
a reason to click **this** one. Most weak titles do only the first.

## Hard rules

- 100 characters maximum; `<` and `>` are not allowed.
- Phones and suggested-video slots cut titles at roughly 60-70 characters. Put the hook and
  the keyword in the first 50.
- The title must be true. The video should pay off the promise within the first 30 seconds,
  or viewers leave and YouTube stops recommending it.

## What a strong title has

1. **A clear subject** - the search phrase or topic, in the viewer's words (from `suggest`).
2. **A reason to click** - one of: a specific result, a surprising claim, a stake, a number, a
   contrast, an open question.
3. **Specifics** - "$1,200", "30 days", "3 mistakes" beat "a lot", "a while", "some".
4. **One idea** - if it needs "and", it is two titles.

## Angles (write one title per angle, then pick)

| Angle | Pattern | Example |
|---|---|---|
| Outcome | How to [result] without [pain] | How to Bake Sourdough Without a Dutch Oven |
| Mistakes | [N] [topic] Mistakes [audience] Make | 5 Sourdough Mistakes Every Beginner Makes |
| Experiment | I [did X] for [time]. Here's What Happened | I Baked Sourdough Every Day for 30 Days |
| Comparison | [A] vs [B]: [the surprising part] | $5 vs $500 Bread Oven: Not What I Expected |
| Curiosity gap | Why [unexpected thing] | Why Your Sourdough Is Always Flat |
| Authority | [Expert/number] [reveals/ranks/reacts] | A Baker Ranks Every Supermarket Flour |
| Speed / cost | [Result] in [time] / on [budget] | Sourdough in 4 Hours (No Starter Needed) |
| Warning | Stop [common habit] | Stop Feeding Your Starter Like This |
| Update | [Topic] in [year]: [what changed] | Home Baking in 2027: What Actually Changed |
| Story | [stake] ... [turn] | I Opened a Bakery With $2,000. It Went Wrong. |

## Search titles vs browse titles

- **Search-led** (how-tos, reviews, answers): put the exact phrase people type near the front,
  then add the reason to click. "Sourdough for Beginners: The 3 Mistakes I Made".
- **Browse-led** (entertainment, stories, challenges): the keyword matters less than the
  curiosity. Short, concrete, high-stakes. "I Survived 7 Days on $1".

Small channels usually get their first traction from search, so lean search-led until
suggested/browse traffic takes over in Studio.

## Title and thumbnail are one unit

They are seen together, so they should not repeat each other. Let the thumbnail carry the
emotion or the visual proof and the title carry the context - or the reverse. If the thumbnail
text says "$5 vs $500", the title should not.

## Avoid

- Keyword lists as titles ("Sourdough Bread Recipe Easy Sourdough Starter Baking Tutorial").
- ALL CAPS throughout, stacked "!!!", rows of emoji or hashtags.
- Leading with episode numbers or the channel name ("Ep. 14 - ...") - new viewers get no reason
  to click. Put series markers at the end.
- Insider words the searcher does not use.
- Promises the video does not keep. A high-click, low-retention video is recommended less
  than an honest one.
- Copying a competitor's title word for word. Borrow the structure, change the substance.
- Years in evergreen titles unless they will be updated.

## Process

1. `yt.py suggest "<topic>" --questions` - collect the phrases viewers use. If that is
   unavailable, take the wording from titles of videos that already perform in the niche
   (`channel` output, web search results) and tell the person the phrase is unverified.
2. `yt.py search "<phrase>"` or `yt.py channel @competitor` - see what ranking and
   over-performing titles look like, and what none of them are saying.
3. Write 8-10 titles across at least five angles.
4. `yt.py lint --title "..." --keyword "..."` on the top three. A missing keyword is only an
   INFO note: fine for a browse-led title, worth fixing for a search-led one.
5. Recommend one and name a runner-up. If the channel has YouTube Studio's title/thumbnail
   A/B testing ("Test & compare"), suggest testing the two; YouTube picks the winner by watch
   time, not by clicks alone.
6. After publishing: if click-through is well below the channel's average after a few days,
   change the title or thumbnail (one at a time, so the cause is clear). Editing them does not
   hurt a video.
