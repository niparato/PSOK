# One facility for five agents on a circle

Five agents report their locations on a circle. A mechanism selects a point on the circle, without payments. An agent's cost is the shorter arc length from the facility to their true location. A mechanism is strategyproof in expectation if no individual misreport decreases this expected cost for any fixed reports of the other four agents. How small can the worst-case ratio of expected total cost to the optimal total cost be?

| Guarantee for five agents | Value |
|---|---:|
| Farjoun–Meir upper bound from PCD | $7-4\sqrt{2}=1.3431457505\ldots$ |
| Upper bound here | $1.2458343178671987\ldots$ |
| Lower bound here | $27/26$ |

Cut at a uniformly random point and order the reports clockwise after the cut. Choose ranks two and four with probability $T=0.27806101914329\ldots$ each and rank three with probability $1-2T$. The upper bound is attained. This is the unique optimal choice among cut-independent, input-independent symmetric rank probabilities. The lower bound allows every strategyproof-in-expectation mechanism, including those with arbitrary locations as outputs. The exact optimum for five remains open. These results have not undergone peer review. [Farjoun–Meir, Theorem 4](https://arxiv.org/html/2510.17435v1#Thmtheorem4) · [Paper (PDF)](paper/main.pdf) · [Paper source](paper/main.tex)

The proof follows one report along a shortest arc to establish truthfulness. It expresses total cost as a quadratic on each of 16 regions and uses eight profiles and seven deviations for the lower bound. The independent checker isolates $T$ by rational bisection, checks all 31 nonempty faces in each region and verifies an equality profile. The `old-rule ratio` in the log refers to the comparison rule with weights $5/18$ at ranks two and four. For the lower bound it suffices to evaluate 12 breakpoints per profile, giving $324/312=27/26$. [Detailed proof](SOLUTION.md) · [Checker](check.py) · [Verification log](results/run.txt)

From this problem directory, run

```bash
python3 -m venv .venv
.venv/bin/python -m pip install python-flint==0.9.0 z3-solver==5.4.1.0
.venv/bin/python -B check.py
```

The `family uniqueness checks` flag reads `True` for the optimum and `False` for the rational comparison rule.
