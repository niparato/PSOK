# Completion at chance nodes in unbounded expectiminimax

## Question

Does Algorithm 1 of [Cohen-Solal and Cazenave](https://arxiv.org/abs/2611.24486v1) eventually recommend an optimal move? We interpret revisits as selecting unresolved actions and test the printed backup predicate.

## Answer

**Not as printed.** On a finite tree it resolves the root after five iterations and selects a draw over a lottery worth $1/2$. Waiting for every outcome at chance nodes and using `best_action` at a resolved root restores completeness within $|S|+|E|$ iterations on finite DAGs with exact arithmetic, positive probabilities and terminal payoffs in $\{-1,0,1\}$. This does not cover cycles or the visit-first `safe_action` recommendation. [English paper (PDF)](paper/main.pdf) · [Paper sources](paper/)

## Verification and reproduction

From this directory run `python3 uem.py`. The [recorded run](results/run_uem.txt) compares decisions with exact expectiminimax on the counterexample and 2,000 random trees. The DAG bound is proved, not extrapolated from the sample.
