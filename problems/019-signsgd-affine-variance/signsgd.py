"""SignSGD divergence counterexamples with affine-variance constant D1 in (n, 2n^2).

Source: Y. Zhang, "On the Principles Behind Neural Network Optimizers", arXiv:2608.16760v1,
Remark 5: "An intriguing open question is whether there exist more counterexamples with
D1 in (n, 2n^2)." Setting: l = (1/n) sum_i l_i, each l_i' L-Lipschitz, l lower bounded, and
sum_i |l_i'|^2 <= D1 |l'|^2 + D0 (Assumption 2.2); SignSGD = Adam with beta1 = beta2 = epsilon = 0 (sign(0) = 0):
theta_{k+1} = theta_k - eta_k sign(l_tau'(theta_k)), tau uniform (Algorithm 1.1), eta_k = eta0/sqrt(k).

Family Q(n, p, a): p components B x^2/2 and q = n - p components -a x^2/2 (q > n/2), with
p B - q a = 1, so l = x^2/(2n). For x != 0 the majority sign points away from 0.
If x1 is outside the countable set from which a finite sequence of steps can reach 0
(e.g. eta0 = 1 and x1 = pi in exact arithmetic), |x_k| / sqrt(k) -> 2 eta0 (q - p)/n
almost surely. Zero is absorbing, so x1 != 0 alone does not suffice.
Exact ratio: sum l_i'^2 / l'^2 = n^2 ((1 + q a)^2 / p + q a^2) for
every x != 0, which tends to n^2/p as a -> 0; p = ceil(n/2) - 1 is the best choice.

  python3 signsgd.py
"""
import math
import random
from fractions import Fraction


def ratio_Q(n, p, a):
    """Exact sup of sum l_i'^2 / l'^2 for Q(n, p, a) (constant in x)."""
    q = n - p
    B = (1 + q * a) / p
    return n * n * (p * B * B + q * a * a)


def ratio_paper(n, a):
    """Same ratio for the paper's (2.5): coefficients of h(x) average 1/n; the mean gradient is h(x)/n."""
    return n * n * ((1 + (n - 1) * a) ** 2 + (n - 1) * a * a)


def run(n, p, a, eta0, x1, steps, seed):
    q = n - p
    B = (1 + q * a) / p
    rng = random.Random(seed)
    x = x1
    for k in range(1, steps + 1):
        i = rng.randrange(n)
        g = B * x if i < p else -a * x
        x -= eta0 / math.sqrt(k) * (1 if g > 0 else -1 if g < 0 else 0)
    return x


def run_paper(n, a, eta0, x1, steps, seed):
    """Sample endpoint on (2.5); the mean gradient is constant on its right tail."""
    rng = random.Random(seed)
    x = x1
    for k in range(1, steps + 1):
        i = rng.randrange(n)
        if i == 0:
            g = (1 + (n - 1) * a) * (1 if x >= -1 else (x + 2))
        else:
            g = -a * (1 if x >= -1 else (x + 2))
        x -= eta0 / math.sqrt(k) * (1 if g > 0 else -1 if g < 0 else 0)
    return x


def wrong_majority_bound_check(n, trials, seed):
    """Random slopes: whenever the majority sign opposes the mean, the ratio is >= n^2/p_max."""
    rng = random.Random(seed)
    pmax = math.ceil(n / 2) - 1
    worst = math.inf
    hits = 0
    for _ in range(trials):
        g = [rng.choice([-1, 1]) * rng.random() ** rng.choice([1, 3, 6]) for _ in range(n)]
        m = sum(g) / n
        if m == 0:
            continue
        agree = sum(1 for x in g if x * m > 0)
        oppose = sum(1 for x in g if x * m < 0)
        if oppose > agree:
            hits += 1
            worst = min(worst, sum(x * x for x in g) / (m * m))
    return hits, worst, Fraction(n * n, pmax)


if __name__ == "__main__":
    print("threshold n^2/p_max (p_max = ceil(n/2) - 1) versus n and 2n^2:")
    for n in range(3, 12):
        pmax = math.ceil(n / 2) - 1
        print(f"  n={n:2d}: p_max={pmax}, n^2/p_max={Fraction(n * n, pmax)} ({n * n / pmax:.3f}), "
              f"n={n}, 2n^2={2 * n * n}")
    print("\nexact ratios (Fractions):")
    for n in (3, 4, 5, 6, 7):
        pmax = math.ceil(n / 2) - 1
        for a in (Fraction(1, 100), Fraction(1, 1000)):
            print(f"  n={n} p={pmax} a={a}: D1 = {ratio_Q(n, pmax, a)} = {float(ratio_Q(n, pmax, a)):.4f}")
    print("\npaper (2.5): D1 = n^2((1+(n-1)a)^2 + (n-1)a^2)")
    for n in (3, 4, 10):
        a = Fraction(1, (n - 1) ** 2)
        print(f"  n={n} a=1/(n-1)^2: D1 = {ratio_paper(n, a)} = {float(ratio_paper(n, a)):.4f} (2n^2 = {2 * n * n})")
    for a in (Fraction(1, 100), Fraction(1, 1000)):
        print(f"  n=3 a={a}: D1 = {float(ratio_paper(3, a)):.4f}")
    print("\nSignSGD runs on Q(n, p_max, a), eta0 = 0.1, x1 = 1, 10^6 steps, 5 seeds:")
    steps = 10 ** 6
    for n, a in ((3, 0.01), (4, 0.01), (5, 0.01), (7, 0.01)):
        pmax = math.ceil(n / 2) - 1
        mu = (n - 2 * pmax) / n
        xs = [run(n, pmax, a, 0.1, 1.0, steps, s) for s in range(5)]
        pred = 2 * 0.1 * mu * math.sqrt(steps)
        print(f"  n={n} D1={ratio_Q(n, pmax, a):.3f}: |x_(T+1)| = {[round(abs(x), 1) for x in xs]}, "
              f"predicted 2 eta0 mu sqrt(T) = {pred:.1f}, 5-seed sample minimum of l(x_(T+1)) approx. {min(x * x for x in xs) / (2 * n):.1f}")
    print("\nSignSGD on the paper's (2.5) with n = 3, a = 0.01 (D1 = 9.37), x1 = -3:")
    xs = [run_paper(3, 0.01, 0.1, -3.0, steps, s) for s in range(5)]
    print(f"  x_(T+1) = {[round(x, 1) for x in xs]}")
    print("\nrandom check of the lower bound (wrong majority => ratio >= n^2/p_max):")
    for n in (3, 4, 5, 6, 7, 8, 9):
        hits, worst, bound = wrong_majority_bound_check(n, 200000, n)
        print(f"  n={n}: {hits} wrong-majority samples, smallest ratio {worst:.4f} >= {float(bound):.4f}: {worst >= bound}")
