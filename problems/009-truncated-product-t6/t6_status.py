"""Status of the 136 instances of t6_split.py from all logs: refuted by t6_reduce2 (every
sub-instance UNSAT), refuted by t6_hard (UNSAT with the normalisation constraints), not refuted
(some sub-instance SAT, waiting for t6_hard), or unfinished.

  python3 t6_status.py <reduce2 logs a;b;...> <hard logs a;b;... | -> [prefix]

With a prefix, also writes the search pair lists: <prefix>_reduce2_0.txt and
<prefix>_reduce2_1.txt (the refuted reduce2 pairs, alternately) and <prefix>_hard.txt (the rest).
"""
import re
import sys

from t6_reduce2 import read_subresults, subkeys

subs = read_subresults(sys.argv[1].split(";"))
hard = {}
for path in [] if sys.argv[2] == "-" else sys.argv[2].split(";"):
    for line in open(path, encoding="utf-8"):
        m = re.match(r"u (\d+) v (\d+) (SAT|UNSAT)", line)
        if m:
            hard[int(m[1]), int(m[2])] = m[3]
pairs = [(a, b) for a in range(16) for b in range(a, 16)]
cls = {"reduce2": [], "hard UNSAT": [], "hard SAT": [], "open (some sub SAT)": [], "unfinished": []}
for p in pairs:
    d = subs.get(p, {})
    if hard.get(p) == "UNSAT":
        cls["hard UNSAT"].append(p)
    elif hard.get(p) == "SAT":
        cls["hard SAT"].append(p)
    elif d.keys() == subkeys(p) and not any(d.values()):
        cls["reduce2"].append(p)
    elif any(d.values()):
        cls["open (some sub SAT)"].append(p)
    else:
        cls["unfinished"].append(p)
for k, v in cls.items():
    print(f"{k}: {len(v)}" + (f" {v}" if k != "reduce2" else ""))
if len(sys.argv) > 3:
    # search pair lists: every pair refuted by t6_reduce2 alone (in two halves), and the
    # rest, which certify.py re-solves with only those refutations as constraints
    red = [p for p in pairs if subs.get(p, {}).keys() == subkeys(p) and not any(subs[p].values())]
    rest = [p for p in pairs if p not in red]
    for part in (0, 1):
        open(f"{sys.argv[3]}_reduce2_{part}.txt", "w").write("\n".join(f"{a},{b}" for a, b in red[part::2]) + "\n")
    open(f"{sys.argv[3]}_hard.txt", "w").write("\n".join(f"{a},{b}" for a, b in rest) + "\n")
    print(f"lists: {len(red)} reduce2 pairs, {len(rest)} hard pairs")
