# Snooker domination: an even ladder and the Kneser graphs

## Question

Players select unused vertices, and the first to make the combined set dominate the graph wins. A move need not dominate a new vertex. [Fiscus et al., Section 5](https://arxiv.org/abs/2504.03448v2) conjecture a second-player win on all even-order rectangular grids with both sides greater than one (Conjecture 24). They also ask who wins on the Kneser graph $K(m,2)$ for $m\ge6$ (Problem 29).

## Answer

- **The 2-by-7 ladder is a counterexample.** The winning openings are the four vertices on the second rung from either end. The same counterexample is in an earlier public record; no priority is claimed.
- **The first player wins on move three on every $K(m,2)$ with $m\ge6$.** Open with the pair 12. Up to relabeling, answer 34 with 56, giving three disjoint pairs, or answer 13 with 23, taking all three pairs on the ground set {1,2,3}. Either triple dominates.
- For Problem 25, among ten computed cycle products only those with a four-cycle factor were second-player wins. The general case is not settled here.

[English paper (PDF)](paper/main.pdf) · [Paper sources](paper/) · [Detailed solution](SOLUTION.md). This result has not been peer reviewed.

## Verification

The [Python checker](check.py) tests all 14 opening vertices of the ladder using the set of selected vertices as the state. The Rust search independently checks the initial outcome, not the full opening list. [Opening results](results/run_check.txt) · [Grid and cycle-product results](results/run_open.txt). From this directory:

```sh
python3 check.py
cargo build --release
sh controls.sh
sh open_cases.sh
```
