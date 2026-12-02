"""Exact coefficient checks for the characteristic-two circuits; no evaluation modulo x^q-x."""
from itertools import product


def require(condition, message):
    if not condition:
        raise AssertionError(message)


# Lists are coefficient vectors, low degree first. In both coefficient rings
# addition is XOR (symmetric difference in the symbolic check).
def add(*terms):
    out = []
    for term in terms:
        for j, c in enumerate(term):
            if j == len(out):
                out.append(c)
            else:
                out[j] ^= c
    return out


def multiply(u, v, times, zero):
    out = [zero] * (len(u) + len(v) - 1)
    for j, a in enumerate(u):
        for k, b in enumerate(v):
            out[j + k] ^= times(a, b)
    return out


def circuit(params, mul, x):
    a, e, k, d, h, f, g, i = ([c] for c in params)
    y = mul(x, add(x, a))
    z = mul(x, y)
    t = mul(add(z, d), add(z, y, k, d))
    u = mul(add(y, e), add(t, f))
    v = mul(add(z, g), add(x, h))
    return add(u, v, i), t


def inverse(target, times, zero, one, formal=False):
    def mul(p, q):
        return multiply(p, q, times, zero)

    x = [zero, one]
    a = target[7] ^ one
    y = mul(x, add(x, [a]))
    z = mul(x, y)
    b = add(mul(z, z), mul(y, z))
    residual = add(target, mul(y, b), mul(x, z))

    def peel(j, col):
        if formal:
            require(len(col) == j + 1 and col[j] == one, f"pivot column {j}")
            require(not any(residual[j + 1:]), f"uncleared rows above {j}")
        c = residual[j]
        for t, elt in enumerate(col):
            residual[t] ^= times(c, elt)
        return c

    e = peel(6, b)
    ye = add(y, [e])
    k = peel(5, mul(ye, z))
    d = peel(4, mul(ye, y))
    h = peel(3, z)
    s = peel(2, ye)
    g = peel(1, x)
    w = peel(0, [one])
    require(not any(residual), "nonzero final residual")
    return a, e, k, d, h, s ^ times(d, k ^ d), g, w ^ times(g, h)


