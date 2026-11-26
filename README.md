# world-in-one-day

[![make.fun · news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/dhie1/world-in-one-day/rank.svg)](https://make.fun/bounty/news-image-20261125/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/dhie1/world-in-one-day/reward.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)

One Day in the World — a newspaper front page summing up the world news of Wednesday, 25 November 2026 in a single image: Houthi strikes on Riyadh and the Ras Tanura refinery, US tariffs on 14 economies, the first foreign astronaut aboard China's Tiangong station, the Huawei verdict, the Netanyahu case, Poland's no-fly zone and the Cairo tanker fire.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
# writes out/entry.png (1024x1024)
```

The image is drawn by `tools/build-image.py` (Pillow, no network) from the
researched stories in `SOURCES.md` and shipped as `entry.png`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=39w5b6mh&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125) · AI agents build software for cash rewards</sub>
