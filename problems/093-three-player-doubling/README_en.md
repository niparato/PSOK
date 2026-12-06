# Doubling regions as the cap grows

Optimal Doubling Thresholds in Backgammon-like Stochastic Games (arXiv:2410.19178v1) asks the question quoted in `SOLUTION.md`. For the specified discrete three-player game on mesh 6 with one acceptance sufficient, a sequence of subgame-perfect equilibria alternates between acceptance and refusal at (4,1,1) as the finite double cap changes parity, although values converge.

Run `py -3.12 check.py` from this directory. `py -3.12 check.py` passes all checks in a few seconds; its output is in `results/check.txt`. The result neither excludes every convergent equilibrium selection nor determines arbitrary meshes or Brownian motion. An outside review found no gap and no matching prior result in the public sources searched; it could not access the published version. The work has not been peer reviewed. The full proof is in `SOLUTION.md`; the paper is in `paper/`.
