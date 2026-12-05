# Undervisited Radar

[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/viperboyz/undervisited-radar-01/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/viperboyz/undervisited-radar-01/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

An offline program for the make.fun bounty
["Undervisited Radar: Rank the Next Roblox Breakout"](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4).
Given a snapshot of Roblox games, it picks the undervisited ones most likely
to break out next — the games that will pass 100,000 visits within a month.

## How it runs

A single Python file, standard library only, no network, no dependencies:

- reads one snapshot from `/input/<id>.in` (stdin when no input file exists),
- writes a ranked list of at most **10** game ids to `/output/<id>.out`
  (stdout as fallback),
- only games with fewer than **25,000** total visits can be picked,
- finishes in about 0.08 s per snapshot (limit: 2 s), and
- is fully deterministic — running it twice on the same snapshot gives
  byte-identical output.

## Cara menjalankan

```bash
# dengan direktori /input dan /output (cara yang dipakai grader):
python3 main.py

# atau lewat stdin/stdout, misalnya untuk satu snapshot latihan:
python3 main.py < snapshot.in
```

No arguments, no flags, no extra files — `main.py` picks up the `.in`
file(s) in `/input` by itself and writes the matching `.out` file(s) to
`/output`. Python 3.13, standard library only.

## How it picks

Each game gets one linear score built from five ideas:

1. **Where the game really stands.** The median of its last 7 days of visits
   since release. A median shrugs off a single freak day; a mean gets dragged
   by it.
2. **Whether the growth is real.** A log-linear slope of daily visits, after
   throwing out days more than 4x above the nonzero median. That slope is
   projected 30 days ahead, compounding at most +12% a day.
3. **Whether players stick around.** Favourites share and average session
   length.
4. **Whether it already had its moment.** An old game whose biggest day is
   far above its recent level gets penalised — its spike is behind it.
5. **What kind of week this is.** The median week-over-week growth of the
   big, established games (>= 25,000 visits) tells us the platform mood.
   In a dead week (drift below 0.89) the program answers with an **empty
   list**, because an empty list scores 1 there and any pick scores 0.
   Otherwise the list length matches the week: 2 picks in a quiet week,
   5 in a normal week, 10 in a viral week. Short lists matter — every wrong
   pick dilutes the score, and quiet weeks have few breakouts to find.

The score is graded by NDCG, so the order of the picks matters, not just
which games are on the list.

## Practice results

Checked with the kit's official reference checker on all 12 public practice
snapshots:

| case | score | bar 0.4 |
| --- | --- | --- |
| ex1 | 1.0000 | pass |
| p01 | 0.4693 | pass |
| p02 | 0.7039 | pass |
| p03 | 0.7654 | pass |
| p04 | 0.7227 | pass |
| p05 | 0.5087 | pass |
| p06 | 0.6730 | pass |
| p07 | 0.4826 | pass |
| p08 | 0.7975 | pass |
| p09 | 0.4698 | pass |
| p10 | 1.0000 | pass |
| p11 | 1.0000 | pass |
| p12 | 1.0000 | pass |

12 of 12 pass the 0.4 bar; mean score 0.72.
