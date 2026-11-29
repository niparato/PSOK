"""Teh, arXiv 2611.25892, Section 7: "With three agents, nine chores suffice both for TEF1
nonexistence and for unbounded optimal factors (Theorem 3.1); what is the minimum number needed in
each case?"  This decides exactly, for m chores, whether some 3-agent instance with nonnegative (or
strictly positive) real costs admits no TEF1 allocation, with z3 over the reals.

Definition 2.1: a prefix is EF1 iff R_i <= d_i(A_j) for all i != j, where R_i = d_i(A_i) minus
the largest cost in A_i.  Only the recipient of the newest chore can newly violate EF1 (her
residual grows; every other agent's own bundle is unchanged and her comparison bundles only grow),
so a child of an EF1 prefix fails iff its recipient i has d_i(A_i minus c) > d_i(A_j) for every c
in A_i, for some j.  dead(v) = fails(v) or (all children dead); the instance has no TEF1
allocation iff dead(root).  Rows are ordered by the cost of the first chore (relabelling the
agents keeps the TEF1 status), which only removes symmetric copies.

  python3 tef1_min.py solve <m> [pos|nonneg] [timeout_s] [out.smt2]   sat: an instance; unsat: none
  python3 tef1_min.py check <file>                  exact check (fractions) of every allocation
  python3 tef1_min.py selftest <m> <trials> [instance files]   formula vs the exact check
"""
import itertools
import sys
import time
from fractions import Fraction

N = 3


def tef1_exists(cost):
    """Exact DFS over all allocations, pruning at the first non-EF1 prefix; returns a TEF1
    allocation (list of recipients) or None."""
    m = len(cost[0])

    def ok(bund, i):
        own = bund[i]
        if len(own) < 2:
            return True
        res = sum(cost[i][c] for c in own) - max(cost[i][c] for c in own)
        return all(res <= sum(cost[i][c] for c in bund[j]) for j in range(N) if j != i)

    def go(t, bund, seq):
        if t == m:
            return list(seq)
        for i in range(N):
            bund[i].append(t)
            seq.append(i)
            if ok(bund, i):
                r = go(t + 1, bund, seq)
                if r is not None:
                    return r
            bund[i].pop()
            seq.pop()
        return None

    return go(0, [[] for _ in range(N)], [])


def no_tef1_formula(m, d):
    """z3 formula over the cost variables d[i][t]: true iff the instance admits no TEF1
    allocation."""
    import z3

    def total(i, chores):  # a bare term for one chore: cvc5 rejects SMT-LIB "(+ x)"
        if not chores:
            return z3.RealVal(0)
        return d[i][chores[0]] if len(chores) == 1 else z3.Sum([d[i][c] for c in chores])

    def fails(bund, i):
        own = bund[i]
        if len(own) < 2:
            return z3.BoolVal(False)
        rest = [j for j in range(N) if j != i]
        return z3.Or([z3.And([total(i, [c2 for c2 in own if c2 != c]) > total(i, bund[j]) for c in own])
                      for j in rest])

    def dead(t, bund):
        if t == m:
            return z3.BoolVal(False)
        kids = []
        for i in range(N):
            bund[i].append(t)
            kids.append(z3.Or(fails(bund, i), dead(t + 1, bund)))
            bund[i].pop()
        return z3.And(kids)

    return dead(0, [[] for _ in range(N)])


def solve(m, pos, timeout, smt2=None):
    import z3
    d = [[z3.Real(f"d{i}_{t}") for t in range(m)] for i in range(N)]
    s = z3.Solver()
    s.set("timeout", timeout * 1000)
    for i in range(N):
        for t in range(m):
            s.add(d[i][t] > 0 if pos else d[i][t] >= 0)
    s.add(d[0][0] <= d[1][0], d[1][0] <= d[2][0])
    t0 = time.time()
    s.add(no_tef1_formula(m, d))
    built = time.time() - t0
    if smt2:  # the same assertions for another solver
        with open(smt2, "w") as f:
            f.write("(set-logic QF_LRA)\n" + s.to_smt2())
        print(f"wrote {smt2}")
        return
    res = s.check()
    print(f"m={m} pos={pos}: {res} (build {built:.1f}s, solve {time.time() - t0 - built:.1f}s)", flush=True)
    if res == z3.sat:
        mod = s.model()
        val = lambda e: Fraction(mod.eval(e, model_completion=True).as_fraction())
        cost = [[val(d[i][t]) for t in range(m)] for i in range(N)]
        for row in cost:
            print(" ".join(str(x) for x in row))
        print("independent check, TEF1 allocation:", tef1_exists(cost))


def selftest(m, trials, files):
    """The formula, evaluated at concrete costs, must agree with the exact DFS: random integer
    costs (zeros included) plus the given instance files."""
    import random
    import z3
    d = [[z3.Real(f"d{i}_{t}") for t in range(m)] for i in range(N)]
    F = no_tef1_formula(m, d)
    rng = random.Random(1)
    cases = [[[Fraction(x) for x in line.split()] for line in open(p) if line.strip()] for p in files]
    cases += [[[Fraction(rng.choice([0, 1, 1, 2, 3, 5, 8, 13])) for _ in range(m)] for _ in range(N)]
              for _ in range(trials)]
    bad = dead_count = 0
    for cost in cases:
        sub = [(d[i][t], z3.RealVal(str(cost[i][t]))) for i in range(N) for t in range(m)]
        val = z3.is_true(z3.simplify(z3.substitute(F, *sub)))
        exact = tef1_exists(cost) is None
        dead_count += exact
        bad += val != exact
    print(f"m={m}: {len(cases)} instances, {dead_count} without TEF1, formula disagrees on {bad}")


def main():
    if sys.argv[1] == "check":
        rows = [[Fraction(x) for x in line.split()] for line in open(sys.argv[2]) if line.strip()]
        print("TEF1 allocation:", tef1_exists(rows))
        return
    if sys.argv[1] == "selftest":
        selftest(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:])
        return
    m = int(sys.argv[2])
    pos = len(sys.argv) > 3 and sys.argv[3] == "pos"
    timeout = int(sys.argv[4]) if len(sys.argv) > 4 else 3600
    smt2 = sys.argv[5] if len(sys.argv) > 5 else None
    solve(m, pos, timeout, smt2)


if __name__ == "__main__":
    main()
