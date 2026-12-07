"""Smallest profitable misreport for the balanced alpha (m/2 for even m, (m+1)/2 for odd m) under reading B of
"median node of the line defined by N(X)" (median agent position of N(X), ties farther from alpha), and a check that
reading A (middle node of the segment, the literal reading) has none up to the given number of nodes.
Uses mech() and cost() of alr_check.py in the same folder.  usage: py -3.12 balanced_b.py <max nodes>"""
import importlib.util
import itertools
import sys
from pathlib import Path

sys.argv, top = sys.argv[:1] + ['2'], int(sys.argv[1])  # alr_check.py runs main() on import with argv[1]
spec = importlib.util.spec_from_file_location('alr', Path(__file__).with_name('alr_check.py'))
alr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(alr)

for reading in 'AB':
    found = None
    for m in range(2, top + 1):
        alpha = m // 2 if m % 2 == 0 else (m + 1) // 2
        for inner in itertools.chain.from_iterable(itertools.combinations(range(2, m), k) for k in range(m - 1)):
            pos = (1,) + inner + (m,)
            for typ in itertools.product((1, 2, 3), repeat=len(pos)):
                z = alr.mech(pos, typ, alpha, reading)
                for i in range(len(pos)):
                    for t2 in (1, 2, 3):
                        if t2 != typ[i]:
                            z2 = alr.mech(pos, typ[:i] + (t2,) + typ[i + 1:], alpha, reading)
                            if alr.cost(pos[i], typ[i], z2) < alr.cost(pos[i], typ[i], z) and found is None:
                                found = (m, alpha, pos, typ, i, t2, z, z2,
                                         alr.cost(pos[i], typ[i], z), alr.cost(pos[i], typ[i], z2))
        if found:
            break
    print(f'reading {reading}: first balanced violation up to {top} nodes:', found)
