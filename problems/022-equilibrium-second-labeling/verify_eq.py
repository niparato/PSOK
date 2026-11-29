"""Independent check of eqnum's findings (pure Python, no shared code).

1. Builds the Gale evenness strings of C_d(m) and C_n(m) directly from the definition
   (any two elements outside the set are separated by an even number of elements inside).
2. Computes the full combinatorial automorphism group of both vertex sets (all permutations
   of [m] mapping the set system onto itself), by backtracking, so that no symmetry is missed.
3. Counts completely labeled vertex pairs for given labelings and decides whether two
   labelings are equivalent under (relabel P by Aut(P)) x (renumber Q by Aut(Q)), and also
   under player exchange (rho -> rho^-1) when d = n.

  python3 verify_eq.py <d> <n> <rho as m integers> [<rho2 as m integers>]
"""
import itertools
import sys


def gale_sets(k, m):
    out = []
    for S in itertools.combinations(range(m), k):
        s = set(S)
        out_pos = [i for i in range(m) if i not in s]
        ok = all(sum(1 for x in S if a < x < b) % 2 == 0 for a, b in itertools.combinations(out_pos, 2))
        if ok:
            out.append(frozenset(S))
    return out


def automorphisms(sets, m):
    """All permutations sigma of [m] with {sigma(S)} = sets, by backtracking with pruning on
    the number of sets containing each pair/element."""
    fam = set(sets)
    deg = [sum(1 for S in sets if i in S) for i in range(m)]
    pair = [[sum(1 for S in sets if i in S and j in S) for j in range(m)] for i in range(m)]
    res = []

    def rec(sigma, used):
        i = len(sigma)
        if i == m:
            if all(frozenset(sigma[x] for x in S) in fam for S in sets):
                res.append(tuple(sigma))
            return
        for t in range(m):
            if used >> t & 1 or deg[t] != deg[i]:
                continue
            if any(pair[i][j] != pair[t][sigma[j]] for j in range(i)):
                continue
            sigma.append(t)
            rec(sigma, used | 1 << t)
            sigma.pop()

    rec([], 0)
    return res


def count(rho, GP, GQ, m):
    """Number of S in GP with { j : rho(j) not in S } in GQ."""
    fq = set(GQ)
    return sum(1 for S in GP if frozenset(j for j in range(m) if rho[j] not in S) in fq)


def orbit(rho, AP, AQ, invert):
    m = len(rho)
    orb = set()
    base = [tuple(rho)]
    if invert:
        inv = [0] * m
        for j, r in enumerate(rho):
            inv[r] = j
        base.append(tuple(inv))
    for r in base:
        for a in AP:
            for b in AQ:
                orb.add(tuple(a[r[b[j]]] for j in range(m)))
    return orb


def main():
    d, n = int(sys.argv[1]), int(sys.argv[2])
    m = d + n
    vals = list(map(int, sys.argv[3:]))
    rhos = [vals[i:i + m] for i in range(0, len(vals), m)]
    GP, GQ = gale_sets(d, m), gale_sets(n, m)
    AP, AQ = automorphisms(GP, m), automorphisms(GQ, m)
    print(f"d={d} n={n}: |vertices P|={len(GP)} |vertices Q|={len(GQ)} |Aut P|={len(AP)} |Aut Q|={len(AQ)}")
    for r in rhos:
        print(f"rho={r}: completely labeled pairs = {count(r, GP, GQ, m)}")
    if len(rhos) == 2:
        orb = orbit(rhos[0], AP, AQ, invert=(d == n))
        print(f"orbit of the first labeling: {len(orb)} labelings; second labeling in it: {tuple(rhos[1]) in orb}")


if __name__ == "__main__":
    main()
