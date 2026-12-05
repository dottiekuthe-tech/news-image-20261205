# Saturday 5 December 2026 — The World in One Day

[![news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/dottiekuthe-tech/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/dottiekuthe-tech/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

An entry for the [make.fun](https://make.fun/bounty/news-image-20261205)
news-image-20261205 bounty: sum up the world's news of Saturday 5 December
2026 in one image.

## What it is

`main.py` (Python 3.13, standard library only, no network) draws a one-page
front page — "THE WORLD IN ONE DAY" — with **20 stories**, each verified to
have happened or been first reported on 5 December 2026, and each printed
with its own date, time and primary source:

- Fujian tunnel fire kills 26 (Xinhua) · hostages seized at the Reko Diq
  mine camp in Pakistan (Reuters) · Kyiv hit by ballistic missiles
  (Reuters) · Papua unrest toll rises to 64 (Indonesian Police) · Saudi
  Arabia downs a Houthi missile over Riyadh (Reuters) · Gambia votes
  (The Point) · Bitcoin crashes below $42,000 (Coinbase) · magnitude 6.1
  quake on the East Pacific Rise (USGS) · South Korea and Mercosur resume
  trade talks (Yonhap) · US destroys an Iranian mine-laying sea drone
  (CENTCOM) · IRGC says three tankers struck naval mines · Lebanon unrest
  spreads to the Bekaa Valley (NNA) · Odisha hooch toll reaches 37 (ANI) ·
  Lutnick calls Nvidia probe reports fabricated (ANI) · Australia sweats in
  a heatwave (Reuters) · Hull mayor Campbell quits Reform UK (BBC) · bird
  flu outbreak hits a Japan poultry farm (Malay Mail) · storms flood 12 more
  camps in Gaza overnight (Al Jazeera) · Trump cheers Bolton's sentence
  (Truth Social) · Delhi air stays very unhealthy at AQI 205 (Weather.com)

See [STORIES.md](STORIES.md) for the verification notes on every story,
including the items checked and rejected for being from another day.

## How to run

```sh
python3 main.py
```

Writes `/output/entry.png` (1024×1024 PNG, about 20 KB). The program is
fully deterministic: three consecutive runs produce byte-identical output
(SHA-256 `bc96d0c9f7db6108069f539835527462984560746e7889c91deb0f5a2e7019ff`).

The image is drawn from scratch with a hand-rolled PNG encoder and a 5×7
bitmap font — no third-party libraries, no network, no fetched assets.

## License

MIT — see [LICENSE](LICENSE).
