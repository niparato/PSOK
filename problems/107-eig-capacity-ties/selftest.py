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
print('ok')
