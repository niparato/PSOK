# The least advantage of rotation in permutation Penney games

## Question

Windows in a sequence of independent continuous draws are compared by their ranks. Against a length-$k$ pattern, moving its last symbol to the front gives a pattern more likely to appear first. [Roy Choudhury, Question 7.2](https://arxiv.org/abs/2611.28063v1) asks how the smallest such advantage decays.

## Answer

The minimum excess win probability over one half is $1/(4(k+1))+O(k^{-2})$: multiplied by $k$, it tends to **1/4**. The pair $23\cdots k1$ and $12\cdots k$ attains the smallest leading overlap coefficient. This does not establish an exact minimizer for each finite $k$.

[English paper (PDF)](paper/main.pdf) · [Source and bibliography](paper/) · [Proof in Japanese](SOLUTION.md). This result has not been peer reviewed.

## Verification

From this directory run `python3 bound.py 30`. The [script](bound.py) evaluates a rational upper bound for the displayed pair for every $3\le k\le30$ and compares it with the published lower bound for $k\ge8$. Its simulations check the waiting time for an increasing window alone, not the asymptotic win probability. [Recorded output](results/run_bound.txt)
