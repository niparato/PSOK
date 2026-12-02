"""Exact search on a cyclic table for seven-variable cubics."""
from itertools import combinations, combinations_with_replacement, permutations
from cyclic import rank, weight_certificate


def exterior(entries, p):
    rows = [[] for _ in range(7)]
    for J in combinations(range(7), p+1):
        for k in range(7):
            rows[(sum(J)+k)%7].append((J,k))
    blocks = [[] for _ in rows]
    for I in combinations(range(7),p):
        for j in range(7):
            r = (sum(I)-j)%7
            col = {}
            for i in range(7):
                k = (-i-j)%7
                if (i,j,k) in entries and i not in I:
                    col[(tuple(sorted((i,)+I)),k)] = (-1)**sum(a<i for a in I)
            if col:
                blocks[r].append([col.get(key,0) for key in rows[r]])
    return sum(map(rank,blocks))


def search_seven():
    table = list(m for m in combinations_with_replacement(range(7),3) if sum(m)%7==0)
    counts = [0]*5
    unresolved = []
    for bits in range(1<<len(table)):
        keep = [m for j,m in enumerate(table) if bits>>j&1]
        entries = {t for m in keep for t in permutations(m)}
        counts[0]+=1
        # Rows of the one-slot flattening have disjoint supports, by residue.
        if len({i for i,j,k in entries})!=7: continue
        counts[1]+=1
        if exterior(entries,1)>42: continue
        counts[2]+=1
        if exterior(entries,2)>105: continue
        counts[3]+=1
        if exterior(entries,3)>140: continue
        counts[4]+=1
        w = weight_certificate(table,keep,7)
        if w is None:
            unresolved.append(min(tuple(sorted(tuple(sorted(p[i] for i in m)) for m in keep))
                                  for q in permutations(range(1,7)) for p in [(0,)+q]))
        else:
            # Fourier numerator in Z[z]/(1+z+...+z^6): z^6=-sum_{j<6} z^j.
            for m in combinations_with_replacement(range(7),3):
                exps = [(h*sum(m))%7 for h in range(7)]
                coeff = tuple(exps.count(i)-exps.count(6) for i in range(6))
                power = sum(w[i] for i in m)
                if (any(coeff) and power<0 or
                    (coeff if not power else (0,)*6) != (7*int(m in keep),0,0,0,0,0)):
                    raise AssertionError('seven-point Fourier limit')
    return counts,unresolved


def check_seven():
    counts, other = search_seven()
    patterns = {((0,0,0),(1,1,2),(3,3,4),(5,5,6)),
                ((0,0,0),(1,1,2),(1,3,3),(4,4,5),(4,6,6)),
                ((0,0,0),(1,1,2),(1,3,3),(1,4,5),(4,4,6))}
    if counts != [4096,2790,87,87,87] or len(other)!=11 or set(other)!=patterns:
        raise AssertionError('seven-variable masks or certificates')
    # (A +/- t C + t^2 B)^3: check pole cancellation and the constant
    # coefficient after adding both cubes, removing 2 A^3, dividing by 2t^2.
    terms = {}
    from itertools import product
    for factors in product(range(3), repeat=3):  # A,B,C
        b,c = factors.count(1),factors.count(2)
        if 2*b+c<=2:
            terms[b,c] = terms.get((b,c),0)+1+(-1)**c
    if terms!={(0,0):2,(0,1):0,(1,0):6,(0,2):6}:
        raise AssertionError('three-cube jet')
    print('seven-variable masks, concise, wedge survivors:', counts,
          '; 76 Fourier and 11 block certificates')


if __name__=='__main__':
    check_seven()
