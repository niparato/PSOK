"""Langton's ant: extract the standard highway word from the blank grid and check Theorem 3.1 of Jillhewar (2026)
with an independent implementation, then confirm by simulating the seed of formula (3).
Convention: heading 0=E 1=N 2=W 3=S; white -> R (clockwise), black -> L; flip; then move one cell."""
import json
import sys
from math import gcd

DIRS = [(1, 0), (0, 1), (-1, 0), (0, -1)]


def simulate(steps, black=(), heading=0):
    black, pos, h, turns = set(black), (0, 0), heading, []
    for _ in range(steps):
        if pos in black:
            black.remove(pos)
            h = (h + 1) % 4
            turns.append('L')
        else:
            black.add(pos)
            h = (h - 1) % 4
            turns.append('R')
        pos = (pos[0] + DIRS[h][0], pos[1] + DIRS[h][1])
    return ''.join(turns)


def path(word, q0=0):
    p, q, ps = (0, 0), q0, [(0, 0)]
    for c in word:
        q = (q - 1) % 4 if c == 'R' else (q + 1) % 4
        p = (p[0] + DIRS[q][0], p[1] + DIRS[q][1])
        ps.append(p)
    return ps, q


def ext_gcd(a, b):
    if b == 0:
        return (1, 0) if a >= 0 else (-1, 0)
    x, y = ext_gcd(b, a % b)
    return y, x - (a // b) * y


def criterion(word, q0=0):
    """Return (ok, reason, seed) following Theorem 3.1."""
    ps, qn = path(word, q0)
    if qn != q0:
        return False, 'heading not reset', None
    d = ps[-1]
    if d == (0, 0):
        return False, 'zero drift', None
    g = gcd(abs(d[0]), abs(d[1]))
    a1, b1 = d[0] // g, d[1] // g
    r, s = ext_gcd(a1, b1)
    assert r * a1 + s * b1 == 1
    classes = {}
    for i in range(len(word)):
        x, y = ps[i]
        u, v = b1 * x - a1 * y, r * x + s * y
        key = (u, v % g)
        a = v // g  # translation by d adds g to v
        base = (x - a * d[0], y - a * d[1])
        classes.setdefault(key, []).append((i, a, base))
    seed = set()
    for members in classes.values():
        lo, hi = min(a for _, a, _ in members), max(a for _, a, _ in members)
        base = members[0][2]
        assert all(m[2] == base for m in members)
        for n in range(lo, hi + 1):
            seq = [word[i] for i, a, _ in sorted((m for m in members if m[1] <= n), key=lambda m: (n - m[1], m[0]))]
            if any(seq[k] == seq[k + 1] for k in range(len(seq) - 1)):
                return False, 'class word does not alternate', None
            if n < hi and seq[0] == 'L':
                seed.add((base[0] + n * d[0], base[1] + n * d[1]))
            if n == hi and seq[0] != 'R':
                return False, 'stabilised word starts with L', None
    return True, f'drift {d}', seed


if __name__ == '__main__':
    trace = simulate(13000)
    w = trace[12000:12104]
    assert trace[12000:12000 + 104 * 8] == w * 8, 'not periodic at 12000'
    # heading at time 12000 = heading after the first 12000 turns
    _, h = path(trace[:12000])
    ok, why, seed = criterion(w, 0)
    print('standard word', w, 'heading at 12000', h, 'criterion', ok, why, 'seed cells', len(seed or ()))
    replay = simulate(104 * 30, seed, 0)
    print('seed replays 30 periods:', replay == w * 30)
    flips = sum(1 for k in range(104) if criterion(w[:k] + ('L' if w[k] == 'R' else 'R') + w[k + 1:])[0])
    print('single-letter flips that still pass:', flips)
    json.dump({'word': w, 'seed': sorted(seed)}, open(sys.argv[1], 'w'))
