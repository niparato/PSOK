"""Check the outside review's criterion for alpha-LR (journal model, nonzero types): for fixed positions and alpha,
some agent has a profitable type misreport iff p + q + 1 > 2r, where p = chosen median of the left side, q = chosen
median of the right side, r = leftmost agent position on the right. Compares with brute force for every position set
and alpha on at most M nodes, under both median readings; also counts the balanced alpha and two-agent sets.
usage: py -3.12 alr_criterion.py <max nodes>"""
import importlib.util
import itertools
import sys
from pathlib import Path

top = int(sys.argv[1])
sys.argv = sys.argv[:1] + ['2']  # alr_check.py runs main() on import
spec = importlib.util.spec_from_file_location('alr', Path(__file__).with_name('alr_check.py'))
alr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(alr)


def brute(pos, alpha, reading):
    for typ in itertools.product((1, 2, 3), repeat=len(pos)):
        z = alr.mech(pos, typ, alpha, reading)
        for i in range(len(pos)):
            for t2 in (1, 2, 3):
                if t2 != typ[i]:
                    z2 = alr.mech(pos, typ[:i] + (t2,) + typ[i + 1:], alpha, reading)
                    if alr.cost(pos[i], typ[i], z2) < alr.cost(pos[i], typ[i], z):
                        return True
    return False


for reading in 'AB':
    agree = disagree = viol = 0
    for m in range(2, top + 1):
        for inner in itertools.chain.from_iterable(itertools.combinations(range(2, m), k) for k in range(m - 1)):
            pos = (1,) + inner + (m,)
            for alpha in range(1, m):
                left = [x for x in pos if x <= alpha]
                right = [x for x in pos if x > alpha]
                p, q, r = alr.median(left, alpha, reading), alr.median(right, alpha, reading), min(right)
                predicted = p + q + 1 > 2 * r
                actual = brute(pos, alpha, reading)
                viol += actual
                if predicted == actual:
                    agree += 1
                else:
                    disagree += 1
                    print('DISAGREE', reading, m, pos, alpha, 'p q r', p, q, r, 'brute', actual)
    print(f'reading {reading}: position/alpha pairs {agree + disagree}, agree {agree}, disagree {disagree}, '
          f'pairs with a violation {viol}')
