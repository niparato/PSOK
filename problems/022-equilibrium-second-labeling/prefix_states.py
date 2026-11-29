"""Why f(nu) = f(mu) for every even d, n (with d + n >= 6): a finite check.

Labelings that agree with the swap permutation pi on positions 5..m differ only in how the
first four bits A = s1 s2 s3 s4 of a vertex string s of P are permuted. Vertex s is an
equilibrium vertex iff s is a Gale string (every run of 1s between two 0s has even length)
and u = (s o rho) has every run of 0s between two 1s of even length (u is the complement of
the Q-string, so this is Gale evenness of the Q-string). Both are checked by reading the
string left to right with the automaton states
  N = no separator seen yet, E = separator seen and the current run even,
  O = separator seen and the current run odd, X = violated (absorbing),
where the separator is 0 for s and 1 for u. After the first four positions, s continues
with R and u with the pairwise swap of R, for the same tail R. Hence the number of
equilibrium vertices is a sum over A of C(state_s(A), state_u(phi(A)), |A|), where C depends
only on these three arguments (and on d, n). If two labelings give the same multiset of
(state_s(A), state_u(phi(A)), |A|) over the 16 prefixes A, they have the same number of
equilibria for every d and n.

The script prints the multiset class of each of the 24 permutations of the first four
positions and checks that mu (reversal of the first four bits) and nu (rotation of the
first four bits) fall in the same class.
"""
import itertools
from collections import Counter


def run_state(bits, sep):
    st = "N"
    for b in bits:
        if st == "X":
            break
        if b == sep:
            st = "X" if st == "O" else "E"
        else:
            st = {"N": "N", "E": "O", "O": "E"}[st]
    return st


def signature(perm):
    """perm[j] = source position (0..3) of the j-th bit of u among the first four."""
    sig = Counter()
    for A in itertools.product((0, 1), repeat=4):
        s_st = run_state(A, 0)
        u_st = run_state([A[perm[j]] for j in range(4)], 1)
        if s_st != "X" and u_st != "X":
            sig[(s_st, u_st, sum(A))] += 1
    return frozenset(sig.items())


def main():
    pi = (1, 0, 3, 2)   # u starts s2 s1 s4 s3
    mu = (3, 2, 1, 0)   # u starts s4 s3 s2 s1
    nu = (1, 2, 3, 0)   # u starts s2 s3 s4 s1
    groups = {}
    for p in itertools.permutations(range(4)):
        groups.setdefault(signature(p), []).append(p)
    names = {pi: "pi", mu: "mu", nu: "nu"}
    for k, (sig, ps) in enumerate(groups.items()):
        label = [names.get(p, "") for p in ps]
        print(f"group {k}: {len(ps)} permutations {ps} {' '.join(x for x in label if x)}")
        print("   multiset:", sorted(sig))
    print("mu and nu have the same multiset:", signature(mu) == signature(nu))
    print("pi and mu have the same multiset:", signature(pi) == signature(mu))


if __name__ == "__main__":
    main()
