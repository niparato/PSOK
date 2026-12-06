# Finite equity with few effective checkers

Does Every Money-Game Position Have an Equity? (Author website) asks the question quoted in `SOLUTION.md`. For an uncapped money game, every position with at most four effective remaining checkers has a finite saddle equity; a nonempty ace-point stack counts as one, although all its checkers are played and scored.

Run `py -3.12 check.py` from this directory. `py -3.12 check.py` passes all checks in about 14 minutes; its output is in `results/check.txt`. The general existence question and the Paradox Position remain open. The outside review found no mathematical gap for the case of at most four actual checkers and searched for prior work; it noted related numerical work, but no theorem with the same guarantees. Its explicit scope does not cover the subsequent effective-checker extension. The work has not been peer reviewed. The full proof is in `SOLUTION.md`; the paper is in `paper/`.
