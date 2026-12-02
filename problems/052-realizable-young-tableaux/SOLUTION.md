# A counterexample to Conjecture 4.1

**Question.** Section 4, “Further Directions,” p. 13 of *Realizable Standard Young Tableaux* (arXiv:2302.09194v2), reads:

> **Conjecture 4.1.** An $m\times n$ tableau $M=[M_x]_{x\in[m]\times[n]}$ is not realizable if and only if there exist two disjoint sets of equal size $A=\{a_1,\ldots,a_\ell\}, B=\{b_1,\ldots,b_\ell\}\subseteq[m]\times[n]$ such that
>
> (i) $M_{a_k}<M_{b_k}$ for each $k\in\{1,\ldots,\ell\}$,
>
> (ii) $|A\cap(\{i\}\times[n])|=|B\cap(\{i\}\times[n])|$ for each $i\in[m]$, and
>
> (iii) $|A\cap([m]\times\{j\})|=|B\cap([m]\times\{j\})|$ for each $j\in[n]$.

Here $[s]=\{1,\ldots,s\}$. As in the proof of Proposition 2.1, a witness is understood to be nonempty ($\ell\ge1$). A rectangular standard Young tableau uses the ranks $1,\ldots,mn$ once each, increasing to the right and down. It is *realizable* if there are strictly increasing real row and column vectors $x,y$ such that the entries $x_i+y_j$ are distinct and their ranks are the tableau entries.

The question agrees in substance with `problem.md`; the section title above is the paper's. I checked Proposition 2.1 (sufficiency only), the discussion of known taboo configurations immediately before Conjecture 4.1, and the remainder of the paper: Section 4 moves on to enumeration, generalizations of realizability and sorting networks, then acknowledgments and references, with no appendix resolving necessity.

**Result.** The following $8\times10$ tableau is not realizable but has no witness of the conjectured kind, so Conjecture 4.1 is false.

```
 1   2  17  20  33  37  49  53  65  68
 3   5  18  21  34  38  50  54  66  69
 4   6  19  22  35  39  51  56  67  71
 7   8  23  24  36  41  52  58  70  73
 9  10  25  27  40  44  55  60  72  76
11  12  26  28  42  45  57  62  74  77
13  14  29  31  43  47  59  63  75  79
15  16  30  32  46  48  61  64  78  80
```

**Proof.** The displayed ranks are a permutation of $1,\ldots,80$ increasing in every row and column. Label the rows, in order, by $R=(0,1,2,7,12,14,18,22)$ and the columns by $C=(0,1,40,44,80,87,120,130,160,166)$. Give the cell with labels $(r,c)$ the auxiliary score $S(r,c)=r+c$. These scores respect the rank order *weakly*, with a few equalities. Those equalities both obstruct a strict realization and restrict the comparisons a witness could use.

Write $p_k$ for the cell of rank $k$. The table below lists **all** equal-score comparisons in increasing rank order: each entry $k$ in the second column denotes the comparison $p_k\to p_{k+1}$. The last column is the sum $P_i$ of the two later-minus-earlier differences in group $i$, now scoring cells with **arbitrary** formal row and column variables $x_r+y_c$, not the auxiliary scores.

| Group $i$ | Earlier ranks $k$ | Column labels used | $P_i$ |
|---|---|---|---|
| 1 | 2, 4 | 0, 1 | $2x_1-x_0-x_2$ |
| 2 | 28, 30 | 40, 44 | $2x_{18}-x_{14}-x_{22}$ |
| 3 | 36, 41 | 80, 87 | $x_0+x_{14}-2x_7$ |
| 4 | 55, 60 | 120, 130 | $x_2+x_{22}-2x_{12}$ |
| 5 | 69, 75 | 160, 166 | $x_7+x_{12}-x_1-x_{18}$ |

For details of the finite calculations: read each successive pair of columns as a block. Subtract the first column label of that block from all its scores. In rank order within the block the resulting scores are

```
0 1 1 2 2 3 7 8 12 13 14 15 18 19 22 23
0 1 2 4 5 6 7 11 12 14 16 18 18 22 22 26
0 1 2 7 7 8 9 12 14 14 18 19 21 22 25 29
0 1 2 7 10 11 12 12 14 17 18 22 22 24 28 32
0 1 2 6 7 7 8 12 13 14 18 18 20 22 24 28
```

All are nondecreasing; each block starts $40$ above the start of its predecessor, whose last offset is at most $32$. Thus the doubletons listed in the table are the only ties. In each group the two arrows cross its column pair in opposite directions (read their ranks in the tableau), so their column variables cancel. For example the first two arrows are $(0,1)\to(1,0)$ and $(2,0)\to(1,1)$, giving $P_1$ as displayed; subtracting earlier row variables from later ones gives the remaining entries by the same rule.

**Non-realizability.** If $x,y$ realized the tableau, each arrow would strictly increase $x_r+y_c$, hence each $P_i$ would be positive. But the table gives the formal identity
\[
P_1+P_2+P_3+P_4+2P_5=0:
\]
the first four sum to $2(x_1+x_{18}-x_7-x_{12})$. This contradicts strict positivity.

**No disjoint-set witness.** Suppose (i)–(iii) held. By (ii) and (iii), summing $S(r,c)=r+c$ gives the same total on $A$ as on $B$. By (i) and weak score order, each $S(b_k)-S(a_k)$ is nonnegative. Their sum is zero, so each comparison must be within a tie. Every tie consists of exactly two cells; (i) prescribes the arrow's direction, and since $A,B$ are disjoint sets with distinct entries in each enumeration, no arrow can be repeated. Consequently the comparisons form a subset of the ten arrows.

In group $i$, each arrow changes column, one in each direction, and no other group uses either of these columns. Thus (iii) forces either both arrows or neither. Write $s_i\in\{0,1\}$ for this choice. Now (ii) makes $\sum_i s_i P_i$ identically zero: the coefficient of each independent $x_r$ is its row's count in $B$ minus its count in $A$. The coefficient of $x_1$ gives $2s_1=s_5$. The binary choices force $s_1=s_5=0$. The coefficients of $x_{18},x_7,x_{12}$ then give $2s_2=-2s_3=-2s_4=0$. Hence no arrow is used, contrary to $\ell\ge1$. This refutes necessity; sufficiency is unaffected. $\square$

**Exact check.** `tools/check.py` checks the tableau conditions, the score lists and all ordered cell comparisons, reconstructs the ten tied arrows, computes the formal differences by counting row and column labels, and verifies the weighted zero identity. Independently of the binary-coefficient argument, it brute-forces all $2^{10}=1024$ subsets of the tied arrows and tests the conjecture's set and balance conditions directly; only the empty subset balances.


Source: Realizable Standard Young Tableaux, arXiv:2302.09194v2, Section 4.
