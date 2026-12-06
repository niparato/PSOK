# Depth-first versus directional search at threshold gates

## Question

Fuki Ito and Toshio Suzuki, Separation and collapse of equilibria inequalities on AND-OR trees without shape constraints, arXiv:2405.20138v3, 2025. [Source](https://arxiv.org/abs/2405.20138). The original question is quoted in [SOLUTION.md](SOLUTION.md).

## Answer and method

For finite read-once trees of odd-arity majority gates, depth-first and directional complexities coincide; general thresholds can separate, with $7/2<18/5$ for a four-leaf example. An induction constructs matching hard distributions and directional mixtures for odd-majority trees. Explicit strategies and hard distributions prove the four-leaf separation. See the complete proof in [SOLUTION.md](SOLUTION.md) and the paper in [paper/](paper/).

## Reproduction

Run from this folder:

```text
py -3.12 check.py
py -3.12 indep_check.py
```

Outputs are in [results/](results/).

## Checks and reviews

The independent checker written from the source definitions agrees. The independent review found no mathematical gap. Its minor missing-definition citation was added. The outside review found no gap, classified the result as partial, and found no prior matching result within its search.

## Limitations

The complexity of general threshold trees and other extensions of the source results remain open. No person has peer reviewed this work.
