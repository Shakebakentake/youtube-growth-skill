# YouTube Growth - a free, open-source skill for Claude and Codex

Turns your AI coding agent into a YouTube research and packaging coach. Ask it in plain
language and it pulls live data, then gives you a ranked answer:

- **What is trending** - trending videos and breakout searches, sorted by how fast they are growing
- **What topics and videos to make** - ideas backed by real searches and competitor over-performers
- **Which niche to pick** - a six-factor scorecard: demand, opening, money, depth, fit, durability
- **Titles** - 8-10 options across different angles, checked against YouTube's limits
- **Tags, descriptions, hashtags, chapters** - copy-paste ready, and honest about what matters
- **Thumbnails** - concept briefs, plus a spec/contrast check of your image at phone size
- **What to avoid in SEO** - policy risks, performance killers, and myths to ignore

MIT licensed. No paid service, no account, no tracking. Python standard library only.

## Install

### Claude Code and Codex (one command)

```bash
git clone https://github.com/Shakebakentake/youtube-growth-skill.git
```

```bash
cd youtube-growth-skill && ./install.sh
```

That copies the `youtube-growth` folder to `~/.claude/skills/` (Claude Code) and to
`~/.codex/skills/` and `~/.agents/skills/` (Codex - its docs have used both locations, so the
installer covers both). Use `./install.sh claude`, `./install.sh codex`, or
`./install.sh project` (installs into the current repo for your whole team) to narrow it.
Restart the app afterwards.

On Windows, copy the `youtube-growth` folder into `%USERPROFILE%\.claude\skills\` and/or
`%USERPROFILE%\.codex\skills\` by hand.

### Claude.ai / Claude desktop app

Upload `dist/youtube-growth.skill` (or a zip of the `youtube-growth` folder) in
Claude's Skills settings. Menu names move around, so look for "Skills" under Settings.

### Any other agent

The skill is a plain folder: `SKILL.md` plus `scripts/` and `references/`. Any agent that reads
`SKILL.md` skills can use it; otherwise point your agent at `youtube-growth/SKILL.md`.

## Use it

Just ask. Examples:

- "What's trending on YouTube in gaming in the UK this week?"
- "I have 800 subs and make budget cooking videos. Give me 10 video ideas I can actually rank for."
- "Which is a better niche for me: personal finance for students or AI tool tutorials?"
- "Write titles and tags for my video about fixing a flat sourdough loaf."
- "Review this thumbnail" (attach the image)
- "Here's my title, description and tags - what should I avoid or fix?"

## The toolkit behind it

You can also run the script yourself:

```bash
python3 youtube-growth/scripts/yt.py suggest "sourdough" --questions
```

| Command | What it does | Needs a key? |
|---|---|---|
| `suggest "<seed>"` | YouTube autocomplete ideas (`--questions`, `--deep` for a-z) | no |
| `trending --region US` | Trending videos by velocity, or Google breakout searches | optional |
| `search "<keyword>"` | Who ranks, their size and age, an "opening score", outliers | yes |
| `channel @handle` | A channel's last 15 uploads, medians, over-performers, title habits (also accepts any video URL) | no |
| `lint --title ... --tags ...` | Checks title, description, tags, hashtags, chapters, and thumbnail text vs title | offline |
| `thumb image.jpg` | Checks size, ratio, weight, contrast; writes a phone-size preview | offline |

Add `--json` for machine-readable output. `thumb` gives extra checks if Pillow is installed
(`pip install pillow`); everything else has zero dependencies.

## Get a free API key (optional)

Everything works without a key except `search` and video-level `trending`. The YouTube Data
API key is free and takes about three minutes:

1. Open <https://console.cloud.google.com/> and create a project.
2. **APIs & Services > Library** - enable **YouTube Data API v3**.
3. **APIs & Services > Credentials > Create credentials > API key**.
4. Make it available to the script:

```bash
export YOUTUBE_API_KEY="paste-your-key-here"
```

The free quota is 10,000 units a day. A `search` costs about 102 units and a `trending` call
costs 1, so that is roughly 95 keyword scans a day. Keep the key out of git.

## Where the data comes from

| Data | Source |
|---|---|
| Keyword suggestions | YouTube's public autocomplete endpoint |
| Trending videos, search results, subscriber counts | Official YouTube Data API v3 |
| Breakout searches | Google Trends' public "trending now" RSS feed |
| Channel uploads and views | YouTube's public channel RSS feed |

The autocomplete endpoint is public but undocumented, so it may change; the script fails
cleanly and the agent falls back to web search. No data about you or your channel is sent
anywhere except the queries themselves to Google/YouTube.

## What this skill will not do

- Invent search volumes, CTRs or earnings. If a number is not from a real source, the skill
  says it is an estimate.
- Help with fake engagement, misleading metadata or copying other creators' work. Those get
  channels removed.
- Promise growth. Packaging earns the click; the video has to earn the watch.

## Layout

```
youtube-growth/
  SKILL.md                      instructions the agent follows
  scripts/yt.py                 the research toolkit
  references/
    trend-research.md           finding trends and ideas
    niches.md                   choosing and scoring a niche
    titles.md                   title angles and rules
    tags-and-metadata.md        tags, descriptions, hashtags, chapters
    thumbnails.md               concept briefs and review checklist
    seo-avoid.md                policy risks, performance killers, myths
install.sh                      installer for Claude Code and Codex
```

## Contributing

Issues and pull requests are welcome - especially corrections when YouTube changes a limit or
policy, new idea angles, and non-English examples. Keep the script dependency-free and keep
claims in the reference files tied to something verifiable.

## Disclaimer

Not affiliated with or endorsed by YouTube, Google, Anthropic or OpenAI. YouTube's limits and
policies change; check the official help pages before relying on a specific number.

## License

[MIT](LICENSE)
