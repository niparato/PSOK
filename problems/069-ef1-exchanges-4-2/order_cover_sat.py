"""Cover search for order_cover.cpp --dump: pick exactly one maximal mask per agent so that every allocation within k
exchanges is covered (some agent is not EF1 there). SAT gives a bad instance (utilities 2^rank of the chosen orders,
printed as JSON for witness_check.py); UNSAT proves that no bad instance exists (see order_cover.cpp for why orders
suffice when s <= 2). The masks come from a full enumeration of orders, so this is independent of an order-variable
SAT encoding.
usage: py -3.12 order_cover_sat.py <dump file> [<instance.json to write>]"""
import json
import sys

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Cadical153

lines = open(sys.argv[1], encoding='ascii').read().splitlines()
n, s, k, ball = map(int, lines[0].split())
pool = IDPool()
agents = [[] for _ in range(n)]  # per agent: (variable, mask as int, order)
for line in lines[1:]:
    head, order = line.split('|')
    parts = head.split()
    agent, words = int(parts[0]), [int(w) for w in parts[1:]]
    mask = sum(w << (64 * i) for i, w in enumerate(words))
    agents[agent].append((pool.id(('m', agent, len(agents[agent]))), mask, list(map(int, order.split()))))
solver = Cadical153()
for options in agents:
    lits = [v for v, _, _ in options]
    solver.add_clause(lits)
    for clause in CardEnc.atmost(lits, bound=1, vpool=pool, encoding=EncType.seqcounter).clauses:
        solver.add_clause(clause)
for b in range(ball):
    clause = [v for options in agents for v, mask, _ in options if mask >> b & 1]
    if not clause:
        print((n, s, k), 'allocation', b, 'is EF1 for every order of every agent: no bad instance')
        raise SystemExit(0)
    solver.add_clause(clause)
if not solver.solve():
    print((n, s, k), f'allocations {ball}, masks per agent {[len(a) for a in agents]}: UNSAT, no bad instance')
    raise SystemExit(0)
model = set(v for v in solver.get_model() if v > 0)
utilities = []
for options in agents:
    order = next(o for v, _, o in options if v in model)
    u = [0] * (n * s)
    for rank, g in enumerate(order):
        u[g] = 2 ** rank
    utilities.append(u)
instance = {'n': n, 's': s, 'k': k, 'utilities': utilities,
            'allocation': [list(range(i * s, i * s + s)) for i in range(n)]}
print((n, s, k), f'allocations {ball}: SAT, bad instance', json.dumps(instance))
if len(sys.argv) > 2:
    json.dump(instance, open(sys.argv[2], 'w', encoding='utf-8'))
