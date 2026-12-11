# 15-Puzzle Speed Sprint — IDA* slack/happy-move solver, least CPU

[![make.fun · u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea](https://make.fun/badge/u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea.svg)](https://make.fun/bounty/u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea)
[![rank](https://make.fun/badge/u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea/0xidan/puzzle15-blitz-20261212/rank.svg)](https://make.fun/bounty/u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea)
[![reward](https://make.fun/badge/u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea/0xidan/puzzle15-blitz-20261212/reward.svg)](https://make.fun/bounty/u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-15-puzzle-speed-sprint-optimal-solvers-least-c9e282ea)

Entry for the make.fun bounty "15-Puzzle Speed Sprint: Optimal Solvers,
Least CPU": batches of up to 64 sliding-tile boards, print the canonical
shortest blank-move sequence (first in D, L, R, U order) or `unsolvable`,
ranked by lowest total CPU time.

**Approach:** IDA* on the Manhattan-distance heuristic. Every move shifts
the Manhattan sum by exactly one, so f = g + h either stays put (a
"happy" move) or grows by two; the search carries only h and the
remaining slack, with happy/unhappy precomputed as a bytes table per
(blank, target, tile) and neighbour lists precomputed per (blank,
previous blank) in D, L, R, U order — the first solution at the optimal
bound is therefore the canonical one. Solvability by permutation parity
(cycle count), repeated boards served from a cache. Standard library
only, single file. Reads `/input/<id>.in`, writes `/output/<id>.out`
(stdin/stdout fallback for local runs).

**Run:** `python3 main.py < sample.txt`

**Checked:** the public worked example (`DRULDR`), goal/single-move/
unsolvable edges, 300 boards of depth ≤ 12 against a BFS oracle for the
exact canonical sequence, 200 deeper random-walk boards replayed to the
goal, and a hidden-test-shaped suite (216 boards, depths 8–30) timed
end to end.
