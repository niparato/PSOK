"""Necessary full-transfer tests on bounded crossing lists."""
from itertools import combinations
from pysat.solvers import Solver
from layers import traces, image
from collections import defaultdict
import tempfile
from pathlib import Path


class Bits:
    def __init__(self):
        self.n = 0
        self.cl = []
        self.one = self.var()
        self.cl.append([self.one])
    def var(self):
        self.n += 1
        return self.n
    def clause(self,*a):
        if self.one in a: return
        self.cl.append([v for v in a if v != -self.one])
    def both(self,a,b):
        if a==self.one or b==-self.one or a==b:return b
        if b==self.one or a==-self.one:return a
        if a==-b:return -self.one
        c=self.var(); self.cl.extend([[-a,-b,c],[a,-c],[b,-c]]); return c
    def xor(self,a,b):
        if a==self.one:return -b
        if b==self.one:return -a
        if a==-self.one:return b
        if b==-self.one:return a
        if a==b:return -self.one
        if a==-b:return self.one
        c=self.var(); self.cl.extend([[-a,-b,-c],[a,b,-c],[a,-b,c],[-a,b,c]]);return c
    def parity(self,seq):
        r=-self.one
        for v in seq:r=self.xor(r,v)
        return r
    def eq(self,a,b):
        self.clause(-a,b);self.clause(a,-b)


def candidates(pattern):
    words = [traces(k) for k in pattern]
    for i in range(1, len(words)):
        words[i] = image(words[i-1], words[i])

    def reflect(ws):
        return {tuple(e ^ 16 for e in w) for w in ws}

    for i in reversed(range(1, len(words))):
        kept = image(reflect(words[i]), reflect(words[i-1]))
        words[i-1] = reflect(kept)
    return words


def model(pattern, s):
    # Event IDs in cut-major order. A literal p[i,j] describes whether
    # j precedes i. Only relative times of events at the same node matter.
    f=Bits(); T=f.one; F=-T
    cut=[]; fields=[]; rev=[]
    for h,words in enumerate(s):
        ws=sorted(words); tags=[f.var() for _ in ws];f.clause(*tags)
        for j in range(pattern[h]):
            bits=[]
            for bit in range(5):
                vals=[(w[j]>>bit)&1 for w in ws]
                if len(set(vals))==1: b=T if vals[0] else F
                else:
                    b=f.var()
                    for tag,v in zip(tags,vals):f.clause(-tag,b if v else -b)
                bits.append(b)
            cut.append(h);fields.append(bits); rev.append(bits[4])
    N=len(cut); it=range(N); d=len(s)
    p={}
    for i in it:
        for j in range(i):
            p[i,j]=T if cut[i]==cut[j] else f.var(); p[j,i]=-p[i,j]
    for i,j,k in combinations(it,3):
        f.clause(-p[i,j],-p[j,k],-p[k,i]);f.clause(p[i,j],p[j,k],p[k,i])
    def on(i,h,target):
        if cut[i]==h: return rev[i] if target else -rev[i]
        if cut[i]+1==h:return -rev[i] if target else rev[i]
        return F
    # Raw pairing between sender at i and receiver at j. If nonlocal, zero.
    A={};B={};C={}
    for i in it:
        for j in it:
            if abs(cut[i]-cut[j])>1 or i==j:
                A[i,j]=B[i,j]=C[i,j]=F;continue
            a=f.var();A[i,j]=a
            for h in (cut[i],cut[i]+1):f.clause(-a,-on(i,h,False),on(j,h,True))
            B[i,j]=f.both(a,p[i,j]);C[i,j]=f.both(a,p[j,i])
    def dot(terms):return f.parity(f.both(a,b) for a,b in terms)
    for i in it:
        for dual in (False, True):
            for j in (0, 1):
                bit = 2*dual + j
                msg = fields[i][bit]
                for final in (False, True):
                    # (1) uses row i of B before the event, C afterwards;
                    # (2) uses column i of C before the event, B afterwards.
                    if dual:
                        table = B if final else C
                        r = dot((table[k,i], fields[k][bit]) for k in it)
                    else:
                        table = C if final else B
                        r = dot((table[i,k], fields[k][bit]) for k in it)
                    endpoint_block = d if j ^ final else 0
                    at_endpoint = on(i, endpoint_block, dual)
                    f.clause(at_endpoint, r, -msg)
                    f.clause(at_endpoint, -r, msg)
    # Input probe = raw receiving vector of event j, output probe =
    # raw sending covector of i. All intermediate messages in this assay
    # are scalar. Off-diagonal block entries must vanish unless end-to-end.
    for j in it:
        m=[f.var() for _ in it]
        for i in it:
            before=dot((B[i,k],m[k]) for k in it)
            f.eq(m[i], f.xor(A[i,j],before))
            after=dot((C[i,k],m[k]) for k in it)
            out=f.xor(m[i],after)
            for h in (cut[j],cut[j]+1):
                for g in (cut[i],cut[i]+1):
                    if h!=g and {h,g}!={0,d}:
                        f.clause(-on(j,h,True),-on(i,g,False),-out)
    return f


def verify_rup(clauses, proof):
    """Retain all clauses. Accept only unit-propagation refutations."""
    watches = defaultdict(list)
    true = set()
    trail = []

    def propagate(units):
        pos = len(trail)
        for u in units:
            if -u in true:
                return False
            if u not in true:
                true.add(u)
                trail.append(u)
        while pos < len(trail):
            false = -trail[pos]
            pos += 1
            bucket = watches[false]
            i = 0
            while i < len(bucket):
                clause = bucket[i]
                if clause[1] == false:
                    clause[0], clause[1] = clause[1], false
                other = clause[1]
                if other not in true:
                    for k in range(2,len(clause)):
                        if -clause[k] not in true:
                            clause[0],clause[k] = clause[k],false
                            watches[clause[0]].append(clause)
                            bucket[i] = bucket[-1]
                            bucket.pop()
                            break
                    else:
                        if -other in true:
                            return False
                        trail.append(other)
                        true.add(other)
                        i += 1
                    continue
                i += 1
        return True

    def install(clause):
        s = set(clause)
        if s & true or any(-u in s for u in s):
            return True
        c = [u for u in sorted(s) if -u not in true]
        if not c:
            return False
        if len(c)==1:
            return propagate(c)
        for u in c[:2]:
            watches[u].append(c)
        return True

    for c in clauses:
        if not install(c):
            return
    for line in proof:
        if line.startswith('d '):
            continue
        c = list(map(int,line.split()))
        if not c or c.pop()!=0 or 0 in c:
            raise AssertionError('malformed proof')
        mark = len(trail)
        if propagate(-u for u in c):
            raise AssertionError(('non-RUP clause',c))
        while len(trail)>mark:
            true.remove(trail.pop())
        if not install(c):
            return
    raise AssertionError('no verified contradiction')


def test(pattern):
    s = candidates(pattern)
    f = model(pattern,s)
    # PySAT's proof stream is a temporary file; keep it in the project.
    tempfile.tempdir = str(Path(__file__).resolve().parent)
    with Solver(name='g4',bootstrap_with=f.cl,with_proof=True) as sol:
        if sol.solve() is not False:
            raise AssertionError(('not excluded',pattern))
        verify_rup(f.cl,sol.get_proof())
    counts = list(map(len,s))
    print(pattern, counts, 'verified UNSAT', flush=True)
    return counts
