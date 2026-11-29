"""Exact checks for the uniqueness of voter utilities in the fractional Nash core
(Goel, Jiang, Zhou, arXiv 2609.00486v1, Definition 4 and the Section 6 conjecture).

For each example, several pairs (w, x) are tested against Definition 4 (proportional payment)
in rational arithmetic; for every pair of solutions of the same election the script prints the
unweighted utilities u_v = sum of x_c over A_v (the conjecture: equal), the weighted utilities
phi_v (they may differ), and checks the two relations the proof derives from the swapped saddle
point: w2_c / phi2_v = w1_c / phi1_v for every approver v of every c with x1_c > 0 or x2_c > 0,
and w1_c < 1 implies x2_c = 1.

  python3 check.py
"""
from fractions import Fraction as F
from itertools import combinations


def proportional_payment(A, k, w, x):
    """Definition 4: positive utility, affordability, stability, weight-selection coupling."""
    n, m = len(A), len(w)
    if len(x) != m or not all(0 <= xc <= 1 for xc in x):
        return False, None
    phi = [sum(w[c] * x[c] for c in A[v]) for v in range(n)]
    if any(p <= 0 for p in phi) or sum(x) > k or not all(0 < wc <= 1 for wc in w):
        return False, phi
    price = F(n, k)
    for c in range(m):
        S = sum(F(1) / phi[v] for v in range(n) if c in A[v])
        if w[c] * x[c] * S != price * x[c]:          # affordability: sum_v p_vc = (n/k) x_c
            return False, phi
        if x[c] < 1 and S > price:                    # stability
            return False, phi
        if w[c] < 1 and x[c] != 1:                    # coupling
            return False, phi
    return True, phi


def relations(A, s1, s2, phi1, phi2):
    (w1, x1), (w2, x2) = s1, s2
    for c in range(len(w1)):
        if x1[c] > 0 or x2[c] > 0:
            for v in range(len(A)):
                if c in A[v] and w2[c] * phi1[v] != w1[c] * phi2[v]:
                    return False
        if (w1[c] < 1 and x2[c] != 1) or (w2[c] < 1 and x1[c] != 1):
            return False
    return True


EXAMPLES = {
    # Example 1 of the paper (n=3, m=5, k=3); c2 and c5 are approved by v3 alone, so the unit
    # of v3 can be split between them in any way
    "Example 1": ([{0, 2}, {0, 3}, {1, 4}], 3, [
        ([F(1, 2), 1, 1, 1, 1], [1, 1, F(1, 2), F(1, 2), 0]),
        ([F(1, 2), 1, 1, 1, 1], [1, F(1, 2), F(1, 2), F(1, 2), F(1, 2)]),
        ([F(1, 2), 1, 1, 1, 1], [1, 0, F(1, 2), F(1, 2), 1]),
    ]),
    # a 4-cycle: voter i approves candidates i and i+1 (mod 4), k = 2; x can shift by t around
    # the cycle without changing any phi_v
    "4-cycle": ([{0, 1}, {1, 2}, {2, 3}, {3, 0}], 2, [
        ([1, 1, 1, 1], [F(1, 2)] * 4),
        ([1, 1, 1, 1], [F(1, 3), F(2, 3), F(1, 3), F(2, 3)]),
        ([1, 1, 1, 1], [F(4, 5), F(1, 5), F(4, 5), F(1, 5)]),
    ]),
    # n = k = 2, v1 approves only c1, v2 only c2 (outside Assumption 1): any weights work, so the
    # weighted utilities phi are not unique, but u = (1, 1) is
    "n = k": ([{0}, {1}], 2, [
        ([1, 1], [1, 1]),
        ([F(1, 3), F(3, 4)], [1, 1]),
    ]),
}


def main():
    for k, x in [(2, [F(3, 2), F(1, 2), 0]), (1, [F(-1, 2), F(3, 4), F(3, 4)]), (1, [1])]:
        assert not proportional_payment([{0, 1, 2}], k, [1, 1, 1], x)[0]
    for name, (A, k, sols) in EXAMPLES.items():
        ok_all = []
        for w, x in sols:
            w, x = [F(a) for a in w], [F(a) for a in x]
            ok, phi = proportional_payment(A, k, w, x)
            u = [sum(x[c] for c in A[v]) for v in range(len(A))]
            ok_all.append(((w, x), phi, u))
            print(f"{name}: w={[str(a) for a in w]} x={[str(a) for a in x]} -> Definition 4: {ok}; "
                  f"u={[str(a) for a in u]} phi={[str(a) for a in phi]}")
            assert ok
        for (s1, p1, u1), (s2, p2, u2) in combinations(ok_all, 2):
            assert u1 == u2, (name, u1, u2)
            assert relations(A, s1, s2, p1, p2), name
        print(f"{name}: {len(sols)} solutions, utilities equal, swap relations hold")


if __name__ == "__main__":
    main()
