# Random Chomp: pairing the first two cells of a random order

**Question.** Devlin and Trifonova, arXiv:2401.16670v1, Section 1 (Introduction), “Our Results”, p. 4:

> Conjecture 1. Suppose Chomp is to be randomly played with a starting configuration of more than one row and more than one column. The player going first will win with probability strictly less than 0.5.

> Conjecture 2. There are functions $0 < g(n) < h(n)$ such that $\lim_{n\to\infty} h(n) = 0$ with the following property. If Chomp is to be randomly played with a starting configuration of $n$ cells and more than one row and more than one column, then the player going first will win with probability between $1/2 - h(n)$ and $1/2 - g(n)$.

`problem.md` gives the right target but places the conjectures in Section 4. Checking the rest of `paper.txt`: Section 2 gives recurrences, Section 3 studies expected length, Section 4 proves Theorems 3–4 for at most two rows, and Section 5 treats nim. Section 6 still identifies the Chomp conjectures as future work; only references follow, with no appendix.

**Result.** Both conjectures hold: on every eligible board of $n$ cells the first-player win probability $P$ satisfies
$$\frac{1}{n(n-1)}\ \le\ \frac12-P\ \le\ \frac{1}{2n},$$
and the lower bound on the gap is attained for every $n\ge3$.

## Proof

A Chomp board $B$ is a finite down-set of positive integer pairs in coordinatewise order: with $(i,j)$ it contains the rectangle from $(1,1)$ to $(i,j)$. The players alternate, each choosing uniformly from the current cells. Choosing $a$ removes $U_a=\{x\in B:x\ge a\}$. Whoever chooses the poison $(1,1)$ loses; this move, and only this move, empties the board. If $T$ is the number of moves starting from a nonempty board, the first player wins exactly when $T$ is even. Write
$$D(B)=\mathbb E[(-1)^{T-1}]=1-2P(B).$$

Generate the game by scanning a uniform random permutation of the initial cells, playing a cell if still present and skipping it otherwise. The first cell is uniform. Given its identity, the rest of the permutation is uniform, and restricting that order to the surviving cells gives a uniform permutation on them. Discarding all other entries therefore gives the required law recursively.

**First-pair identity.** For $n=|B|\ge2$,
$$D(B)=\frac{1}{\binom n2}\sum_{\{a,b\}\subset B:\ a,b\ \mathrm{incomparable}}
D\bigl(B\setminus(U_a\cup U_b)\bigr). \tag{1}$$
Here the pair is the first two *entries of the permutation*, not necessarily the first two moves. Its unordered value is uniform on all two-element subsets; conditional on that value, its two orientations are equally likely, independently of the remaining order.

* If $a,b$ are comparable, name them so $a<b$. Then $U_b\subset U_a$. In the order $a,b$ only $a$ plays; in the order $b,a$ both play. In either case the board after the two entries is $B\setminus U_a$. Holding the rest of the permutation fixed, all further plays are identical, so the two total move counts differ by one and their signs cancel. This includes $a=(1,1)$: there are no further plays in either order.
* If $a,b$ are incomparable, both play in either order. Their common remaining board $R=B\setminus(U_a\cup U_b)$ is a down-set and still contains the poison, since neither cell is the poison. The remaining order restricted to $R$ is uniform. The first two moves add an even number to the turn count on $R$, so the conditional expected sign is $D(R)$.

Averaging proves (1). In particular **every nonempty board has nonnegative bias**: the singleton has $T=1$ and $D=1$, and (1) expresses the bias on each larger board as a sum with nonnegative coefficients of biases on strictly smaller nonempty boards. This proves the assertion by induction, including the empty-sum case: on a line of length at least two, $D=0$.

Now suppose there are at least two rows and columns. Down-closure ensures that both $(1,2)$ and $(2,1)$ are present. They are incomparable, and every cell other than the poison lies in at least one of their two up-sets. This pair therefore contributes the singleton bias $1$ in (1). No other term can subtract from it. Consequently
$$D(B)\ge\binom n2^{-1}=\frac{2}{n(n-1)}>0.$$
This proves Conjecture 1. In fact this bound is best possible at each size: take rows of lengths $(n-1,1)$ for $n\ge3$. Every incomparable pair consists of $(2,1)$ and $(1,j)$ with $2\le j\le n-1$. After their moves the remaining board is a row of length $j-1$. Only $j=2$ contributes nonzero bias, proving equality by (1).

For the other inequality, condition on a single first move. Poison gives sign $+1$; any other cell $a$ contributes the negative of the expected sign on the remaining nonempty board because it adds one turn. Thus
$$nD(B)=1-\sum_{a\ne(1,1)}D(B\setminus U_a)\le1,$$
by the nonnegativity already proved. Dividing the two bounds on $D$ by two gives the claimed gap. For Conjecture 2 choose $g(n)=1/(2n^2)$ and $h(n)=1/n$ on positive integers. Then $0<g(n)<h(n)$ and $h(n)\to0$. For every eligible board $n\ge3$, so $g(n)<1/[n(n-1)]\le1/2-P(B)\le1/(2n)<h(n)$, as required.

## Exact checks and scope

The counterexample search for this round preceded the pair argument. The earlier search ended at 28 cells. For each size 29 through 36, `tools/check.py` enumerates all partitions (row lengths), skipping only previously proved sign classes: at most two rows or columns, at most 22 cells below the first row or to the right of the first column, or at most one cell outside the first row and column together. To enumerate partitions it chooses a first part between 1 and the remaining sum, capped by the preceding part, then recurses, yielding an empty tail at sum zero. For all 24638 remaining candidates it computes $P$ with fractions from the game definition: choosing $(i,j)$ truncates every row from $i$ on to length at most $j-1$, deleting empty rows. Average the complements of successor probabilities, using $P(\varnothing)=1$ to make choosing poison a loss. No counterexample was found.

The checker also evaluates (1) independently on every board through 18 cells by deleting each incomparable pair's up-sets together and using already computed smaller pair-recursion values. It compares with the exact one-move probabilities, checks the line cases, and tests both gap bounds, the strict envelopes and the equality family. It tests the new bounds on the old and new search ranges and on the earlier long-row certificate samples, and retains the earlier hook, rank, block-swap and certificate checks. These finite checks are not premises of the proof. In contrast to the paper's two-row sign result and the previous proof's uniform unsigned convergence and restricted sign families, (1) controls the sign and the gap on every shape.
