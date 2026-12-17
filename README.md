# Wake Up, Please! — frantic alarm clock vs earmuffed orange cat

[![make.fun · u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/efrendi111094-crypto/makefun-alarm-cat-20261217b/rank.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/efrendi111094-crypto/makefun-alarm-cat-20261217b/reward.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

Entry for the make.fun bounty [`u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3`](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
(repository: `makefun-alarm-cat-20261217b`).

A caption-free 1024x1024 PNG drawn from scratch in pure Python (stdlib only, no network): a small red alarm clock throws everything it has at an impossibly sleepy orange cat -- ringing bells, a crashed cymbal, a trumpet blasted at the cat's earmuffs, a feather tickling its chin, and a spilled bucket of water at its feet -- while the cat sleeps blissfully on its pillow as the sun rises in the window. Five failed wake-up tricks, zero text in the picture.

## How it works

`main.py` (Python 3.13, standard library only, deterministic, no network)
contains a tiny supersampled rasteriser and a hand-written PNG encoder. It
draws the whole scene procedurally -- shapes, outlines, shading -- and writes
`entry.png` (1024x1024) to `$MAKEFUN_OUTPUT_DIR` (default `/output`).

Run it with:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 -P -s main.py
```

Built for [make.fun](https://make.fun/r/tzrh51cg) (referral: `tzrh51cg`).
