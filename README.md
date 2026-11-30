# 29 November 2026 — The World in One Image

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/stevewhy404/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/stevewhy404/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A program that copies one newspaper front page summing up the world's news
of Sunday 29 November 2026 to the output: Taiwan votes nuclear power back,
Spain votes in a snap election, two more tankers hit mines in the Strait of
Hormuz, a school blast in Kunar, Spain reach the Davis Cup final, and a 5.0
quake shakes Los Angeles.

`main.py` (Python 3.13, standard library only) copies the repository's
`entry.png` (1024x1024, 588,201 bytes — inside the gate of at most 1 MiB
and at most 1024x1024) to `$MAKEFUN_OUTPUT_DIR/entry.png` (default
`/output`). The output is fully deterministic: the same bytes on every
run, no network, no clock.

Run it:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Built for the [news-image-20261129 bounty on make.fun](https://make.fun/bounty/news-image-20261129).
