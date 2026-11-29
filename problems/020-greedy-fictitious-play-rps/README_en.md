# Exact steps for greedy fictitious play in rock-paper-scissors

## Question

Choose pure best responses, then move toward them by the step that minimizes the duality gap. When both players start at rock, a fixed tie rule can stall. [Markakis and Santorinaios, Section 5](https://arxiv.org/abs/2606.12149v1) conjecture that avoiding the previous response at a tie restores convergence at rate $1/T$.

## Answer

Both players cycle through paper, scissors and rock. The **unique** optimal step is $2/3$ initially and $1/t$ thereafter; with payoffs $-1,0,1$ the gap after $T$ rounds is exactly $2/(3T)$. With a positive step floor the same trajectory lasts through round $T$ if and only if the floor is at most $\min(2/3,1/T)$.

[English paper (PDF)](paper/main.pdf) · [Source and bibliography](paper/) · [Proof in Japanese](SOLUTION.md). This result has not been peer reviewed.

## Verification

Run `python3 agfp.py 2000` in this directory. The [checker](agfp.py) tests every breakpoint of the gap along each update line with exact fractions. [2,000 rounds](results/run_2000.txt) and [100,000 rounds](results/run_100000.txt) give the predicted steps and gaps; the proof covers all rounds by induction.
