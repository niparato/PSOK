"""Exact finite checks for PROOF.md. Run from the task folder with Python 3.12."""
from fractions import Fraction as F
from search_small import search


RATIO = F(304, 567)
# Integer weights, with first band starting at 8 (rescaling all weights is harmless).
BASE = {0: None, 8: 8, 9: 8, 512: 512, 576: 512, 32768: 32768}


def optima(edges, bands):
    """Enumerate matching subsets; track best weight and per-band cardinalities."""
    best = 0
    nu = {b: 0 for b in bands if b is not None}
    for subset in range(1 << len(edges)):
        used = value = 0
        count = dict.fromkeys(nu, 0)
        for i, (u, w) in enumerate(edges):
            if subset >> i & 1:
                ends = (1 << u) | (1 << (i + 1))
                if used & ends:
                    break
                used |= ends
                value += w
                if w:
                    count[bands[i]] += 1
        else:
            best = max(best, value)
            for b in count:
                nu[b] = max(nu[b], count[b])
    return best, nu


def verify(edges, old_virtual, old_actual, old_colors):
    """The last edge is the arrival; vertex i+1 is born on edge i."""
    u, w = edges[-1]
    virtual = old_virtual.copy()  # integers in thirds
    # Recognize bands without their boundaries. Label by first weight seen.
    reps, bands = [], []
    for _, wt in edges:
        if not wt:
            bands.append(None)
            continue
        matches = [r for r in reps if 8 * max(r, wt) <= 9 * min(r, wt)]
        assert len(matches) <= 1
        if not matches:
            reps.append(wt)
        bands.append(matches[0] if matches else wt)
    assert len({BASE[r] for r in reps}) == len(reps)
    assert all(BASE[b] == BASE[wt] if wt else b is None
               for b, (_, wt) in zip(bands, edges))

    incident = [i for i, (p, _) in enumerate(edges[:-1])
                if bands[i] == bands[-1] and (p == u or i + 1 == u)]
    if w:
        heavy = [i for i in incident if virtual[i] >= 2]
        assert len(heavy) <= 1
        if heavy:
            virtual[heavy[0]] = 1
        virtual.append(3 - sum(virtual[i] for i in incident))
    else:
        virtual.append(0)
    assert all(0 <= t <= 3 for t in virtual)
    assert all((old > 0) == (new > 0) and old >= new
               for old, new in zip(old_virtual, virtual))

    endpoints = [(p, i + 1) for i, (p, _) in enumerate(edges)]
    marks = {r: set() for r in reps}
    for r in reps:
        load = [0] * (len(edges) + 1)
        for pair, b, t in zip(endpoints, bands, virtual):
            if b == r and t:
                marks[r].update(pair)
                for v in pair:
                    load[v] += t
        assert max(load) <= 3
    actual = [0 if not t or any(h > b and not marks[h].isdisjoint(pair) for h in reps)
              else t for t, b, pair in zip(virtual, bands, endpoints)]
    assert all(a <= old for a, old in zip(actual, old_actual))
    # Three color matchings. Removing a color on an old edge cannot admit
    # that edge to another color. Bit k means inclusion in matching k.
    colors = old_colors.copy()
    for i in range(len(colors)):
        while colors[i].bit_count() > actual[i]:
            colors[i] ^= 1 << (colors[i].bit_length() - 1)
    taken = 0
    for pair, mask in zip(endpoints, colors):
        if u in pair:
            taken |= mask
    free = 7 ^ taken
    mask = 0
    for _ in range(actual[-1]):
        assert free
        mask |= free & -free
        free &= free - 1
    colors.append(mask)
    loads = [0] * (len(edges) + 1)
    color_values = [0] * 3
    for pair, mask, a, (_, wt) in zip(endpoints, colors, actual, edges):
        assert mask.bit_count() == a
        for v in pair:
            assert not (loads[v] & mask)
            loads[v] |= mask
        for k in range(3):
            if mask >> k & 1:
                color_values[k] += wt

    best, nu = optima(edges, bands)
    virtual_value3 = actual_floor3 = 0
    for r in reps:
        s3 = sum(t for b, t in zip(bands, virtual) if b == r)
        assert s3 >= 2 * nu[r] and len(marks[r]) <= 2 * s3
        base = BASE[r]
        assert 63 * sum(BASE[h] for h in reps if h < r) <= base
        virtual_value3 += base * s3
        actual_floor3 += base * sum(t for b, t in zip(bands, actual) if b == r)
    assert 63 * (virtual_value3 - actual_floor3) <= 6 * virtual_value3
    alg3 = sum(t * wt for t, (_, wt) in zip(actual, edges))
    assert alg3 == sum(color_values) and alg3 >= actual_floor3
    assert alg3 * RATIO.denominator >= 3 * best * RATIO.numerator
    return virtual, actual, colors


