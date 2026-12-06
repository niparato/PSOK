"""Exact coefficient and constant checks for PROOF.md. No external packages."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import comb, factorial, gcd


def require(test, label):
    if not test:
        raise ArithmeticError(label)


def sign(x):
    return (x > 0) - (x < 0)


def four_or_fewer():
    tested = 0
    for m in range(1, 5):
        for die in combinations_with_replacement(range(-8, 9), m):
            if sum(die) or sum(map(sign, die)) <= 0:
                continue
            t = [sum(sign(sum(w)) for w in product(die, repeat=n))
                 for n in (1, 2, 3)]
            if m == 3:
                require(t[:2] == [1, -1], (die, t))
            elif 0 not in die:
                require(m == 4 and t[:2] == [2, 2] and t[2] <= -4, (die, t))
            else:
                require(m == 4 and die.count(0) == 1, die)
            tested += 1
    print('Small balanced initially winning dice brute-forced:', tested)


def constants(n):
    require(2 < F(6, 5)**4 and 2 < F(97, 90)**10, 'Chernoff constants')
    require(F(19) < F(9, 2)**2 and 3*(n//10)+1 >= 16**2, 'tail cutoffs')
    require(64*(n+1)**4*(3*n+4)*F(97, 100)**n < 1, 'tail base')
    require(F(n+2, n+1)**4*F(3*n+7, 3*n+4)*F(97, 100) < 1, 'tail ratio')
    p = lambda u: 13-20*u-8*u**2+16*u**3
    require(max(p(u) for u in [-1, F(-1, 2), F(5, 6), 1]) == 19, 'Fourier bound')
    for r, (i, j) in enumerate([(0, 0), (-1, 1), (1, 0), (0, 1), (2, 0)]):
        require(2*i+3*j == r, 'central tuple')
    require(3*8**12-3*8**6+1 > 27*8**6, 'third moment bound')


def planar_checks():
    steps = ((1, F(-1, 2)), (-1, F(-1, 2)), (0, 1), (0, 0))
    for i, j, moment in [(1, 0, 0), (0, 1, 0), (1, 1, 0), (2, 0, F(1, 2)),
                         (0, 2, F(3, 8)), (3, 0, 0), (2, 1, F(-1, 4)),
                         (1, 2, 0), (0, 3, F(3, 16))]:
        require(sum(x**i*y**j for x, y in steps) == 4*moment, 'step moments')
    # Coefficients of j^2 v / n^2, v^3 / n^2, and v/n after differentiating g.
    A, B = 2, F(8, 3)  # inverse variances
    mix, vert = F(-3, 4), F(3, 16)
    require((mix*A*A*B/3, vert*B**3/3, -(mix*A*B+3*vert*B**2)/3)
            == (F(-8, 3), F(32, 27), 0), 'odd polynomial')
    require(6*(16+60*32**6) < 10**12 and
            10**12+12*4096**3+2*(16+32**3)*256 < 10**13, 'integrated errors')
    require(4*factorial(16)*2**16 < 10**19 and F(32, 27*8*3**6) > F(1, 10000)
            and F(9*10**13, 10**24)+F(10**19, 10**64) < F(1, 10000), 'box bounds')
    # Work with doubled V. For each n, changing the slope can only change a
    # sign at a site threshold. Test every threshold and every open interval.
    mass = Counter({(0, 0): 1})
    for n in range(1, 21):
        new = Counter()
        for (j, v), count in mass.items():
            for dj, dv in ((1, -1), (-1, -1), (0, 2), (0, 0)):
                new[j+dj, v+dv] += count
        mass = new
        cuts = sorted({F(3)} | {F(abs(v), abs(j)) for j, v in mass if j and abs(v) >= 3*abs(j)})
        slopes = cuts + [(a+b)/2 for a, b in zip(cuts, cuts[1:])] + [cuts[-1]+1]
        paired_sites = {(j,v) if v > 0 else (-j,-v) for j,v in mass if v}
        for slope in slopes:  # slope = 2r+1
            a, b = slope.numerator, slope.denominator
            margin = sum(sign(a*j+b*v)*count for (j, v), count in mass.items())
            twice_paired = sum((sign(b*v+a*j)+sign(b*v-a*j)) * (mass[j,v]-mass[-j,-v])
                               for j,v in paired_sites)
            require(twice_paired == 2*margin and margin > 0, ('planar', n, slope))
    print('Planar moments, odd polynomial, constants, and all slope cells through 20 rolls: OK')


def finite(limit):
    # t[r]: signed count for the vertical-only walk (1,1,-2).
    t = []
    z = []  # balanced refinements among vertical ties
    for r in range(limit+1):
        c = r//3
        if r % 3 == 0:
            z.append(comb(r, c)*comb(2*c, c))
        else:
            z.append(0)
        # mass at l negative draws is binom(r,l)*2**(r-l).
        w = 1 << r
        pos = 0
        for l in range((r+2)//3):  # 3*l < r
            pos += w
            w = w*(r-l)//(2*(l+1))
        tie = w if r % 3 == 0 else 0
        t.append(2*pos+tie-3**r)

    first = []
    for n in range(1, limit+1):
        margin = 0
        w = 1
        for a in range(n//2+1):
            r = n-2*a
            margin += w*(t[r]+sign(a-r//3)*z[r])
            w = w*r*(r-1)//((a+1)**2)
        require(margin > 0, ('nonpositive lexicographic margin', n, margin))
        if n <= 7:
            M = 64
            die = (M**6, 1-M**6, M*M+M, M*M-M, -2*M*M-1)
            direct = sum(sign(sum(word)) for word in product(die, repeat=n))
            require(margin == direct, (n, margin, direct))
            counts = Counter(die)
            require(sum(counts.elements()) == 0 and sum(v**3 for v in die) > 0
                    and gcd(*(v-die[0] for v in die)) == 1, die)
            first.append(margin)
    print(f'Five-face lexicographic margins strictly positive for n=1..{limit}.')
    print('First margins, also by labeled-word enumeration:', first)


if __name__ == '__main__':
    four_or_fewer()
    constants(2000)
    planar_checks()
    finite(1999)
    print('Exact tail inequalities verified from n=2000 onward by base and ratio. OK')
