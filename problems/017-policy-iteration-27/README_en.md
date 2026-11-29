# Policy iteration can visit all 27 policies with three states and three actions

## Question

A policy-improvement step switches at least one state to an action with strictly positive gain under the current policy. Can such steps visit every policy of a three-state, three-action Markov decision process? [Goenka et al., Section 6](https://arxiv.org/abs/2211.15602v2) pose this as a first step toward constructions with more than two actions.

## Answer

**Yes.** At discount $19/20$, a path from $(2,1,2)$ to $(1,0,1)$ visits all 27 policies using 26 single-state switches. Its smallest gain is $489/70900$. Six of the nine state-action pairs have deterministic transitions; the other three use two possible successors each. The example establishes that PI *can* take this path, not that every switching rule will. [English paper (PDF)](paper/main.pdf) · [Paper sources](paper/). This result has not been peer reviewed.

## Verification and reproduction

The [certificate](results/mdp_n3k3_rounded.txt) contains the rewards, transition probabilities and ordered policy triples. From this directory run the [exact checker](verify_mdp.py) with standard Python 3:

```sh
python3 verify_mdp.py results/mdp_n3k3_rounded.txt
```

It tests coverage of the entire policy set, solves for the value vectors using fractions and checks every switch. The [discovery search](pi_dag.py) used numerical hill climbing and is not needed for verification.
