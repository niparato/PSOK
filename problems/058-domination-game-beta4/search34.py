from itertools import combinations
from functools import cache

def search():
    count=0
    for cuts in combinations(range(1,34),4):
        a=tuple(j-i for i,j in zip((0,)+cuts,cuts+(34,)))
        if min(a[(i-1)%5]+a[(i+1)%5] for i in range(5))!=4: continue
        if any(b[i:]+b[:i]<a for b in (a,a[::-1]) for i in range(5)): continue
        bags=[((1<<t)-1)<<sum(a[:i]) for i,t in enumerate(a)]
        targets=[u|bags[(i-1)%5]|bags[(i+1)%5] for i in range(5) for j in range(a[i]) for u in [1<<(sum(a[:i])+j)]]
        assert len(targets)==34 and min(t.bit_count() for t in targets)==5
        @cache
        def win(d,s):
            if all(t&d for t in targets): return True
            if any(t&s==t for t in targets): return False
            turn=d.bit_count()==s.bit_count()
            for bag in bags:
                free=bag&~(d|s)
                if not free: continue
                u=free&-free
                if (win(d|u,s) if turn else win(d,s|u))==turn: return turn
            return not turn
        assert win(0,0),a
        win.cache_clear()
        count+=1
    return count



def hub_search():
    from itertools import product
    from collections import Counter
    counts = Counter()
    for a in product((1, 2, 3), repeat=10):
        if sum(a) != 16 or any(b[i:]+b[:i] < a for b in (a, a[::-1]) for i in range(10)):
            continue
        ds = [a[i-1]+a[(i+1)%10] for i in range(10)]
        if not all(t in (3, 4) for t in ds):
            continue
        bags = [((1<<t)-1) << sum(a[:i]) for i, t in enumerate(a)]
        bags += [b << 16 for b in bags]
        def check(hoods):
            closed = []
            for i, b in enumerate(bags):
                while b:
                    v = b & -b
                    b ^= v
                    closed.append(v | bags[i-1] | bags[(i+1)%20] |
                                  sum(1<<(32+j) for j, hood in enumerate(hoods) if hood & v))
            closed.extend((1<<(32+j)) | hood for j, hood in enumerate(hoods))
            assert all(t.bit_count()==5 for t in closed[:32]) and len(closed)==32+len(hoods)
            assert all(((closed[i]>>j)^(closed[j]>>i)) & 1 == 0 for i in range(len(closed)) for j in range(i))
            assert potential_win(closed), (a, hoods)

        for ns in product(*(range(t+1) if d == 3 else (0,) for t, d in zip(a, ds))):
            hoods = [0, 0]
            for i in range(10):
                if ds[i] == 3:
                    x = ((1<<ns[i])-1) << sum(a[:i])
                    y = bags[i] ^ x
                    hoods[0] |= x | (y<<16)
                    hoods[1] |= y | (x<<16)
            assert hoods[0].bit_count() == hoods[1].bit_count() in (12,14)
            assert not hoods[0] & hoods[1]
            check(hoods)
            counts[hoods[0].bit_count()] += 1

        deficient = [i for i,d in enumerate(ds) if d == 3]
        for colors in product(range(3), repeat=len(deficient)):
            # Name the first color zero, using the cyclic relabeling of hubs.
            if colors[0] != 0: continue
            hoods = [0, 0, 0]
            for i, j in zip(deficient, colors):
                hoods[j] |= bags[i]
                hoods[(j+1)%3] |= bags[i+10]
            if min(hood.bit_count() for hood in hoods) <= 4: continue
            check(hoods)
            counts['three hubs'] += 1
    return dict(counts)


def potential_win(closed):
    scale = 1 << max(t.bit_count() for t in closed)
    board = (1<<len(closed))-1
    def solve(d, s, first):
        alive = [t & ~s for t in closed if not t & d]
        if 0 in alive: return False
        weights = [scale >> t.bit_count() for t in alive]
        if sum(weights)*(1 if first else 2) < scale: return True
        free = board ^ (d|s)
        loads = []
        while free:
            b = free & -free
            free ^= b
            loads.append((sum(w for t,w in zip(alive, weights) if t&b), b))
        for _, b in sorted(loads, reverse=True):
            outcome = solve(d|b,s,False) if first else solve(d,s|b,True)
            if outcome == first: return first
        return not first
    return solve(0,0,True)
