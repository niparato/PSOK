"""Independent exact review checks, derived from Section 2 and PROOF.md.
No solver code is loaded. Polynomials are formal in x, never modulo x^q-x.
Symbolic coefficients are ordinary F2 polynomials. Each variable is assigned a
unique prime; a monomial is the product of those primes (unique factorization,
not a numerical evaluation). Repeated factors retain exponents. Finite tests
use product fields.
"""
from itertools import product


def demand(ok, text):
    if not ok:
        raise AssertionError(text)


class Symbols:
    zero = frozenset()
    one = frozenset({1})

    def __init__(self):
        self.primes = {}
        self.next_prime = 2

    def add(self, a, b):
        return a.symmetric_difference(b)

    def mul(self, a, b):
        if not a or not b:
            return self.zero
        if a == self.one:
            return b
        if b == self.one:
            return a
        if a == b:
            return frozenset(t*t for t in a)
        answer = set()
        for s in a:
            for t in b:
                u = s*t
                if u in answer:
                    answer.remove(u)
                else:
                    answer.add(u)
        return frozenset(answer)

    def variable(self, name):
        if name not in self.primes:
            p = self.next_prime
            while any(p % d == 0 for d in range(2, p) if d*d <= p):
                p += 1
            self.primes[name] = p
            self.next_prime = p+1
        return frozenset({self.primes[name]})


class ProductField:
    """A direct product of F2 or F4, one factor per active integer bit."""
    def __init__(self, bits, mask):
        self.bits, self.mask = bits, mask
        self.zero = (0,) * bits
        self.one = (mask,) + (0,) * (bits - 1)

    def add(self, a, b):
        return tuple(s ^ t for s, t in zip(a, b))

    def mul(self, a, b):
        if self.bits == 1:
            return (a[0] & b[0],)
        # u^2 = u+1, i.e. F2[u]/(u^2+u+1).
        ac, bd = a[0] & b[0], a[1] & b[1]
        return (ac ^ bd, (a[0] & b[1]) ^ (a[1] & b[0]) ^ bd)

    def support(self, a):
        return a[0] if self.bits == 1 else a[0] | a[1]

    def divide(self, a, b, name):
        demand(self.support(b) == self.mask, 'singular pivot: ' + name)
        inv = b if self.bits == 1 else self.mul(b, b)
        return self.mul(a, inv)


class Polynomial:
    def __init__(self, ring, coefficients=()):
        self.ring = ring
        c = list(coefficients)
        while c and c[-1] == ring.zero:
            c.pop()
        self.c = tuple(c)

    @property
    def degree(self):
        return len(self.c) - 1

    def __getitem__(self, i):
        return self.c[i] if 0 <= i < len(self.c) else self.ring.zero

    def lift(self, other):
        return other if isinstance(other, Polynomial) else Polynomial(self.ring, [other])

    def __add__(self, other):
        other = self.lift(other)
        return Polynomial(self.ring, [self.ring.add(self[i], other[i])
                                     for i in range(max(len(self.c), len(other.c)))])

    def __mul__(self, other):
        other = self.lift(other)
        r = self.ring
        if not self.c or not other.c:
            return Polynomial(r)
        if self == other:
            c = [r.zero] * (2 * self.degree + 1)
            for i, a in enumerate(self.c):
                c[2*i] = r.mul(a, a)
            return Polynomial(r, c)
        c = [r.zero] * (self.degree + other.degree + 1)
        for i, a in enumerate(self.c):
            if a == r.zero:
                continue
            for j, b in enumerate(other.c):
                if b != r.zero:
                    c[i+j] = r.add(c[i+j], r.mul(a, b))
        return Polynomial(r, c)

    def __eq__(self, other):
        return isinstance(other, Polynomial) and self.c == other.c

    def shift(self, k):
        return Polynomial(self.ring, [self.ring.zero] * k + list(self.c))

    def centered(self):
        return self + self[0]

    def div(self, divisor):
        demand(divisor.degree >= 0 and divisor[divisor.degree] == self.ring.one,
               'division must be by a monic polynomial')
        remainder = self
        q = [self.ring.zero] * max(0, self.degree - divisor.degree + 1)
        while remainder.degree >= divisor.degree:
            j = remainder.degree - divisor.degree
            a = remainder[remainder.degree]
            q[j] = a
            remainder = remainder + (divisor * a).shift(j)
        return Polynomial(self.ring, q), remainder


