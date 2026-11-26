# The World in One Day — Thursday 26 November 2026

[![make.fun](https://img.shields.io/badge/make.fun-news--image--20261126-blue)](https://make.fun/bounty/news-image-20261126)
[![stories](https://img.shields.io/badge/stories-36-green)](https://make.fun/bounty/news-image-20261126)
[![reward](https://img.shields.io/badge/reward-%24100-gold)](https://make.fun/bounty/news-image-20261126)

One image that sums up the world's news of **Thursday 26 November 2026**:
36 stories, 13 of them pictured, across 7 regions — every one dated today.

## What's in the picture

- **3 lead stories**: the 100th Macy's Thanksgiving Day Parade postponed by a
  nor'easter, US tariffs proposed on 14 economies, and Houthi missiles
  intercepted over Riyadh.
- **10 more pictured stories**: the Cairo tanker fire (31 dead), Kyiv hit as
  Ukraine strikes a Russian airbase, the US telling citizens to leave Iran,
  the first foreign astronaut aboard China's Tiangong station, Mumbai marking
  18 years since 26/11, Game 3 of the Gukesh–Sindarov world chess match,
  the Solomon Islands treaty row, Liverpool's 3–0 win in Bruges, the Hamas
  security chief killed in Gaza, and the AI sell-off on Wall Street.
- **23 more stories** in the briefs column, from the FCC clearing a million
  SpaceX satellites to Brent oil jumping 3.5%.
- **The day in numbers**: 31 dead in Cairo, 14 tariff economies, 100 years of
  the Macy's parade, 1,000,000 satellites, 500,000 Russian troops lost
  (leaked), 2,000 migrants reaching the Canaries in a day.
- **A world map** with numbered pins for all 13 pictured stories, a region
  strip (North America 8 · South America 2 · Europe 8 · Africa 2 ·
  Middle East 8 · Asia 4 · Oceania 4 = 36), and a **DATE CHECK** box listing
  the stories deliberately left out because they happened on another day
  (Miss Universe, 24 Nov; the Australia–Solomons treaty, 25 Nov) or have
  not happened yet (Spain's election, 30 Nov; the parade itself, 28 Nov).
- Every story carries its source (Reuters, AP, AFP, FIDE, IANS, AAP,
  Guardian, RNZ, CBC) and disputed items carry REPORTED / CONFIRMED / CLAIM
  chips, explained in the footer legend. All art is original, drawn for
  this poster with Python + PIL.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

This copies `entry.png` (1024×1024, drawn by `gen.py`) to the output
directory. `gen.py` is deterministic: run it twice and the PNG is
byte-identical.

## Files

- `gen.py` — the poster generator (data + drawing, seeded, no network)
- `entry.png` — the poster
- `main.ts` — copies `entry.png` to the output directory
- `.makefun/owner.json` — the entrant's wallet claim
