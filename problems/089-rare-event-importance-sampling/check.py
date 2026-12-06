"""Exact finite checks for the sectors in PROOF.md; no Gaussian simulation."""
from collections import Counter
from fractions import Fraction as F
from itertools import product


def times(a, b):
    # Coefficients in the order x^2, xy, y^2 for two linear forms.
    return (a[0]*b[0], a[0]*b[1] + a[1]*b[0], a[1]*b[1])


def check_orbit():
    x, y = (1, 0), (0, 1)
    orbit = []
    for _ in range(4):
        orbit.append((x, y))
        x, y = tuple(-c for c in y), x
    assert (x, y) == orbit[0]
    for i in (0, 1):
        assert tuple(map(sum, zip(*(v[i] for v in orbit)))) == (0, 0)
        assert tuple(map(sum, zip(*(times(v[i], v[i]) for v in orbit)))) == (2, 0, 2)
    assert tuple(map(sum, zip(*(times(*v) for v in orbit)))) == (0, 0, 0)
    # Each squared coordinate averages to half the squared radius.
    assert F(2, 4) * (1 + 1) == 1


def cells(r):
    k = 8*r
    edges = [(F(j, 4), F(j, 4) + F(1, k)) for j in range(4)]
    selected = []
    for i in range(k):
        a, b = F(i, k), F(i+1, k)
        inside = 0
        for lo, hi in edges:
            if a < hi and b > lo:
                assert lo <= a < b <= hi
                inside += 1
        assert inside <= 1
        selected.append(inside)
    assert selected == selected[k//4:] + selected[:k//4]
    return selected


def main():
    check_orbit()
    for r in range(1, 33):
        hit = cells(r)
        p = F(sum(hit), len(hit))
        assert p == F(1, 2*r)
        assert (1-p)**r >= 1-r*p == F(1, 2)
        for m in range(1, 6):
            assert (1-p)**(2*r*m) >= F(1, 4**m)
        if r > 3:
            continue
        for n in range(1, 5):
            counts = Counter(sum(hit[i] for i in sample)
                             for sample in product(range(len(hit)), repeat=n))
            total = len(hit)**n
            assert sum(counts.values()) == total
            assert F(counts[0], total) == (1-p)**n
            law = [(F(h, n)/p, F(count, total)) for h, count in counts.items()]
            assert sum(v*w for v, w in law) == 1
            var = sum((v-1)**2*w for v, w in law)
            assert var == (1-p)/(n*p)
            eps = F(1, 2)
            assert sum(w for v, w in law if abs(v-1) > eps) <= var/eps**2
    print('OK: quarter-turn moment identities; sector probabilities and no-hit bounds '
          'for rows 1..32; exhaustive samples for rows 1..3 and n=1..4.')


if __name__ == '__main__':
    main()
