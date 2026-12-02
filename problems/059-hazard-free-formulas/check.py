"""Exact finite checks for PROOF.md (standard library only)."""
from fractions import Fraction
from itertools import product
from math import comb, factorial


if not __debug__:
    raise RuntimeError("Checks require assertions; run without -O")


def split(n):
    m = n // 3
    h = 0
    while 9**h < m + 1:
        h += 1
    return m, h


def check_ranks():
    previous = [1]
    for n in range(301):
        m, h = split(n)
        row = [comb(n, k) * 2**k for k in range(n + 1)]
        if n:
            assert row == [a + 2*b for a, b in zip(previous + [0], [0] + previous)]
            assert max(row) <= 3 * max(previous)
        previous = row
        assert sum(row) == 3**n and max(row)**2 * (m + 1) <= 9**n
        a = Fraction(comb(3*m, 2*m) * 4**m, 27**m)
        b = Fraction(comb(3*m+3, 2*m+2) * 4**(m+1), 27**(m+1))
        if n == 3*m:
            assert Fraction(max(row), 3**n) == a
        assert b/a == Fraction(2*(3*m+1)*(3*m+2), 9*(m+1)*(2*m+1))
        r = Fraction(2*m+1, 2*m+2)
        assert b/a <= r and r*r <= Fraction(m+1, m+2)
        assert 9*(2*m+1)**2 - 4*(3*m+1)*(3*m+2) == 1
        assert 4*(m+1)**3 - (2*m+1)**2*(m+2) == 3*m+2
        assert a*a*(m+1) <= 1 and 9**n >= n+1 >= m+1
        assert 0 <= h <= n and 9**h >= m+1
        if h:
            assert 9**(h-1) < m+1 and 2*(h+3) <= 3*(h+2)
        assert sum(2*3**i for i in range(n-h)) == 3**(n-h)-1
    print("Rank and split arithmetic verified for n=0..300.")


def check_tables(n):
    # 2 denotes unstable; the digit order is not used as a gate order.
    patterns = list(product(range(3), repeat=n))
    boolean = list(product(range(2), repeat=n))
    index = {p: i for i, p in enumerate(patterns)}
    erasures, resolutions, chain_weights = [], [], []
    chains = factorial(n) * 2**n
    for p in patterns:
        resolutions.append(sum(1 << j for j, y in enumerate(boolean)
                               if all(a == 2 or a == b for a, b in zip(p, y))))
        erasures.append([index[p[:i] + (2,) + p[i+1:]]
                         for i, a in enumerate(p) if a != 2])
        k = n - p.count(2)
        chain_weights.append(factorial(k) * factorial(n-k) * 2**(n-k))
    # Pair of bit sets: inputs giving definite 1, inputs giving nonzero.
    # Min intersects both sets and max unites both sets.
    all_inputs = (1 << len(patterns)) - 1
    literals = {(i, a): (sum(1 << j for j, p in enumerate(patterns) if p[i] == a),
                         sum(1 << j for j, p in enumerate(patterns) if p[i] in (a, 2)))
                for i in range(n) for a in (0, 1)}
    m, h = split(n)
    width = max(comb(n, k) * 2**k for k in range(n+1))
    tables = 1 << len(boolean)
    largest = 0
    for table in range(tables):
        lo = hi = 0
        implicant = []
        for i, resolutions_i in enumerate(resolutions):
            ones = table & resolutions_i
            implicant.append(ones == resolutions_i)
            if ones == resolutions_i:
                lo |= 1 << i
            if ones:
                hi |= 1 << i
        primes = [i for i, imp in enumerate(implicant)
                  if imp and not any(implicant[e] for e in erasures[i])]
        M = len(primes)
        assert sum(chain_weights[i] for i in primes) <= chains and M <= width
        tree = {}
        for i in primes:
            node = tree
            for digit in patterns[i]:
                node = node.setdefault(digit, {})
        fixed_edges = [0]*n

        def evaluate(node, depth):
            if depth == n:
                return all_inputs, all_inputs, 1  # constant 1 terminal
            low = high = leaves = 0
            for digit, child in node.items():
                l, u, count = evaluate(child, depth+1)
                if digit != 2:
                    a, b = literals[depth, digit]
                    l &= a
                    u &= b
                    count += 1
                    fixed_edges[depth] += 1
                low |= l
                high |= u
                leaves += count
            return low, high, leaves

        l, u, size = evaluate(tree, 0) if tree else (0, 0, 1)
        assert (l, u) == (lo, hi), (n, table, 'extension mismatch')
        assert all(v <= min(2*3**i, M) for i, v in enumerate(fixed_edges))
        if M:
            assert size == sum(fixed_edges) + M
            assert size <= M + 3**(n-h) - 1 + h*M
        assert size**2 * (m+1) <= (h+2)**2 * 9**n
        largest = max(largest, size)
    print(f"n={n}: {tables} tables x {len(patterns)} inputs; "
          f"max constructed leaf count {largest} (before simplification).")


if __name__ == '__main__':
    check_ranks()
    for arity in range(1, 5):
        check_tables(arity)
    print("All exact checks passed.")
