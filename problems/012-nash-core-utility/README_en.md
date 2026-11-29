# Voter utilities in the fractional Nash core

## Question

A voter receives the sum of the selected fractions of the candidates they approve. [Goel, Jiang and Zhou, Section 6](https://arxiv.org/abs/2609.00486v1) ask whether this sum can differ between fractional Nash core solutions of the same election.

## Answer

**No.** Exchanging the payments and multipliers of two saddle points shows that each voter receives the same unweighted utility. The committee need not be unique: three splits in the source's Example 1 all give utilities (3/2, 3/2, 1). Weighted utilities can differ, even for two voters. The claim compares solutions; it does not assert existence.

[English paper (PDF)](paper/main.pdf) · [Source and bibliography](paper/) · [Proof in Japanese](SOLUTION.md). This result has not been peer reviewed.

## Verification

Run `python3 check.py` in this directory. The [checker](check.py) tests the payment conditions and all seven pairs among the supplied solutions of three elections using exact fractions. [Recorded output](results/run_check.txt)
