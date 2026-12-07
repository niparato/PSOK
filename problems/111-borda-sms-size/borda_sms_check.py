"""Independent check of Theorem 15 (size of a smallest minimal support for a Borda winner) of
Contet-Grandi-Mengin, arXiv:2509.09312v5, against brute force on small complete n-weighted tournaments.

A support X (mu_X <= mu entrywise) makes w a necessary Borda winner when every completion keeps w's score maximal.
Small cases (full=True) enumerate the completions themselves; larger ones use the exact per-pair worst case, since
sigma_w - sigma_c is a sum of terms that each depend on one unordered pair.
usage: py -3.12 borda_sms_check.py"""
import itertools
import sys


def tournaments(m, n):
    pairs = list(itertools.combinations(range(m), 2))
    for ks in itertools.product(range(n + 1), repeat=len(pairs)):
        mu = [[0] * m for _ in range(m)]
        for (i, j), k in zip(pairs, ks):
            mu[i][j], mu[j][i] = k, n - k
        yield mu


def necessary_full(m, n, X, w):
    """Enumerate every completion of X and test that w keeps a maximal Borda score."""
    pairs = list(itertools.combinations(range(m), 2))
    ranges = [range(X[i][j], n - X[j][i] + 1) for i, j in pairs]  # value of mu'(i,j)
    for vals in itertools.product(*ranges):
        score = [0] * m
        for (i, j), v in zip(pairs, vals):
            score[i] += v
            score[j] += n - v
        if score[w] < max(score):
            return False
    return True


def necessary_pairwise(m, n, X, w):
    """Worst case over completions of sigma_w - sigma_c, pair by pair."""
    wmin = sum(X[w][d] for d in range(m) if d != w)
    return all(wmin >= sum(n - X[d][c] for d in range(m) if d != c) for c in range(m) if c != w)


def sms_brute(m, n, mu, w, full):
    cells = [(i, j) for i in range(m) for j in range(m) if i != j and mu[i][j] > 0]
    if not full:  # an edge (c,w) only lowers w's possible maximum, never its minimum, so it never helps a support
        cells = [(i, j) for i, j in cells if j != w]
    test = necessary_full if full else necessary_pairwise
    best = None
    for vals in itertools.product(*[range(mu[i][j] + 1) for i, j in cells]):
        size = sum(vals)
        if best is not None and size >= best:
            continue
        X = [[0] * m for _ in range(m)]
        for (i, j), v in zip(cells, vals):
            X[i][j] = v
        if test(m, n, X, w):
            best = size
    return best


def paper_formula(m, n, mu, w):
    N, sw = n * (m - 1), sum(mu[w])
    mn = min(mu[w][c] for c in range(m) if c != w)
    return (m - 1) * (N - sw) if sw <= N - mn else N - min(n * (m - 1) // m, mn)


def corrected_formula(m, n, mu, w):
    N, sw = n * (m - 1), sum(mu[w])
    mn = min(mu[w][c] for c in range(m) if c != w)
    if sw >= N - mn:
        return N - min(n * (m - 1) // m, mn)
    return sw + sum(max(0, N - sw - mu[w][c]) for c in range(m) if c != w)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    plan = [(2, n, True) for n in range(1, 7)] + [(3, n, True) for n in range(1, 4)] + [(3, n, False) for n in (4, 5, 6)]
    plan += [(4, 1, True), (4, 2, False), (4, 3, False), (5, 1, False)]
    for m, n, full in plan:
        cases = bad_paper = bad_strict = bad_fix = 0
        first = first_strict = None
        for mu in tournaments(m, n):
            scores = [sum(r) for r in mu]
            for w in range(m):
                if scores[w] != max(scores):
                    continue
                cases += 1
                s = sms_brute(m, n, mu, w, full)
                p, f = paper_formula(m, n, mu, w), corrected_formula(m, n, mu, w)
                # strictly inside the first branch: sigma_w < n(m-1) - min_c mu(w,c), not only at its boundary
                strict = scores[w] < n * (m - 1) - min(mu[w][c] for c in range(m) if c != w)
                bad_paper += p != s
                bad_strict += p != s and strict
                bad_fix += f != s
                if p != s and first is None:
                    first = (mu, w, s, p)
                if p != s and strict and first_strict is None:
                    first_strict = (mu, w, s, p)
        print(f'm={m} n={n} {"full" if full else "pairwise"}: cases {cases}, paper wrong {bad_paper} '
              f'(strict first branch {bad_strict}), corrected wrong {bad_fix}', flush=True)
        for label, item in (('first', first), ('first strict', first_strict)):
            if item:
                mu, w, s, p = item
                print(f'   {label} paper failure: mu={mu} w={w} smallest support {s} vs Theorem 15 {p}', flush=True)


if __name__ == '__main__':
    main()
