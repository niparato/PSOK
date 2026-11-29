"""Exact check of the exchange example in Section 1, using unnormalised masses."""
from fractions import Fraction

P, Q, H, K = range(4)
people = range(4)

# The last four equal-length intervals. Each row is one person's valuation.
last = ((26, 23, 24, 27), (8, 5, 4, 3), (3, 4, 8, 5), (1, 1, 1, 1))
residue = [sum(row) for row in last]
rounds = []
for r in range(4, 0, -1):
    h = residue[H] + 4
    k = 4 * 8 ** (4-r)
    # Columns are the assigned suffix M, then the three whole quarters Y,Z,D.
    parcels = ((100, 1, 89, 95) if r == 1 else (10, 9, 2, 3),
               (5, 5, 4, 3), (1, h-1, h, h-2), (k, 2*k, 2*k, 2*k))
    whole = [[row[0]+rest, *row[1:]] for row, rest in zip(parcels, residue)]
    orders = [sorted(people, key=lambda j: -row[j]) for row in whole]
    assert orders[H] == [2, 1, 3, 0]
    assert orders[P][:2] == [0, 3 if r == 1 else 1] and orders[Q][:2] == [0, 1]
    # Q's mark leaves M. P leaves a smaller suffix. H's top choice is uncontested.
    assert parcels[Q][0] == parcels[Q][1] and parcels[P][0] > parcels[P][orders[P][1]]
    assert len(set(whole[K])) == 1
    rounds.append((parcels, residue))
    residue = [sum(row) for row in whole]
rounds.reverse()
assert residue == [457, 88, 5970, 4*8**4]

def dominations(assigned, rest):
    return {(i, j) for i in people for j in people
            if i != j and assigned[i][i] >= assigned[i][j]+rest[i]}

assigned = [[0]*4 for i in people]
for r, (parcels, rest) in enumerate(rounds, 1):
    for i in people:
        assigned[i] = [x+y for x,y in zip(assigned[i],parcels[i])]
    dom = dominations(assigned, rest)
    assert dom == ({(H,P), (K,P)} if r < 4 else {(H,P), (K,P), (P,Q)})
    assert all(row[i] >= max(row) for i,row in enumerate(assigned))

def gains(i, rivals):
    return [parcels[i][i]-max(parcels[i][j] for j in rivals) for parcels,_ in rounds]

for i, expected in zip((P,Q,H), ((5,7,7,7),(0,0,0,0),(1,1,1,1))):
    g = gains(i, [j for j in people if j != i and (i,j) not in dom])
    assert tuple(g) == expected and g[0] <= sum(g[1:])

# Old selection rule permits the first round. After giving M to Q, H takes
# Z, P takes D, and the cutter gets Y; replace only this round's entries.
first = rounds[0][0]
for i in people:
    reassigned = [first[i][j] for j in (3,0,2,1)]
    assigned[i] = [x-old+new for x,old,new in zip(assigned[i],first[i],reassigned)]
assert assigned[P][P]-assigned[P][Q] == -2
assert dominations(assigned, rounds[-1][1]) == {(H,P), (H,Q), (K,P), (K,Q), (P,K)}

final_choices = (3,0,2,1)
assert all(last[i][final_choices[i]] == max(last[i]) for i in (P,Q,H))
final_p = [x+last[P][j] for x,j in zip(assigned[P],final_choices)]
gap = Fraction(final_p[Q]-final_p[P],residue[P])
assert final_p == [152,153,119,33] and gap == Fraction(1,457)
assert gains(P, [Q,H,K]) == [5,1,1,1]
print("First round allowed by old exchange rule; final values for P:", final_p, "/", residue[P])
print("Envy of P toward Q:",gap)
print("New all-opponent gains for P: [5, 1, 1, 1]; first round excluded.")
