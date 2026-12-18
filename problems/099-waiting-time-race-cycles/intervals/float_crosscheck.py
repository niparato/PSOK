#!/usr/bin/env python3
"""Floating-point cross-check of the interval certificates, written apart from the certificate code.

Usage (from this folder): py -3.12 float_crosscheck.py [certified_intervals.csv] [longest_cover.csv] [report.txt]
Needs numpy. The report goes to ../results/intervals_float_crosscheck.txt by default.

W(U,V) = P(tau_U < tau_V) + P(tau_U = tau_V)/2 on two independent streams with the same p = P(H).
  Method A: solve the absorbing chain on pairs of prefix states (short words only).
  Method B: propagate each waiting-time law separately and sum f_U(t) (S_V(t) + f_V(t)/2).
Neither method is a proof; this only checks that the exact certificate agrees with plain numerics.
"""
import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Fr
from itertools import product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def decode(s):
    a = s.split(':')
    if a[0] == 'R':
        return 'H' * int(a[1])
    if a[0] == 'S':
        return 'H' * int(a[1]) + 'T' + 'H' * int(a[2])
    return s


def automaton(w):
    """KMP transitions succ[i, c]: from matched length i (0..m-1) on letter c (0=H, 1=T); m means a hit."""
    m = len(w)
    fail = [0] * (m + 1)
    k = 0
    for i in range(1, m):
        while k and w[i] != w[k]:
            k = fail[k]
        if w[i] == w[k]:
            k += 1
        fail[i + 1] = k
    succ = np.zeros((m, 2), dtype=np.int64)
    for i in range(m):
        for c, ch in enumerate('HT'):
            j = i
            while w[j] != ch and j:
                j = fail[j]
            succ[i, c] = j + 1 if w[j] == ch else 0
    return succ


def automaton_brute(w):
    """By definition: the longest prefix of w that is a suffix of w[:i] + ch."""
    m = len(w)
    return [[max(k for k in range(min(m, i + 1) + 1) if (w[:i] + ch).endswith(w[:k])) for ch in 'HT']
            for i in range(m)]


def law(w, p, tol=1e-16):
    """f[t] = P(tau = t), S[t] = P(tau > t). S is the remaining mass itself, not 1 minus a sum."""
    succ = automaton(w)
    m = len(w)
    q = 1.0 - p
    x = np.zeros(m)
    x[0] = 1.0
    f, S = [0.0], [1.0]
    sH, sT = succ[:, 0], succ[:, 1]
    while S[-1] > tol:
        y = np.bincount(sH, weights=p * x, minlength=m + 1) + np.bincount(sT, weights=q * x, minlength=m + 1)
        f.append(y[m])
        x = y[:m]
        S.append(x.sum())
    return np.array(f), np.array(S)


def score_laws(lu, lv):
    """Method B. The truncated remainder is below the smaller final survival (< tol)."""
    fu, _ = lu
    fv, Sv = lv
    L = min(len(fu), len(fv))
    return float(np.sum(fu[1:L] * (Sv[1:L] + fv[1:L] / 2)))


def score_chain(u, v, p):
    """Method A: value of U from the pair of prefix states (i, j); a tie counts one half."""
    su, sv = automaton(u), automaton(v)
    m, n = len(u), len(v)
    pr = (p, 1.0 - p)
    N = m * n
    A = np.eye(N)
    r = np.zeros(N)
    for i in range(m):
        for j in range(n):
            k = i * n + j
            for cu, cv in product((0, 1), (0, 1)):
                a, b = su[i, cu], sv[j, cv]
                pp = pr[cu] * pr[cv]
                if a == m and b == n:
                    r[k] += pp / 2
                elif a == m:
                    r[k] += pp
                elif b < n:
                    A[k, a * n + b] -= pp
    return float(np.linalg.solve(A, r)[0])


def check_row(row):
    """Method B for the three edges of one row at its ends and at 1/4, 1/2, 3/4."""
    lo, hi = Fr(row['lo']), Fr(row['hi'])
    ws = [decode(row[k]) for k in 'ABC']
    bounds = [Fr(row[k]) for k in ('W_AB_lower', 'W_BC_lower', 'W_CA_lower')]
    out = []
    for t in (0, Fr(1, 4), Fr(1, 2), Fr(3, 4), 1):
        p = float(lo + (hi - lo) * t)
        laws = [law(w, p) for w in ws]
        out.append((p, [score_laws(laws[i], laws[(i + 1) % 3]) for i in range(3)]))
    return row, bounds, out


