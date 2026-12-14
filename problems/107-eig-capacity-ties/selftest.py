from fractions import Fraction as F
from eig import eig, innerchoice, feasible, costs, sc_mc, optimum

for x, c, expected in [((0,0,1,1,2),(3,2),(2,3)), ((0,0,0,1,1,1,2,2),(5,4),(3,5))]:
    for reading in ('agents','positions'):
        r = eig(x,c,reading)
        assert r[0] == (0,1) and r[1] == c
        assert tuple(r[2].count(j) for j in (0,1)) == expected
        assert not feasible(r)
        assert feasible(eig(x,c,'index'))
    assert costs(x,r) == costs(x,eig(x,c,'index'))
    if len(x) % 2:
        assert innerchoice(x,c) == eig(x,c,'index')
        assert innerchoice(x,c)[1] == (2,3)
assert optimum((0,0,1,1,2),(3,2)) == (F(1), F(1,2))
assert optimum((0,2),(1,1)) == (0,0)
assert optimum((0,1,2),(2,1)) == (1,F(1,2))
r = eig((1,1,1),(2,1),'index')
assert feasible(r) and sc_mc((1,1,1),r) == (0,0)
assert feasible(eig((0,1,2,3),(2,2),'index'))
assert innerchoice((0,1,2),(2,1))[1] == (2,1)
# Four agents fit when midpoint agents go left, but not when both are sent right.
r = eig((0,1,1,2),(3,2),'agents')
assert r[0] == (0,2) and r[1] == (3,2) and feasible(r)
ties = [i for i,t in enumerate((0,1,1,2)) if abs(t-r[0][0]) == abs(t-r[0][1])]
assert ties == [1,2] and not feasible((r[0], r[1], tuple(1 if i in ties else j for i,j in enumerate(r[2]))))
print('ok')