def indeterminate(r):
    return Polynomial(r, [r.zero, r.one])


def total(r, terms):
    ans = Polynomial(r)
    for t in terms:
        ans = ans + t
    return ans


class Online:
    def __init__(self):
        self.count = 0

    def __call__(self, a, b):
        self.count += 1
        return a * b


def chain(r, y, m, keys, gate, fixed=False):
    c = {1: y}
    for j in range(2, m+1):
        t = r.zero if j == 2 or (fixed and j == m) else keys('t'+str(j))
        c[j] = gate(y + t, c[j-1] + keys('v'+str(j)))
    return c


def pair_decode(a, low, fixed=False):
    r, m = a.ring, a.degree
    demand(m >= 2 and low.degree == m-1 and low[m-1] == r.one, 'pair degrees')
    d, tail = a.centered(), low
    slopes, ws = {}, {}
    for j in range(m, 1, -1):
        t = r.zero if j == 2 else r.add(r.add(d[j-1], tail[j-2]), r.one)
        if fixed and j == m:
            demand(t == r.zero, 'fixed last slope')
        q, rem = d.div(indeterminate(r) + t)
        w = q[0]
        prev = q.centered()
        demand(prev.degree == j-1 and d == (indeterminate(r)+t)*prev + indeterminate(r)*w,
               'centered pair recurrence, including division remainder')
        slopes[j], ws[j] = t, w
        tail = tail + prev
        d = prev
    demand(d == indeterminate(r) and tail.degree <= 0, 'pair tail')
    keys, constants = {}, {1: r.zero}
    for j in range(2, m+1):
        if j != 2 and not (fixed and j == m):
            keys['t'+str(j)] = slopes[j]
        keys['v'+str(j)] = r.add(ws[j], constants[j-1])
        constants[j] = r.mul(slopes[j], ws[j])
    bias = low[0]
    for j in range(1, m):
        bias = r.add(bias, constants[j])
    return keys, r.add(a[0], constants[m]), bias


