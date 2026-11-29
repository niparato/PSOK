"""Question 7.2 of arXiv 2611.28063v1: min_A P(T_R(A) < T_A) - 1/2 is of order 1/k.

Upper bound for A = 23..k1, B = R(A) = 12..k (SOLUTION.md):
  P(T_B < T_A) - 1/2 = F(1) D / 2,  F(1) = E[min(T_A, T_B)] <= E[T_B],
  k! D <= 1/(k+1) + 2 sum_{d=2}^{k-1} C(2d,d) k!/(k+d)! + H_k,  H_k = 8(k-1)/(k! - 2(k-1)),
  E[T_B] = 1 / sum_{j>=1} (1/(jk)! - 1/(jk+1)!)   (David-Barton: no increasing run of length k).
Lower bound for every A (Corollary 6.3, k >= 8): 69345239 / (12982643212 (k+1)).

  python3 bound.py [kmax]        prints k, lower bound, upper bound, k * upper bound, and a
                                  Monte Carlo check of E[T_B] for k = 3, 4
"""
import math
import random
import sys
from fractions import Fraction as Fr


def monotone_wait_upper(k, terms=6):
    s = sum(Fr(1, math.factorial(j * k)) - Fr(1, math.factorial(j * k + 1)) for j in range(1, terms + 1))
    return 1 / s


def upper(k):
    kf = math.factorial(k)
    s = Fr(1, k + 1) + 2 * sum(Fr(math.comb(2 * d, d) * kf, math.factorial(k + d)) for d in range(2, k))
    s += Fr(8 * (k - 1), kf - 2 * (k - 1))
    return monotone_wait_upper(k) / kf * s / 2


def lower(k):
    return Fr(69345239, 12982643212 * (k + 1))


def mc_wait(k, trials, rng):
    total = 0
    for _ in range(trials):
        run, last, t = 1, rng.random(), 1
        while run < k:
            x = rng.random()
            t += 1
            run = run + 1 if x > last else 1
            last = x
        total += t
    return total / trials


def main():
    kmax = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    print(" k  lower(all A, k>=8)   upper(A=23..k1)   k*upper   six-term upper on E[T_12..k]/k!")
    for k in range(3, kmax + 1):
        u = upper(k)
        lo = f"{float(lower(k)):.3e}" if k >= 8 else "      -  "
        print(f"{k:2d}  {lo:>18}   {float(u):.6f}          {float(k * u):.4f}    {float(monotone_wait_upper(k) / math.factorial(k)):.6f}")
    rng = random.Random(3)
    for k in (3, 4):
        print(f"Monte Carlo E[T_12..{k}] = {mc_wait(k, 200000, rng):.3f}, six-term upper {float(monotone_wait_upper(k)):.3f}")


if __name__ == "__main__":
    main()