def exhaustive(edges=(), state=([], [], [])):
    if len(edges) == 4:
        return 0
    count = 0
    for u in range(len(edges) + 1):
        for w in BASE:
            extended = edges + ((u, w),)
            next_state = verify(extended, *state)
            count += 1 + exhaustive(extended, next_state)
    return count


def ordinal_checks():
    for delta in (F(1, 2), F(1, 8), F(1, 32), F(1, 100)):
        n = 3 // delta + 1
        B = max(64, 1 + (-(-2 // delta)))
        assert n > 3 / delta and B >= 1 + 2 / delta
        prevsum = 0
        counted = set()
        for j in range(2 * n):
            big, small = B**j, 1 + F(j, (2 * n)**2)
            assert 1 <= small < 1 + F(1, 2 * n) <= F(9, 8)
            if j:
                assert small > 1 + F(j - 1, (2 * n)**2) and big >= 64 * B**(j - 1)
            assert prevsum * (B - 1) == big - 1
            if j % 2:
                assert prevsum <= delta * big / 2
                assert F(1, 2) + delta - F(prevsum, big) >= F(1, 2) + delta / 2
                if j >= 3:
                    pair = {j - 2, j - 1}  # previous spine and current tooth
                    assert counted.isdisjoint(pair)
                    counted |= pair
            prevsum += big
        assert counted == set(range(1, 2 * n - 1))
        final = (1 + F(1, 2 * n)) * (F(n - 1, 2) + 2) / n
        assert final == F(1, 2) + F(7, 4 * n) + F(3, 4 * n**2)
        assert final <= F(1, 2) + F(5, 2 * n) < F(1, 2) + delta


# Unrestricted rule. Here mass is counted in units of 1/200.
FLOOR, EXTRA = 99, 2
Q, T, R = F(301, 600), F(4, 297), F(3, 2)
FULL = F(9917, 19800)


def general_step(edges, state):
    old, ever, masks = state
    m = old[:] + [0]
    parent, weight = edges[-1]
    children = [[] for _ in range(len(edges) + 1)]
    for i, (p, _) in enumerate(edges[:-1]):
        children[p].append(i)
    at = children[parent]
    champ = max((i for i in at if edges[i][1] > 0), key=lambda i: edges[i][1], default=None)
    prev = edges[champ][1] if champ is not None else 0
    if weight > 0:
        if parent and m[parent-1] > FLOOR and weight * 297 >= 4 * edges[parent-1][1]:
            m[parent-1] = FLOOR
        free = not parent or m[parent-1] <= FLOOR
        if weight > prev:
            for i in at:
                m[i] = EXTRA if i == champ and free and 2 * weight <= 3 * prev else 0
            m[-1] = FLOOR + (EXTRA if free and 2 * weight > 3 * prev else 0)
        elif free and 3 * weight >= 2 * prev:
            for i in at:
                m[i] = FLOOR if i == champ else 0
            m[-1] = EXTRA
    ever = ever + [m[-1] > FLOOR]
    children[parent].append(len(edges)-1)
    assert all(a <= b for a, b in zip(m, old))
    assert all(a in (0, EXTRA, FLOOR, FLOOR+EXTRA) for a in m)

    # Realize the decreases and admission, then independently test every
    # color for collisions via incident-bit intersections.
    colors = masks.copy()
    for i, mask in enumerate(masks):
        while mask.bit_count() > m[i]:
            mask ^= 1 << (mask.bit_length()-1)
        colors[i] = mask
    taken = colors[parent-1] if parent else 0
    for i in at[:-1]:
        taken |= colors[i]
    free_colors = ((1 << 200)-1) ^ taken
    new = 0
    for _ in range(m[-1]):
        bit = free_colors & -free_colors
        assert bit
        free_colors ^= bit
        new |= bit
    colors.append(new)
    assert [mask.bit_count() for mask in colors] == m
    W, C, exceptional = [], [], []  # C in units of weight/200
    for u, seq in enumerate(children):
        mask = colors[u-1] if u else 0
        for i in seq:
            assert mask & colors[i] == 0
            mask |= colors[i]
        load = sum(m[i] for i in seq) + (m[u-1] if u else 0)
        assert load == mask.bit_count() <= 200
        M = max([0] + [edges[i][1] for i in seq])
        W.append(M)
        C.append(sum(m[i]*edges[i][1] for i in seq))
        exceptional.append(bool(u and ever[u-1] and 99*M <= 2*edges[u-1][1]))  # rt=2/99
        assert C[u] >= FLOOR*M
        high = [edges[i][1] for i in seq if ever[i]]
        assert all(2*b > 3*a for a,b in zip(high, high[1:])) and sum(high) <= 3*M
        if M:
            champ = next(i for i in seq if edges[i][1] == M)
            backups = [i for i in seq if i != champ and m[i]]
            assert m[champ] >= FLOOR and len(backups) <= 1
            if backups:
                b = backups[0]
                assert m[champ] == FLOOR and m[b] == EXTRA and 3*edges[b][1] >= 2*M
            elif not exceptional[u]:
                assert ever[champ]
                assert all(i == champ or 3*edges[i][1] <= 2*M for i in seq)
    for i,(u,w) in enumerate(edges):
        deficit600 = 301*w - 3*(C[u]+C[i+1])
        assert deficit600 <= (4*W[u] if exceptional[u] else 0)
    opt, _ = optima(edges, [1]*len(edges))
    assert sum(W) <= 2*opt
    bad = sum(x for x,flag in zip(W, exceptional) if flag)
    assert 99*bad <= 6*sum(W)
    alg200 = sum(C)
    assert alg200 == sum(a*w for a,(_,w) in zip(m,edges))
    assert 3*alg200 >= 301*opt - 4*bad
    assert alg200 * FULL.denominator >= 200 * FULL.numerator * opt
    return m, ever, colors


def unrestricted_checks():
    f, h = F(99,200), F(1,100)
    assert 0 < h < f and 2*f+h == 1 and f+h/R == Q <= R*f
    assert T == (Q-f)/f and R*T == F(2,99)
    assert R/(R-1) == 3 and Q - 6*R*T*(Q-f) == FULL == F(1,2)+F(17,19800)

    def walk(edges=(), state=([], [], [])):
        if len(edges) == 4:
            return 0
        total = 0
        for u in range(len(edges)+1):
            for wt in (0, 2, 3, 4, 297, 300):
                ext = edges + ((u, wt),)
                total += 1 + walk(ext, general_step(ext,state))
        return total

    count = walk()
    for seq in (
        # Repeated dominant jumps; tiny subtrees harmed even after release.
        ((0,297),(1,3),(1,2),(0,446),(4,5),(0,670),(6,8),(1,3),(4,6),(6,10)),
        # Equality on trim and on backup tests, displacement at both ends.
        ((0,297),(1,4),(1,6),(1,4),(0,198),(0,445),(6,3),(0,668),(8,9),(8,14)),
        ((0,-2),(1,300),(2,3),(2,4),(1,200),(2,5),(2,6),(2,7),(1,450),(1,675)),
    ):
        state = ([], [], [])
        for end in range(1,len(seq)+1):
            state = general_step(seq[:end],state)
    print(f'Unrestricted rule: {count} exhaustive prefixes and longer histories, ratio {FULL} > 1/2.')


def main():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    assert (1 - F(6, 63)) * F(2, 3) * F(8, 9) == RATIO > F(1, 2)
    assert 64 / F(9, 8) > F(9, 8)
    search()
    unrestricted_checks()
    count = exhaustive()
    # Longer mixed-band histories: both late blocking and late arrivals at
    # already blocked endpoints, and multiple components within a band.
    for parents, weights in [
        ([0, 0, 2, 0, 2, 1, 1, 6, 1, 2], [9, 8, 9, 512, 576, 9, 512, 32768, 8, 32768]),
        ([0, 1, 0, 3, 3, 0, 1, 7, 7, 4], [0, 32768, 8, 8, 9, 8, 512, 576, 9, 32768]),
    ]:
        state = ([], [], [])
        seq = tuple(zip(parents, weights))
        for end in range(1, len(seq) + 1):
            state = verify(seq[:end], *state)
    ordinal_checks()
    print(f'OK: {count} exhaustive nonempty prefixes, longer blocking histories, '
          f'ordinal estimates and exact ratio {RATIO} > 1/2.')


if __name__ == '__main__':
    main()