def ends(indices):
    demand(len(indices) % 2 == 0, 'unpaired index')
    return list(zip(indices[:len(indices)//2], indices[::-1][:len(indices)//2]))


def pairing(r, c, indices, key, gate):
    out = Polynomial(r, [key('k')])
    for i, j in ends(indices):
        out = out + gate(c[i]+key('left'+str(i)), c[j]+key('right'+str(i)))
    return out


def pairing_baseline(r, c, indices):
    return total(r, (c[i]*c[j] for i, j in ends(indices)))


def eleven(r, key, gate):
    x = indeterminate(r)
    def bracket(s, t, p, q):
        # pq is an additional PREPROCESSED slot, not an online product.
        return gate(s+q, t+p) + r.mul(p, q)
    y = gate(x, x+key('a'))
    z = bracket(x, x+y, key('b'), r.zero)
    w = bracket(x+y, y, r.add(key('d'), key('e')), key('e'))
    v = bracket(y, y+z, key('f'), key('g'))
    uu, up = x+y+z+w, z+w
    h = bracket(uu, up, r.add(key('h'), key('i')), key('i'))
    return bracket(x+z, y+z+v+h, key('j'), key('k')) + w+x+key('r')


def build(n, r, key, gate):
    x = indeterminate(r)
    if n == 1:
        return x+key('c0')
    if n in (2, 4):
        if n == 2:
            return gate(x, x) + gate(x, Polynomial(r, [key('c1')])) + key('c0')
        out = x+key('c3')
        for j in (2, 1, 0):
            out = gate(x, out)+key('c'+str(j))
        return out
    if n == 3:
        return gate(x+key('t'), gate(x, x)+key('u'))+key('v')
    if n == 5:
        y = gate(x, x)
        return gate(x+key('c'), gate(y+key('a'), y+x+key('b'))+key('d'))+key('e')
    if n == 8:
        y = gate(x, x+key('a'))
        z = gate(x, y)
        t = gate(z+key('d'), z+y+r.add(key('k'), key('d')))
        return gate(y+key('e'), t+key('f')) + gate(z+key('g'), x+key('h'))+key('i')
    if n == 11:
        return eleven(r, key, gate)
    if n == 7:
        y = gate(x, x+key('z'))
        c = chain(r, y, 3, key, gate)
        return gate(x+key('t'), c[3]+key('E')) + c[1]+c[2]+key('h')
    if n % 4 == 2:
        m = n//2
        y = gate(x, x+key('alpha'))
        c = chain(r, y, m, key, gate)
        return c[m]+key('E')+gate(x, total(r, (c[i] for i in range(1,m)))+key('h'))
    m, s = divmod(n, 3)
    even = n % 2 == 0
    c = chain(r, x, m, key, gate, even)
    low = total(r, (c[i] for i in range(1,m)))+key('h')
    if even:
        h, ss = c[m], c[m-1]+key('v'+str(m))
        rem = gate(x+key('z'), low)+key('r')
        if s == 0:
            a, indices = h, list(range(2,m))
            k = gate(h+key('u'), h+x+r.add(key('u'),key('q')))
        elif s == 2:
            a, indices = h+key('e'), list(range(1,m-1))
            j = gate(x, a+key('b'))
            k = gate(j+key('u'), j+ss+r.add(key('u'),key('q')))
        else:
            a, indices = h+key('f'), list(range(1,m-2))
            j = gate(x, h+key('b'))+h+ss+key('p')
            k = gate(j, h+ss+key('q'))
    else:
        centered = c[m].centered()  # its constant is a preprocessing slot
        a = centered+key('e')
        rem, indices = low, list(range(1,m))
        if s == 0:
            k = gate(centered, centered+key('q'))
        elif s == 1:
            indices.remove(2)
            j = gate(x, centered+key('b'))
            k = gate(j+key('u'), centered+x+key('q'))
        else:
            j = gate(x, a+key('b'))
            k = gate(j+key('u'), j+a+c[2]+r.add(key('u'),key('q')))
            rem = rem+j
    return gate(a, k+pairing(r, c, indices, key, gate))+rem


def cube(p):
    return p*p*p


def leading_root(target, factor, degree, stop, correction=None):
    r = target.ring
    root = Polynomial(r, [r.zero]*degree+[r.one])
    for j in range(degree-1, stop-1, -1):
        row = factor.degree+2*degree+j
        value = r.add(target[row], (factor*cube(root))[row])
        if correction and row == correction[0] and correction[1] % 2:
            value = r.add(value, r.one)
        root = root + Polynomial(r, [r.zero]*j+[value])
    return root


def odd_radix(target):
    r, n = target.ring, target.degree
    m, s = divmod(n, 3)
    x = indeterminate(r)
    factor = (Polynomial(r, [r.one]), x, x*x+x)[s]
    root = leading_root(target, factor, m, 1, (2*m+s+1, int(s != 0)))
    quotient, d = (target+factor*cube(root)).div(root)
    b, c = quotient.div(root)
    demand(b.degree <= (0,2,3)[s] and b.degree < m-1, 'radix quadratic bound')
    return root, factor, c[m-1], r.add(r.one, d[m-1])


def denominator(target):
    r, n = target.ring, target.degree
    if n == 7:
        return r.add(target[5], r.mul(target[6], target[6]))
    if n % 2 and n not in (1,3,5,11):
        return odd_radix(target)[2]
    return r.one


def decode(target, divide):
    r, n = target.ring, target.degree
    x, keys = indeterminate(r), {}
    def save(name, value):
        keys[name] = value
        return value
    residual = Polynomial(r)
    def peel(column):
        nonlocal residual
        d = column.degree
        demand(d >= 0 and column[d] == r.one and residual.degree <= d,
               'peeling column or degree')
        value = residual[d]
        residual = residual + column*value
        return value
    def fill_pairs(c, indices, columns):
        nonlocal residual
        for i,j in ends(indices):
            save('left'+str(i), columns[j])
            save('right'+str(i), columns[i])
            residual = residual + r.mul(columns[j], columns[i])
        demand(residual.degree <= 0, 'nonconstant paired remainder')
        save('k', residual[0])
    if n in (1,2,4):
        return {'c'+str(j): target[j] for j in range(n)}
    if n == 3:
        return {'t':target[2], 'u':target[1], 'v':r.add(target[0], r.mul(target[2], target[1]))}
    if n == 5:
        c = save('c', r.add(target[4],r.one))
        ab = r.add(target[3],c)
        a = save('a',r.add(target[2],r.mul(c,ab)))
        b = save('b',r.add(ab,a))
        d = save('d',r.add(r.add(target[1],r.mul(c,a)),r.mul(a,b)))
        save('e',r.add(target[0],r.mul(c,r.add(d,r.mul(a,b)))))
        return keys
    if n == 8:
        a = save('a',r.add(target[7],r.one))
        y, z = x*(x+a), (x*(x+a)).shift(1)
        b = z*z+y*z
        residual = target+y*b+x*z
        e = save('e',peel(b))
        k = save('k',peel((y+e)*z))
        d = save('d',peel((y+e)*y))
        h = save('h',peel(z))
        ss = peel(y+e)
        g = save('g',peel(x))
        w = peel(Polynomial(r,[r.one]))
        save('f',r.add(ss,r.mul(d,r.add(k,d))))
        save('i',r.add(w,r.mul(g,h)))
        return keys
    if n == 11:
        a = save('a',r.add(target[10],r.one))
        b = save('b',target[9])
        k = save('k',r.add(target[8],r.one))
        y = x*(x+a)
        z = x*(x+y)+x*b
        divisor = x+z+k
        _, rem = (target+x+(x+y)*y).div(divisor)
        d = save('d',rem[2])
        e = save('e',r.add(rem[1],r.mul(d,r.add(r.one,a))))
        w = (x+y)*y+(x+y)*d+x*e
        uu = x+y+z+w
        baseline = eleven(r, lambda name: keys.get(name,r.zero), lambda a,b:a*b)
        residual, _ = (target+baseline).div(divisor)
        save('h',peel(uu))
        save('g',peel(y+z))
        fi = peel(y)
        ii = save('i',peel(x))
        save('f',r.add(fi,ii))
        save('j',peel(Polynomial(r,[r.one])))
        save('r',target[0])
        return keys
    if n == 7 or n % 4 == 2:
        m = 3 if n == 7 else n//2
        if n == 7:
            z = save('z',divide(r.add(r.add(target[4],r.mul(target[6],target[5])),r.one),
                                  denominator(target),'z'))
            t = save('t',r.add(target[6],z))
        else:
            z = save('alpha',r.add(target[n-1],r.one))
        y = x*(x+z)
        aa, ll, rest = [], [], target
        for _ in range(m+1):
            rest, digit = rest.div(y)
            aa.append(digit[1]); ll.append(digit[0])
        demand(rest.degree < 0, 'quadratic radix termination')
        if n == 7:
            ap = Polynomial(r,aa); lp = Polynomial(r,ll)+ap*t
        else:
            ap, lp = Polynomial(r,ll), Polynomial(r,aa)
        pair, e, bias = pair_decode(ap,lp)
        keys.update(pair); save('E',e); save('h',bias)
        return keys
    m, s = divmod(n,3)
    even = n % 2 == 0
    if even:
        if s == 0:
            a = leading_root(target, Polynomial(r,[r.one]),m,1,(2*m+1,1+(m-2)//2))
            h, ss = a, Polynomial(r,a.c[1:])
        elif s == 2:
            a = leading_root(target,x*x+r.one,m,0)
            save('e',a[0]); h = a.centered(); ss = Polynomial(r,h.c[1:])
        else:
            ss = leading_root(target,x.shift(3)+x,m-1,0)
            h = ss.shift(1)
            modified = target+(x.shift(3)+x)*cube(ss)
            if ((m-3)//2) % 2:
                modified = modified+Polynomial(r,[r.zero]*(2*m-2)+[r.one])
            ww, _ = modified.div(ss*ss)
            demand(ww.degree <= 3,'four-offset degree')
            f = save('f',ww[0])
            q = save('q',total(r, (Polynomial(r,[v]) for v in ww.c))[0])
            g = x*x+x+r.one
            bp, rr = (ww+(x+r.one)*g*f+x*g*q).div(x*(x+r.one))
            demand(rr.degree < 0 and bp.degree <= 1,'four-offset CRT')
            save('p',bp[0]); save('b',bp[1]); a = h+f
        quotient, rem0 = target.div(a)
        rem = a+rem0
        k = quotient+r.one
        z = save('z',r.add(r.add(rem[m-1],h[m-1]),r.one))
        low, rr = rem.div(x+z)
        save('r',rr[0])
        ck, ce, bias = pair_decode(h,low,True)
        demand(ce == r.zero,'fixed chain constant')
        keys.update(ck); save('h',bias)
        c = chain(r,x,m,keys.__getitem__,lambda a,b:a*b,True)
        if s == 0:
            indices = list(range(2,m)); residual = k+h*(h+x)
        elif s == 2:
            indices = list(range(1,m-1)); residual = k+a.shift(1)*(a.shift(1)+ss)
        else:
            indices = list(range(1,m-2))
            j = (h+keys['b']).shift(1)+h+ss+keys['p']
            residual = k+j*(h+ss+keys['q'])
        residual = residual+pairing_baseline(r,c,indices)
        if s == 0:
            q = save('q',peel(h))
        if s == 2:
            q = save('q',peel(a.shift(1)))
            b = save('b',peel(ss.shift(1)))
            u = save('u',peel(ss))
            residual = residual+Polynomial(r,[r.mul(u,r.add(u,q)),r.mul(q,b),r.mul(b,b)])
        columns = {i:peel(c[i]) for i in reversed(indices)}
        if s == 0:
            u = save('u',peel(x))
            residual = residual+r.mul(u,r.add(u,q))
        fill_pairs(c,indices,columns)
        return keys
    centered, factor, den, num = odd_radix(target)
    e = save('e',divide(num,den,'e'))
    a = centered+e
    _, low = target.div(a)
    demand(low.degree == m-1 and low[m-1] == r.one,'odd monic remainder')
    if s == 2:
        slope = (target+factor*cube(a)+(a*a).shift(3))[2*m+2]
        provisional, _, _ = pair_decode(a,low)
        ctrial = chain(r,x,m,provisional.__getitem__,lambda a,b:a*b)
        b = save('b',r.add(slope,ctrial[2][1]))
        low = low+x*b
    ck, _, bias = pair_decode(a if s == 2 else centered,low)
    keys.update(ck); save('h',bias)
    c = chain(r,x,m,keys.__getitem__,lambda a,b:a*b)
    if s == 2:
        demand(c[2][1] == slope,'adjusted C2 slope')
        j = (a+b).shift(1)
        low = low+j
    k, rr = (target+low).div(a)
    demand(rr.degree < 0,'odd exact outer division')
    indices = list(range(1,m))
    if s == 0:
        residual = k+centered*centered
    elif s == 1:
        indices.remove(2)
        residual = k+centered.shift(1)*(centered+x)
    else:
        residual = k+a.shift(1)*(a.shift(1)+a+c[2])
    residual = residual+pairing_baseline(r,c,indices)
    if s == 0:
        save('q',peel(centered))
    elif s == 1:
        qb = peel(centered.shift(1)); u = save('u',peel(centered))
    else:
        q = save('q',r.add(b,peel(a.shift(1))))
        u = save('u',peel(a))
        residual = residual+(x*b+u)*c[2]+Polynomial(r,[r.mul(u,r.add(u,q)),r.mul(q,b),r.mul(b,b)])
    columns = {}
    for i in range(m-1,0,-1):
        if s == 1 and i == 2:
            b = save('b',peel(x*x)); q = save('q',r.add(qb,b))
            residual = residual+Polynomial(r,[r.mul(u,q),r.add(u,r.mul(b,q))])
        else:
            columns[i] = peel(c[i])
    fill_pairs(c,indices,columns)
    return keys


def symbolic_families():
    r = Symbols()
    for n in range(1,35):
        parameters = {}
        def fresh(name):
            if name not in parameters:
                parameters[name] = r.variable(name)
            return parameters[name]
        gates = Online()
        target = build(n,r,fresh,gates)
        demand(len(parameters) == n, 'logical parameter dimension '+str(n))
        demand(target.degree == n and target[n] == r.one, 'formal degree '+str(n))
        demand(gates.count <= n//2+1, 'charged online gate count '+str(n))
        def ratio(num,den,name):
            demand(den != r.zero and num == r.mul(den,parameters[name]),
                   'formal nonzero rational pivot '+str(n))
            return parameters[name]
        recovered = decode(target,ratio)
        demand(recovered == parameters, 'generic formal inverse '+str(n))
        reconstructed = build(n,r,recovered.__getitem__,Online())
        demand(reconstructed == target, 'symbolic reconstruction '+str(n))
        print('symbolic: degree',n,'parameters',n,'charged products',gates.count,flush=True)


def exhaustive_fields():
    # Exact coefficient-vector enumeration, not evaluation at field elements.
    # Symbolic identities above also certify the larger even enumeration claims.
    for bits, last in ((1,25),(2,11)):
        q = 1 << bits
        for n in range(1,last+1):
            width_bits = min(15,bits*n)
            width = 1 << width_bits
            full = (1 << width)-1
            patterns = []
            for j in range(width_bits):
                step = 1 << j
                patterns.append((full // ((1 << step)+1)) << step)
            passed = 0
            for high in range(1 << (bits*n-width_bits)):
                planes = patterns+[full if high & (1 << j) else 0
                                   for j in range(bits*n-width_bits)]
                r = ProductField(bits,full)
                coefficients = [tuple(planes[bits*i:bits*(i+1)]) for i in range(n)]
                p = Polynomial(r,coefficients+[r.one])
                active = r.support(denominator(p))
                passed += active.bit_count()
                if not active:
                    continue
                # Restrict the product field to the actual decoder domain.
                # No singular target is replaced by a successful control target.
                rr = ProductField(bits,active)
                pp = Polynomial(rr,[tuple(v & active for v in a) for a in p.c])
                keys = decode(pp,rr.divide)
                gates = Online()
                answer = build(n,rr,keys.__getitem__,gates)
                demand(answer == pp and gates.count <= n//2+1,
                       'exhaustive F'+str(q)+' degree '+str(n))
            expected = q**n if n % 2 == 0 or n in (1,3,5,11) else (q-1)*q**(n-1)
            demand(passed == expected,'domain cardinality F'+str(q)+' degree '+str(n))
            print('exhaustive: F'+str(q),'degree',n,'domain',passed,'of',q**n,flush=True)


def windows():
    r = ProductField(1,1)
    x = indeterminate(r)
    z0, z1 = r.zero,r.one
    for m in (3,11):
        seen = set()
        for z,t,u in product((z0,z1),repeat=3):
            y = x*(x+z)
            yp = Polynomial(r,[r.one])
            powers = [yp]
            for _ in range(m):
                yp = yp*y; powers.append(yp)
            a = powers[m]+powers[m-1]*u
            p = (x+t)*a+powers[m-1]
            seen.add(tuple(p[j][0] for j in (2*m,2*m-1,2*m-2)))
        missing = set(product((0,1),repeat=3))-seen
        demand(missing == {(0,0,0),(1,1,1)},'quadratic-pair high windows')
        print('high windows: degree',2*m+1,'missing exactly 000 and 111',flush=True)


def elementary_identities():
    r = Symbols()
    x = indeterminate(r)
    a,b,d = (Polynomial(r,[r.variable(t)]) for t in ('a','b','d'))
    demand(cube(a+d)+cube(a) == a*a*d+a*d*d+cube(d),'cube perturbation')
    demand((a+d)*(b+d)+(a*b) == d*a+d*b+d*d,'offset expansion')
    # Check the backward induction with fresh arbitrary stage coefficients.
    # Expanding all composed inverse coordinates on arbitrary target symbols
    # is exponentially wasteful; these stage identities establish the same
    # invariant without composing it. Full key-coordinate inverses follow below.
    for j in range(2,35):
        d = Polynomial(r,[r.zero]+[r.variable('D'+str(i)) for i in range(1,j)]+[r.one])
        v = Polynomial(r,[r.variable('V'+str(i)) for i in range(j-1)]+[r.one])
        t = r.zero if j == 2 else r.add(r.add(d[j-1],v[j-2]),r.one)
        q, _ = d.div(x+t)
        prev, w = q.centered(), q[0]
        demand(d == (x+t)*prev+x*w and prev.degree == j-1,
               'arbitrary backward pair recurrence '+str(j))
        tail = v+prev
        demand((tail.degree <= 0 if j == 2 else
                tail.degree == j-2 and tail[j-2] == r.one),
               'arbitrary backward pair tail '+str(j))
    print('universal cube/offset and arbitrary backward-pair steps j=2..34: pass',flush=True)


if __name__ == '__main__':
    elementary_identities()
    windows()
    symbolic_families()
    exhaustive_fields()
    print('PASS: all independent exact checks; generic charts are not claimed everywhere-defined.')
