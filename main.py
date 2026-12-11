"""15-puzzle optimal solver: canonical shortest solution, least CPU.

IDA* over the Manhattan-distance heuristic, trying blank moves in the
order D, L, R, U so the first solution found at the optimal bound is the
canonical (lexicographically first, D < L < R < U) shortest sequence.

Two observations keep the inner loop lean:

* Every move changes the Manhattan sum by exactly one, so along any path
  f = g + h either stays put (a "happy" move, tile steps toward home) or
  grows by two.  The search therefore carries only h and the remaining
  slack (bound - f): happy moves keep the slack, unhappy moves spend two
  of it, and the bound only ever rises in steps of two.
* Whether a move is happy depends only on the blank cell, the target
  cell and the tile, so it is precomputed as a bytes table indexed by
  tile.  Neighbour lists are also precomputed per (blank, previous
  blank) pair, which removes the no-backtrack test from the loop.

Solvability is decided by permutation parity (cycle count) against the
blank's distance parity, and repeated boards inside one test are served
from a cache.  Standard library only.
"""

import os
import sys

# MD[tile][cell]: Manhattan distance from cell to the tile's goal cell.
MD = []
for _t in range(16):
    if _t == 0:
        MD.append([0] * 16)
    else:
        _gr, _gc = divmod(_t - 1, 4)
        MD.append([abs(cell // 4 - _gr) + abs(cell % 4 - _gc)
                   for cell in range(16)])

# MOVES[blank][prev + 1]: tuple of (next_blank, happy) in D, L, R, U
# order, excluding the move back to prev.  happy[tile] is 1 when sliding
# that tile into the blank cell lowers the Manhattan sum.
MOVES = []
for _b in range(16):
    _r, _c = divmod(_b, 4)
    _cand = []
    if _r < 3:
        _cand.append(_b + 4)   # D
    if _c > 0:
        _cand.append(_b - 1)   # L
    if _c < 3:
        _cand.append(_b + 1)   # R
    if _r > 0:
        _cand.append(_b - 4)   # U
    _entries = tuple(
        (nb, bytes(1 if MD[t][_b] < MD[t][nb] else 0 for t in range(16)))
        for nb in _cand
    )
    MOVES.append(tuple(
        tuple(e for e in _entries if e[0] != prev)
        for prev in range(-1, 16)
    ))

MOVE_CHAR = {4: "D", -4: "U", -1: "L", 1: "R"}


def solve(board):
    """Canonical shortest blank-move string for one board, or
    'unsolvable'.  board is a list of 16 ints, 0 = blank."""
    board = list(board)
    # Permutation parity via cycles of i -> goal cell of the tile at i
    # (blank counts as the tile whose goal is cell 15).  Each move flips
    # both this parity and the blank's distance-to-goal parity, so the
    # board is solvable exactly when the two parities agree.
    seen = bytearray(16)
    cycles = 0
    blank = -1
    for i in range(16):
        if board[i] == 0:
            blank = i
        if not seen[i]:
            cycles += 1
            j = i
            while not seen[j]:
                seen[j] = 1
                t = board[j]
                j = t - 1 if t else 15
    if (16 - cycles) & 1 != ((3 - blank // 4) + (3 - blank % 4)) & 1:
        return "unsolvable"

    h0 = 0
    for i, t in enumerate(board):
        if t:
            h0 += MD[t][i]
    if h0 == 0:
        return ""

    path = []

    def dfs(b, h, slack, prev, board=board, path=path, moves=MOVES):
        if h == 0:
            return True
        for nb, happy in moves[b][prev + 1]:
            t = board[nb]
            if happy[t]:
                board[b] = t
                board[nb] = 0
                path.append(nb)
                if dfs(nb, h - 1, slack, b):
                    return True
                path.pop()
                board[b] = 0
                board[nb] = t
            elif slack >= 2:
                board[b] = t
                board[nb] = 0
                path.append(nb)
                if dfs(nb, h + 1, slack - 2, b):
                    return True
                path.pop()
                board[b] = 0
                board[nb] = t
        return False

    bound = h0
    while True:
        if dfs(blank, h0, bound - h0, -1):
            out = []
            b = blank
            for nb in path:
                out.append(MOVE_CHAR[nb - b])
                b = nb
            return "".join(out)
        bound += 2


def main():
    # Grading harness: read the only file in /input, write the matching
    # file in /output.  Fall back to stdin/stdout for local runs.
    in_path = None
    out_path = None
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    for name in names:
        if name.endswith(".in"):
            in_path = "/input/" + name
            out_path = "/output/" + name[:-3] + ".out"
            break
    if in_path is None and names:
        in_path = "/input/" + names[0]
        out_path = "/output/" + names[0] + ".out"

    if in_path is not None:
        with open(in_path, "rb") as fh:
            data = fh.read()
    else:
        data = sys.stdin.buffer.read()

    nums = list(map(int, data.split()))
    if not nums:
        answers = []
    else:
        count = nums[0]
        answers = []
        cache = {}
        pos = 1
        for _ in range(count):
            board = nums[pos:pos + 16]
            pos += 16
            key = bytes(board)
            ans = cache.get(key)
            if ans is None:
                ans = solve(board)
                cache[key] = ans
            answers.append(ans)

    text = "\n".join(answers)
    if answers:
        text += "\n"
    if out_path is not None:
        try:
            with open(out_path, "w") as fh:
                fh.write(text)
        except OSError:
            os.makedirs("/output", exist_ok=True)
            with open(out_path, "w") as fh:
                fh.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
