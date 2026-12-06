"""Exact finite checks for PROOF.md. Run with Python 3.12, no dependencies."""
from fractions import Fraction
from itertools import combinations, permutations, product
from math import ceil, isqrt
from functools import cache


def det(v, w):
    return v[0] * w[1] - v[1] * w[0]


def rounds(A, last):
    """Read both scores independently from the zero-start counts (priority = list order)."""
    m, n = len(A), len(A[0])
    x, y = [0] * m, [0] * n
    for t in range(last + 1):
        row = [sum(a * b for a, b in zip(line, y)) for line in A]
        col = [sum(a * b for a, b in zip(line, x)) for line in zip(*A)]
        i, j = row.index(max(row)), col.index(min(col))
        yield t, i, j, row[i] - col[j]  # t times the empirical gap
        x[i] += 1
        y[j] += 1


def small(A, V, move, gap_factor):
    M = max(abs(det(v, w)) for v in V for w in V)
    S = (0, 0)
    path = []
    for t, i, j, numerator in rounds(A, 24):
        v = move(i, j)
        h = max(det(w, S) for w in V)
        assert v in V and h == det(v, S) and numerator == gap_factor * h
        assert h >= 0 and h * h <= 225 * M * M * t
        assert numerator * numerator <= 900 * t
        if t:
            L = 1 + isqrt(t - 1)
            assert L * L >= t and (L - 1)**2 < t and h <= (7 * L + 1) * M
            assert (7 * L + 1)**2 <= 225 * t
            assert 0 <= h - path[-1][2] <= M
        path.append((v, S, h))
        S = (S[0] + v[0], S[1] + v[1])

    # Test every interval of the sample satisfying the open-half-plane hypothesis.
    for s, (u, _, h0) in enumerate(path):
        for _, state, h1 in path[s:]:
            if det(u, state) <= 0:
                break
            assert h1 - h0 <= 6 * M


def small_rank_one():
    count = 0
    for m, n in product((2, 3), repeat=2):
        for c in product((-1, 0, 1), repeat=m):
            for d in product((-1, 0, 1), repeat=n):
                A = [[a * b for b in d] for a in c]
                V = list(product(c, d))
                small(A, V, lambda i, j: (c[i], d[j]), 1)
                count += 1
    return count


