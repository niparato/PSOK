# Nine chores are necessary for temporal EF1 to fail with three agents

## Question

Chores arrive in a fixed order and must be assigned irrevocably. Costs are additive, nonnegative and known in advance. At every prefix, each agent should value her own bundle, after removing its costliest chore, at no greater cost than anyone else's bundle. How many chores does it take to make this condition (TEF1) impossible? How many to make the best multiplicative relaxation arbitrarily large? [Teh, Section 7](https://arxiv.org/abs/2611.25892v1) asks both questions.

## Answer

**Nine in both cases.** With eight chores or fewer, factor one always suffices. A search over real costs encodes all possible recipient histories and asks whether every history fails at some prefix. Z3 and cvc5 both report that the eight-chore formula is unsatisfiable. Teh's Theorem 3.1 supplies nine-chore examples for every prescribed factor. [English paper (PDF)](paper/main.pdf) · [Paper sources](paper/). This result has not been peer reviewed.

## Verification and reproduction

From this directory, regenerate the solver runs and independently test the two nine-chore witnesses by exact enumeration:

```sh
python3 -m pip install z3-solver cvc5
sh run_all.sh
sh reproduce_checks.sh
python3 tef1_min.py check table3.txt
python3 tef1_min.py check m9_z3.txt
```

Both fixed-instance checks return `None`. The [recorded runs](results/) include the two solvers' answers and comparisons of the encoding with direct enumeration. No proof trace accompanies the unsatisfiability results.
