"""面積1の円板。17点の包含・最小面積・最小包含円を分数で確かめます。"""
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path

here = Path(__file__).resolve().parent
data = json.loads((here / "results" / "points.json").read_text())
points = [tuple(F(v * data["scale"] + u) for v, u in zip(base, delta))
          for base, delta in zip(data["base"], data["delta"], strict=True)]
points[5] = tuple(v + F(u) for v, u in zip(points[5], data["point6_extra"], strict=True))
assert len(set(points)) == len(points) == 17


def det(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(b[1]-a[1])


def squared(x, y):
    return x*x+y*y


def atan_inverse(k):
    # Two adjacent partial sums on opposite sides, including the entire series tail.
    partial = sum((F((-1)**i, (2*i+1)*k**(2*i+1)) for i in range(40)), F(0))
    return partial, partial + F(1, 81*k**81)


a, b = atan_inverse(5)
c, d = atan_inverse(239)
pi_low, pi_high = 16*a-4*d, 16*b-4*c
triples = {t: abs(det(*(points[i] for i in t)))/2 for t in combinations(range(17),3)}
assert len(triples) == 680
area = min(triples.values())
attainers = [tuple(i+1 for i in t) for t, value in triples.items() if value == area]
assert attainers == [(6, 11, 14), (10, 14, 16)]
denominator = data["denominator"]
max_norm = max(squared(*p) for p in points)
assert pi_high * max_norm < denominator**2
result = area / denominator**2
assert result == F(133494688637863675180343100858087,7853981633974485512913674423914225)
assert result > F("0.01699707165858357")

# Reconstruct the circumcenter by solving the two equal-distance equations.
p, q, r = [points[i-1] for i in (3,13,15)]
u, v = q[0]-p[0], q[1]-p[1]
w, z = r[0]-p[0], r[1]-p[1]
k, m = (squared(*q)-squared(*p))/2, (squared(*r)-squared(*p))/2
D = u*z-v*w
center = ((k*z-m*v)/D,(m*u-k*w)/D)
distances = [squared(x-center[0],y-center[1]) for x,y in points]
radius2 = max(distances)
assert [i+1 for i,x in enumerate(distances) if x==radius2] == [3,13,15]
assert all(det(*t, center)*D > 0 for t in [(p,q),(q,r),(r,p)])
K = 10000000000000002563128412203858106
assert K-1 < radius2 < K and area/(pi_high*K) > result
assert F("0.016997071658583579724101947276078076") < area/(pi_high*radius2)
assert area/(pi_low*radius2) < F("0.016997071658583579724101947276078077")
print(f"PASS; inside=17/17, triangles={len(triples)}, minimum={result}, attained={attainers}")
print(f"minimum enclosing circle: support=3,13,15, center={center}, squared radius={radius2}")
print("0.016997071658583579724101947276078076 < scaled minimum < 0.016997071658583579724101947276078077")
