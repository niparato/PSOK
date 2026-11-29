# A lower bound of 3/2 + 16/5751 for randomized list update

## Question

Five items start in a list. Accessing the item in position $i$ costs $i-1$. Immediately after access, that item may move forward for free. Any other adjacent swap costs one. What competitive ratio can a randomized rule guarantee when the request sequence is independent of its random choices? An additive constant independent of sequence length is allowed.

## Result

Every such algorithm has competitive ratio at least **$3/2+16/5751=17285/11502=1.5027821248\ldots$**. This improves the five-item bound $3/2+1/864$ and applies to every fixed list length of at least five. The optimal ratio remains open. This result has not been peer reviewed. [Ambühl, §2.5, pp. 38 and 41](https://doi.org/10.3929/ethz-a-004394113) · [Paper (PDF)](paper/main.pdf) · [Paper source](paper/main.tex)

## Proof and verification

A phase extends the nine leaves of Ambühl's game tree with further requests. Its expected offline comparator cost is $5751/512$. From every initial permutation, the expected online cost plus the change in a boundary potential is at least $17285/1024$. The potential terms telescope over repeated phases. [Distribution, proof and potential](SOLUTION.md)

The checker groups 156 possible request words into 1,047 observable prefixes, tests all 120 initial permutations and checks the offline minimum cost for every one of the 18,720 word–endpoint pairs. [Checker](check.py) · [All 120 inequalities](results/revised.csv) · [Run output](results/run.txt)

## Reproduction

Run in this directory with Python 3.10 or later and its standard library. The last line is `PASS` after both the comparison distribution and the revised distribution have been checked.

```sh
python3 -B check.py
```
