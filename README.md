# news-image-20261127 — The World Today: Friday, 27 November 2026

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/jinan86/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/jinan86/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

Entry for the [make.fun bounty "Sum up 27 November's world news in one image"](https://make.fun/bounty/news-image-20261127) ($100 prize pool).

## What it is

`main.py` (Python 3.13, standard library only, no network) draws a
one-page newspaper front page — **THE WORLD TODAY, Friday, 27 November
2026** — and writes it to `/output/entry.png` (1024×1024 PNG, under 1 MiB).
It is fully deterministic: two runs produce byte-identical output.

![entry.png](entry.png)

## The day's news

- **Lead — New Zealand:** the final election count is released today;
  about 400,000 special votes decide whether the ruling coalition keeps
  its razor-slim 67-of-131 majority (Reuters, 27 Nov 2026).
- **Thailand:** blast at the Bangchak refinery in Bangkok — nine hurt,
  three critical; all units shut (AP / Reuters).
- **United States:** a nor'easter forces the 100th Macy's Thanksgiving
  Day Parade to Saturday, a first; over 500,000 homes lose power
  (Reuters / CNN).
- **Britain:** net migration falls to 77,000, the lowest since 1997
  outside the pandemic (ONS).
- **Markets:** Trump's new tariff salvo sinks Asian shares; oil climbs
  on mine-strike claims in the Strait of Hormuz (Reuters).
- **Also today:** Germany arrests two over a Cologne synagogue plot;
  Spain races to stop an oil spill off Ibiza; Egypt holds the driver
  in the Cairo tanker fire that killed 31; Sooryavanshi's 204 off 53
  balls; Sinner out of the Australian Open; EU leaders weigh Ukraine aid.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
