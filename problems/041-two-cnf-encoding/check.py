"""Finite exact checks for PROOF.md; no external packages."""
from fractions import Fraction as F
from itertools import combinations, product
from math import comb


def require(ok):
    if not ok:
        raise AssertionError('finite proof check failed')


def bit(x, i):
    return (x >> i) & 1


def normalization():
    # A clause is specified by its unique forbidden bit pair on its support.
    clauses = [(i, j, a, b) for i, j in combinations(range(3), 2)
               for a, b in product(range(2), repeat=2)]
    for mask in range(1 << len(clauses)):
        f = [c for k, c in enumerate(clauses) if bit(mask, k)]
        models = [x for x in range(8) if all((bit(x, i), bit(x, j)) != (a, b)
                                              for i, j, a, b in f)]
        if not models:
            require(not satisfiable(list(product((1, -1), (2, -2))), set()))
            continue
        pivot = models[0]
        sets = [frozenset(x for x in models if bit(x ^ pivot, i)) for i in range(3)]
        reps = sorted({v for v in sets if v}, key=lambda v: (len(v), sets.index(v)))
        constraints = []
        for u, v in combinations(reps, 2):
            require(v - u and pivot not in u | v)
            if not u - v:
                constraints.append((sets.index(u), sets.index(v), 1))
            elif not u & v:
                constraints.append((sets.index(u), sets.index(v), 0))
        for x in range(8):
            y = x ^ pivot
            restored = all(bit(y, i) == (bit(y, sets.index(v)) if v else 0)
                           for i, v in enumerate(sets))
            encoded = restored and all(not bit(y, i) or bit(y, j) == b
                                       for i, j, b in constraints)
            require(encoded == (x in models))
    return 1 << len(clauses)


def closed_triangles():
    triples = set()
    # Use all ternary relations containing 000, not a syntactic inference rule.
    for mask in range(1, 256, 2):
        rows = [x for x in range(8) if bit(mask, x)]
        colors = []
        for i, j in combinations(range(3), 2):
            pairs = {(bit(x, i), bit(x, j)) for x in rows}
            if (0, 1) not in pairs or not any(a for a, _ in pairs):
                break
            colors.append(0 if len(pairs) == 4 else (1 if (1, 1) in pairs else 2))
        else:
            triples.add(tuple(colors))
    palettes = [tuple(c for c in range(3) if bit(mask, c)) for mask in range(1, 8)]
    for a, b, c in product(palettes, repeat=3):  # ij,ik,jk
        if all(x in triples for x in product(a, b, c)):
            if len(a) == len(b) == 3:
                require(c == (0,))
            if len(b) == len(c) == 3:
                require(a == (2,))
            require(not len(a) == len(c) == 3)
    return len(triples)


def graphs():
    count = 0
    for n in range(1, 7):
        pairs = list(combinations(range(n), 2))
        for mask in range(1 << len(pairs)):
            adj = [0] * n
            for k, (u, v) in enumerate(pairs):
                if bit(mask, k):
                    adj[u] |= 1 << v
                    adj[v] |= 1 << u
            common = sum(bool(adj[u] & adj[v]) for u, v in pairs)
            require(2 * common >= 2 * mask.bit_count() - n)
            count += 1
    return count