def small_skew():
    count = 0
    for n in (2, 3, 4):
        pairs = list(combinations(range(n), 2))
        for upper in product((-1, 0, 1), repeat=len(pairs)):
            A = [[0] * n for _ in range(n)]
            for (i, j), a in zip(pairs, upper):
                A[i][j], A[j][i] = a, -a
            if any(upper):
                p, q = next((i, j) for i, j in pairs if A[i][j])
                d = A[p][q]
                V = [(r[p], r[q] // d) for r in A]  # d = +/-1
            else:
                V = [(0, 0)] * n
            if not all(A[i][j] == det(V[i], V[j]) for i, j in pairs):
                # A planar factorization is necessary for nonzero rank <= 2.
                assert n == 4 and A[0][1]*A[2][3]-A[0][2]*A[1][3]+A[0][3]*A[1][2] != 0
                continue

            def move(i, j):
                assert i == j
                return V[i]

            small(A, V, move, 2)
            count += 1
    return count


def T(m):
    return 8 * m * m + 6 * m


def lower_example(skew, n, circuits):
    if skew:
        V = list(product((1, -1), repeat=2))
        V.extend([V[-1]] * (n - len(V)))
        # All determinants of square corners are even.
        A = [[Fraction(det(v, w), 2) for w in V] for v in V]
    else:
        c = [1] + [-1] * (n - 1)
        A = [[a * b for b in c] for a in c]
    assert max(abs(a) for line in A for a in line) == 1
    play = rounds(A, T(circuits))
    X = Y = t = 0
    for m in range(circuits):
        r = 4 * m
        assert (t, X, Y) == (T(m), 0, r)
        assert T(m+1) - t == 4 * r + 14
        assert T(m+1) == 8*m*m + 22*m + 14
        if m:
            assert T(m+1) <= 44*m*m <= 64*m*m
        else:
            assert T(1) == 14
        for dx, dy, length, end in (
            (1, 1, 1, (1, r+1)), (1, -1, r+1, (r+2, 0)),
            (1, -1, 1, (r+3, -1)), (-1, -1, r+3, (0, -r-4)),
            (-1, 1, r+4, (-r-4, 0)), (1, 1, r+4, (0, r+4)),
        ):
            for _ in range(length):
                s, i, j, numerator = next(play)
                assert t == s and numerator == abs(X) + abs(Y)
                if skew:
                    assert i == j and (dx, dy) == V[i]
                else:
                    assert (dx, dy) == (c[i], c[j])
                assert dx == (1 if Y >= 0 else -1) and dy == (1 if X <= 0 else -1)
                assert t <= 4 * numerator**2 and numerator**2 <= 900 * t
                if t == 1:
                    assert numerator == 2
                X, Y, t = X + dx, Y + dy, t + 1
            assert (X, Y) == end
    s, _, _, numerator = next(play)
    assert s == t == T(circuits) and numerator == 4 * circuits
    assert t <= 4 * numerator**2 and numerator**2 <= 900 * t


def echelon(matrix):
    rows = [list(map(Fraction, row)) for row in matrix]
    piv = []
    for j in range(len(rows[0]) if rows else 0):
        k = len(piv)
        i = next((i for i in range(k, len(rows)) if rows[i][j]), None)
        if i is None:
            continue
        rows[k], rows[i] = rows[i], rows[k]
        rows[k] = [x / rows[k][j] for x in rows[k]]
        for i in range(len(rows)):
            if i != k and rows[i][j]:
                c = rows[i][j]
                rows[i] = [x - c*y for x, y in zip(rows[i], rows[k])]
        piv.append(j)
    return rows, piv


def rank(A):
    return len(echelon(A)[1])


def centered(A):
    return [[v - row[0] - w + A[0][0] for v, w in zip(row, A[0])] for row in A]


def joint(A):
    pairs = list(product(range(len(A)), range(len(A[0]))))
    return tuple(tuple(A[i][l]-A[k][j] for k, l in pairs) for i, j in pairs)


def exhaustive():
    for n, alphabet, target, witness, when in (
        (2, (-1, 0, 1), 8, (-1,-1,1,-1), 2),
        (3, (0, 1), 4, (0,0,0,1,0,0,1,1,0), 4),
    ):
        hit = False
        for entries in product(alphabet, repeat=n*n):
            A = [entries[i:i+n] for i in range(0, len(entries), n)]
            B = joint(A)
            r = rank(centered(A))
            assert rank(centered(B)) == 2*r and r < n
            score = [0] * len(B)
            for t, i, j, h in rounds(A, 256):
                assert score.index(max(score)) == i*n+j and max(score) == h
                assert h*h <= target*t
                if entries == witness and t == when:
                    assert h*h == target*t
                    hit = True
                score = [s + row[i*n+j] for s, row in zip(score, B)]
        assert hit
        print(f'Exhaustive {n}x{n}: {len(alphabet)**(n*n)} games, max t*g^2 = {target} through t=256.')


def search_five():
    # All labeled ternary skew matrices, common list priority. During a run
    # only slope +1 can pass the stationary leader (or tie with priority).
    n, T = 5, 32768
    pairs = list(combinations(range(n), 2))
    peak = -1
    for upper in product((-1, 0, 1), repeat=len(pairs)):
        A = [[0]*n for _ in range(n)]
        for (i,j), a in zip(pairs, upper):
            A[i][j], A[j][i] = a, -a
        s, z = [0]*n, [0]*n
        t = 0
        while t < T:
            H = max(s)
            i = s.index(H)
            h = T-t
            for j, row in enumerate(A):
                if row[i] == 1:
                    h = min(h, H-s[j]+int(j>i))
            assert h >= 1
            z[i] += h
            t += h
            s = [v + h*row[i] for v,row in zip(s,A)]
            # Verify the last decision in this batch; the first one was i.
            assert all(v-row[i] <= H-int(j<i) for j,(row,v) in enumerate(zip(A,s)))
        assert s == [dot(row,z) for row in A] and sum(z) == T
        peak = max(peak, max(s))
        if upper == (-1,-1,1,1,-1,-1,1,-1,-1,-1):
            for t, i, j, h in rounds(A, T):
                assert i == j
            assert h == 2*max(s) == 410
    assert peak == 205
    print('5x5 common-priority search: all 59049 ternary skew games, maximum height 205 at t=32768.')


def submatrix(B, J):
    return tuple(tuple(B[i][j] for j in J) for i in J)


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


@cache
def geometry(B):
    # The rows of the centered matrix represent the quotient points as
    # linear functionals via omega. Keep independent columns for coordinates.
    n = len(B)
    M = max(abs(x) for row in B for x in row)
    P = centered(B)
    piv = echelon(P)[1]
    r, rem = divmod(len(piv), 2)
    assert rem == 0 and all(B[i][j] == -B[j][i] for i, j in product(range(n), repeat=2))
    F = [[1]+[row[j] for j in piv] for row in P]  # homogeneous coordinates
    W = [v+[row[0]] for v, row in zip(F, B)]
    graph = rank(W) == len(piv)+1
    assert rank(F) == 2*r+1 and rank(W) == 2*r+1+int(not graph)
    if not r:
        assert all(B[i][j] == B[i][0]-B[j][0] for i, j in product(range(n), repeat=2))
        return r, graph, M, M, {}, 0

    child = 0
    for size in range(1, n):
        for J in combinations(range(n), size):
            if graph and rank([F[i] for i in J]) == len(piv)+1:
                continue
            if not graph and rank([W[i] for i in J]) == len(piv)+2:
                continue
            rj, gj, _, cj, _, _ = geometry(submatrix(B, J))
            assert rj < r or (not graph and gj and rj == r)
            if rank([F[i] for i in J]) < len(piv)+1:
                assert rj < r
            child = max(child, cj)
    rows = F if graph else W
    d = len(rows[0])
    bases = {}
    K = Q = 0
    for D in combinations(range(n), d):
        aug = [rows[i]+[int(k == l) for l in range(d)] for k, i in enumerate(D)]
        reduced, pivots = echelon(aug)
        if pivots != list(range(d)):
            continue
        inverse = [row[d:] for row in reduced]
        if graph:
            lam = [[dot(row, col) for col in zip(*inverse)] for row in rows]
            for i, weights in enumerate(lam):
                assert sum(weights) == 1
                assert [dot(weights, col) for col in zip(*(W[j] for j in D))] == W[i]
                K = max(K, sum(map(abs, weights)))
            bases[D] = lam
        else:
            eta = inverse[-1]
            assert [dot(eta, col) for col in zip(*(W[j] for j in D))] == [0]*(d-1)+[1]
            bases[D] = eta
            Q += 2*ceil(M*sum(map(abs, eta)))+1
    assert bases
    C = (2*len(bases)*(4*K+1)*M+2*(M+child) if graph else 8*(2*Q+1)*(M+child))
    return r, graph, M, C, bases, (K if graph else Q)


def check_gain(B, bias, T):
    r, graph, M, C, bases, kq = geometry(B)
    n = len(B)
    scores, leaders = [], []
    z = [0]*n
    for t in range(T+1):
        s = tuple(b+dot(row, z) for b, row in zip(bias, B))
        i = s.index(max(s))
        if t:
            assert 0 <= max(s)-max(scores[-1]) <= M
            assert (max(s)-max(bias))**(r+1) <= C**(r+1)*t**r
        scores.append(s)
        leaders.append(i)
        z[i] += 1
    if not r:
        assert max(scores[-1])-max(bias) <= B[leaders[-1]][0]-B[leaders[0]][0] <= M
        return

    if graph:
        # Integer ceiling of T^(r/(r+1)).
        L = next(l for l in range(1, T+1) if l**(r+1) >= T**r)
        assert (L-1)**(r+1) < T**r and L**(r+1) <= 2**(r+1)*T**r
        first = {}
        for u in range(0, T, L):
            v = min(T, u+L)
            J = tuple(sorted(set(leaders[u:v])))
            label = next((D for D in bases if set(D).issubset(J)), None)
            if label is not None:
                D = label
                assert all(max(scores[u])-scores[u][i] <= M*L for i in D)
                start = first.setdefault(D, u)
                diff = [y-x for x, y in zip(scores[start], scores[u])]
                assert sum(diff[i] for i in leaders[start:u]) == 0
                for i, lam in enumerate(bases[D]):
                    assert diff[i] == dot(lam, [diff[j] for j in D])
                    assert abs(diff[i]-diff[D[0]]) <= 2*M*L*kq
                assert max(scores[v])-max(scores[start]) <= (4*kq+1)*M*L
                continue
            rj, _, _, cj, _, _ = geometry(submatrix(B, J))
            assert rj < r
            check_restriction(scores, J, u, v, rj, cj, M)
    else:
        # Powers of two, exactly the bisections in the proof.
        assert not T & (T-1)
        nodes = [0]
        h = T
        while nodes:
            split = []
            uses = dict.fromkeys(bases, 0)
            for u in nodes:
                J = tuple(sorted(set(leaders[u:u+h])))
                full = False
                for D, eta in bases.items():
                    if not set(D).issubset(J):
                        continue
                    full = True
                    uses[D] += 1
                    tau = -dot(eta, [bias[i] for i in D])
                    assert u-tau == dot(eta, [scores[u][i] for i in D])
                    assert abs(u-tau) <= h*M*sum(map(abs, eta))
                if full:
                    assert h > 1
                    split.extend((u, u+h//2))
                else:
                    rj, gj, _, cj, _, _ = geometry(submatrix(B, J))
                    assert rj < r or gj and rj == r
                    check_restriction(scores, J, u, u+h, rj, cj, M)
            assert len(nodes) <= 2*kq+1 and len(split) <= 2*kq
            assert all(c <= 2*ceil(M*sum(map(abs, bases[D])))+1 for D,c in uses.items())
            h //= 2
            nodes = split


def check_restriction(scores, J, u, v, rj, cj, M):
    H = max(scores[u])
    h1 = max(scores[v][i] for i in J)
    assert H == max(scores[u][i] for i in J) and 0 <= max(scores[v])-h1 <= M
    assert 0 <= h1-H and (h1-H)**(rj+1) <= cj**(rj+1)*(v-u)**rj


def gain_examples():
    games = []
    for n in (2, 3, 4):
        pairs = list(combinations(range(n), 2))
        for upper in product((-1, 0, 1), repeat=len(pairs)):
            B = [[0]*n for _ in range(n)]
            for (i,j), v in zip(pairs, upper):
                B[i][j], B[j][i] = v, -v
            games.append(tuple(map(tuple, B)))
    # Test the graph and non-graph steps also at rank four, and on
    # joint-action matrices (including a genuinely rectangular game).
    for n in (5, 6):
        games.append(tuple(tuple((j>i)-(i>j) for j in range(n)) for i in range(n)))
    games.append(joint([[1, 3, 0], [3, -1, 2]]))
    games.append(joint([[1,0,0], [0,1,0], [0,0,1]]))
    kinds = set()
    for B in games:
        n = len(B)
        r, graph, *_ = geometry(B)
        kinds.add((r, graph))
        assert 1+r <= 1+(n-1)//2
        for b in ((0,)*n, tuple(Fraction(i, n) for i in range(n))):
            check_gain(B, b, 128)
    assert {(1,False), (1,True), (2,False), (2,True)} <= kinds
    for m in range(2, 12):
        A = [[a*b for b in [1]+[-1]*(m-1)] for a in (1,-1)]
        assert rank(centered(A)) == 1
        for t,i,j,h in rounds(A, 128):
            assert j < 2 and t <= 4*h*h
    print(f'Rank induction checked on {len(games)} skew score systems with zero and biased starts.')


# Follow-up 2: finite reduction and all-time run certificates.
def count_scores(A, C, x, y):
    return [dot(row, y) for row in A], [dot(col, x) for col in C]


def next_run(A, C, x, y):
    """Maximal joint best-response run; None means the run never ends."""
    u, v = count_scores(A, C, x, y)
    i, j = u.index(max(u)), v.index(min(v))
    offsets = []
    for k, a in enumerate(C[j]):
        slope = a - A[i][j]
        if slope > 0:
            offsets.append((u[i]-u[k]+int(k>i)+slope-1)//slope)
    for l, a in enumerate(A[i]):
        slope = A[i][j] - a
        if slope > 0:
            offsets.append((v[l]-v[j]+int(l>j)+slope-1)//slope)
    assert not offsets or min(offsets) > 0
    return i, j, min(offsets, default=None), u[i]-v[j]


def grid_round2():
    for n, alphabet, peak, multiplicity in [(3, (-1,0,1), 140, 2), (4, (0,1), 96, 4)]:
        best, hits = -1, 0
        for a in product(alphabet, repeat=n*n):
            A = [a[i:i+n] for i in range(0, n*n, n)]
            C = list(zip(*A))
            x, y = [0]*n, [0]*n
            t = 0
            while t < 4096:
                i, j, h, _ = next_run(A, C, x, y)
                s = 4096-t if h is None else min(h, 4096-t)
                x[i] += s
                y[j] += s
                t += s
            u, v = count_scores(A, C, x, y)
            H = max(u)-min(v)
            if H > best:
                best, hits = H, 0
            hits += (H == best)
            if H == peak:  # replay every terminal maximizer one round at a time
                assert H == list(rounds(A, 4096))[-1][-1]
        assert (best, hits) == (peak, multiplicity)
        print(f'Exact {n}x{n} search at t=4096: max numerator {best}, {hits} maximizers.')


def decision_margins(A, C, x, y, i, j):
    u, v = count_scores(A, C, x, y)
    return ([u[i]-w-int(k<i) for k,w in enumerate(u)] +
            [w-v[j]-int(l<j) for l,w in enumerate(v)]), u[i]-v[j]


def affine_certificate(A, C, x0, y0, first, second, K):
    """Return lim H^2/t only on a polynomial proof; None if it fails."""
    X, Y = [0]*len(x0), [0]*len(y0)
    U, V = X[:], Y[:]
    for (i,j,h), (ii,jj,g) in zip(first, second):
        if (i,j) != (ii,jj) or g < h:
            return None
        X[i] += h
        Y[j] += h
        U[i] += g-h
        V[j] += g-h
    # These three evaluations represent degree <= 2 in the cycle index k.
    states = [([v+k*b+(k*(k-1)//2)*d for v,b,d in zip(x0,X,U)],
               [v+k*b+(k*(k-1)//2)*d for v,b,d in zip(y0,Y,V)]) for k in range(3)]
    limits = []
    for (i,j,h), (_,_,g) in zip(first, second):
        samples = []
        for k,(x,y) in enumerate(states):
            m, H = decision_margins(A, C, x, y, i, j)
            t, s = sum(x), h+k*(g-h)
            x[i] += s-1
            y[j] += s-1
            e, _ = decision_margins(A, C, x, y, i, j)
            samples.append(m + e + [H, K*t-H*H])
            x[i] += 1
            y[j] += 1
        H0,H1,H2 = (row[-2] for row in samples)
        if H2-2*H1+H0:  # before treating K*t-H^2 as quadratic
            return None
        if any(a < 0 or b-a < 0 or c-2*b+a < 0 for a,b,c in zip(*samples)):
            return None
        d = sum(U)
        if not d and H1 != H0:
            return None
        limits.append(Fraction(2*(H1-H0)**2, d) if d else 0)
    if len(set(limits)) != 1:
        return None
    return limits[0]


def tail_certificate(C, K):
    A = tuple(zip(*C))
    x, y = [0]*len(A), [0]*len(C)
    starts, runs = [], []
    for _ in range(300):
        i, j, h, H = next_run(A, C, x, y)
        assert H*H <= K*sum(x)
        if h is None:
            return 0
        starts.append((tuple(x), tuple(y)))
        runs.append((i,j,h))
        x[i] += h
        y[j] += h
        for p in (4,6,12,8,2,16,24,20,36,48):
            if len(runs) < 2*p or runs[-1][:2] != runs[-p-1][:2]:
                continue
            val = affine_certificate(A, C, *starts[-2*p], runs[-2*p:-p], runs[-p:], K)
            if val is not None:
                return val
    return None


def binary_shapes():
    cube = tuple(product((0,1), repeat=3))
    for m, target in zip(range(4,9), (6,4,4,3,3)):
        largest = 0
        for R in combinations(cube, m):
            b,c,d = zip(*R)
            span = [[1]*m, [v-u for u,v in zip(b,c)], [v-u for u,v in zip(b,d)]]
            r = rank(span)
            size = sum(rank(span+[[v-u for v,u in zip(z,b)]]) == r
                       for z in product((0,1), repeat=m))
            largest = max(largest, size)
        assert largest == target


def binary_all_time():
    binary_shapes()
    limits = set()
    total = 0
    for n in range(1,9):
        for C in permutations(product((0,1), repeat=3), n):
            val = tail_certificate(C, 5)
            assert val is not None
            limits.add(val)
            total += 1
    assert total == 109600
    assert limits == {0, Fraction(1,2), Fraction(16,27), Fraction(8,9), Fraction(32,27)}
    print('All 3-row binary games: certified 109600 reduced column lists, 5 exact limiting ratios.')

    D = ((1,0,0,0),(0,0,1,1),(0,1,0,1),(0,1,1,0))
    exceptional_forms = set()
    for base in (D, tuple(tuple(1-a for a in row) for row in zip(*D))):
        for rows in permutations(base):
            exceptional_forms.update(permutations(zip(*rows)))  # column lists
    missed = 0
    cube = tuple(product((0,1), repeat=4))
    # Mixed rank is independent of column order; compute once per column set.
    low = {Z for n in (4,5,6) for Z in combinations(cube, n) if rank(centered(Z)) <= 2}
    for C in product(cube, repeat=4):
        rank2 = len(set(C)) < 4 or tuple(sorted(C)) in low
        val = tail_certificate(C, 5 if rank2 else 6)
        if val is None:
            assert not rank2 and C in exceptional_forms
            missed += 1
        elif rank2:
            limits.add(val)
    assert missed == 184
    for n in (5,6):
        count = 0
        for Z in low:
            if len(Z) == n and len(set(zip(*Z))) == 4:
                for C in permutations(Z):
                    val = tail_certificate(C, 5)
                    assert val is not None
                    limits.add(val)
                    count += 1
        assert count == 2160
    assert max(limits) == Fraction(9,4)
    # Sharpness witnesses, including their actual priority orders.
    staircase = ((1,1,1),(0,1,1),(0,0,1),(0,0,0))
    assert list(rounds(tuple(zip(*staircase)), 5))[-1][-1] == 5
    cycle = ((1,1,0,0),(0,1,1,0),(0,0,1,1),(1,0,0,1))
    assert rank(centered(cycle)) == 2 and tail_certificate(cycle, 5) == Fraction(9,4)
    for n, K, worst in ((1,0,0), (2,2,Fraction(1,2)), (3,4,Fraction(32,27))):
        vals = [tail_certificate(C, K) for C in product(product((0,1), repeat=n), repeat=n)]
        assert None not in vals and max(vals) == worst
        # All-time constant attained by the strictly lower triangular matrix
        # (including the constant zero game for n=1).
        lower = [[int(i > j) for j in range(n)] for i in range(n)]
        t = max(1, 2*n-2)
        assert list(rounds(lower, t))[-1][-1]**2 == K*t
    print('Binary mixed rank <=2: H^2 <= 5t; largest limiting H^2/t = 9/4.')
    print('Binary 4x4: all-time certificates for 65352 of 65536, other 184 in one structural class.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('assertions must be enabled')
    grid_round2()
    binary_all_time()
    exhaustive()
    search_five()
    gain_examples()
    # Action counts quoted in the source comparison (not needed in the planar proof).
    for k in range(3, 100):
        assert (k+2)**2 - 9 - ((k+1)**2 - 9) == 2*k + 3
        assert (k+2)**2 - 5 - ((k+1)**2 - 5) == 2*k + 3
    assert 4**2 - 9 == 7
    a, b = small_rank_one(), small_skew()
    print(f'All {a} small outer-product games and {b} planar skew games passed (including zero games).')
    for skew, n in ((False, 2), (False, 5), (True, 4), (True, 6)):
        lower_example(skew, n, 24)
    print(f'Sharpness: both fixed-order examples and padded copies verified step by step through t={T(24)}.')
