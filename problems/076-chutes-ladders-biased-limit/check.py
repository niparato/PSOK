"""Exact checks for PROOF.md; run with Python 3.12."""
import re
from pathlib import Path
from fractions import Fraction as F

JUMP = {1: 38, 4: 14, 9: 31, 16: 6, 21: 42, 28: 84, 36: 44, 48: 26,
        49: 11, 51: 67, 56: 53, 62: 19, 64: 60, 71: 91, 80: 100,
        87: 24, 93: 73, 95: 75, 98: 78}


def move(s, r):
    return s if s+r > 100 else JUMP.get(s+r, s+r)


def orbit(s, d):
    path = []
    while s != 100 and s not in path:
        path.append(s)
        s = move(s, d)
    cycle = () if s == 100 else tuple(sorted(path[path.index(s):]))
    return path, cycle


def enumerate_rows(d):
    basins = {s: orbit(s, d)[1] for s in range(101) if s not in JUMP}
    labels = sorted(set(basins.values()))
    path, end = orbit(0, d)
    assert not end and labels[0] == ()
    rows = []
    for group in [path, *labels[1:]]:
        counts = [0] * len(labels)
        for s in group:
            for r in range(1, 7):
                if r != d:
                    counts[labels.index(basins[move(s, r)])] += 1
        assert sum(counts) == 5*len(group)
        rows.append(counts)
    return path, labels[1:], rows


def solve(a):
    a = [list(map(F, row)) for row in a]
    for i in range(len(a)):
        j = next(j for j in range(i, len(a)) if a[j][i])
        a[i], a[j] = a[j], a[i]
        a[i] = [v/a[i][i] for v in a[i]]
        for j in range(len(a)):
            if j != i and a[j][i]:
                a[j] = [v-a[j][i]*w for v, w in zip(a[j], a[i])]
    return [row[-1] for row in a]



def check_listing():
    # Compare every die-face label with the transient matrix of Listing 2.
    text = (Path(__file__).resolve().parent/'paper.txt').read_text('utf8')
    text = text.split('T =m a t r i x ( [')[1].split('i f o +')[0]
    text = re.sub(r'^\d+\n=== page \d+ ===\n', '', text, flags=re.M)
    states = [s for s in range(100) if s not in JUMP]
    for s, line in zip(states, re.findall(r'\[([^\[\]]+)\]', text), strict=True):
        for t, token in zip(states, line.split(','), strict=True):
            labels = [k for r, k in enumerate('otrfvs', 1) if move(s, r) == t]
            assert token.strip() == ('+'.join(labels) or '0'), (s, t, token, labels)
    return states


states = check_listing()
for d in (4, 5):
    path, cycles, rows = enumerate_rows(d)
    if d == 4:
        assert len(path) == 31
        assert cycles == [(60,), (73,77,81,85,89), (78,82,86,90,94), (97,), (99,)]
        assert rows == [[113,3,23,12,3,1], [2,0,2,1,0,0], [15,0,0,10,0,0],
                        [19,0,4,0,1,1], [1,0,0,1,2,1], [1,0,0,0,0,4]]
    else:
        assert len(path) == 16
        assert cycles == [(6,11), (73,78,83,88), (96,), (97,), (99,)]
        assert rows == [[3,51,8,9,0,9], [2,6,0,0,0,2], [4,3,0,4,1,8],
                        [1,0,1,1,1,1], [1,0,1,0,2,1], [1,0,0,0,0,4]]
    assert all(5*row[0] >= sum(row) for row in rows[1:])
    h = solve([[sum(row)*(i == j)-n for j, n in enumerate(row[1:])] + [sum(row)]
               for i, row in enumerate(rows[1:])])
    assert h == ([F(v,173) for v in (343,285,280,670)] + [5] if d == 4 else [5]*5)
    c = sum(n*v for n,v in zip(rows[0][1:], h))/sum(rows[0])
    limit = (1+c)*len(path)
    if d == 4:
        assert c == F(13819,26815) != F(12394,39209)*F(12394,6401)
        assert limit == F(40634,865) and F('46.975') < limit < F('46.985')
    else:
        assert c == F(77,16) != F(77,93)*5
        assert limit == 93 != F('82.37')

    # Independent finite-bias sanity check, not extrapolation.
    q = F(1,10**6)
    system = []
    for i,s in enumerate(states):
        row = [int(j == i) for j in range(len(states))] + [1]
        for r in range(1,7):
            t = move(s,r)
            if t != 100:
                row[states.index(t)] -= 1-q if r == d else q/5
        system.append(row)
    assert abs(solve(system)[0]-limit) < F(1,100)
    print(f'delta={d}: all orbit and deviation counts verified; c={c}, limit={limit}')
print('Listing 2 transitions and both finite-bias checks passed.')
