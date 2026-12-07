from fractions import Fraction
from itertools import combinations_with_replacement
from math import sqrt


def ratio(n, m):
    return max(Fraction(n * (m*n-k), n * (m*n-k)-k*(n-k))
               for k in range(1, n))


def index(xs, ys):
    u = sorted(24 - min(abs(x-y) for y in ys) for x in xs)
    n = len(xs)
    d = n * sum(u)
    if not d:
        return None
    return d - sum((2*i-n+1)*v for i, v in enumerate(u)), d


def brute(n):
    worst = [Fraction(0), Fraction(0)]
    comparisons = [tuple((y,) for y in range(25)),
                   tuple(combinations_with_replacement(range(25), 2))]
    for xs in combinations_with_replacement(range(0, 25, 2), n):
        lo, hi = xs[0], xs[-1]
        mid = (hi if hi < 12 else lo if lo > 12 else 12,)
        end = (lo, hi) if n <= 2 else (min(max(lo, 6), hi), max(lo, min(18, hi)))
        for j, loc in enumerate((mid, end)):
            mn, md = index(xs, loc)
            bestn, bestd = 0, 1
            for ys in comparisons[j]:
                value = index(xs, ys)
                if value is not None:
                    cn, cd = value
                    if cn * bestd > bestn * cd:
                        bestn, bestd = cn, cd
            worst[j] = max(worst[j], Fraction(bestn * md, bestd * mn))
    return worst


def main():
    for n in range(2, 13):
        mid = ratio(n, 2)
        end = Fraction(1) if n == 2 else ratio(n, 4)
        line = f'n={n}: R={mid}, R_q={end}'
        if n <= 5:
            bm, be = brute(n)
            assert (mid, end) == (bm, be), f'mismatch for n={n}'
            line += f'; brute={bm},{be}: match'
        print(line, flush=True)
    print(f'limits: R={(1+sqrt(2))/2:.12f}, R_q={(3+2*sqrt(3))/6:.12f}')


if __name__ == '__main__':
    main()
