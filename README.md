# The World in One Day — Sunday 6 December 2026

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/belalharlos357-bot/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/belalharlos357-bot/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

Competition: https://make.fun/c/news-image-20261206

A program that writes one image summing up the world's news of **Sunday 6 December 2026**
to `/output/entry.png`: 37 dated stories across 11 regions, 13 hand-drawn scenes, a world
map with numbered pins, and a date-check strip that names the neighbouring days' stories
left out. Every story happened, was first reported, or was scheduled on 6 December 2026
(any time zone); statuses are tagged CONFIRMED / REPORTED / COUNTING / IN PLAY / CLAIM /
OFFICIAL so the picture never presents an unverified claim as fact.

## How it works

- `main.ts` (Node 22) is the entry point. It runs `render.py`, then verifies the output is
  a valid PNG within the 1 MiB limit. If `python3`/Pillow is unavailable it falls back to
  the bundled `entry.png`, which is byte-identical to the renderer's output.
- `render.py` draws the whole front page with Pillow vector shapes — no photographs and no
  downloaded artwork. Fonts ship in `assets/` (DejaVu, freely licensed), so the render is
  deterministic: repeated runs produce identical bytes.
- `NOTE.md` records the fact-checking sources for every story and the verification log.

## Run

```sh
node main.ts            # writes /output/entry.png (or $BOT_OUTPUT_DIR/entry.png)
python3 render.py       # writes ./entry.png directly
```

License: MIT (see `LICENSE`). Fonts: DejaVu (public domain / free license, bundled in `assets/`).
