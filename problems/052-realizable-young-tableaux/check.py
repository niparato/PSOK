"""Exact verification of the Conjecture 4.1 counterexample in PROOF.md."""
from collections import Counter
from itertools import combinations, pairwise


R = (0, 1, 2, 7, 12, 14, 18, 22)
C = (0, 1, 40, 44, 80, 87, 120, 130, 160, 166)
M = (
    (1, 2, 17, 20, 33, 37, 49, 53, 65, 68),
    (3, 5, 18, 21, 34, 38, 50, 54, 66, 69),
    (4, 6, 19, 22, 35, 39, 51, 56, 67, 71),
    (7, 8, 23, 24, 36, 41, 52, 58, 70, 73),
    (9, 10, 25, 27, 40, 44, 55, 60, 72, 76),
    (11, 12, 26, 28, 42, 45, 57, 62, 74, 77),
    (13, 14, 29, 31, 43, 47, 59, 63, 75, 79),
    (15, 16, 30, 32, 46, 48, 61, 64, 78, 80),
)
OFFSETS = (
    (0, 1, 1, 2, 2, 3, 7, 8, 12, 13, 14, 15, 18, 19, 22, 23),
    (0, 1, 2, 4, 5, 6, 7, 11, 12, 14, 16, 18, 18, 22, 22, 26),
    (0, 1, 2, 7, 7, 8, 9, 12, 14, 14, 18, 19, 21, 22, 25, 29),
    (0, 1, 2, 7, 10, 11, 12, 12, 14, 17, 18, 22, 22, 24, 28, 32),
    (0, 1, 2, 6, 7, 7, 8, 12, 13, 14, 18, 18, 20, 22, 24, 28),
)


def main():
    assert len(M) == len(R) == 8 and all(len(row) == len(C) == 10 for row in M)
    for seq in (*M, *zip(*M), R, C):
        assert all(a < b for a, b in pairwise(seq))
    cell = {M[i][j]: (r, c) for i, r in enumerate(R) for j, c in enumerate(C)}
    ranks = range(1, 81)
    assert set(cell) == set(ranks)
    for i, offsets in enumerate(OFFSETS):
        cols = C[2*i:2*i+2]
        assert cols[0] == 40*i
        assert all(cell[k][1] in cols for k in range(16*i+1, 16*i+17))
        assert tuple(sum(cell[k])-cols[0] for k in range(16*i+1, 16*i+17)) == offsets
        assert max(offsets) <= 32

    arrows = []
    for a, b in combinations(ranks, 2):
        diff = sum(cell[b]) - sum(cell[a])
        assert diff >= 0
        if diff == 0:
            arrows.append((a, b))
    assert arrows == [(k, k+1) for k in (2, 4, 28, 30, 36, 41, 55, 60, 69, 75)]
    assert len({k for arrow in arrows for k in arrow}) == 20

    expected = (
        {1: 2, 0: -1, 2: -1}, {18: 2, 14: -1, 22: -1},
        {0: 1, 14: 1, 7: -2}, {2: 1, 22: 1, 12: -2},
        {7: 1, 12: 1, 1: -1, 18: -1},
    )
    weighted = Counter()
    for i, polynomial in enumerate(expected):
        rows, cols = Counter(), Counter()
        for a, b in arrows[2*i:2*i+2]:
            r, c = cell[a]
            t, d = cell[b]
            assert {c, d} == set(C[2*i:2*i+2])
            rows[r] -= 1
            rows[t] += 1
            cols[c] -= 1
            cols[d] += 1
        assert cols == Counter() and rows == Counter(polynomial)
        for r, coeff in rows.items():
            weighted[r] += (1, 1, 1, 1, 2)[i] * coeff
    assert weighted == Counter()

    balanced = []
    for mask in range(1 << len(arrows)):
        pairs = [(a, b) for i, (a, b) in enumerate(arrows) if mask & (1 << i)]
        A, B = ({cell[p[j]] for p in pairs} for j in (0, 1))
        assert len(A) == len(B) == len(pairs) and A.isdisjoint(B)
        if all(Counter(p[j] for p in A) == Counter(p[j] for p in B) for j in (0, 1)):
            balanced.append(mask)
    assert mask + 1 == 1024 and balanced == [0]
    print('8 x 10 tableau verified. Ten tied comparisons; weighted sum cancels exactly.')
    print('Checked all 1024 subsets: none nonempty with equal row and column counts.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O; verification uses assertions.')
    main()
