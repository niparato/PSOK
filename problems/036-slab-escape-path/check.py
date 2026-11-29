"""Verify the constants in the width-one slab bound from the displayed formulas."""
from flint import arb, ctx, fmpq
ctx.prec = 216  # all inexact operations enclose their exact real results


def q(a, b=1):
    return arb(fmpq(a, b))


alpha = (q(17,64).asin()) / 3
u = q(1,6) + q(4,3)*alpha.sin()
cosine = (1-u*u).sqrt()
v = 1/(2*cosine)
c = arb.pi() - 2*(u/cosine).atan() - 4*v.atan() + 2*u/cosine + 2*v
assert arb('2.2782916') < c < arb('2.2782917')
S, slope, Q = q(21,50), q(42,25), q(103,200)
p = (1-S*S).sqrt()*slope


def support(weight):
    return sum((1+(slope+sign*weight/S)**2).sqrt() for sign in (-1,1))/2


step = Q/64
H = [support(i*step) for i in range(65)]
slopes = [(b-a)/step for a,b in zip(H,H[1:])]
assert all(0 < t < q(5,8) for t in slopes)
assert all(a < b for a,b in zip(slopes,slopes[1:]))
def lower_perimeter(t):
    return 2+t*t+t**4/12+t**6/40+5*t**8/448

numerator = c + 3*p + step*sum(map(lower_perimeter,slopes))
bound = numerator/H[-1]
assert bound > arb('3.8031044')
assert numerator/(H[-1]+q(1,10**6)) > arb('3.8031')
single = (H[-1]-H[0])/Q
assert (c+3*p+Q*(2+single**2))/H[-1] > arb('3.7939')
previous_bound = (9+c*c).sqrt()
assert arb('3.7670429787') < previous_bound < arb('3.7670429788')
relaxation = 13*c/12+3/c
assert bound-relaxation > arb('0.0181790')
assert bound > arb(14).sqrt() and bound > (arb.pi()**2+2).sqrt()
print('c',c,'\nfirst/last secant',slopes[0],slopes[-1], '\n64 terms, certified lower-bound expression', bound)

# Numeric inequalities for the all-normals companion lemma in the written proof.
A = relaxation**2
K = A-13
root13 = arb(13).sqrt()
lo, hi = q(8,5), q(321,25)
assert 1 < K < q(4,3) < lo
assert all(x*x/(x-K) < A for x in (lo,hi))
universal = (13*K/A).sqrt()
assert (13-lo+lo*K/(lo+K)).sqrt()+universal > 2*c
assert (5/root13+q(12,13)*q(2,5))**2 < hi
B = (13*K).sqrt()/A
for s in (q(0),q(2,5)):
    assert B*(relaxation+s) + (A-(5/root13+12*s/13)**2).sqrt() > 2*c
t0=(36-5*c*c)/72
assert 0 < t0 < 1 and c*c>3
# Polynomial identity A minus the planar quadrature's RHS =
# (36/c^2)*(t - t0)^2. Check its coefficients over Q(c) via sympy.
from sympy import symbols, cancel
x,t = symbols('x t')
assert cancel((13*x/12+3/x)**2-(x*x+9-5*t+36*t*(1-t)/x**2)
              -36/x**2*(t-(36-5*x*x)/72)**2)==0
print('one-interval bound, smoothing, relaxation gap and all-normals lemma constants: passed')
print('Ghomi lower bound', previous_bound)
