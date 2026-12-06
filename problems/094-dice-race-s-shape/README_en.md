# S-shape in the limited-throws dice game

A Real-World Stochastic Two-Person Game (Probability in the Engineering and Informational Sciences 20, 599--608) asks the question quoted in `SOLUTION.md`. The S-shape holds at every horizon for targets through 5120 when the dice cap is 10, through 512 when it is 2, through 256 for every cap, and for all targets when the cap is 1. A limiting transition profile is also S-shaped for each fixed cap.

Run `py -3.12 check.py` from this directory. `py -3.12 check.py` passes all checks in about 11 minutes; its output is in `results/check.txt`. The general unit-mesh conjecture remains open beyond the certified ranges. An outside review found no gap in the partial result and no prior result with the same guarantee in the sources searched; its explicit finite computation covered targets through 4096 for cap 10, not the later extension to 5120. The work has not been peer reviewed. The full proof is in `SOLUTION.md`; the paper is in `paper/`.
