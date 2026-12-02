"""Exact checks for the degree-four and degree-five bounds and restricted minima in PROOF.md."""
from fractions import Fraction as F
from functools import cache
from itertools import combinations, combinations_with_replacement
import sys

sys.dont_write_bytecode = True
from search34 import search, hub_search, potential_win


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask ^= bit


def full(n):
    return (1 << n) - 1


def open_targets(m, columns):
    """columns[y] is N(y) in X coordinates. Build N(x) in Y coordinates."""
    return [sum(1 << y for y, col in enumerate(columns) if col & (1 << x))
            for x in range(m)]


def closed_targets(m, columns, rows):
    return ([(nb << m) | (1 << x) for x, nb in enumerate(rows)] +
            [nb | (1 << (m + y)) for y, nb in enumerate(columns)])


def dominator_wins(closed, staller_first=False):
    board = full(len(closed))

    @cache
    def win(d, s):
        if all(nb & d for nb in closed):
            return True
        if any(not (nb & ~s) for nb in closed):
            return False
        moves = bits(board & ~(d | s))
        if d.bit_count()+int(staller_first) == s.bit_count():
            return any(win(d | b, s) for b in moves)
        return all(win(d, s | b) for b in moves)

    result = win(0, 0)
    win.cache_clear()
    return result


def small_games():
    checked = 0
    for m in (4, 5):
        allowed = [c for c in range(1 << m) if c.bit_count() >= 4]
        for size in range(m, 8):
            for cols in combinations_with_replacement(allowed, size):
                rows = open_targets(m, cols)
                if any(nb.bit_count() < 4 for nb in rows):
                    continue
                closed = closed_targets(m, cols, rows)
                assert dominator_wins(closed), (m, cols)
                split = [t | full(m) if i < m else t for i, t in enumerate(closed)]
                assert dominator_wins(split), (m, cols)
                checked += 1
    return checked


def invpow(k):
    return F(1, 1 << k)


def scalar_checks():
    assert (1 << 5) + 8 == 40 and (1 << 5) - 8 == 24
    for d in range(4, 65):
        p = invpow(d)
        assert (2*d-2)*p <= F(6, 16) < F(1, 2)
        assert d*p <= (2*d-2)*p and F(d, 2*d-2) < 1
        assert (1 << (d+1)) >= 8*d and 2*d >= d+1
        assert 40 < (1 << (5*d)) and F(d+1, 2*d) < 1
        assert 2*d*invpow(6*d) < F(d, 20)*p
        assert F(6*d, 5)*p + 2*d*invpow(6*d) < F(5*d, 4)*p
        assert (F(5*d, 4)*p == F(5, 16) if d == 4 else
                F(5*d, 4)*p <= F(25, 128) < F(1, 4))
        for m in range(d, 2*d):
            assert m//2 <= d-1  # ceil((m-1)/2)
        for k in range(1, d+1):
            assert 2*d-2*k+1 >= 1 and k-1 + (d-k) == d-1
            if d == 4:
                assert F(7-k + k-1, 32) == F(6, 32) < F(1, 4)
        if d <= 6:
            for size in range((1 << (d+1))-2*d, 1 << (d+1)):
                assert size >= 6*d and F(size, size-d) <= F(6, 5)
                for t in range(d, size+1):
                    assert invpow(t) <= ((size-t)*p + (t-d)*invpow(size))/(size-d)
        assert (1 << d) >= d and 2*(1 << (d-1)) == 1 << d


def gledel(d):
    cols = []
    for pattern in range(1 << d):
        col = sum(1 << (2*i + ((pattern >> i) & 1)) for i in range(d))
        cols.extend([col, col])
    return cols


