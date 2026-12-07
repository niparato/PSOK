"""Exact mechanisms for sorted reports; facility indices are left then right."""
from fractions import Fraction
from itertools import product


def output(x, capacities, y, caps):
    x = tuple(map(Fraction, x))
    y = tuple(map(Fraction, y))
    if y[0] == y[1]:
        # All agents are indifferent. Fill the left facility first.
        assignment = tuple(0 if i < caps[0] else 1 for i in range(len(x)))
    else:
        assignment = tuple(0 if abs(t-y[0]) <= abs(t-y[1]) else 1 for t in x)
    return y, tuple(caps), assignment


def eig(x, capacities, reading='agents'):
    x = tuple(map(Fraction, x))
    n = len(x)
    big, small = max(capacities), min(capacities)
    y1, y2 = x[n-big-1], x[big]
    z = (y1+y2)/2
    if reading == 'index':
        a = sum(t <= z for t in x[n-big-1:])
        b = sum(t > z for t in x[:big+1])
    elif reading in ('agents', 'positions'):
        left = [t for t in x if y1 <= t <= z]
        right = [t for t in x if z < t <= y2]
        if reading == 'positions':
            left, right = set(left), set(right)
        a, b = len(left), len(right)
    else:
        raise ValueError(reading)
    return output(x, capacities, (y1,y2), (big,small) if a >= b else (small,big))


def innerchoice(x, capacities):
    x = tuple(map(Fraction, x))
    n = len(x)
    k = n//2
    assert n % 2 and sorted(capacities) == [k,k+1]
    y = (x[k-1], x[k+1])
    d1, d2 = x[k]-x[k-1], x[k+1]-x[k]
    caps = (k+1,k) if d1 <= d2 else (k,k+1)
    return output(x, capacities, y, caps)


def feasible(result):
    _, caps, assignment = result
    return all(assignment.count(j) <= caps[j] for j in (0,1))


def costs(x, result):
    y, _, assignment = result
    return tuple(abs(Fraction(t)-y[j]) for t,j in zip(x,assignment))


def sc_mc(x, result):
    c = costs(x,result)
    return sum(c, Fraction(0)), max(c, default=Fraction(0))


def optimum(x, capacities):
    """Brute force all assignments; optimize SC and MC independently per group."""
    x = tuple(map(Fraction,x))
    best_sc = best_mc = None
    for a in product((0,1), repeat=len(x)):
        if any(a.count(j) > capacities[j] for j in (0,1)):
            continue
        groups = [sorted(x[i] for i in range(len(x)) if a[i] == j) for j in (0,1)]
        sc = sum((sum((abs(t-g[len(g)//2]) for t in g), Fraction(0)) for g in groups if g), Fraction(0))
        mc = max(((g[-1]-g[0])/2 for g in groups if g), default=Fraction(0))
        best_sc = sc if best_sc is None else min(best_sc, sc)
        best_mc = mc if best_mc is None else min(best_mc, mc)
    if best_sc is None:
        raise ValueError('insufficient capacity')
    return best_sc, best_mc
