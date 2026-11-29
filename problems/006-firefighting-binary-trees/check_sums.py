"""Necessary size condition from the signed contributions of boundary vertices."""
for d, i, k in [(5, 19, 2), (8, 166, 3), (10, 677, 4), (12, 2725, 5), (15, 43689, 6)]:
    n = (1 << (d + 1)) - 1
    terms = {0}  # padding: at most k boundary vertices
    for h in range(d + 1):
        q = 1 << h
        terms.update((-1, 2*q-2, -q, q-1, 1-2*q))
    sums = {0}
    for _ in range(k):
        sums = {a + b for a in sums for b in terms}
    if i in sums or i-n in sums:
        raise ValueError(f'no exclusion for d={d}, i={i}, k={k}')
    print(f'd={d} i={i} k={k}: {len(sums)} sums, neither i nor i-n present')
