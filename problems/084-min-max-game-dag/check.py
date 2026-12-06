"""Exhaustive, integer minimax check of the counterexample in PROOF.md."""
from fractions import Fraction
from itertools import product
from math import comb


def enumerate_wins(game, n):
    words = list(product((0, 1), repeat=n))

    def label(a, b):
        return (a if game[0] == 'A' else sum(a),
                b if game[1] == 'B' else sum(b))

    labels = sorted({label(a, b) for a in words for b in words})
    index = {key: i for i, key in enumerate(labels)}
    wins = [0] * (len(labels) + 1)
    by_middle = [0, 0, 0]
    for mask in range(1 << len(labels)):
        def bob_wins(a, b):
            if len(b) == n:
                return (mask >> index[label(a, b)]) & 1
            if len(a) == len(b):
                return bob_wins(a + (0,), b) and bob_wins(a + (1,), b)
            return bob_wins(a, b + (0,)) or bob_wins(a, b + (1,))

        if bob_wins((), ()):
            k = mask.bit_count()
            wins[k] += 1
            if n == 2 and game == 'ab' and k == 3:
                middle, = [c for (i, c), j in index.items() if i == 1 and mask & (1 << j)]
                by_middle[middle] += 1
    return wins, by_middle


def main():
    p = Fraction(1, 1000)
    q = 1 - p
    probs = {}
    for n in (1, 2):
        for game in ('Ab', 'ab', 'aB'):
            wins, middle = enumerate_wins(game, n)
            m = len(wins) - 1
            assert all(0 <= h <= comb(m, k) for k, h in enumerate(wins))
            prob = sum(h * p**k * q**(m-k) for k, h in enumerate(wins))
            probs[n, game] = prob
            if n == 1:
                assert wins == [0, 0, 4, 4, 1]
            elif game == 'ab':
                assert m == 9 and m - 3 == 6
                assert middle == [2**2, 3**2, 2**2]
                assert wins[:4] == [0, 0, 0, 17]
            elif game == 'aB':
                assert m == 12 and m - 3 == 9
                assert wins[:4] == [0, 0, 0, 2 * 2**3] and wins[3] == 16
            print(f'n={n} {game}: {1 << m} markings, Bob-win probability at p={p}: {prob}')
    ab, aB = probs[2, 'ab'], probs[2, 'aB']
    assert comb(12, 4) == 495 and 17 * 6 + 495 == 597 and 17 - 16 == 1
    assert q**6 >= 1 - 6*p and ab >= 17*p**3*q**6
    assert aB <= 16*p**3*q**9 + comb(12, 4)*p**4 <= 16*p**3 + 495*p**4
    bound = p**3*(1 - 597*p)
    assert 0 < p < Fraction(1, 597)
    assert ab - aB >= bound == Fraction(403, 10**12) > 0
    print(f'Counterexample verified: P_ab - P_aB = {ab - aB} >= {bound} > 0.')


if __name__ == '__main__':
    main()
