"""Exact shared-prefix strategy search on a finite adversary tree."""
from itertools import product
from functools import lru_cache


def search(depth=4, weights=(1, 2, 3), units=6, num=7, den=12):
    # Rooted labelled by birth; generate every possible adversary move. A
    # losing predecessor-to-prefix transition witnesses failure of a policy,
    # not impossibility for arbitrary fractional policies off this grid.
    @lru_cache(None)
    def matching_data(edges):
        pairs = [(1 << p) | (1 << (i+1)) for i, (p, _) in enumerate(edges)]
        best = 0
        for mask in range(1 << len(edges)):
            used = val = 0
            for i, (ends, (_, w)) in enumerate(zip(pairs, edges)):
                if mask >> i & 1:
                    if used & ends:
                        break
                    used |= ends
                    val += w
            else:
                best = max(best, val)
        return pairs, best

    @lru_cache(None)
    def winning(edges, mass):
        if len(edges) == depth:
            return True
        for p, w in product(range(len(edges)+1), weights):
            ext = edges + ((p, w),)
            pairs, opt = matching_data(ext)
            # At the old endpoint only, discard arbitrary old units. Off that
            # endpoint decreases can be postponed. Fill all remaining units:
            # any excess can always be removed on a later conflict.
            inc = [i for i, ends in enumerate(pairs[:-1]) if ends & (1 << p)]
            for keep in product(*(range(mass[i]+1) for i in inc)):
                m = list(mass) + [units - sum(keep)]
                for i, k in zip(inc, keep):
                    m[i] = k
                assert all(0 <= a <= b for a,b in zip(m,mass)) and 0 <= m[-1] <= units
                assert all(sum(k for k,e in zip(m,pairs) if e & (1 << v)) <= units
                           for v in range(len(ext)+1))
                if den * sum(k*wt for k,(_,wt) in zip(m,ext)) >= num*units*opt and winning(ext,tuple(m)):
                    break
            else:
                return False
        return True

    assert winning((), ())
    print(f'Finite search: winning {num}/{den} policy through depth {depth} on {weights}.')


if __name__ == '__main__':
    search()