def symbolic():
    # A coefficient is a set of exponent tuples with multiplicity one modulo 2.
    zero = frozenset()
    one = frozenset({(0,) * 8})
    par = tuple(frozenset({tuple(int(j == i) for j in range(8))}) for i in range(8))

    def times(a, b):
        acc = set()
        for u in a:
            for v in b:
                acc.symmetric_difference_update([tuple(i + j for i, j in zip(u, v))])
        return frozenset(acc)

    nprod = 0

    def mul(p, q):
        nonlocal nprod
        nprod += 1
        return multiply(p, q, times, zero)

    x = [zero, one]
    p, t = circuit(par, mul, x)
    require(nprod == 8 // 2 + 1 == 5, "online count")
    a, _, k, d, *_ = par
    require(len(p) == 9 and p[7:] == [a ^ one, one], "top coefficients")
    y = [zero, a, one]
    z = [zero] + y
    expected_t = add(mul(z, z), mul(y, z), mul([k], z), mul([d], y), [times(d, k ^ d)])
    require(t == expected_t, "third gate expansion")
    require(inverse(p, times, zero, one, formal=True) == par, "symbolic inverse")
    print("Formal expansion: 5 gates, monic degree 8, all 8 parameters recovered.")


def exhaustive(q):
    # For q=4 use F2[u]/(u^2+u+1); the modulus has no binary root.
    table = []
    for a in range(q):
        row = []
        for b in range(q):
            c = (a if b & 1 else 0) ^ (a << 1 if b & 2 else 0)
            row.append(c ^ 0b111 if c & 4 else c)
        table.append(row)

    def times(a, b):
        return table[a][b]

    def mul(p, r):
        return multiply(p, r, times, 0)

    count = 0
    for coeff in product(range(q), repeat=8):
        target = [*coeff, 1]
        params = inverse(target, times, 0, 1)
        out, _ = circuit(params, mul, [0, 1])
        require(out == target, f"F_{q} round trip failed for {coeff}")
        count += 1
    require(count == q ** 8, "incomplete enumeration")
    print(f"F_{q}: all {count} monic octics decoded and reconstructed.")


def divmon(p, d, times):
    """Quotient and fixed-length remainder; no division in coefficient ring."""
    p = list(p)
    k = len(d) - 1
    q = []
    for j in range(len(p)-1, k-1, -1):
        c = p[j]
        q.append(c)
        for i in range(k):
            p[j-k+i] ^= times(c, d[i])
    return q[::-1], p[:k]


def chain(z, m, keys, mul, zero, fixed):
    c = [[], z]
    for j in range(2, m+1):
        t = zero if j == 2 or (fixed and j == m) else next(keys)
        c.append(mul(add(z, [t]), add(c[-1], [next(keys)])))
    return c


def unchain(a, s, times, zero, one, fixed):
    m = len(a)-1
    require(len(s) == m and a[-1] == s[-1] == one, 'pair degrees')
    h = list(a)
    residual = list(s)
    offsets = []
    for j in range(m, 1, -1):
        if j == 2:
            t = zero
        else:
            t = h[j-1] ^ residual[j-2] ^ one
        if fixed and j == m:
            require(t == zero, 'constrained last slope')
        quo, _ = divmon(h, [t, one], times)
        v, quo[0] = quo[0], zero
        offsets.append((t, v))
        residual = add(residual, quo)
        h = quo
    require(not any(residual[1:]) and h == [zero, one], 'pair residual')
    keys = []
    e = sum_e = zero
    for j, (t, v) in enumerate(reversed(offsets), 2):
        sum_e ^= e
        if j != 2 and not (fixed and j == m):
            keys.append(t)
        keys.append(v ^ e)
        e = times(t, v)
    return keys, a[0] ^ e, s[0] ^ sum_e


def encode(n, params, mul, zero, one):
    k = iter(params)
    x = [zero, one]
    if n == 2:
        b, a = params
        return add(mul(x, x), mul([a], x), [b])
    if n == 4:
        v = add(x, [params[-1]])
        for b in reversed(params[:-1]):
            v = add(mul(x, v), [b])
        return v
    if n % 4 == 2:
        m = n//2
        y = mul(x, add(x, [next(k)]))
        c = chain(y, m, k, mul, zero, False)
        a = add(c[m], [next(k)])
        s = add(*c[1:m], [next(k)])
        p = add(a, mul(x, s))
    else:
        m, delta = divmod(n, 3)
        nk = 2*m-4
        ck = [next(k) for _ in range(nk)]
        c = chain(x, m, iter(ck), mul, zero, True)
        h = c[m]
        s = add(c[m-1], [ck[-1]])  # h = x*s
        a = add(h, [next(k)]) if delta == 2 else h
        z, bias, r = (next(k) for _ in range(3))
        rem = add(mul(add(x, [z]), add(*c[1:m], [bias])), [r])
        if delta == 0:
            u, q = next(k), next(k)
            t = mul(add(h, [u]), add(h, x, [q ^ u]))
            lo, hi = 2, m-1
        elif delta == 2:
            j = mul(x, add(a, [next(k)]))
            u, q = next(k), next(k)
            t = mul(add(j, [u]), add(j, s, [q ^ u]))
            lo, hi = 1, m-2
        else:
            f, q, b, p = (next(k) for _ in range(4))
            j = add(mul(x, add(h, [b])), h, s, [p])
            t = mul(j, add(h, s, [q]))
            a = add(h, [f])
            lo, hi = 1, m-3
        for i in range(lo, (lo+hi+1)//2):
            t = add(t, mul(add(c[i], [next(k)]), add(c[lo+hi-i], [next(k)])))
        p = add(mul(a, add(t, [next(k)])), rem)
    require(next(k, None) is None, 'extra key')
    return p


def decode(p, times, zero, one):
    n = len(p)-1
    def mul(u, v):
        return multiply(u, v, times, zero)
    if n in (2, 4):
        return p[:-1]
    if n % 4 == 2:
        m = n//2
        alpha = p[-2] ^ one
        y = [zero, alpha, one]
        a, s = [], []
        w = p
        for _ in range(m):
            w, (v, t) = divmon(w, y, times)
            a.append(v)
            s.append(t)
        keys, b, d = unchain(a+w, s, times, zero, one, False)
        return [alpha, *keys, b, d]

    m, delta = divmod(n, 3)
    x = [zero, one]
    # Leading template F(x)*root^3. Work from the monic end only.
    if delta == 1:
        deg, stop, shifts = m-1, 0, (4, 1)
    elif delta == 2:
        deg, stop, shifts = m, 0, (2, 0)
    else:
        deg, stop, shifts = m, 1, (0,)
    root = [zero]*deg + [one]
    for j in range(deg-1, stop-1, -1):
        idx = 2*deg+j+shifts[0]
        v = p[idx]
        if delta == 0 and j == 1 and (m//2) % 2:
            v ^= one
        for shift in shifts:
            l = idx-shift
            for i in range((l-deg+1)//2, min(deg,l//2)+1):
                v ^= times(times(root[i], root[i]), root[l-2*i])
        root[j] = v
    if delta == 1:
        s = root
        h = [zero]+s
        d = mul(s, s)
        cub = mul(d, s)
        v = add(p, [zero]*4+cub, [zero]+cub)
        if ((m-3)//2) % 2:
            v[2*m-2] ^= one
        w, _ = divmon(v, d, times)
        require(not any(w[4:]), 'CRT head')
        f, q = w[0], w[0] ^ w[1] ^ w[2] ^ w[3]
        # (x+1)G=x^3+1; xG=x^3+x^2+x.
        bp, rr = divmon(add(w[:4], [f, q, q, f^q]), [zero, one, one], times)
        require(not any(rr), 'CRT residues')
        pp, b = bp
        a = add(h, [f])
        head = [f, q, b, pp]
    else:
        a = root
        h = [zero]+a[1:]
        s = h[1:]
    k, r0 = divmon(p, a, times)
    r = add(r0, a)
    k[0] ^= one  # p = a*k + r with r monic of degree m
    z = r[m-1] ^ h[m-1] ^ one
    low, (rconst,) = divmon(r, [z, one], times)
    keys, hconst, bias = unchain(h, low, times, zero, one, True)
    require(hconst == zero, 'head constant')
    c = chain(x, m, iter(keys), mul, zero, True)
    if delta == 0:
        v = add(k, mul(h, add(h, x)))
        lo, hi = 2, m-1
    elif delta == 2:
        j = [zero]+a
        v = add(k, mul(j, add(j, s)))
        lo, hi = 1, m-2
    else:
        j = add([zero]+add(h, [b]), h, s, [pp])
        v = add(k, mul(j, add(h, s, [q])))
        lo, hi = 1, m-3
    inds = range(lo, (lo+hi+1)//2)
    for i in inds:
        v = add(v, mul(c[i], c[lo+hi-i]))
    def peel(col):
        n = len(col)-1
        require(col[-1] == one and not any(v[n+1:]), 'pivot shape')
        u = v[n]
        for i, t in enumerate(col):
            v[i] ^= times(u, t)
        return u
    if delta == 2:
        q = peel(j)
        b = peel([zero]+s)
        u = peel(s)
        v = add(v, [times(u,u^q), times(q,b), times(b,b)])
        head = [b,u,q]
    if delta == 0:
        q = peel(h)
    coeff = {i:peel(c[i]) for i in range(hi,lo-1,-1)}
    if delta == 0:
        u = peel(x)
        v[0] ^= times(u,u^q)
        head = [u,q]
    pairs = []
    for i in inds:
        l, t = coeff[lo+hi-i], coeff[i]
        pairs.extend((l, t))
        v[0] ^= times(l, t)
    return keys + ([a[0]] if delta == 2 else []) + [z,bias,rconst,*head,*pairs,v[0]]


def formal_ring(n):
    # Monomials have one 12-bit exponent slot per variable. Reserve its high
    # bit as a guard: no product is accepted with any exponent reaching 2048.
    zero, one = frozenset(), frozenset([0])
    par = [frozenset([1 << (12*i)]) for i in range(n)]
    guard = sum(2048 << (12*i) for i in range(n))
    def times(a, b):
        if a == one: return b
        if b == one: return a
        s = set()
        for i in a:
            row = [i+j for j in b]
            require(not any(k & guard for k in row), 'exponent overflow')
            s.symmetric_difference_update(row)
        return frozenset(s)
    return zero, one, par, times


def templates():
    # Indeterminates even for the previous gate values: these local checks
    # are independent of the length of the chain and of the index interval.
    o, one, (x,h,s,a,b,p,q,t,c,w), m = formal_ring(10)
    sq = lambda y: m(y,y)
    cube = lambda y: m(sq(y),y)
    require(cube(h^t) ^ cube(h) == m(sq(h),t)^m(h,sq(t))^cube(t), 'cube pivot')
    require(m(x^t,h^c^w) ^ m(t,c^w) == m(x^t,h)^m(x,c^w), 'centered chain')
    require(m(h^p,s^q)^m(h,s) == m(p,s)^m(q,h)^m(p,q), 'paired offsets')
    require(m(h^p,h^x^p^q)^m(h,h^x) == m(q,h)^m(p,x)^m(p,p^q), 'plain cube')
    j = m(x,a^b)
    xa = m(x,a)
    require(m(j^p,j^s^p^q)^m(xa,xa^s) ==
            m(q,xa)^m(b,m(x,s))^m(p,s)^sq(m(b,x))^m(q,m(b,x))^m(p,p^q),
            'shifted cube')
    # Product as polynomial in the common monic S; check its top two columns.
    g = sq(x)^x^one
    cols = multiply(multiply([a,x], [q,x^one], m,o), [m(b,x)^p,g], m,o)
    wt = m(a,m(x^one,g))^m(q,m(x,g))^m(m(b,x)^p,m(x,x^one))
    require(cols[2:] == [wt,sq(sq(x))^x], 'CRT high columns')
    # Now collect that cubic in x; invert its coefficient block.
    v = [a, q^p, q^b^p, a^q^b]
    require(wt == v[0]^m(v[1],x)^m(v[2],sq(x))^m(v[3],cube(x)), 'CRT expansion')
    f, z = v[0], v[0]^v[1]^v[2]^v[3]
    bp, rr = divmon(add(v,[f,z,z,f^z]), [o,one,one],m)
    require((f,z,bp,rr) == (a,q,[p,b],[o,o]), 'CRT inverse')
    print('Formal chain, offset, cube and four-pivot identities verified.')


def formal_family(n):
    zero, one, par, times = formal_ring(n)
    count = 0
    def mul(a, b):
        nonlocal count
        count += 1
        return multiply(a, b, times, zero)
    p = encode(n, par, mul, zero, one)
    require(count == n//2+1 and len(p) == n+1 and p[n] == one, 'size/degree')
    require(decode(p, times, zero, one) == par, f'formal inverse degree {n}')
    print(f'F_2[keys]: degree {n}, {count} products, polynomial keys recovered.')


def all_targets(n, q):
    # Bit planes: every lane is a different polynomial. XOR is field addition;
    # for F4 the second plane is the coefficient of u where u^2=u+1.
    nb = n * (1 if q == 2 else 2)
    low = min(15, nb)
    w = 1 << low
    one = (1 << w)-1
    def times(a, b):
        if not a or not b: return 0
        if a == one: return b
        if b == one: return a
        if q == 2: return a & b
        al, ah = a & one, a >> w
        bl, bh = b & one, b >> w
        hh = ah & bh
        return ((al & bl) ^ hh) | (((al & bh) ^ (ah & bl) ^ hh) << w)
    def mul(a, b): return multiply(a, b, times, 0)
    planes = [one // ((1 << (1 << j))+1) << (1 << j) for j in range(low)]
    for batch in range(1 << (nb-low)):
        bits = planes + [one if batch >> j & 1 else 0 for j in range(nb-low)]
        coeff = bits if q == 2 else [a | (b << w) for a, b in zip(bits[::2], bits[1::2])]
        p = coeff + [one]
        require(encode(n, decode(p, times, 0, one), mul, 0, one) == p,
                f'F_{q} degree {n} batch {batch}')
    print(f'F_{q}: all {q**n} monic targets of degree {n}.')


# Odd schedules. Every constant removed by centering a gate is a preprocessing slot.
def eleven(keys, mul, zero, one):
    a,b,d,e,f,g,h,i,j,k,r = keys
    x = [zero,one]
    def gate(A,B,p,q):  # AB+pA+qB, with both A,B centered
        z = mul(add(A,[q]),add(B,[p])); z[0] = zero
        return z
    y = mul(x,add(x,[a]))
    z = gate(x,add(x,y),b,zero)
    w = gate(add(x,y),y,d^e,e)
    v = gate(y,add(y,z),f,g)
    U,V = add(x,y,z,w),add(z,w)
    t = gate(U,V,h^i,i)
    D,E = add(x,z),add(y,z,v,t)
    return add(gate(D,E,j,k),w,x,[r])


def inv11(P, times, o, one):
    mul = lambda a,b:multiply(a,b,times,o)
    key = [o]*11
    for row,slot in [(8,9),(9,1),(10,0)]:
        key[slot] = P[row]^eleven(key,mul,o,one)[row]
    x = [o,one]; a,b,*_ = key
    y = [o,a,one]; z = add(mul(x,add(x,y)),[o,b]); D = add(x,z,[key[9]])
    # Coefficients of the remainder at 2 and 1 give the two keys of w.
    for row,slot in [(2,2),(1,3)]:
        _,rr = divmon(add(P,eleven(key,mul,o,one)),D,times)
        key[slot] = rr[row]
    for degree,slot in [(4,6),(3,5),(2,4),(1,7)]:
        q,_ = divmon(add(P,eleven(key,mul,o,one)),D,times)
        # f*y and i*(x+y) both pivot at 2: recover f+i there.
        if degree == 1:
            key[4] ^= q[1]
        key[slot] = q[degree]
    # j multiplies x+z, not the constant 1 in the output.
    key[8] = add(P,eleven(key,mul,o,one))[3]
    key[10] = P[0]
    return key


def ends(indices):
    return list(zip(indices[:len(indices)//2], reversed(indices)))


def oddenc(n, par, mul, o, one):
    x=[o,one]; it=iter(par)
    if n==1:return add(x,[par[0]])
    if n==3:return add(mul(add(x,[par[2]]), add(mul(x,x),[par[1]])),[par[0]])
    if n==5:
        a,b,c,d,e=par; y=mul(x,x)
        return add(mul(add(x,[c]), add(mul(add(y,[a]),add(y,x,[b])),[d])),[e])
    if n==11:return eleven(par,mul,o,one)
    if n==7:
        y=mul(x,add(x,[next(it)])); C=chain(y,3,it,mul,o,False)
        A=add(C[3],[next(it)]); L=add(*C[1:3],[next(it)])
        return add(mul(add(x,[next(it)]),A),L)
    m,s=divmod(n,3); C=chain(x,m,it,mul,o,False)
    off=next(it); bias=next(it); L=add(*C[1:m],[bias])
    M=[o]+C[m][1:]; A=add(M,[off])
    I=list(range(1,m))
    if s==0:
        q=next(it); K=mul(M,add(M,[q]))
    elif s==1:
        I.remove(2); b,u,q=next(it),next(it),next(it)
        J=mul(x,add(M,[b])); K=mul(add(J,[u]),add(M,x,[q]))
    else:
        b,u,q=next(it),next(it),next(it); J=mul(x,add(A,[b]))
        K=mul(add(J,[u]),add(J,A,C[2],[u^q])); L=add(L,J)
    for i,j in ends(I):K=add(K,mul(add(C[i],[next(it)]),add(C[j],[next(it)])))
    K=add(K,[next(it)]); require(next(it,None) is None,'odd key count')
    return add(mul(A,K),L)


def odddec(P,times,o,one,ratio):
    n=len(P)-1; x=[o,one]; mul=lambda a,b:multiply(a,b,times,o)
    if n==1:return P[:1]
    if n==3:return [P[0]^times(P[1],P[2]),P[1],P[2]]
    if n==5:
        c=P[4]^one; S=P[3]^c; a=P[2]^times(c,S); b=a^S
        d=P[1]^times(c,a)^times(a,b); e=P[0]^times(c,d^times(a,b))
        return [a,b,c,d,e]
    if n==11:return inv11(P,times,o,one)
    if n==7:
        h=ratio(P[4]^times(P[6],P[5])^one,P[5]^times(P[6],P[6])); t=P[6]^h
        E=[]; A=[]; v=P
        for _ in range(3):
            v,(l,c)=divmon(v,[o,h,one],times); E.append(l); A.append(c)
        A.append(one); L=add(E,[times(t,c) for c in A[:3]])
        ck,e,d=unchain(A,L,times,o,one,False)
        return [h,*ck,e,d,t]
    m,s=divmod(n,3); M=[o]*m+[one]
    F=([one],x,[o,one,one])[s]
    for j in range(m-1,0,-1):
        top=2*m+s+j; base=mul(F,mul(M,mul(M,M)))
        M[j]=P[top]^base[top]^(one if s and j==1 else o)
    # P = F M^3 + B M^2 + C M + D (B need not be reduced).
    w,D=divmon(add(P,mul(F,mul(M,mul(M,M)))),M,times)
    B,C0=divmon(w,M,times)
    require(not any(B[m-1:]), 'quadratic radix digit too high')
    e=ratio(one^D[m-1],C0[m-1]); A=add(M,[e]); _,R=divmon(P,A,times)
    I=list(range(1,m)); head=[]
    if s==2:
        v=add(P,mul(F,mul(A,mul(A,A))),[o]*3+mul(A,A)); a=v[2*m+2]
        trial=unchain(A,R,times,o,one,False)[0][0]; b=a^trial
        R=add(R,[o,b])
    ck,_,bias=unchain(A if s==2 else M,R,times,o,one,False)
    C=chain(x,m,iter(ck),mul,o,False)
    if s==2:
        require(C[2][1]==a,'linear tail adjustment'); J=[o]+add(A,[b]); R=add(J,R)
    K,rem=divmon(add(P,R),A,times);require(not any(rem),'outer division')
    if s==0:v=add(K,mul(M,M))
    if s==1:I.remove(2);v=add(K,mul([o]+M,add(M,x)))
    if s==2:v=add(K,mul([o]+A,add([o]+A,A,C[2])))
    for i,j in ends(I):v=add(v,mul(C[i],C[j]))
    def peel(col):
        nonlocal v
        d=len(col)-1;require(col[-1]==one and not any(v[d+1:]),'odd pivot')
        u=v[d];v=add(v,[times(u,c) for c in col]);return u
    if s==0:head=[peel(M)]
    if s==1:qb=peel([o]+M); u=peel(M)
    if s==2:
        q=b^peel([o]+A); u=peel(A)
        v=add(v,[times(u,u^q),times(q,b),times(b,b)],mul([u],C[2]),mul([o,b],C[2]));head=[b,u,q]
    cols={}
    for i in range(m-1,0,-1):
        if s==1 and i==2:
            b=peel([o,o,one]); q=b^qb; v=add(v,[times(u,q),u^times(b,q)]);head=[b,u,q]
        else:cols[i]=peel(C[i])
    pairs=[]
    for i,j in ends(I):pairs.extend([cols[j],cols[i]]);v[0]^=times(cols[j],cols[i])
    return [*ck,e,bias,*head,*pairs,v[0]]


def odd_checks():
    # Exhaust the top windows of the quadratic-pair candidate at the
    # Frobenius septic (degree 7) and at degree 23 (m = 11), a test case of
    # the general odd schedule; the paper's listed odd degrees reach 25, so
    # the first odd degree beyond its list is 27. Lower rows are free for
    # fixed window keys by repeated monic division and unchain.
    for m in (3,11):
        tops=set()
        mul=lambda a,b:multiply(a,b,lambda c,d:c&d,0)
        for h,t,u in product((0,1), repeat=3):
            y=[0,h,1];power=[1]
            for _ in range(m-1):power=mul(power,y)
            p=add(mul([t,1],mul(add(y,[u]),power)),power)
            tops.add(tuple(p[-4:-1]))
        require(set(product((0,1),repeat=3))-tops=={(0,0,0),(1,1,1)},'binary search windows')
    for n in range(1,26,2):
        o,one,par,times=formal_ring(n); count=0
        def mul(a,b):
            nonlocal count
            count+=1;return multiply(a,b,times,o)
        P=oddenc(n,par,mul,o,one)
        def quotient(num,den):
            e=par[0 if n==7 else 2*(n//3)-3]
            require(den and num==times(e,den),'formal rational pivot');return e
        require(len(P)==n+1 and P[-1]==one and count<=n//2+1,'odd degree/count')
        require(odddec(P,times,o,one,quotient)==par,f'odd formal inverse {n}')
        print(f'Formal odd circuit: degree {n}, {count} gates.')
    for q,last in [(2,25),(4,11)]:
        for n in range(1,last+1,2):
            nb=n*(q.bit_length()-1);lo=min(nb,14);w=1<<lo;one=(1<<w)-1
            def times(a,b):
                if q==2:return a&b
                l,h=a&one,a>>w;m,t=b&one,b>>w
                return ((l&m)^(h&t))|(((l&t)^(h&m)^(h&t))<<w)
            base=[one//((1<<(1<<i))+1)<<(1<<i) for i in range(lo)]
            passed=0
            for batch in range(1<<(nb-lo)):
                bits=base+[one if batch>>i&1 else 0 for i in range(nb-lo)]
                p=(bits if q==2 else [a|(b<<w) for a,b in zip(bits[::2],bits[1::2])])+[one]
                valid=one
                def quotient(a,b):
                    nonlocal valid
                    valid &= (b&one)|(b>>w)
                    return times(a,b if q==2 else times(b,b))
                # Fill singular lanes with a known nonsingular target, so all
                # pivot-shape assertions still apply to the complete batch.
                if n==7:den=p[5]^times(p[6],p[6]);witness=(1<<7)|(1<<5)
                elif n not in (1,3,5,11):
                    m,s=divmod(n,3); M=[0]*m+[one];F=([one],[0,one],[0,one,one])[s];mul=lambda a,b:multiply(a,b,times,0)
                    for j in range(m-1,0,-1):
                        idx=2*m+s+j;M[j]=p[idx]^mul(F,mul(M,mul(M,M)))[idx]^(one if s and j==1 else 0)
                    v=divmon(add(p,mul(F,mul(M,mul(M,M)))),M,times)[0]
                    den=divmon(v,M,times)[1][m-1]
                    witness=(1<<n)^((1<<(3*m+1)) if s==2 else 0)^((1<<(2*m+s+1)) if s else 0)^(1<<(2*m-1))
                else:den=one;witness=0
                ok=(den&one)|(den>>w);mask=ok|(ok<<w);bad=one^ok
                p=[(a&mask)^(bad if witness>>i&1 else 0) for i,a in enumerate(p)]
                mul=lambda a,b:multiply(a,b,times,0)
                keys=odddec(p,times,0,one,quotient)
                require(valid==one and oddenc(n,keys,mul,0,one)==p,'odd exhaustive section')
                passed+=ok.bit_count()
            require(passed==(q**n if n in (1,3,5,11) else (q-1)*q**(n-1)), 'odd open-set size')
            print(f'F_{q}: degree {n}, all {passed} targets on decoder domain.')


if __name__ == '__main__':
    odd_checks()
    symbolic()
    exhaustive(2)
    exhaustive(4)
    templates()
    for n in range(2, 35, 2):
        if n != 8:
            formal_family(n)
    for n in range(2, 35, 2):
        if n != 8:
            all_targets(n, 2)
    for n in (2, 4, 6, 10, 12, 14, 16):
        all_targets(n, 4)
