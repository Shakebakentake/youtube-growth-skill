# Thumbnails

The thumbnail decides whether the title even gets read. Most views come from a phone, where
the image is about 170 pixels wide - design for that size and it will work everywhere.

## Specs

- 16:9, at least 1280x720 (640px minimum width). Larger is fine and looks better on TVs.
- JPG or PNG (GIF/BMP accepted, WebP is not).
- Keep the file under 2 MB to be safe everywhere. Desktop uploads on many accounts now accept
  much larger files, but mobile and some accounts still enforce 2 MB.
- Shorts thumbnails are vertical, 9:16.
- Custom thumbnails need a verified account.
- Check a file with `python3 scripts/yt.py thumb image.jpg --preview small.png`.
- Check the words against the title with `python3 scripts/yt.py lint --title "..." --thumb-text "..."`.

## The one-glance test

A viewer gives a thumbnail well under a second. They should get, in that glance:

1. **One clear subject** - a face, an object, a result. Not a collage.
2. **One idea or tension** - before/after, a problem, a surprising scale, a question.
3. **A reason the title completes** - the image raises it, the title answers or sharpens it.

If it needs explaining, it has too much in it. Three elements is the ceiling: subject,
supporting element, text.

## Design rules that hold up

- **Text: four words or fewer**, large, heavy weight, with an outline or solid backing. It
  should add something the title does not say. Many strong thumbnails have no text at all.
- **Contrast**: bright subject against a simpler, darker or blurred background (or the
  reverse). Separate the subject from the background with a rim light or outline.
- **Colour**: two or three strong colours. Avoid large areas of YouTube's own white, dark grey
  and red, which blend into the interface.
- **Faces**: a real, readable emotion that matches the video, eyes visible, face large enough
  to read at phone size. Faces are optional - a striking object or result works too.
- **Composition**: subject on a third, looking or pointing toward the text or object.
- **Keep the bottom-right corner clear** - the duration badge covers it. The bottom edge is
  also covered by the progress bar on watched videos.
- **Show the result or the moment**, not the setup. The finished loaf, not the bag of flour.
- **Consistency**: a recognisable style across the channel (font, colour, framing) helps
  returning viewers spot new uploads - but each one still has to work on its own.

## Concept brief format

When asked for thumbnail ideas, give 2-3 distinct concepts, each as:

```
Concept: [name]
Subject:  [who/what, expression or state, how large in frame]
Tension:  [the single idea - what makes someone curious]
Text:     ["UP TO 4 WORDS"] or none
Colours:  [background / subject / accent]
Layout:   [left/right placement, where the eye goes first, what is in the background]
Pairs with title: "[the title it is designed for]"
Why it works: [one line]
```

Make the concepts genuinely different (for example: face-led, result-led, comparison), so the
creator can test them rather than pick between near-twins.

## Review checklist

Look at the image at full size and at phone size, then answer:

- Can you tell what the video is about in one second, at 170px wide?
- Is there a single focal point? Where does the eye land first?
- Is every word readable at phone size? Could a word be cut?
- Does it repeat the title, or complement it?
- Does it stand out next to the competitors' thumbnails for the same search? (Look at them -
  if every result is a red-arrow face, a clean, calm image is the one that stands out.)
- Is the bottom-right corner clear?
- Is it honest? Does that moment, object or result actually appear in the video?

## Avoid

- Misleading images (something that is not in the video, fake "banned"/"deleted" stamps, fake
  play buttons or notification badges). These break YouTube's thumbnail and spam policies and
  can earn a strike, and they wreck retention when viewers feel tricked.
- Sexually suggestive, violent or shocking images used as bait - age restriction, removal, or
  limited ads.
- Small text, thin fonts, long sentences.
- Screenshots straight from the video with no subject isolation.
- Too many arrows, circles and emoji. One arrow can direct attention; five is noise.
- Other people's photos, logos or artwork without the right to use them.
- AI-generated faces of real people, or realistic fabricated scenes presented as real.

## Testing

YouTube Studio's "Test & compare" lets eligible channels upload up to three thumbnails (and,
where available, titles) for one video; YouTube splits traffic and reports the winner by share
of watch time. Test concepts that differ meaningfully. Without the feature, change one thing
at a time and compare click-through rate over a similar number of impressions.
