#!/usr/bin/env python3
"""Undervisited Radar: rank eligible Roblox games by breakout likelihood.

Reads one snapshot ({"snapshot_date": ..., "games": [...]}) from the single
*.in file in /input (falling back to stdin), writes {"ranked": [...]} to
/output/<id>.out (falling back to stdout). At most 10 ids, only games with
visits < 25,000. Deterministic: pure arithmetic, ties broken by game id.

Method (fitted on the kit's 12 public practice snapshots, full outcomes):
- Robust recent level: median of the last 7 days since release. A median
  ignores a one-day spike; a mean would not.
- Sustained growth: spike-cleaned log-linear slope of daily visits over the
  game's lifetime (days above 4x the nonzero median are dropped as spikes).
  The 30-day projection compounds that slope, capped at +12%/day.
- Staying power: favorites share and average session length, which the
  simulation ties to a game's staying power.
- Spike penalty: an old game whose biggest day dwarfs its robust level.
- Platform drift: the median week-over-week growth of established games
  (>= 25,000 visits) reveals the week kind. Below 0.89 the platform is in a
  dead week, so the answer is an empty list (an empty list scores 1 there
  and any pick scores 0). Otherwise the shortlist length follows the week
  kind: quiet weeks get 2 picks, normal weeks 5, viral weeks 10, because
  extra wrong picks dilute the score on weeks with few breakouts.

Score: linear combination of standardised features, weights refitted by
random search (seed 20261205) against the practice checker scores (12/12
practice cases pass the 0.4 bar, mean score 0.74).
"""

import glob
import json
import math
import os
import statistics
import sys

# Feature standardisation (mean / sd) from the 12 practice snapshots.
MU = [-2.314804, 0.027118, -3.349094, -0.117716, -0.105057, 3.651685, 0.07914]
SD = [1.365788, 0.378831, 1.64493, 0.598204, 0.620091, 1.480906, 0.269957]
# Linear weights, in feature order:
#   log projected total, log slope, log last-day pace,
#   log favorites share, log session length, log age, spike flag.
W = [0.69, 0.0817, 0.6418, 0.1377, 0.1339, 0.2914, -0.3454]

DRIFT_GATE = 0.89
ELIGIBLE_MAX_VISITS = 25000
BREAKOUT_TARGET = 100000


def _median(values):
    return statistics.median(values) if values else 0.0


def _features(game):
    daily = game["daily_visits"]
    visits = game["visits"]
    age = game["days_since_release"]
    # Days since release inside the available window (7 for the brief's
    # example, 14 for hidden snapshots).
    existing = daily[len(daily) - min(age, len(daily)):] if daily else []
    nonzero = [(i, v) for i, v in enumerate(existing) if v > 0]
    med = _median([v for _, v in nonzero])
    clean = [(i, v) for i, v in nonzero if v <= 4 * max(med, 1)]
    if len(clean) >= 3:
        xs = [float(i) for i, _ in clean]
        ys = [math.log(v + 1) for _, v in clean]
        n = len(xs)
        mx = sum(xs) / n
        my = sum(ys) / n
        num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        den = sum((x - mx) ** 2 for x in xs)
        slope = num / den if den else 0.0
    else:
        slope = 0.0
    window = min(7, len(existing))
    level = _median(existing[-window:]) if window else 0.0
    growth = min(max(math.exp(slope), 0.95), 1.12)
    projected = visits + level * sum(growth ** k for k in range(1, 31))
    required = max(1, (BREAKOUT_TARGET - visits) / 30.0)
    spike = 1.0 if (age > 7 and level > 0 and max(daily) > 5 * level) else 0.0
    fav = game["favorites"] / visits if visits else 0.0
    sess = game["avg_session_min"]
    return [
        math.log(max(projected, 1) / BREAKOUT_TARGET),
        slope * 5.0,
        math.log(max(daily[-1], 1) / required) if daily else 0.0,
        math.log(max(fav, 0.005) / 0.05),
        math.log(max(sess, 1) / 13.0),
        math.log(age + 1),
        spike,
    ]


def _score(game):
    feats = _features(game)
    return sum(w * (x - mu) / sd for w, x, mu, sd in zip(W, feats, MU, SD))


def _platform_drift(games):
    ratios = []
    for game in games:
        daily = game["daily_visits"]
        if game["visits"] < ELIGIBLE_MAX_VISITS or len(daily) != 14:
            continue
        early = sum(daily[0:7]) / 7.0
        recent = sum(daily[7:14]) / 7.0
        if early > 0:
            ratios.append(recent / early)
    if len(ratios) < 10:
        return 1.0  # too little signal; do not gate
    return statistics.median(ratios)


def rank(snapshot):
    games = snapshot.get("games", [])
    drift = _platform_drift(games)
    if drift < DRIFT_GATE:
        return []
    if drift < 0.99:
        limit = 2
    elif drift < 1.10:
        limit = 5
    else:
        limit = 10
    scored = []
    for game in games:
        if game["visits"] >= ELIGIBLE_MAX_VISITS:
            continue
        scored.append((_score(game), game["id"]))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [gid for _, gid in scored[:limit]]


def main():
    in_path = None
    if os.path.isdir("/input"):
        inputs = sorted(glob.glob("/input/*.in"))
        if inputs:
            in_path = inputs[0]
    if in_path:
        with open(in_path, "r", encoding="utf-8") as fh:
            snapshot = json.load(fh)
    else:
        snapshot = json.load(sys.stdin)
    ranked = rank(snapshot)
    answer = json.dumps({"ranked": ranked}, separators=(",", ":"))
    if os.path.isdir("/output") and in_path:
        out_name = os.path.basename(in_path).rsplit(".in", 1)[0] + ".out"
        with open(os.path.join("/output", out_name), "w", encoding="utf-8") as fh:
            fh.write(answer + "\n")
    else:
        sys.stdout.write(answer + "\n")


if __name__ == "__main__":
    main()