def sharp_check():
    d = 4
    m = 2*d
    cols = gledel(d)
    rows = open_targets(m, cols)
    closed = closed_targets(m, cols, rows)
    assert {col.bit_count() for col in cols} == {d}
    assert {row.bit_count() for row in rows} == {1 << d}
    assert len(closed) == 40
    split = [t | full(m) if i < m else t for i, t in enumerate(closed)]
    assert min(t.bit_count()-1 for t in split) == d
    assert split[m:] == closed[m:]
    leaves = closed[m:]
    # Consecutive vertex indices are the prescribed pairs on both sides.
    def test(s, i):
        if i == len(closed):
            assert any(nb & s == nb for nb in leaves)  # same target works on split board
            return 1
        return test(s | (1 << i), i+2) + test(s | (2 << i), i+2)

    count = test(0, 0)
    assert count == 1 << (len(closed)//2)
    return count


def strategy_check():
    d = 4
    m = 2*d
    cols = gledel(d)[:-1]
    rows = open_targets(m, cols)
    assert m + len(cols) == 39
    assert min(row.bit_count() for row in rows) >= d
    switches = 0
    finishes = 0

    def phase(taken, stalled):
        nonlocal switches, finishes
        # Potential and loads on X, scaled by 2^m; keep repeated columns.
        alive = [(c, 1 << (m - (c & ~stalled).bit_count()))
                 for c in cols if not c & taken]
        assert sum(w for _, w in alive) < 2 << m
        free = full(m) & ~(taken | stalled)
        if not free:
            missed = [j for j, c in enumerate(cols) if not c & taken]
            assert len(missed) <= 1
            chosen = 1 << (missed[0] if missed else 0)
            p = sum(invpow(nb.bit_count()) for x, nb in enumerate(rows)
                    if not taken & (1 << x) and not chosen & nb)
            assert p < F(1, 2)
            finishes += 1
            return
        move = max(bits(free), key=lambda b: sum(w for c, w in alive if c & b))
        taken |= move
        free ^= move
        for b in bits(free):
            phase(taken, stalled | b)
        extra = min(bits(free), key=lambda b: rows[b.bit_length()-1].bit_count())
        paired = tuple(bits(free ^ extra))
        assert len(paired) % 2 == 0
        # Test X domination of all columns for all maximal future S choices.
        states = [stalled]
        for i in range(0, len(paired), 2):
            states = [s | b for s in states for b in paired[i:i+2]]
        assert all(s.bit_count() <= d-1 and all(c & ~s for c in cols) for s in states)
        targets = [row for x, row in enumerate(rows) if not (taken | extra) & (1 << x)]
        assert sum(invpow(nb.bit_count()) for nb in targets) < F(1, 4)
        for y0 in bits(full(len(cols))):
            assert sum(invpow((nb & ~y0).bit_count()) for nb in targets) < F(1, 2)
            switches += 1

    phase(0, 0)
    return finishes, switches


def order_checks():
    # All potentially relevant excess lists, no graphicality assumptions.
    for j in range(5):
        for es in combinations_with_replacement(range(1, 30), j):
            cost = sum(1-invpow(e) for e in es)
            if cost <= 2 and sum(es[:-1]) >= 4:
                assert j == 2 and min(es) >= 4 and cost > 1
    assert 6*(1-invpow(1)) == 3 < 7*(1-invpow(1))
    for low in (32, 33):
        for a in range(8, low+1):
            for b in range(8, a+1):
                p = low-a+invpow(b-4)
                assert p+5 < 32 and low-b+invpow(a-4)+5 < 32
                for overlap in range(max(0, a+b-low), b+1):
                    if p+b-overlap+invpow(b-4) >= 32:
                        assert a-b+overlap <= low-32
                        if low-a-b+overlap > 4*3:
                            assert 8 <= a <= (9 if low == 32 else 10)
    # Enumerate all loss lists admitted by the tie-broken minimum cut
    # in degree four and bound a move by the heaviest possible neighbors.
    for h in (8, 9, 10):
        for c in range(h-8+1):
            for s in range(1, 18):
                for lost in combinations_with_replacement(range(s), c):
                    if any(lost.count(i) > 1 for i in range(s-1)): continue
                    ds = [4-lost.count(i) for i in range(s-1)] + [h-lost.count(s-1)]
                    if max(ds) >= s: continue
                    assert min(ds) >= 3 and ds[-1] >= 8
                    weights = [F(32, 1<<(k+1)) for k in ds]
                    for i, k in enumerate(ds):
                        load = weights[i]+sum(sorted(weights[:i]+weights[i+1:], reverse=True)[:k])
                        assert sum(weights)+load <= 16+10+4+2*invpow(4) < 32
    def packed(k,p):
        return (p//k)*((1<<k)-1)+(1<<(p%k))-1
    for d in range(4, 65):
        B = 1<<(d+1)
        assert F(B-1, B)+invpow(2*d) < 1
        assert 2*invpow(d) < 1 and 1-2*d+invpow(d)+d+1 < 0
        k = (d-1)//2
        dp = [0]
        for c in range(1, 4*d+1):
            dp.append(max(dp[c-j]+(1<<j)-1 for j in range(1, min(c,k)+1)))
            assert dp[-1] == packed(k,c)
        if d <= 5:
            hs = [h for h in range(2*d, (1<<d)-2*(d-1))
                  if h+2*packed(k,h-2*d) >= 1<<d]
            assert hs == ([] if d == 4 else list(range(16,24)))



def deficiency_check():
    # Every labeled low board through five vertices with positive degrees
    # k or k+1 and all balanced assignments of its degree-k vertices.
    tested = 0
    for n in range(2, 6):
        board = full(n)
        edges = list(combinations(range(n), 2))
        for mask in range(1<<len(edges)):
            nb = [0]*n
            for j, (a,b) in enumerate(edges):
                if mask >> j & 1:
                    nb[a] |= 1<<b
                    nb[b] |= 1<<a
            ds = [v.bit_count() for v in nb]
            k = min(ds)
            if k == 0 or max(ds) > k+1:
                continue
            z = sum(1<<i for i, v in enumerate(ds) if v == k+1)
            colored = board ^ z
            if colored.bit_count()%2:
                continue
            union = [0]*(1<<n)
            for a in range(1, 1<<n):
                b = a & -a
                union[a] = union[a^b] | nb[b.bit_length()-1]
            f = [a.bit_count()-b.bit_count() for a,b in enumerate(union)]
            for vv in combinations(list(bits(colored)), colored.bit_count()//2):
                v = sum(vv)
                u = colored ^ v
                independent = [a for a in range(1 << n) if not a & union[a]]
                for aa in independent:
                    if aa & u: continue
                    for ab in independent:
                        if ab & v: continue
                        both = aa & ab
                        assert not both & union[aa|ab]
                        lhs = (aa & z).bit_count() + (ab & z).bit_count()
                        assert lhs + k*f[aa|ab] <= z.bit_count()
                # Brute-force the hub-separating cuts. Check the first-move
                # Hall certificate in BOTH pieces of a minimum cut and the
                # loss cap on the smaller shore in the stated tie break.
                def cutkey(left):
                    c = sum((nb[i] & ~left).bit_count() for i in range(n) if left>>i&1)
                    c += (left&v).bit_count() + (u&~left).bit_count()
                    return c, min(left.bit_count(), n-left.bit_count())
                left = min(range(1<<n), key=cutkey)
                small = min(left.bit_count(), n-left.bit_count())
                for shore, hood in ((left,u), (board^left,v)):
                    for a in range(1<<n):
                        if not a & ~shore:
                            assert ((union[a] & shore) | (a&hood)).bit_count() >= a.bit_count()
                    if shore.bit_count() == small:
                        for bit in bits(shore):
                            cutdeg = (union[bit] & ~shore).bit_count()+int(bool(bit & colored & ~hood))
                            assert 2*cutdeg < k+1
                # Inclusion-minimal maximizing crowns: removing one whole
                # board must leave a winning complementary loop certificate.
                crowns=[]
                for color in (u,v):
                    sets=[a for a in range(1<<n) if not a&color]
                    mx=max(f[a] for a in sets)
                    aa=min((a for a in sets if f[a]==mx),key=int.bit_count)
                    tt=union[aa]; rem=board & ~(aa|tt)
                    assert not aa&tt and all((union[b]&aa).bit_count()>=2 for b in bits(tt))
                    for i in range(1<<n):
                        if not i&~rem:
                            assert ((union[i]|(i&color))&rem).bit_count()>=i.bit_count()
                    crowns.append(aa)
                assert not union[crowns[0]]&crowns[1]
                inside = [a for a in range(1<<n) if not a & u]
                m = max(f[a] for a in inside)
                if m > 1:
                    if max(f[a] for a in range(1<<n) if not a & v) > 1:
                        assert z.bit_count() >= 4*k
                    continue
                common = v
                if m:
                    for a in inside:
                        if f[a] == m:
                            common &= a
                assert common
                x = common & -common
                loops = (u | union[x]) & ~x
                # Hall for the actual relation on H-x.
                assert all(((union[a] | (loops&a)) & ~x).bit_count() >= a.bit_count()
                           for a in range(1<<n) if not a&x)
                # Now use the original graph's closed targets at the exchange,
                # not the matching abstracted from them, for a minimax check.
                hu, hv = 1<<n, 2<<n
                ts = [b | (1<<i) | (hu if u>>i&1 else hv if v>>i&1 else 0)
                      for i,b in enumerate(nb)] + [hu|u, hv|v]
                def play(free, dom, turn):
                    if all(t & dom for t in ts): return True
                    if not free: return False
                    outcomes = (play(free^b, dom|b if turn else dom, not turn) for b in bits(free))
                    return any(outcomes) if turn else all(outcomes)
                assert play(board^x, hu|x, False)
                tested += 1
    return tested


def equality_check():
    # Equality in the neutral count, with and without a common neighbor.
    for common in (0, 1):
        n = 32+common
        nb = [0]*n
        def edge(i,j):
            nb[i] |= 1<<j
            nb[j] |= 1<<i
        for base in range(0, 28, 7):
            for i in range(base, base+4):
                for j in range(base+4, base+7):
                    edge(i,j)
        for i,j in combinations(range(28,n),2):
            if not common or (i,j) not in ((28,29),(30,32),(31,32)):
                edge(i,j)
        a = full(4) | (full(4)<<7)
        t = full(14)^a
        u = a | (3<<28)
        v = (a<<14) | (3<<30)
        c = (1<<32) if common else 0
        z = full(n) ^ (u|v|c)
        assert z.bit_count()==12 and z==t|(t<<14)
        for i in range(n):
            expected = 4 if z>>i&1 else 2 if c>>i&1 else 3
            assert nb[i].bit_count() == expected
        for aa,tt in ((a,t),(a<<14,t<<14)):
            nn = 0
            for bit in bits(aa): nn |= nb[bit.bit_length()-1]
            assert nn == tt and aa.bit_count()-tt.bit_count()==2
            for subset in range(1<<tt.bit_count()):
                nn = 0
                for j,bit in enumerate(bits(tt)):
                    if subset>>j&1: nn |= nb[bit.bit_length()-1]
                assert nn & ~aa == 0 and nn.bit_count() >= subset.bit_count()
        small = [nb[i]|(1<<i) for i in range(14)]
        assert sum(invpow(h.bit_count()) for h in small)<1 and dominator_wins(small)
        for subset in range(1<<(n-28)):
            nn = c & (subset<<28)
            for bit in bits(subset<<28): nn |= nb[bit.bit_length()-1]
            assert nn.bit_count() >= subset.bit_count()
        hu,hv = 1<<n, 2<<n
        ts = [h|(1<<i)|(hu if (u|c)>>i&1 else 0)|(hv if (v|c)>>i&1 else 0)
              for i,h in enumerate(nb)] + [hu|u|c, hv|v|c]
        assert min(h.bit_count() for h in ts) == 5 and potential_win(ts)


def twin_check():
    # Nine core vertices; duplicate the incidence row of the first vertex.
    cols = [c | ((c&1)<<8) for c in gledel(4)[:-2]]
    rows = open_targets(9, cols)
    ts = closed_targets(9, cols, rows)
    assert len(ts) == 39 and min(t.bit_count()-1 for t in ts) == 4
    assert cols[::2] == cols[1::2] and all(rows)
    def phase(free, d, s):
        alive = [(t & ~s) for t in cols[::2] if not t&d]
        ws = [1<<(9-t.bit_count()) for t in alive]
        assert sum(ws) < 1<<9
        if not free:
            assert not alive
            return
        b = max(bits(free), key=lambda b: sum(w for t,w in zip(alive,ws) if t&b))
        free ^= b
        if not free:
            assert all(t & (b|d) for t in cols)
        for a in bits(free):
            phase(free^a,d|b,s|a)
    phase(full(9),0,0)


def crown_search():
    # Four K_{3,4} blocks plus K4, with a 3+1 coloring on each four-side.
    ntest = 0
    for blocks in combinations_with_replacement(range(9), 4):
        # Rename the monochromatic K4 hub to 0.
        closed = [1 << i for i in range(35)]
        def edge(i, j):
            closed[i] |= 1 << j
            closed[j] |= 1 << i
        for i, code in enumerate(blocks):
            a, b = divmod(code, 3)
            base = 3 + 7*i
            for j in range(4):
                for k in range(4, 7):
                    edge(base+j, base+k)
                edge(base+j, a if j < 3 else b)
        for i in range(31, 35):
            edge(i, 0)
            for j in range(31, i):
                edge(i, j)
        if min(t.bit_count() for t in closed[:3]) <= 5:
            continue
        assert all(t.bit_count() == 5 for t in closed[3:])
        assert all(t & (1<<i) for i,t in enumerate(closed))
        assert all(bool(t & (1<<j)) == bool(s & (1<<i))
                   for i,t in enumerate(closed) for j,s in enumerate(closed))
        assert potential_win(closed), blocks
        ntest += 1
    return ntest


def profile_search():
    # Connected low board, fixed cyclic order up to relabeling of equal hubs.
    def matchings(items):
        if not items:
            yield ()
        for i in range(1, len(items)):
            for m in matchings(items[1:i]+items[i+1:]):
                yield ((items[0], items[i]),)+m

    counts = []
    for sizes in ((8,8,8), (9,9,8), (10,10,8), (11,11,8), (10,10,6),
                  (10,10,5,5), (10,5,10,5)):
        k = len(sizes)
        m = 35-k
        z = m-sum(sizes)
        count = 0
        for bars in combinations(range(z+k-1), k-1):
            gaps = [b-a-1 for a,b in zip((-1,)+bars, bars+(z+k-1,))]
            color = [c for i, (size,gap) in enumerate(zip(sizes,gaps))
                     for c in [i]*size+[-1]*gap]
            neutral = [j for j,c in enumerate(color) if c == -1]
            ring = [(i,(i+1)%m) for i in range(m)]
            hub = [(i,m+c) for i,c in enumerate(color) if c >= 0]
            if k == 3:
                base = [(i,i+m//2) for i in range(m//2)]
                chords = (base+list(extra) for extra in matchings(neutral))
            else:
                a = [i for i in range(m) if i not in neutral]
                base = list(zip(a[:15], a[15:]))
                x, = neutral
                chords = (base[:i]+base[i+1:]+[(u,x),(v,x)]
                          for i,(u,v) in enumerate(base))
            for edges in chords:
                closed = [1<<i for i in range(35)]
                for i,j in ring+edges+hub:
                    if closed[i] & (1<<j): break  # repeated edge or loop
                    closed[i] |= 1<<j
                    closed[j] |= 1<<i
                else:
                    assert [t.bit_count()-1 for t in closed] == [4]*m+list(sizes)
                    assert potential_win(closed), (sizes,gaps,edges)
                    count += 1
        counts.append(count)
    return counts


def profile_checks():
    # Enumerate in increasing excess order; prune only by initial potential
    # and the maximum degree in a reduced graph.
    result = set()
    for k in range(3, 7):
        def lists(prefix, cost):
            if len(prefix) == k:
                yield prefix[::-1]
                return
            for e in range(prefix[-1] if prefix else 1, 32-k):
                c = cost+1-invpow(e)
                if c > 3: break
                yield from lists(prefix+(e,), c)
        for es in lists((), 0):
            if sum(es)%2: continue
            h = es[0]+4
            w = [invpow(e) for e in es]
            p = 35-k-h+sum(w[1:])
            low_possible = p+5 >= 32
            js = [j for j in range(1,k) if p+4+es[j]+w[j] >= 32]
            if not js and not low_possible: continue
            if h >= 8:
                assert not low_possible and all(es[0] == es[j] and
                    p+4+es[j]+w[j] < 33 for j in js)
            if sum(es[1:]) <= 7:
                assert h <= 9
                continue
            assert k in (3,4) and h >= 8
            if k == 3 and es[2]+4 >= 10:
                assert 32-(es[2]+4)+9+4*w[2] < 32
                continue
            assert es[:2] == (es[0],)*2 and es[2:] in ((2,), (4,), (1,1))
            if es != (4,4,4):
                # Either max opening forces the other max. Test capacity,
                # then exclude the one-spare-incidence equality case.
                assert js == [1]
                sigma = 33-2*h+sum(es[2:])-12
                if sigma < 0 or sigma == 1: continue
            result.add(tuple(e+4 for e in es))
    assert result == {(10,10,5,5), (10,10,6)} | {(h,h,8) for h in range(8,12)}
    for h in range(5,10):
        for j in range(4):
            assert 16+h-j+2*(3-j)+(2<<j)*invpow(h-4) <= 31+F(1,16) < 32
    for r in range(4):
        assert F(2**r-1,2) <= 2*r
    assert 17+5+7 < 32 and 17+9 < 32 and 35-9 < 32
    for r in range(3,64):
        assert 2**r-1 >= F(3*r,2)
        for sigma in range(1,r):
            if 2**sigma-1 >= r+F(sigma,2): continue
            for l in range(sigma+1):
                for j in range((sigma-l)//2+1):
                    cost = 2**l-1+(F(2**j,4) if j else 0)
                    assert cost < r+F(l+j,2)
        assert 3 < r+1
    assert 2**4-1 < (16-1)+F(4,2)
    for a in combinations_with_replacement(range(6),7):
        if sum(a) == 7:
            assert sum(1-invpow(x) for x in a) > 1
    assert [h for h in range(10, 32-8-1) if h+2*((h-10)//2*3+(h-10)%2)>=32] == list(range(16,23))
    return sorted(result)


def shore_checks():
    # Test all minimal crowns on (m+1,m) labeled vertices for m<=3,
    # modulo permutations on the large side. Try every S-side opening.
    from itertools import permutations, product
    for m in range(1,4):
        for cols in combinations_with_replacement(range(1,1<<m),m+1):
            def hood(mask):
                t = 0
                for i,x in enumerate(cols):
                    if mask>>i&1: t |= x
                return t
            if any(hood(a).bit_count()<a.bit_count() for a in range(full(m+1))): continue
            closed = closed_targets(m,cols,open_targets(m,cols))
            for s in range(m):
                # The fixed opener plus disjoint pairs must cover all vertices
                # for every transversal, not just dominate on average.
                i = next(i for i,x in enumerate(cols) if x>>s&1)
                for perm in permutations(j+m for j in range(m+1) if j != i):
                    if all(closed[j]>>p&1 for j,p in enumerate(perm)): break
                else: raise AssertionError(cols)
                for tv in product(*[(j,p) for j,p in enumerate(perm) if j!=s]):
                    d = (1<<s)+sum(1<<p for p in tv)
                    assert all(t&d for t in closed)
    # Four movable low vertices; all initial cut-loss vectors of sum <=3,
    # all mutual adjacencies. Pad each degree to 4 inside the smaller shore
    # with nonmovable neighbors. Branch at every eligible transfer.
    edges = list(combinations(range(4),2))
    for em in range(1<<6):
        adj = [[j for j in range(4) if j!=i and em>>(edges.index(tuple(sorted((i,j)))))&1]
               for i in range(4)]
        for loss in product(range(4),repeat=4):
            if sum(loss)>3 or any(len(a)+t>4 for a,t in zip(adj,loss)): continue
            def walk(moved,c):
                for i,a in enumerate(adj):
                    j = loss[i]+sum(x in a for x in moved)
                    if i in moved or j<2: continue
                    assert not moved or moved[-1] in a
                    assert 0 <= c+4-2*j <= c <= 3
                    walk(moved+[i],c+4-2*j)
            walk([],sum(loss))


def slack_boards():
    # Concrete exchanged boards: one spare incidence at d=4, and the
    # two-spare case with a neutral on an otherwise colored deficient side.
    for prefix in ([5], [3], [2,2], []):
        for loss in ((0,1) if prefix else (0,)):
            n = 33 if prefix else 32
            nb = [0]*n
            def edge(i,j):
                assert i != j and not nb[i] & (1<<j)
                nb[i] |= 1<<j
                nb[j] |= 1<<i
            u, v = [], []
            for side, hood in enumerate((u,v)):
                m = 8 if prefix else 9
                start = side*(2*m-2)
                aa = list(range(start,start+m))
                tt = list(range(start+m,start+2*m-2))
                rows = [3]*m
                if prefix:
                    pp = prefix+[1]*(6+loss-sum(prefix)) if not side else [1]*6
                    pp += [0]*(len(tt)-len(pp))
                    cols = [3+p for p in pp]
                    if not side: cols[-1] -= loss
                else:
                    cols = [4]*7
                    if not side: rows[0] = 4
                    else: cols[-1] = 3
                for a,deg in zip(aa,rows):
                    for j in sorted(range(len(cols)),key=cols.__getitem__,reverse=True)[:deg]:
                        assert cols[j] > 0
                        cols[j] -= 1
                        edge(a,tt[j])
                assert not any(cols)
                hood.extend(a for a in aa if nb[a].bit_count() == 3)
                # Check every subset of T for saturation. Also verify the
                # local first-player weight, with the hub target if needed.
                for mask in range(1<<len(tt)):
                    ns = 0
                    for j,t in enumerate(tt):
                        if mask>>j&1: ns |= nb[t]
                    assert ns.bit_count() >= mask.bit_count()
                pot = sum(invpow(1+nb[i].bit_count()) for i in aa+tt)
                if len(hood) < m: pot += invpow(len(hood))
                assert pot < 1
            if prefix:
                for i,j in combinations(range(28,33),2):
                    if (i,j) not in (((28,29),(30,31),(31,32)) if loss else ((28,29),(30,31))):
                        edge(i,j)
                if loss: edge(13,31)
                for mask in range(32):
                    ns = 0
                    for i in range(5):
                        if mask>>i&1: ns |= nb[28+i]
                    assert (ns>>28).bit_count() >= mask.bit_count()
            free = [i for i in range(n) if nb[i].bit_count()==3 and i not in u+v]
            h = (len(u+v+free))//2
            left = h-len(u)
            u.extend(free[:left]); v.extend(free[left:])
            assert len(u)==len(v)==h
            hu,hv = 1<<n,2<<n
            closed = [t|(1<<i)|(hu if i in u else hv if i in v else 0) for i,t in enumerate(nb)]
            closed += [hu|sum(1<<i for i in u),hv|sum(1<<i for i in v)]
            deg = sorted((t.bit_count()-1 for t in closed),reverse=True)
            expect = [h,h]+[3+p for p in prefix]
            assert deg == expect+[4]*(n+2-len(expect))
            assert (h == (12 if prefix == [5] else 11) if prefix else h == 9)
            assert potential_win(closed)


def cube_search():
    # Two four-cubes; replace selected dimension-zero edges by hub spokes.
    out = []
    for hubs in [(8,8,8),(9,9,8),(10,10,8),(11,11,8),(10,10,6),
                 (8,8,8,8),(9,9,6,6),(10,10,6,6)]:
        colors = [32+i for i,degree in enumerate(hubs) for _ in range(degree)]
        m = len(colors)//2
        count = 0
        for take in range(m-8,9):
            blocks = list(range(take)) + list(range(8,8+m-take))
            for shift in range(len(colors)):
                closed = [1<<v for v in range(32+len(hubs))]
                def edge(a,b):
                    closed[a] |= 1<<b
                    closed[b] |= 1<<a
                for v in range(32):
                    for bit in (1,2,4,8):
                        if not v&bit and (bit!=1 or v//2 not in blocks):
                            edge(v,v^bit)
                for j,b in enumerate(blocks):
                    for k in (0,1):
                        edge(2*b+k,colors[(shift+j+k*m)%(2*m)])
                assert [t.bit_count()-1 for t in closed] == [4]*32+list(hubs)
                assert potential_win(closed), (hubs,take,shift,closed)
                count += 1
        out.append(count)
    return out


def third_round_bounds():
    for h,E,slack in [(10,2,3),(11,4,3),(10,4,5),(9,4,7)]:
        assert 33-2*h+E-12 == slack
        for j in range(slack//2+1):
            for t in range(4 if j else 3,34):
                assert 3*(t+2-j) > (3 if j<=1 else 2)*t
    for es,want in [((6,6,2),set()),((6,6,1,1),{1,13})]:
        sums = {sum(e for i,e in enumerate(es) if mask>>i&1) for mask in range(1<<len(es))}
        assert {a for a in sums if (sum(es)-2*a)%8==4} == want
    assert (35+3)//2 < 20
    for q in range(9):
        for neutral in (False,True):
            for own in ([1] if neutral else [0,2]):
                for priv in range(5 if neutral else 4):
                    load = own+priv+(4 if neutral else 3)
                    if 8+q+2*(8-q)+load+F(4,16) >= 32:
                        assert q<=1 and priv>=3
                        if q: assert neutral and priv==4

    def partitions(n, cap):
        if not n: yield ()
        for x in range(1,min(n,cap)+1):
            for tail in partitions(n-x,x): yield (x,)+tail
    for k in range(2,11):
        r = 2*((1<<k)-1)
        assert 2*k<r and k+(1<<k)<=r
        for j in range(k+1):
            a = F(1<<j,4) if j else 0
            for l in range(2*k-2*j+1):
                for parts in partitions(l,l):
                    loss = sum((1<<v)-1 for v in parts)
                    for base in ([5,r] if k==2 else [r]):
                        if a+loss >= base+F(l+j,2):
                            top,*tail = parts
                            assert top-F(l,2)+2+2*a+2*sum((1<<v)-1 for v in tail)<=base
    for d in range(6,129):
        B = 1<<(d+1)
        assert B>=13*d and 27*d < 1<<(9*d) and 10*(d+1)+1<=9*(1<<(d-3))
        for t in range(1,d+1):
            m=2*d+t; L=B-m
            assert L>=10*d and F(L,L-d)<=F(10,9)
            if 10*(d+t)+1<=9*invpow(t+2)/invpow(d):
                assert F((m-d)*L,L-d)+F(1,9)<=invpow(t+2)/invpow(d)
                if d<=9:
                    assert (F((m-d)*L,L-d)*invpow(d)+m*invpow(L))*(1<<(t+1))<F(1,2)


def small_crowns_second():
    totals=[]
    for t in range(1,5):
        count=0
        for cols in combinations_with_replacement([c for c in range(1<<t) if c.bit_count()>=2],t+1):
            if sum(c.bit_count()==2 for c in cols)>2: continue
            rows=open_targets(t,cols)
            if not all(2<=r.bit_count()<=4 for r in rows): continue
            assert dominator_wins(closed_targets(t,cols,rows),True)
            count+=1
        totals.append(count)
    for t in range(10):
        for d in range(3,19):
            if 3*d<=t+2 and 2*t+d<=18: assert (d,t)==(3,7)
    assert 18+9+4+F(1,2)<32 and 17+10+4+F(1,32)<32
    return totals


def isolation_checks():
    # Check terminal cuts and their extremal shore choice on every five-vertex
    # graph (interchanging terminal labels does not change the family).
    n=5; edges=list(combinations(range(n),2)); board=full(n)
    for mask in range(1<<len(edges)):
        cut=[sum(1 for e,(a,b) in enumerate(edges) if mask>>e&1 and ((d>>a)^(d>>b))&1)
             for d in range(1<<n)]
        for terminals in (3,7):
            previous=[]
            for term in bits(terminals):
                valid=[d for d in range(1<<n) if d&terminals==term]
                lam=min(cut[d] for d in valid)
                opts=[d for d in valid if cut[d]==lam]; inside=min(opts,key=int.bit_count)
                for d in opts:
                    assert not inside&~d
                    if terminals==3: assert cut[board^d]==lam
                for other in previous:
                    assert all(not x&inside for x in other)
                previous.append(opts)
    assert 17+12<32 and 35-5<32 and 11+9+8<32 and 8+9+12<32
    assert 35-8-F(30,16)+6<32 and 35-6-F(30,16)+4<32
    for s in range(5,18):
        for c in range(5):
            for j in range(c+1):
                w=s-1+10-j+2*(c-j)+2*invpow(6-j)
                if c<=3:
                    if (s,c,j)==(17,3,0): assert w-F(1,2)<32
                    else: assert w<32
                elif j: assert w<32
    assert 27+4<32 and 17+7+6<32 and 17+5+8<32
    assert 27+6-F(63,64)-F(3,4)<32 and 28+4-F(63,64)-F(3,4)<32
    for a in range(1,18):
        for b in range(1,18-a):
            if 4*(b-a)<=10: assert b<=9
    for h in (5,6,8,10):
        for j in range(1+(h//2 if h<8 else 4)):
            assert ((1<<j)-1)*invpow(h-4)<=j


def local_board_checks():
    for L,slack in [(33,3),(33,5),(33,7)]+[(32+b,8) for b in range(2,6)]:
        for d1 in range(2,7):
            for d2 in range(2,7):
                for z in range(5):
                    for k in range(max(z,4 if z else 0),9):
                        if 3*(d1+d2+k-z)+2*z>12+slack: continue
                        if z:
                            assert slack==8 and k==z==4
                            continue
                        for s1 in range(d1,L+1,2):
                            for s2 in range(d2,L+1,2):
                                if s1+s2<=L+k:
                                    assert min(s1,s2)<=(16 if L==33 else 19)
    for maxdeg,limit in ((8,16),(4,19)):
        for t in range(3,9):
            for deg in combinations_with_replacement(range(2,maxdeg+1),t):
                if sum(x>4 for x in deg)>1: continue
                for a in range(t+2,limit-t+1):
                    inc=sum(deg)-3*a
                    if inc<0 or max(deg)>a: continue
                    assert a+t!=19
                    for j in range(min(inc,a)+1):
                        if j and (t<4 or a-j<a-t): continue
                        extra=16*invpow(a-j) if j else 0
                        assert extra<=j
                        w=a-F(j,2)+sum(16*invpow(x+1) for x in deg)+extra
                        assert w<16
                        if maxdeg==8: assert w<=a+t-F(15,32)
    # Build the weight-32 exceptional board: distribute each column's stubs
    # consecutively around the row cycle. Move the heavy columns apart/next
    # to one another in the list, and test the certified two-round responses.
    for pos in range(1,15):
        ds=[2,4]+[5]*12; ds.insert(pos,2); cols=[]; cursor=0
        for d in ds:
            cols.append(sum(1<<((cursor+j)%17) for j in range(d))); cursor+=d
        rows=open_targets(17,cols); assert all(r.bit_count()==4 for r in rows)
        targets=closed_targets(17,cols,rows); free=full(32)
        # Units 64 avoid half-integers; threshold is 64 here.
        def state(d,s):
            live=[c&~s for c in targets if not c&d]
            return sum(64>>c.bit_count() for c in live),{
                b:sum(64>>c.bit_count() for c in live if c&b) for b in bits(free&~(d|s))}
        w,loads=state(0,0); assert w==64 and max(loads.values())>=13
        move=max(loads,key=loads.get); assert move & full(17)
        for st in bits(free^move):
            w,_=state(move,st); assert w<=64
            if w<64: continue
            h,=[17+i for i,d in enumerate(ds) if d==2 and targets[17+i]&st and not targets[17+i]&move]
            answer=next(bits(cols[h-17])) if st==1<<h else 1<<h
            w,loads=state(move|answer,st); assert w+max(loads.values())<64
        assert potential_win(targets)


def degree_five_checks():
    # Each row is (|A|,|T|,deficiency,neutral count,#twos,#threes).
    leftovers = []
    for h in range(16,23):
        pH=64-2*h
        rows=[]
        for d in range(2,pH//4-1):
            for j in range((pH-16)//2+1):
                for t in range(4,h+j-d+1):
                    a=t+d; c=a-j
                    if c<d: continue
                    for n in range(t+1):
                        for m in range(t-n+1):
                            n5=4*d+j+2*n+m
                            if n5>t-n-m: continue
                            weight=2*t+d-2*d-j+2*n+F(m,2)+(32*invpow(c) if j else 0)
                            if weight<32 or (a,t,j,n,m)==(17,15,0,2,0): continue
                            rows.append((a,t,d,j,n,m))
        pairs=set()
        for left,right in combinations_with_replacement(rows,2):
            a,t,d,j,n,m=left; b,u,e,i,o,p=right
            for z in range(min(i,j)+1):
                lo=max(5 if z else 0,z,a+t+b+u-z-64)
                hi=min(t,u,(pH-2*(i+j-z))//4-d-e+z)
                for k in range(lo,hi+1):
                    slack=pH-2*(i+j-z)-4*(d+e+k-z)
                    if 2*(n+o)+m+p>slack+4*k: continue
                    pairs.add((j,i,z,k,n,m,o,p,slack))
        for j,i,z,k,n,m,o,p,slack in pairs:
            assert k==5 and z in (2,3) and j==i==z
            # Neighbors of the common neutrals are all five shared receivers.
            # A shared receiver of internal degree two sees just those two
            # if z=2, so minimality permits at most one such receiver per side.
            cap=1 if z==2 else 0
            assert 2*(max(0,n-cap)+max(0,o-cap))>slack
        leftovers.append(sorted(pairs))
    return leftovers


def repair_check():
    # Exercise the core phase, branching on original vertices, even where
    # (R) is too weak to certify the final open targets. d is the column rank
    # lower bound; the core invariant does not require a row-degree bound.
    stats = dict(switch=0, repair=0, end=0, certified=0)
    def test(m, cols, d):
        rows = open_targets(m,cols)
        closed = closed_targets(m,cols,rows)
        t=m-2*d; X=full(m); Y=full(len(cols)); scale=1<<m
        assert t>=1 and sum(invpow(c.bit_count()) for c in cols)<2
        initial=sum(invpow(r.bit_count()) for r in rows)
        def end(dx,sx,dy,sy,pairs=()):
            assert sy.bit_count()<=t+1
            q=sum(invpow((r&~sy).bit_count()) for i,r in enumerate(rows) if not dx>>i&1 and not r&dy)
            assert q <= (1<<(t+1))*initial
            ss=[sx]
            for mask in pairs: ss=[v|b for v in ss for b in bits(mask)]
            for st in ss:
                assert all(c & ~st or dy>>i&1 for i,c in enumerate(cols))
            if q<F(1,2): stats['certified']+=1
            stats['end']+=1
        @cache
        def turn(dx,sx,dy,sy,last):
            free=X&~(dx|sx); fy=Y&~(dy|sy)
            live=[(i,c,scale>>(c&~sx).bit_count()) for i,c in enumerate(cols) if not dy>>i&1 and not c&dx]
            assert sum(w for _,_,w in live)<2*scale
            misses=[1<<i for i,c,w in live if not c&~sx]
            assert len(misses)<=1 and not sy & sum(misses)
            if misses:
                dy |= misses[0]; fy ^= misses[0]; stats['repair']+=1
            elif free:
                if last and not dy and sy.bit_count()==t+1:
                    dx |= free&-free; free &= free-1
                    bs=list(bits(free)); pairs=[sum(bs[i:i+2]) for i in range(0,len(bs),2)]
                    assert sx.bit_count()+len(pairs)<=d-1
                    stats['switch']+=1; end(dx,sx,dy,sy,pairs); return
                if last:
                    c=cols[last.bit_length()-1]
                    options=free if c&dx else free&c
                    assert options
                    move=options&-options
                else:
                    move=max(bits(free),key=lambda b: sum(w for _,c,w in live if c&b))
                dx|=move; free^=move
            assert all(c&dx or dy>>i&1 for i,c in enumerate(cols) if sy>>i&1 or not c&free)
            if not free: end(dx,sx,dy,sy); return
            for b in bits(free): turn(dx,sx|b,dy,sy,0)
            for b in bits(fy): turn(dx,sx,dy,sy|b,b)
        turn(0,0,0,0,0)
        if initial*(1<<(t+1))<F(1,2): assert potential_win(closed)
    for i,j in combinations(range(10),2):
        cols=[sum(1<<x for x in p) for p in combinations(range(5),2)]
        test(5,[cols[i],cols[j],full(5),full(5)],2)
    # All six pairs on four of five vertices: a completed center really can
    # need repair in this phase. Also allow a larger core and repeated types.
    test(5,[sum(1<<i for i in p) for p in combinations(range(4),2)],2)
    test(6,[3,3,12,48,15,60],2)
    # Dense rows, but a low column sets the exact minimum degree.
    test(5,[3]+[31]*6,2)
    assert all(stats.values()), stats
    return stats


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O; checks use assertions.')
    cubes = cube_search()
    assert cubes[:5] == [120,104,84,60,104]
    assert cubes[5:] == [32,60,32]
    print('Cube-spoke games at 35 and 36:', cubes[:5], cubes[5:])
    third_round_bounds()
    assert small_crowns_second()==[0,0,10,386]
    isolation_checks()
    local_board_checks()
    leftovers=degree_five_checks()
    assert leftovers==[[(2,2,2,5,2,0,2,0,0),(3,3,3,5,2,0,2,0,2)],
                       [(3,3,3,5,2,0,2,0,0)]]+[[] for _ in range(5)]
    print('35-vertex cuts and local boards verified; all degree-five rows at 66 excluded.')
    print('Core/repair phase checks:',repair_check())
    assert crown_search() == 89
    print('35-vertex four-block search: 89 Dominator wins.')
    profiles = profile_search()
    assert profiles == [2010,185,21,3,185,52,52]
    print('Residual-profile cycle/chord games:', profiles)
    print('Degree profiles before the isolating-cut/local-board exclusions:', profile_checks())
    shore_checks()
    slack_boards()
    print('Near-equality board checks passed.')
    c5 = search()
    assert c5 == 491
    print('34-vertex degree-four C5 blow-up minimax:', c5)
    hubs = hub_search()
    assert hubs == {12: 2592, 14: 2916, 'three hubs': 5646}
    print('Hub-board minimax (34 vertices by hub degree, 35 with three hubs):', hubs)
    order_checks()
    print('Hub degree, small cut, and higher-degree bounds: passed.')
    print('Small two-opening certificates checked against actual games:', deficiency_check())
    equality_check()
    twin_check()
    scalar_checks()
    print('Exact scalar and switch estimates: passed.')
    print('Small bipartite games won by Dominator (minimax):', small_games())
    f, s = strategy_check()
    print(f'39-vertex phase tree: {f} exhausted-X lines, {s} deviations certified.')
    print('40-vertex construction: trapping transversals checked:', sharp_check())