def gadget(words, cols, unrestricted):
    # Rows 1..3 in one group. Signed integers are DIMACS literals.
    base = max(3, *cols)
    top = base
    clauses = []

    def fresh():
        nonlocal top
        top += 1
        return top

    def link(u, v):
        require(abs(u) != abs(v))
        clauses.append((-u, v))

    pair_node = {}
    for i, j in combinations(range(1, 4), 2):
        z = fresh()
        pair_node[i, j] = z
        link(i, z)
        link(j, z)

    nodes = {}

    def word_node(start, w):
        key = start, w
        if key not in nodes:
            nodes[key] = z = fresh()
            for c, v in zip(w, cols[start:]):
                if c:
                    link(z, v if c == 1 else -v)
        return nodes[key]

    groups = {}
    for i, w in enumerate(words, 1):
        if unrestricted or w.count(2) <= 1:  # small illustrative cutoff
            groups.setdefault(w, []).append(i)
        else:
            for k, c in enumerate(w):
                link(i, word_node(k, (c,)))
    prev = len(clauses)
    for w, rows in groups.items():
        z = word_node(0, w)
        while len(rows) >= 2:
            j, i = rows.pop(), rows.pop()
            link(pair_node[i, j], z)
        for i in rows:
            link(i, z)
    require(len(clauses) - prev <= 2 * len(groups) + (3 + len(groups)) // 2)
    return base, clauses


def satisfiable(clauses, true):
    # Propositional DPLL on the actual clauses, independent of node semantics.
    while True:
        rest = []
        units = set()
        for c in clauses:
            if true.intersection(c):
                continue
            left = tuple(l for l in c if -l not in true)
            if not left:
                return False
            if len(left) == 1:
                units.add(left[0])
            rest.append(left)
        if not rest:
            return True
        if any(-l in units for l in units):
            return False
        if not units:
            l = rest[0][0]
            return satisfiable(rest, true | {l}) or satisfiable(rest, true | {-l})
        true = true | units
        clauses = rest


def dictionaries():
    count = 0
    for words in product(product(range(3), repeat=2), repeat=3):
        for cols, unrestricted in product(((4, 5), (1, 2)), (False, True)):
            base, clauses = gadget(words, cols, unrestricted)
            for x in range(1 << base):
                true = {v if bit(x, v-1) else -v for v in range(1, base+1)}
                wanted = all(i not in true or not c or (v in true) == (c == 1)
                             for i, w in enumerate(words, 1) for v, c in zip(cols, w))
                require(satisfiable(clauses, true) == wanted)
            count += 1
    return count


def constants():
    for s in range(4, 13):
        t = 2**s
        alpha, delta = F(s+8, t), F(1, t**3)
        eps = delta / 4
        require(alpha <= 1 and delta-eps > eps and 3*delta < 1)
        require((1 + F(3, t))**(t//8) <= F(8, 5) < 2)
        # Raise fractional-exponent inequalities to integer powers.
        for r in (1, 2, 8, t, t+1):
            for a in (1, 2, 3):
                actual = sum(comb(r, j)*(3-a)**j*a**(r-j) for j in range(r//t+1))
                upper = sum(comb(r, j)*3**j for j in range(r//t+1))
                require(actual <= a**r * upper and upper**t <= 2**((s+8)*r))
                if s == 4 and r <= 8:
                    require(actual == sum(sum(c >= a for c in w) <= r//t
                                          for w in product(range(3), repeat=r)))
        # Representative exact widths for n=2^L (no real logarithm).
        for L in (32, 65, 120):
            n = 1 << L
            for a in (1, 2, 3):
                rad = a**t * 2**(s+8)
                target = n**(t-1)
                lo, hi = 0, target.bit_length() // (rad.bit_length()-1) + 1
                while hi-lo > 1:
                    mid = (hi+lo)//2
                    if rad**mid <= target:
                        lo = mid
                    else:
                        hi = mid
                r = lo
                require(rad**r <= target < rad**(r+1))
                require(sum(comb(r,j)*(3-a)**j*a**(r-j) for j in range(r//t+1))**t
                        <= n**(t-1))
        eta = F(1, t)
        bound = ((1+alpha)/4 + eta+2*eps + F(15, 2)*delta*t)/(1-eta)
        require(bound > F(1, 4))


if __name__ == '__main__':
    print('Normalized and restored clause sets:', normalization())
    print('Realizable ordered closed triples:', closed_triangles(), '(all palette products tested)')
    print('Common-neighbor graph counts verified:', graphs())
    print('Projected pair/word gadgets verified:', dictionaries())
    constants()
    print('Exact word counts, widths and parameter estimates passed.')
