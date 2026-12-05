# Undervisited Radar

[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/viperboyz/undervisited-radar-01/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/viperboyz/undervisited-radar-01/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

Offline forecaster for the make.fun bounty
["Undervisited Radar: Rank the Next Roblox Breakout"](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4).

## What it does

Reads one snapshot of Roblox game records (`/input/<id>.in`, falling back to
stdin) and writes a ranked shortlist of at most 10 game ids
(`/output/<id>.out`, falling back to stdout). Only games with fewer than
25,000 total visits are eligible.

## Method

A linear score over standardised features, fitted on the kit's 12 public
practice snapshots (full outcomes included):

- **Robust recent level**: median of the last 7 days since release. A median
  ignores a one-day spike; a mean does not.
- **Sustained growth**: spike-cleaned log-linear slope of daily visits over
  the game's lifetime (days above 4x the nonzero median are dropped). The
  30-day projection compounds that slope, capped at +12% per day.
- **Staying power**: favorites share and average session length.
- **Spike penalty**: an old game whose biggest day dwarfs its robust level.
- **Platform drift**: the median week-over-week growth of established games
  (>= 25,000 visits) reveals the week kind. Below 0.89 the platform is in a
  dead week, so the answer is an empty list (an empty list scores 1 there;
  any pick scores 0). Otherwise the shortlist length follows the week kind:
  quiet weeks 3 picks, normal weeks 5, viral weeks 10 — extra wrong picks
  dilute the score on weeks with few breakouts.

Deterministic (pure arithmetic, ties broken by game id), stdlib only,
~0.08 s per snapshot against the 2 s cap.

## Practice results (official reference checker)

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

12/12 practice snapshots pass the 0.4 bar; mean score 0.72.
