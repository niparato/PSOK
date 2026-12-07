"""Independent direct check of the printed rule on the documented examples."""
from fractions import Fraction

for x, caps in [((0,0,1,1,2),(3,2)), ((0,0,0,1,1,1,2,2),(5,4)), ((0,0,0,1,1,2,2),(4,3))]:
    n = len(x)
    big, small = max(caps), min(caps)
    left, right = x[n-big-1], x[big]
    midpoint = Fraction(left + right, 2)
    a = sum(left <= v <= midpoint for v in x)
    b = sum(midpoint < v <= right for v in x)
    lc, rc = (big, small) if a >= b else (small, big)
    loads = (sum(v <= midpoint for v in x), sum(v > midpoint for v in x))
    assert left < right and (loads[0] > lc or loads[1] > rc)
    print('n=', n, 'positions=', (left,right), 'counts=', (a,b), 'capacities=', (lc,rc), 'loads=', loads)
print('All three printed-rule assignments exceed capacity.')
