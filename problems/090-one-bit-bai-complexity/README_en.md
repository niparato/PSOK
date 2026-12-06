# Instance-dependent query complexity of one-bit best-arm identification

The unnumbered question in Section 6 of arXiv:2610.02771v2 asks for the exact instance-dependent complexity of one-bit best-arm identification. An observation reports membership of a reward in a chosen measurable set, and correctness is required over the entire model.

For every admissible instance and fixed positive accuracy and confidence parameters, finite linear programs give upper and lower bounds on the optimal expected query count to any requested additive precision. This is not a closed form or an efficient algorithm. A closed-form high-confidence characteristic time for general reward laws remains open, and the result does not assert one procedure is simultaneously pointwise optimal for all instances. No human has peer reviewed this result.

An independent checker based on the source definitions agrees on finite tests. Two outside reviewers found no gap. One also searched for earlier results and found no matching public text, but could not obtain the text of a related later paper, so overlap is not ruled out.

See [SOLUTION.md](SOLUTION.md) for the proof and [paper/main.pdf](paper/main.pdf) for the accompanying paper. The two checkers can be run from this directory with `py -3.12 check.py` and `py -3.12 indep_check.py`; their recorded outputs are in [results/](results/).
