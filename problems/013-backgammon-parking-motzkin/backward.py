"""Count |O_B^{-1}(sigma)| for one (partial) outcome sigma by the last-car recurrence, memoised.

sigma: tuple over the n spots, 0 = empty, cars 1..t. The last car t ends where it preferred, at
s = pos(t). Before it arrived, either s was empty, or s held a car j that t bumped to the first
empty spot, which must then be j's final spot pos(j); so pos(j) is before every empty spot of
sigma:
  N(sigma) = N(sigma, s emptied) + sum_{j < t, pos(j) < min holes} N(sigma, s := j, pos(j) emptied)
and N(all empty) = 1.

  python3 backward.py <nmax>      Q(k, m) for every k + m <= nmax (outcome 1..k, then n..k+1)
"""
import sys
from functools import lru_cache

sys.setrecursionlimit(100000)


@lru_cache(maxsize=None)
def N(sig):
    t = max(sig)
    if t == 0:
        return 1
    n = len(sig)
    s = sig.index(t)
    hmin = min((i for i in range(n) if sig[i] == 0), default=n)
    lst = list(sig)
    lst[s] = 0
    total = N(tuple(lst))
    for f in range(hmin):
        j = sig[f]
        if j and j != t:
            lst2 = list(sig)
            lst2[s] = j
            lst2[f] = 0
            total += N(tuple(lst2))
    return total


def target(k, m):
    n = k + m
    return tuple(list(range(1, k + 1)) + list(range(n, k, -1)))


def main():
    nmax = int(sys.argv[1])
    for n in range(1, nmax + 1):
        vals = [N(target(k, n - k)) for k in range(n)]
        print(f"n={n}: " + " ".join(f"k={k}:{v}" for k, v in enumerate(vals)), flush=True)
        print(f"   memo size {N.cache_info().currsize}", flush=True)


if __name__ == "__main__":
    main()
