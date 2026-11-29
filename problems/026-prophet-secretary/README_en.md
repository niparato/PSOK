# The optimal prophet secretary ratio is below 0.722635487238961

## Question

Independent nonnegative rewards with known distributions arrive in uniformly random order. At each arrival the gambler sees the item's label and value and may accept it, ending the game. Rejections are final. What fraction of the expected maximum can the gambler guarantee on every input? The optimal fraction remains open.

## Answer

Take one deterministic item and 4,194,304 identically distributed items, each with 128 intermediate reward levels. On this input the optimal gambler's expected reward divided by the prophet's expected reward lies strictly between 0.722635487238960 and 0.722635487238961. Every universal guarantee is at most this ratio. This result is a preprint.

| Source | Upper bound under the same arrival and observation rules |
|---|---|
| Giambartolomei, Mallmann-Trenn and Saona | 0.7235 (their evaluation gives 0.72348603329…) |
| Shmalo, preprint | 0.7229334600126004777 |
| Present finite input | Strictly below 0.722635487238961 |

The earlier values appear in [Giambartolomei et al., Theorem 1.1 and Appendix C](https://arxiv.org/pdf/2304.04024) and [Shmalo, Theorem 1.1 and Section 3](https://doi.org/10.5281/zenodo.24147150).

## Proof and verification

The continuation value depends on the number of ordinary items left and on whether the deterministic item remains. At each arrival an optimal rule takes the larger of the observed reward and the continuation value. Dividing the resulting optimum by the expected maximum gives the ratio. The checker encloses both expectations using integer arithmetic and checks two smaller inputs with 2 and 16 intermediate levels. See the [paper](paper/main.pdf), [manuscript files](paper/), [distribution and proof](SOLUTION.md), [checker](check.py) and [reference output](results/run.txt).

## Reproduction

From this folder, run the following commands with Python 3.10 or later. The first checks all three inputs and the second independently checks the main input. Each uses only the standard library and prints `PASS` on success.

```sh
python3 -B check.py
python3 -I -B paper/verify.py
```
