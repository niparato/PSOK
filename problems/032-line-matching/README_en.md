# A lower bound for online matching on the line at every server count

An algorithm knows the locations of $n$ servers on the real line. Each arriving request must be matched irrevocably to an unused server at a cost equal to their distance. The input is fixed independently of the algorithm’s random choices. The optimal randomized competitive ratio $R_n$ compares expected cost on each input with the minimum offline cost, taking the worst case over server placements and request sequences.

**For every integer $n\ge1$, $R_n\ge(2/5)\sqrt{\log_2(n+1)}$.** The order of growth remains open. This result is a preprint.

| Comparison | Previous lower bound | Present lower bound |
|---|---|---|
| $n=2^k-1$ | Published theorem $\sqrt{k}/15$. Its proof also gives $(n+1)k/[12n(\sqrt{k}+3+2^{-n})]$. | $(2/5)\sqrt{k}$ |
| Asymptotic coefficient of $\sqrt{\log_2(n+1)}$ | $1/12$ from the displayed bound along that subsequence | At least $(4/5)\sqrt{\pi/(2\log_2 6)}>0.6236$ for the lower limit through all $n$ |

Peserico and Scquizzato use equally spaced servers. Our construction generally has unequal spacings. The comparison concerns $R_n$, which takes the worst case over placements. [Published Theorem 2.3 and proof](https://doi.org/10.1145/3594873)

## Proof and reproducibility

A uniformly chosen balanced sign sequence specifies the requests. All sign sequences have the same offline cost. A spacing argument gives a lower bound on the conditional expected cost of each online round. Their sum divided by the offline cost gives the claimed bound. [Paper (PDF)](paper/main.pdf) · [Paper source](paper/main.tex) · [Proof](SOLUTION.md)

For $n=2^{331}-1$, the 4,224 state rows covering 128 rounds give a distributional lower bound strictly between 10.195375608187 and 10.195375608188. [Certificate](results/certificate-rows.csv) · [Round totals](results/rounds.csv)

Run the following in this directory with Python 3.10 or later. The standard-library checker regenerates the round totals and prints `PASS` after verifying the finite example, the all-$n$ inequalities and exact small assignment problems. [Checker](check.py) · [Recorded run](results/run.txt)

```sh
python3 -B check.py
```
