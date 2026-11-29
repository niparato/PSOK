"""Read-only audit of the scalar certificate in results/revised.csv."""
from csv import DictReader
from fractions import Fraction
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integer_bound(n):
    """Clear 40**n in J_n; return L_n with a positive denominator."""
    power = 40**n
    numerator = (831 * n + 129) * power
    numerator += 13 * (47 - 7 * n) * 35**n
    numerator -= 27 * (20 + 7 * n) * 27**n
    return Fraction(numerator, 1480 * n * power)


def previous_bound(n):
    early = Fraction(29, 32) ** n
    late = Fraction(7, 11) ** n
    return (Fraction(14, 25) + (early - late) / (2 * n)
            - Fraction(3, 50) * early - Fraction(3, 22) * late)


def main():
    certificate = Path(__file__).resolve().parents[1] / "results" / "revised.csv"
    with certificate.open(newline="") as stream:
        rows = list(DictReader(stream))
    require(len(rows) == 14, "expected 14 certificate rows")
    rho = Fraction(20421985367039, 36372480000000)
    for n, row in enumerate(rows, 1):
        value = integer_bound(n)
        margin = value - rho
        require(int(row["n"]) == n and Fraction(row["L_n"]) == value,
                f"basis value at {n}")
        require(Fraction(row["margin"]) == margin and margin >= 0,
                f"margin at {n}")
        require((margin == 0) == (n == 6), f"minimizing index at {n}")
        require(int(row["tabulated floor"]) == (1480000 * n * margin) // 1,
                f"scaled margin at {n}")
    c = Fraction(831, 1480)
    require(c > rho and integer_bound(14) > c, "tail intercept")
    # After removing the positive exponential factors, each successive
    # drop in the two subtracted terms of J_n is affine in n.
    for base, slope, offset in [(Fraction(7, 8), 7, -47),
                                (Fraction(27, 40), 7, 20)]:
        require((1 - base) * slope > 0, "tail slope")
        require(14 * slope + offset > base * (15 * slope + offset),
                "tail drop at 14")
    previous = previous_bound(13)
    require(previous == min(map(previous_bound, range(1, 15))),
            "previous minimum among the first 14 indices")
    require(Fraction("0.55351918094") < previous < Fraction("0.55351918095") < rho,
            "comparison with the previous guarantee")
    print("PASS: 14 certificate rows, unique minimum at 6, monotone tail, comparison")


if __name__ == "__main__":
    main()
