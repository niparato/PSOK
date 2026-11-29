"""Is Unbounded Expectiminimax with completion (arXiv 2611.24486v1, Algorithm 1) complete?

Read A on revisits as the unresolved actions (section 3.1). Compare the two
resolution tests of Algorithm 1, stopping at the first resolved root rather than a time limit:
  fix=False  backup_value as printed: chance states use the second player's rule
             r = (min_a c_{s,a} = -1) OR min_a r_{s,a}
  fix=True   chance states use only  r = min_a r_{s,a}  (resolved iff every outcome is)

  python3 uem.py           counterexample + random finite games, prints a table
"""
from fractions import Fraction
from math import lcm
import random
import sys

MAX, MIN, CHANCE, TERM = "max", "min", "chance", "term"


class Game:
    """Explicit finite acyclic game graph. Terminal values are in {-1, 0, 1}, so
    'resolved winning with probability 1' (c=1) is the same as value 1."""

    def __init__(self):
        self.kind, self.kids, self.prob, self.val, self.h = [], [], [], [], []

    def add(self, kind, val=0.0, h=0.0):
        self.kind.append(kind); self.kids.append([]); self.prob.append([])
        self.val.append(Fraction(val)); self.h.append(Fraction(h))
        return len(self.kind) - 1

    def link(self, s, t, p=1.0):
        self.kids[s].append(t); self.prob[s].append(Fraction(p))

    def exact(self, s, memo=None):
        memo = {} if memo is None else memo
        if s in memo:
            return memo[s]
        k = self.kind[s]
        if k == TERM:
            v = self.val[s]
        else:
            vs = [self.exact(t, memo) for t in self.kids[s]]
            v = max(vs) if k == MAX else min(vs) if k == MIN else sum(p * x for p, x in zip(self.prob[s], vs))
        memo[s] = v
        return v


def trunc(x):
    return int(x)  # toward zero, like trunc() in the paper


