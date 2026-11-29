"""Independent check of an UNSAT result: write the CNF of rank_sat.py (Tseitin XOR chains), solve
it with CaDiCaL recording a DRAT proof, and verify the proof with drat-trim.

  python3 drat_check.py <kind> <N> <r> <out prefix> [A|B]

Writes <prefix>.cnf and <prefix>.drat, then runs drat-trim (built from ext/drat-trim with the
shim in shim/) and prints its verdict line.
"""
import os
import subprocess
import sys
import time

from pysat.solvers import Solver

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from rank_sat import build, tensor  # noqa: E402


def main():
    kind, n, r, prefix = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    sym = sys.argv[5] if len(sys.argv) > 5 else None
    dims, ent = tensor(kind, n)
    e, A, B, C = build(dims, ent, r, sym)
    with open(prefix + ".cnf", "w") as f:
        f.write(f"p cnf {e.n} {len(e.cl)}\n")
        for c in e.cl:
            f.write(" ".join(map(str, c)) + " 0\n")
    t0 = time.time()
    with Solver(name="cadical195", bootstrap_with=e.cl, with_proof=True) as s:
        res = s.solve()
        print(f"{kind} N={n} r={r} sym={sym}: CaDiCaL {'SAT' if res else 'UNSAT'} in {time.time() - t0:.1f}s")
        if res:
            return
        proof = s.get_proof()
    with open(prefix + ".drat", "w") as f:
        for line in proof:
            f.write(line + "\n")
    print(f"  proof: {len(proof)} lines")
    t1 = time.time()
    out = subprocess.run([os.path.join(here, "drat-trim.exe" if os.name == "nt" else "drat-trim"), prefix + ".cnf", prefix + ".drat", "-t", "200000"],
                         capture_output=True, text=True).stdout
    verdict = [l for l in out.splitlines() if l.startswith("s ")]
    print(f"  drat-trim: {verdict} in {time.time() - t1:.1f}s")


main()
