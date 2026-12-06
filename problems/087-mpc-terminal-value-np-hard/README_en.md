# Complexity of optimal MPC terminal values

The unnumbered question in Section 5, Conclusions and Future Work of arXiv:2601.10418v2 is:

> Alternatively, after showing the failure of backwards-induced MPC schemes, it would be interesting to study whether there are tractable global approaches for computing better values. We conjecture that calculating the optimal values is NP-hard, since they may depend delicately on the entire structure of the environment.

## Answer and method

Exactly computing a terminal-value table maximizing expected return from a fixed start is NP-hard, even with lookahead 2, horizon 3, two actions, and explicitly listed finite rational laws.

A reduction from feedback arc set encodes a vertex order in terminal values. The result does not prove hardness of approximation or cover all restricted models. See [SOLUTION.md](SOLUTION.md) for the full proof and [paper/main.pdf](paper/main.pdf) for the paper.

## Verification and reproduction

An independent checker based on the source definitions agrees on finite tests. Two outside reviewers found no gap, and one also searched for earlier results without finding the same result. Finite tests do not establish the universal claims by extrapolation. No human has peer reviewed this work.

From this directory run:

```text
py -3.12 check.py
py -3.12 indep_check.py
```

The recorded outputs are in [results/](results/).