class UEM:
    def __init__(self, g, fix, rng):
        self.g, self.fix, self.rng = g, fix, rng
        self.S = set()
        self.c, self.v, self.r, self.n = {}, {}, {}, {}

    def bt(self, s):  # completion value of a terminal state
        return 1 if self.g.val[s] > 0 else -1 if self.g.val[s] < 0 else 0

    def iteration(self, s):
        g = self.g
        if g.kind[s] == TERM:
            self.S.add(s)
            return self.bt(s), g.val[s], 1
        if s not in self.S:
            self.S.add(s)
            for i, t in enumerate(g.kids[s]):
                if g.kind[t] == TERM:
                    self.c[s, i], self.v[s, i], self.r[s, i] = self.bt(t), g.val[t], 1
                else:
                    self.c[s, i], self.v[s, i], self.r[s, i] = 0, g.h[t], 0
                self.n[s, i] = 1
        else:
            A = [i for i in range(len(g.kids[s])) if self.r[s, i] == 0]
            if A:
                i = self.best_action(s, A)
                self.c[s, i], self.v[s, i], self.r[s, i] = self.iteration(g.kids[s][i])
                self.n[s, i] += 1
        return self.backup_value(s)

    def best_action(self, s, A):
        k = self.g.kind[s]
        if k == MAX:
            return max(A, key=lambda i: (self.c[s, i], self.v[s, i], self.n[s, i]))
        if k == MIN:
            return min(A, key=lambda i: (self.c[s, i], self.v[s, i], -self.n[s, i]))
        w = [self.g.prob[s][i] for i in A]
        # Draw proportionally even if some rational weights underflow a float.
        unit = lcm(*(p.denominator for p in w))
        weights = [p.numerator * (unit // p.denominator) for p in w]
        draw = self.rng.randrange(sum(weights))
        for i, weight in zip(A, weights):
            if draw < weight:
                return i
            draw -= weight
        raise AssertionError('invalid chance distribution')

    def safe_action(self, s):
        A = range(len(self.g.kids[s]))
        if self.g.kind[s] == MAX:
            return max(A, key=lambda i: (self.c[s, i], self.n[s, i], self.v[s, i]))
        return min(A, key=lambda i: (self.c[s, i], -self.n[s, i], self.v[s, i]))

    def backup_value(self, s):
        g, k = self.g, self.g.kind[s]
        I = range(len(g.kids[s]))
        allr = min(self.r[s, i] for i in I)
        if k == MAX:
            r = int(max(self.c[s, i] for i in I) == 1 or allr)
        elif k == CHANCE and self.fix:
            r = allr
        else:  # second player, and (as printed) chance states too
            r = int(min(self.c[s, i] for i in I) == -1 or allr)
        if k == MAX:
            return max((self.c[s, i], self.v[s, i], r) for i in I)
        if k == MIN:
            return min((self.c[s, i], self.v[s, i], r) for i in I)
        C = trunc(sum(self.c[s, i] * g.prob[s][i] for i in I))
        V = sum(self.v[s, i] * g.prob[s][i] for i in I)
        return C, V, r

    def search(self, root, iters):
        for it in range(1, iters + 1):
            _, _, r = self.iteration(root)
            if r:
                return it
        return None


def counterexample(k=3):
    """Root MAX: a1 -> chance {x: 1/4 terminal loss, y: 3/4 MAX state whose only move wins};
    a2 -> a chain of k MAX states ending in a draw. True values: a1 = 1/2, a2 = 0."""
    g = Game()
    root = g.add(MAX)
    c = g.add(CHANCE, h=Fraction(-9, 10))
    x = g.add(TERM, val=-1)
    y = g.add(MAX, h=-1.0)  # the evaluation badly underestimates y
    win = g.add(TERM, val=1)
    g.link(root, c); g.link(c, x, 0.25); g.link(c, y, 0.75); g.link(y, win)
    prev = root
    for _ in range(k):
        m = g.add(MAX, h=0.0)
        g.link(prev, m)
        prev = m
    g.link(prev, g.add(TERM, val=0))
    return g, root


def random_game(rng, depth, kids=(2, 3)):
    g = Game()

    def build(d, kind):
        if d == 0 or (d < depth and rng.random() < 0.15):
            return g.add(TERM, val=rng.choice([-1, 0, 1]))
        s = g.add(kind, h=rng.uniform(-1, 1))
        nxt = {MAX: CHANCE, CHANCE: MIN, MIN: CHANCE}[kind] if kind != CHANCE else rng.choice([MAX, MIN])
        n = rng.randint(*kids)
        ps = [Fraction(rng.random() + 0.05) for _ in range(n)]
        for p in ps:
            g.link(s, build(d - 1, nxt), p / sum(ps) if kind == CHANCE else 1.0)
        return s

    root = build(depth, MAX)
    if g.kind[root] == TERM or len(g.kids[root]) < 2:
        return random_game(rng, depth, kids)
    return g, root


def decide(g, root, fix, seed, iters):
    u = UEM(g, fix, random.Random(seed))
    it = u.search(root, iters)
    allA = list(range(len(g.kids[root])))
    best = g.kids[root][u.best_action(root, allA)]
    # Safe decision ranks by visit count after c, so a solved fractional value
    # (c=0, v=0.5) loses to a more-visited draw. Once resolved use best_action:
    # early resolution can leave unresolved estimates, so c must come first.
    safe = g.kids[root][u.safe_action(root)]
    safe2 = best if it is not None else safe
    return it, g.exact(best), g.exact(safe), g.exact(safe2)


def main():
    # Regression: A rounds to a certain win in binary64, but B is better.
    q = Fraction(1, 2**54)
    test = Game()
    root = test.add(MAX)
    a, b = test.add(CHANCE, h=0.75), test.add(MAX)
    test.link(root, a); test.link(root, b)
    for p, v in [(Fraction(1, 2), 1), (Fraction(1, 2) - q, 1), (q, 0)]:
        test.link(a, test.add(TERM, val=v), p)
    test.link(b, test.add(TERM, val=1))
    assert test.exact(a) == 1 - q
    u = UEM(test, True, random.Random(0))
    assert u.search(root, 10) is not None
    assert (u.c[root, 0], u.v[root, 0], u.r[root, 0]) == (0, 1 - q, 1)
    assert test.exact(test.kids[root][u.best_action(root, range(2))]) == 1

    g, root = counterexample()
    star = g.exact(root)
    print(f"counterexample: true root value {float(star):+.3f} (a1 = +0.5, a2 = 0)")
    for fix in (False, True):
        it, vb, vs, vs2 = decide(g, root, fix, 0, 10_000)
        print(f"  fix={fix!s:5}  root resolved after {it} iterations; plays value: "
              f"best_action {float(vb):+.3f}, safe_action {float(vs):+.3f}, safe_action(best once resolved) {float(vs2):+.3f}")

    rng = random.Random(1)
    games = [random_game(rng, depth=6) for _ in range(2000)]
    print("\nrandom finite trees (2000, depth 6, terminal values in {-1,0,1}, random evaluations):")
    print("  suboptimal moves after the search stops (root resolved), out of 2000")
    for fix in (False, True):
        wrong = [0, 0, 0]
        unresolved = 0
        for j, (g, root) in enumerate(games):
            it, *vals = decide(g, root, fix, j, 200_000)
            star = g.exact(root)
            unresolved += it is None
            for m, v in enumerate(vals):
                wrong[m] += v < star
        print(f"  fix={fix!s:5}  never resolved {unresolved}   best_action {wrong[0]:4}   "
              f"safe_action {wrong[1]:4}   safe_action(best once resolved) {wrong[2]:4}")


if __name__ == "__main__":
    sys.exit(main())
