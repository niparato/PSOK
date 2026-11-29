"""Independent exact check of an MDP and a policy-improvement path printed by pi_dag.py, and an
attempt to round the MDP to small denominators while keeping the path valid.

Checks: every T(s, a, .) is a probability vector, 0 <= gamma < 1, the path lists every policy
exactly once, every step switches at least one state and each switched state's new action has
positive gain rho_pi(s, a) = R(s, a) + gamma sum_t T(s, a, t) V_pi(t) - V_pi(s) under the current
policy, computed with fractions. Also prints the value vectors along the path (they must rise).

  python3 verify_mdp.py <pi_dag output file> [denominator to round to]
"""
import ast
import itertools
import sys
from fractions import Fraction as Fr


def values(T, R, gamma, pi, n):
    A = [[(1 if i == j else 0) - gamma * T[i][pi[i]][j] for j in range(n)] + [R[i][pi[i]]] for i in range(n)]
    for c in range(n):
        p = next(r for r in range(c, n) if A[r][c] != 0)
        A[c], A[p] = A[p], A[c]
        A[c] = [x / A[c][c] for x in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                A[r] = [x - A[r][c] * y for x, y in zip(A[r], A[c])]
    return [A[i][n] for i in range(n)]


def check(path, T, R, gamma, n, k):
    """Return (ok, smallest gain used, number of multi-switch steps, value vectors)."""
    ok = all(x >= 0 for Ts in T for row in Ts for x in row) and all(sum(row) == 1 for Ts in T for row in Ts)
    ok &= 0 <= gamma < 1 and sorted(path) == sorted(itertools.product(range(k), repeat=n))
    least, multi, Vs = None, 0, []
    for pi, nxt in zip(path, path[1:]):
        V = values(T, R, gamma, pi, n)
        Vs.append(V)
        switched = [s for s in range(n) if nxt[s] != pi[s]]
        ok &= bool(switched)
        multi += len(switched) > 1
        for s in switched:
            a = nxt[s]
            g = R[s][a] + gamma * sum(T[s][a][t] * V[t] for t in range(n)) - V[s]
            ok &= g > 0
            least = g if least is None or g < least else least
    Vs.append(values(T, R, gamma, path[-1], n))
    ok &= all(all(b >= a for a, b in zip(u, v)) and u != v for u, v in zip(Vs, Vs[1:]))
    return ok, least, multi, Vs


def main():
    lines = open(sys.argv[1]).read().splitlines()
    path = ast.literal_eval(next(l for l in lines if l.startswith("PATH "))[5:])
    T = [[[Fr(x) for x in row] for row in Ts] for Ts in ast.literal_eval(next(l for l in lines if l.startswith("T "))[2:])]
    R = [[Fr(x) for x in row] for row in ast.literal_eval(next(l for l in lines if l.startswith("R "))[2:])]
    gamma = Fr(19, 20)
    n, k = len(T), len(T[0])
    ok, least, multi, Vs = check(path, T, R, gamma, n, k)
    print(f"n={n} k={k} gamma={gamma}: path of {len(path)} policies valid: {ok}; smallest gain {float(least):.3e}; "
          f"{multi} multi-switch steps")
    if len(sys.argv) > 2:
        d = int(sys.argv[2])
        Tq = [[[Fr(round(x * d), d) for x in row] for row in Ts] for Ts in T]
        for Ts in Tq:
            for row in Ts:
                row[row.index(max(row))] += 1 - sum(row)
        Rq = [[Fr(round(x * d), d) for x in row] for row in R]
        ok2, least2, _, _ = check(path, Tq, Rq, gamma, n, k)
        print(f"rounded to 1/{d}: valid {ok2}" + (f", smallest gain {float(least2):.3e}" if ok2 else ""))
        if ok2:
            print("T =", [[[str(x) for x in row] for row in Ts] for Ts in Tq])
            print("R =", [[str(x) for x in row] for row in Rq])


if __name__ == "__main__":
    main()
