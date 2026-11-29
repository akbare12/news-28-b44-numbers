# The World in One Day — Saturday 28 November 2026

[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/akbare12/news-28-b44-numbers/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/akbare12/news-28-b44-numbers/reward.svg)](https://make.fun/bounty/news-image-20261128)

A newspaper front page summing up the world's news of **Saturday
28 November 2026** in a single 1024×1024 image.

## The day

- **Kunar school blast** — 10 dead, 110 injured at a school in Andar
  Ser, outside Asadabad, at about 10.00 local time (05:30 UTC).
- **Taiwan nine-in-one** — KMT 11, DPP 10, IND 1; Chiang Wan-an
  re-elected Taipei mayor with 781,312 votes (53.72%); the nuclear
  referendum passes Yes with 61.99%.
- **Russia claims 1,246 drones down** — a claim by Russia's defence
  ministry, labelled CLAIM, unverified independently.

Twelve more stories in cards — Victoria's Labor falling after 12
years, the Myanmar wedding strike, Black Friday's $13.1bn, Kamchatka
M6.7, the LA quake, the Falklands ITLOS ruling 18–3, the Tirana
student protest (30 hurt), Netanyahu's rotation offer to Eisenkot,
Macy's 100th parade, the Crete rescues, the Saudi missile intercept
and the Gaza MSF deaths — plus 25 more stories in ALSO, a dotted
world map with numbered pins on the true cities, a DATE CHECK box
for stories that are NOT 28 November (Flores M7,7 was August 2026),
and a HOW SURE legend (C = confirmed, R = reported, CL = claim).

## How it runs

`main.py` is standard-library only: it copies `entry.png` into
`MAKEFUN_OUTPUT_DIR` with `shutil.copyfile` and sets the output file
to mode 0644. The image was rendered at build time by `gen.py`
(Pillow), which draws the masthead, the three heroes, the twelve
cards, the map, the ALSO list and the DATE CHECK box from the
verified 28 November 2026 canon.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Licence

MIT — see `LICENSE`.
