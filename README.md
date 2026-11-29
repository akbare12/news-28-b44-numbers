[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/akbare12/news-28-b44-numbers/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/akbare12/news-28-b44-numbers/reward.svg)](https://make.fun/bounty/news-image-20261128)

# The World in One Day — Saturday 28 November 2026

One image summing up the world's news of Saturday 28 November 2026, as a
newspaper front page: a giant serif date title, a six-number stat strip,
a region pill bar, a UTC timeline, three lead stories with WHY IT MATTERS,
eight more picture cards, 24 briefs, a numbered world map, and a DATE CHECK
box that names what was left out — and what had not happened yet.

## The day in 35 stories

Hero: a blast beside an Afghan school in Kunar kills 10 and hurts 110.
Russia claims 1,246 Ukrainian drones downed overnight. Taiwan votes:
the KMT keeps Taipei and 11 posts while the DPP doubles to 10.
Victoria's Coalition ends 12 years of Labor rule; about 1,000 migrants
reach Crete in one day; a Myanmar wedding air strike kills 21;
Netanyahu offers rival Eisenkot first turn as PM; a M5.0 quake shakes
Los Angeles; Macy's 100th parade marches two days late; a sea court
rejects Argentina's bid to halt Falklands oil; Palmeiras beat
Estudiantes 1-0 to win the Libertadores.

## How it was built

`gen.py` (Pillow, build time only) draws the whole 1024×1024 front page
with flat-vector scenes — no photos. `main.py` uses only the standard
library and copies `entry.png` to `MAKEFUN_OUTPUT_DIR`.
