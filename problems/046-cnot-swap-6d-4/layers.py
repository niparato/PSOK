"""Free within-block row operations: finite relaxation on selected cuts."""
from functools import cache


def outer(z, x):
    return (x if z & 1 else 0) | ((x << 2) if z & 2 else 0)


def adjoin(mask, v):
    return mask | sum(((mask >> j) & 1) << (j ^ v) for j in range(4))


empty = (1, 1, 0)


def put(block, c):
    x, z = c & 3, c >> 2
    l, h, p = block
    return adjoin(l, x), adjoin(h, z), p ^ outer(z, x)


blocks = [empty]
index = {empty: 0}
for b in blocks:
    for c in range(16):
        v = put(b, c)
        if v not in index:
            index[v] = len(blocks)
            blocks.append(v)

# opt[block] enumerates possible (slot color, remaining block).
opt = [[] for _ in blocks]
put_id = []
for k, b in enumerate(blocks):
    row = [index[put(b, c)] for c in range(16)]
    put_id.append(row)
    for c, j in enumerate(row):
        opt[j].append((c, k))


@cache
def change(a, send, recv, target):
    if target:
        return tuple({put_id[k][c ^ recv] for c, k in opt[a] if c >> 2 == send})
    return tuple({put_id[k][c ^ (recv << 2)] for c, k in opt[a] if c & 3 == send})


@cache
def labeled(a,b):
    return [(16*o+4*z+x,aa,bb) for o in (0,1) for x in range(4) for z in range(4)
            for aa in change(a, z if o else x, x if o else z, bool(o))
            for bb in change(b, x if o else z, z if o else x, not o)]


def half(a,b,m):
    paths = {(a,b): {()}}
    for i in range(1,m+1):
        new = {}
        for (v,w), words in paths.items():
            for e,vv,ww in labeled(v,w):
                if (vv,ww) not in new:
                    new[vv,ww] = set()
                new[vv,ww].update(s+(e,) for s in words)
        paths = new
    return paths


@cache
def traces(m):
    a,b = put_id[0][5], put_id[0][10]
    left = half(a,b,m//2)
    right = half(b,a,m-m//2)
    return {l+r[::-1] for k in left.keys() & right.keys() for l in left[k] for r in right[k]}


@cache
def middle_change(b,e,side):
    # side=0 for the cut to our left, side=1 for the cut to our right
    x,z = e&3,(e>>2)&3
    target = (e>>4) == side
    return change(b,z if target else x,x if target else z,target)


def half_images(left,right,length):
    tries = []
    left_masks = {}
    for side,words in enumerate((left,right)):
        trie = {}
        for i,w in enumerate(words):
            for j in range(min(length,len(w))+1):
                p = w[:j]
                if side == 0:
                    left_masks[p] = left_masks.get(p,0) | (1<<i)
                if j < len(w):
                    trie.setdefault(p,set()).add(w[j])
        tries.append(trie)
    states = {((),(),0)}
    for _ in range(length):
        nxt = set()
        for l,r,b in states:
            for e in tries[0].get(l,()):
                nxt.update((l+(e,),r,t) for t in middle_change(b,e,0))
            for e in tries[1].get(r,()):
                nxt.update((l,r+(e,),t) for t in middle_change(b,e,1))
        states = nxt
    image = {}
    for l,r,b in states:
        by_b = image.setdefault(r,{})
        by_b[b] = by_b.get(b,0) | left_masks[l]
    return image


def image(left,right):
    if not left or not right:
        return set()
    left = list(left)
    n = len(left[0])+len(next(iter(right)))
    f = half_images(left,right,n//2)
    g = half_images([w[::-1] for w in left],[w[::-1] for w in right], n-n//2)
    out = set()
    for r in right:
        for i in range(len(r)+1):
            a,b = f.get(r[:i],{}),g.get(r[i:][::-1],{})
            if any(mask & b.get(t,0) for t,mask in a.items()):
                out.add(r)
                break
    return out


def critical_patterns():
    if [len(traces(i)) for i in range(6)] != [0,0,0,2,80,2548]:
        raise AssertionError('single-cut trace counts')
    def extend(p, deficit, words):
        if deficit >= 5:
            yield p
            return
        for k in (3,4,5):
            w = image(words,traces(k)) if p else traces(k)
            if w:
                yield from extend(p+(k,), deficit+6-k, w)
    return set(extend((),0,None))
