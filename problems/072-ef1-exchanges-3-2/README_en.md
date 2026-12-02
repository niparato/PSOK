# Reaching EF1 by exchanges with three agents and two goods each: f(3,2) = 2

**Question.** Yuen, Igarashi, Kamiyama and Suksompong (arXiv:2412.19264v2, Sections 5.1 and 6) prove 2 <= f(3,2) <= 3 and ask to tighten such bounds.

**Answer.** f(3,2) = 2: some EF1 allocation is always reachable within two exchanges.

**Checks.** An exact SAT search and a separately written order enumeration agree. An outside review confirmed the value and asked for the points in REVIEW_RESPONSE.md; the corrected version was reviewed again. No person has reviewed this result.

See the [English paper](paper/main.pdf), the [full proof](SOLUTION.md) and the [outputs](results/).

## Reproduction

```text
py -3.12 verify.py --params params.json --artifacts artifacts
py -3.12 order_check.py 3 2 2
py -3.12 control_check.py
```
