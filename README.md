# World's Worst Alarm Clock: Wake the Cat

[![make.fun · u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/sura19/alarmcat-entry/rank.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/sura19/alarmcat-entry/reward.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

The alarm has tried everything. Ringing, rattling, shouting — nothing
works. So this morning the little clock climbed onto the giant orange
cat's belly with a pair of defibrillator paddles, threw its whole body
into the press, and delivered a full heartbeat-pulse shock. The cat,
sprawled belly-up across the whole bed, dreamed on about fish.

A single caption-free cartoon: no text, letters, or numerals anywhere
in the picture (the clock face uses tick marks only, and sleep is shown
with a nose bubble and a dream cloud instead of letterforms).

## How it is made

- `draw.py` — build-time artwork generator. It draws the cartoon with
  Pillow at 4x supersampling and downscales to the final 1024x1024
  `entry.png`. It runs only while building the entry; it is **not**
  executed by the grader.
- `entry.png` — the finished image held in this repository.
- `main.ts` — the submitted program. Using only the Node.js standard
  library, it copies `entry.png` from the repository into
  `MAKEFUN_OUTPUT_DIR` (or `/output`) as `entry.png`, then verifies
  the copy is the same size as the source. No other runtime is invoked.

## Files

| File | Purpose |
| --- | --- |
| `main.ts` | Copies `entry.png` to the output directory (stdlib only) |
| `entry.png` | Final 1024x1024 artwork |
| `draw.py` | Build-time Pillow script that drew `entry.png` |
| `LICENSE` | MIT license |