def main():
    args = sys.argv[1:]
    cert_csv = Path(args[0]) if len(args) > 0 else HERE / 'certified_intervals.csv'
    cover_csv = Path(args[1]) if len(args) > 1 else HERE / 'longest_cover.csv'
    report = Path(args[2]) if len(args) > 2 else HERE.parent / 'results' / 'intervals_float_crosscheck.txt'
    lines = []

    def say(*a):
        s = ' '.join(str(x) for x in a)
        print(s, flush=True)
        lines.append(s)

    # 1. Transitions against the definition, for every word of length at most 8.
    total = bad = 0
    for m in range(1, 9):
        for t in product('HT', repeat=m):
            w = ''.join(t)
            total += 1
            bad += automaton(w).tolist() != automaton_brute(w)
    say(f'[automaton] words up to length 8: {total}, mismatches {bad}')

    # 2. The 37-letter witness by both methods, at the stated points and boundaries.
    A, B, C = 'H' * 37, 'HT' + 'H' * 22, 'H' * 9 + 'T' + 'H' * 12
    say('[37] word lengths', len(A), len(B), len(C))
    maxdiff = 0.0
    for ps in ['0.969998', '0.97', '0.970002', '0.969959755', '0.970165452', '0.969959754', '0.970165453']:
        p = float(Fr(ps))
        la = {w: law(w, p) for w in (A, B, C)}
        vb = [score_laws(la[A], la[B]), score_laws(la[B], la[C]), score_laws(la[C], la[A])]
        va = [score_chain(A, B, p), score_chain(B, C, p), score_chain(C, A, p)]
        diff = max(abs(x - y) for x, y in zip(va, vb))
        maxdiff = max(maxdiff, diff)
        say(f'[37] p={ps}  AB {va[0]:.15f}  BC {va[1]:.15f}  CA {va[2]:.15f}  (A-B diff {diff:.1e})')
    say(f'[37] max |method A - method B| = {maxdiff:.2e}')

    def root(fn, a, b):
        fa = fn(a) - 0.5
        for _ in range(60):
            mid = (a + b) / 2
            fm = fn(mid) - 0.5
            if (fm > 0) == (fa > 0):
                a, fa = mid, fm
            else:
                b = mid
        return (a + b) / 2
    left = root(lambda p: score_chain(A, B, p), 0.96995, 0.96997)
    right = root(lambda p: score_chain(C, A, p), 0.97016, 0.97017)
    say(f'[37] W(A,B)=1/2 at p = {left:.12f}  (stated: between 0.969959754 and 0.969959755)')
    say(f'[37] W(C,A)=1/2 at p = {right:.12f}  (stated: between 0.970165452 and 0.970165453)')
    lo, hi = 0.969959755, 0.970165452
    worst = [1.0, 1.0, 1.0]
    for k in range(201):
        p = lo + (hi - lo) * k / 200
        v = [score_chain(A, B, p), score_chain(B, C, p), score_chain(C, A, p)]
        worst = [min(x, y) for x, y in zip(worst, v)]
    say(f'[37] min over 201 points of J: AB {worst[0]:.15f}  BC {worst[1]:.15f}  CA {worst[2]:.15f}')

    # 3. Every ledger row, three edges, five points.
    rows = list(csv.DictReader(open(cert_csv, newline='')))
    say(f'[rows] {len(rows)} rows')
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as pool:
        results = list(pool.map(check_row, rows, chunksize=1))
    not_cycle, below_bound, tiny = [], [], []
    min_margin = (1.0, None)
    for row, bounds, out in results:
        for p, vals in out:
            for i, (v, bd) in enumerate(zip(vals, bounds)):
                margin = v - 0.5
                if margin < min_margin[0]:
                    min_margin = (margin, (row['lo'], row['hi'], i, p))
                if abs(margin) < 1e-12:
                    tiny.append((row['lo'], row['hi'], i, p, margin))
                elif margin < 0:
                    not_cycle.append((row['lo'], row['hi'], i, p, margin))
                if v < float(bd) - 1e-12:
                    below_bound.append((row['lo'], row['hi'], i, p, v, float(bd)))
    say(f'[rows] points with W<=1/2 (beyond 1e-12): {len(not_cycle)}')
    for x in not_cycle[:20]:
        say('   ', x)
    say(f'[rows] points where W is below the stated lower bound by more than 1e-12: {len(below_bound)}')
    for x in below_bound[:20]:
        say('   ', x)
    say(f'[rows] points with |W-1/2|<1e-12 (not decided in floating point): {len(tiny)}')
    say(f'[rows] smallest margin W-1/2 over all sampled points: {min_margin[0]:.3e} at {min_margin[1]}')
    rep = [min(Fr(r[k]) for k in ('W_AB_lower', 'W_BC_lower', 'W_CA_lower')) - Fr(1, 2) for r in rows]
    say(f'[rows] smallest stated lower-bound margin: {float(min(rep)):.3e}')

    # 4. Union, longest component, greedy cover and the endpoint band (exact rationals).
    iv = sorted((Fr(r['lo']), Fr(r['hi'])) for r in rows)
    comps = []
    for a, b in iv:
        if comps and a <= comps[-1][1]:
            comps[-1][1] = max(comps[-1][1], b)
        else:
            comps.append([a, b])
    width = sum(b - a for a, b in comps)
    longest = max(comps, key=lambda z: z[1] - z[0])
    say(f'[union] components {len(comps)}, total width {float(width):.9f}, longest '
        f'[{float(longest[0]):.9f}, {float(longest[1]):.9f}] width {float(longest[1] - longest[0]):.9f}')
    say(f'[union] all intervals above 1/2: {all(a > Fr(1, 2) for a, _ in iv)}')
    cov = list(csv.DictReader(open(cover_csv, newline='')))
    keys = {(r['lo'], r['hi'], r['A'], r['B'], r['C']) for r in rows}
    in_ledger = all((r['lo'], r['hi'], r['A'], r['B'], r['C']) in keys for r in cov)
    x = longest[0]
    chain_ok = min(Fr(r['lo']) for r in cov) <= longest[0]
    for r in sorted(cov, key=lambda r: Fr(r['lo'])):
        chain_ok = chain_ok and Fr(r['lo']) <= x
        x = max(x, Fr(r['hi']))
    chain_ok = chain_ok and x >= longest[1]
    say(f'[cover] rows {len(cov)}, all in ledger {in_ledger}, covers the longest component without gaps {chain_ok}')
    p5 = Fr(9999, 10000) ** 5
    ends = [(r['lo'], r['hi'], r['A'], r['B'], r['C']) for r in rows if Fr(r['lo']) < p5 < Fr(r['hi'])]
    say(f'[endpoint] (9999/10000)^5 = {float(p5):.12f}; rows containing it: {ends}')

    # 5. Rows of maximum length <= 8 must lie in the 16 Appendix E-C windows of arXiv:2601.16580v2
    #    (the paper's 0 read as H; printed endpoints padded outward by 0.00002).
    published = [('0.72097', '0.72283'), ('0.74274', '0.74448'), ('0.72936', '0.73069'), ('0.70653', '0.70678'),
                 ('0.59244', '0.59247'), ('0.50739', '0.50740'), ('0.73539', '0.73621'), ('0.62149', '0.62150'),
                 ('0.67205', '0.67251'), ('0.78023', '0.78175'), ('0.77126', '0.77219'), ('0.75959', '0.76019'),
                 ('0.62374', '0.62376'), ('0.61477', '0.61477'), ('0.62025', '0.62025'), ('0.69639', '0.69650')]
    pad = Fr('0.00002')
    win = [(Fr(a) - pad, Fr(b) + pad) for a, b in published]
    short = [r for r in rows if max(len(decode(r[k])) for k in 'ABC') <= 8]
    outside = [(r['lo'], r['hi']) for r in short if not any(a <= Fr(r['lo']) and Fr(r['hi']) <= b for a, b in win)]
    say(f'[census] rows with maximum length <= 8: {len(short)}; not inside a padded published window: {outside}')
    cut = [tuple(c) for c in comps]
    for l, r in win + [(Fr('0.7994'), Fr('0.7996')), (p5, Fr(1))]:
        nxt = []
        for a, b in cut:
            if b <= l or a >= r:
                nxt.append((a, b))
                continue
            if a < l:
                nxt.append((a, l))
            if r < b:
                nxt.append((r, b))
        cut = nxt
    say(f'[census] width outside the earlier PSOK bands and padded published windows: {float(sum(b - a for a, b in cut)):.12f}')

    # 6. The six rows displayed in SOLUTION.md are in the ledger.
    table = [('0.715981417', '0.716109827', 'S:0:10', 'THTHT', 'HTHHHTHH'),
             ('0.725964144', '0.726018195', 'S:1:9', 'THTTH', 'HHTTHHHH'),
             ('0.763420780', '0.763945284', 'S:3:5', 'THHTH', 'R:9'),
             ('0.805835933', '0.807072493', 'S:0:9', 'HTTH', 'R:10'),
             ('0.917872355', '0.918082160', 'R:32', 'S:7:23', 'HTTHH'),
             ('0.969959755', '0.970165452', 'R:37', 'S:1:22', 'S:9:12')]
    say(f'[table] displayed rows found in the ledger: {sum(t in keys for t in table)}/6')
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text('\n'.join(lines) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
