# Two inequivalent second-place labelings of dual cyclic polytopes

## Question

Rank facet labelings by their number of completely labeled vertex pairs. Is the labeling beginning `4321`, followed by adjacent swaps, the unique runner-up up to rotations and reflections for even $n\ge d\ge6$? [Ickstadt, Theobald and von Stengel, §5.4](https://arxiv.org/abs/2609.24878v3)

## Answer

**No.** Replacing `4321` by `2341` preserves the score in all even dimensions by a bijection on four-bit prefixes. At $6\times6$ the two labelings preserve different numbers of adjacent pairs but both score 60 (59 ordinary equilibria), behind 76. In the 15 tested even sizes $4\le d\le n\le12$, adjacent swaps alone maximize up to symmetry. Exactly two classes place second except at $4\times4$, where seven do. The general rank is not established. [English paper and score table (PDF)](paper/main.pdf) · [Paper sources](paper/)

## Verification and reproduction

From this directory run `python3 prefix_states.py` for the prefix counts or `python3 classify.py results/run_6_6.txt` to classify the archived search. The [paper](paper/) gives the compile and replay commands for the threshold search and the independent orbit checker. [All 15 classifications](results/classes.txt)
