# Envy-free cake division for four agents in 151 queries and 33 physical cuts

Four agents each assign the interval $[0,1]$ total value one under an additive, nonatomic valuation. How many queries and cut points suffice in the worst case to divide the entire cake so that each agent weakly prefers their own share to every other share? A share may contain several intervals. A Cut query seeks an endpoint for a given value. An Eval query returns an interval's value. Only a boundary adopted by the protocol counts as a physical cut.

| Protocol | Cut | Eval | Total queries | Physical cuts |
|---|---:|---:|---:|---:|
| Amanatidis et al., stated query budget | 61 | 110 | 171 | 38 |
| Present protocol | 54 | 97 | 151 | 33 |

Theorem 1 of Amanatidis et al. gives the two query counts. The 38 physical cuts follow by counting boundaries in their schedule, $5\cdot5+3\cdot4+1$. The new bounds allow tied preferences and zero-value intervals. The minimum worst-case costs remain open. This manuscript has not been peer reviewed. [Published Theorem 1](https://ir.cwi.nl/pub/27996/27996.pdf#page=6) · [Full query count](https://arxiv.org/pdf/1807.00317#page=16) · [Paper (PDF)](paper/main.pdf) · [Manuscript files](paper/)

## Proof

The same cutter quarters the residue up to five times. The other agents rank the quarters and, if necessary, trim some before allocation. When exchanging one round's pieces, each agent's gain is computed against every other recipient, including agents they already dominate. Here an agent dominates another if giving the latter the entire residue would cause no envy. The amended rule gives either a complete envy-free allocation or an envy-free partial allocation in which one agent dominates two others. The first phase uses at most 45 Cut, 75 Eval and 25 physical cuts. In the final phase, if two favorites coincide, the protocol defers the assignment and lets the agents choose bundles made from two divisions. This phase needs at most 9 Cut, 22 Eval and 8 physical cuts. [Detailed proof and example](SOLUTION.md)

## Verification

- The budget check enumerates all $24^3=13{,}824$ rank profiles. Each initial round uses at most 9 Cut, 15 Eval and 5 physical cuts. Each final branch allocates the whole residue and satisfies all 12 directed envy comparisons. [Checker](check.py) · [Output](results/check.txt)
- After relabeling the four quarters, the first-phase checker tests 5,952 reassignment outcomes, the common choice of a round, and domination of two distinct agents after round five. [Checker](front.py) · [Output](results/front.txt)
- With the published round-selection rule, an exact rational example leaves one agent envying another by $1/457$. The amended rule excludes that choice. [Checker](check_example.py) · [Output](results/example.txt)

From this directory run the following commands with Python 3.10 or later. The first checker uses only the standard library. The other checks print `PASS` or the budget tuple `(54, 97, 33)` and the branch comparisons.

```sh
python3 check_example.py
python3 -m venv .venv
.venv/bin/python -m pip install z3-solver==5.4.1.0
.venv/bin/python front.py
.venv/bin/python check.py
```
