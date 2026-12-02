Source: arXiv:2603.27774v3, Section 4.3, Conjecture 1.

# A quarter for arbitrary 2-CNF encodings

**Question (Section 4.3, verbatim, with the displayed mathematics typeset).** “Conjecture 1. Every 2-CNF formula $\varphi$ on $n$ variables has a 2-CNF encoding $\varphi'$ such that $|\varphi'|\le (\frac14+o(1))\frac{n^2}{\lg n}$.”

**Result.** The conjecture holds: compress the *closed* pair-constraint table in regular rectangles, charging each rectangle with a three-symbol alphabet against ones with a one-symbol alphabet.

Here $\lg$ is base two, size counts clauses, and 2-CNF means sets of clauses each containing exactly two distinct non-complementary literals. An encoding on the base variables and fresh auxiliary variables must extend exactly the satisfying base assignments (Definition 1). This is not a bound on what idealized BVA can do. The label in `problem.md` is incorrect for the supplied v3 text: its monotone upper bound is Theorem 7, and the question following it is Conjecture 1. I checked Section 4's bounds, the later sections (AtMostOne and implementation/experiments), and the appendix sections A–D, including the Section 4 proofs in B: the general upper bound there has coefficient $\lg(3)/4$, not $1/4$. Proposition 3 gives the matching lower bound already for monotone inputs.

## Put all consequences in the table

If there is no model, take the four clauses on two fresh variables that exclude all four assignments. Otherwise choose a model and flip variables so that this model is all zero (undo flips in the output). Regard each variable as its set of models in which it is one. Fix empty-set variables to zero, and identify equal nonempty sets, keeping one representative of each. The fixes cost two clauses per variable (encode a required literal $l$ by $(l\vee d),(l\vee\neg d)$ for fresh $d$); the identifications cost two implications each. Thus the cost to restore the base coordinates is at most $2n$. If there are no representatives we are done.

Order the $m\le n$ representatives by increasing set cardinality, breaking ties arbitrarily. On a pair $i<j$, the possible pairs of bits include 00 and 01: indeed the later set is not contained in the earlier one. Since the earlier set is nonempty at least one of 10 and 11 is possible. Write the symbol $0$ if both are possible, $+$ if 10 is missing, and $-$ if 11 is missing. Thus the latter two symbols are the implications $x_i\Rightarrow x_j$ and $x_i\Rightarrow\neg x_j$, respectively. This table is *closed*: each recorded possible pair occurs in a model. Its implications suffice: an assignment satisfying them and the restoration constraints violates no original clause. In fact, on two different representatives a violating pair for an original clause cannot occur in any model; on one representative (possibly with a fixed coordinate) both values occur in models, and fixed coordinates have their model values. This also proves the reverse direction, since all table and restoration constraints are consequences. In particular this argument does not require computing the table efficiently.

## Large alphabets must have small alphabets nearby

Fix an integer $s\ge4$, and write $t=2^s$, $K=t$, $\delta=t^{-3}$ and $\epsilon=\delta/4$. Split the order into at most $K$ consecutive intervals of size at most $\lceil m/K\rceil$ (empty parts are dropped). View the table as a symmetric three-coloring of ordered vertex pairs, using the earlier-to-later symbol in both directions, with arbitrary color 0 on the diagonal. For nonempty sets $A,B$, let $d_c(A,B)$ be the fraction of $A\times B$ colored $c$. Disjoint parts $A,B$ are regular if for every color $c$ and all $A'\subseteq A,B'\subseteq B$ with $|A'|\ge\epsilon |A|, |B'|\ge\epsilon |B|$, we have $|d_c(A',B')-d_c(A,B)|\le\epsilon$.

There is a refinement into a bounded number of parts (bound depending only on $s$) in which irregular unordered pairs of distinct parts have total weight $\sum |A||B|\le\epsilon m^2$. Here is the energy proof. For partition $\mathcal P$ take $\sum_{A,B\in\mathcal P} |A||B|\sum_c d_c(A,B)^2/m^2$, in $[0,1]$. In each old rectangle and color the increase on refinement is its weight times the weighted variance of the new densities (relative weights sum to one). If the desired bound fails, cut the parts by one pair of witnessing subsets for each irregular unordered pair; $k$ parts yield at most $k2^k$ parts. On each witness subrectangle the mean deviation from the old density, for its witnessing color, has absolute value greater than $\epsilon$. Its relative weight is at least $\epsilon^2$, so by the mean-square inequality the variance exceeds $\epsilon^4$. The energy thus increases by more than $\epsilon^5$, even counting only one orientation per witness. This cannot continue for $\lceil\epsilon^{-5}\rceil$ steps.

Call a vertex pair bad if in one original interval or across an irregular pair of parts. The number $B$ of unordered bad pairs satisfies
\[
 B\le m(\lceil m/K\rceil-1)/2+\epsilon m^2\le (1/(2K)+\epsilon)n^2.
\]
All other pairs lie in good rectangles of distinct parts in different intervals. In each such rectangle the palette consists of the colors of density at least $\delta$. It is nonempty since $3\delta<1$. Across three parts with all rectangles good, *every* choice of three palette colors appears on an actual triangle. Indeed in the first part fewer than $\epsilon$ times its size have degree fraction strictly below $d_c-\epsilon$ to the second for its specified color (otherwise this set witnesses irregularity); likewise for the third. Choose a vertex outside both exceptional sets. Its two colored neighborhoods have relative sizes at least $\delta-\epsilon>\epsilon$; between them the specified color has density at least $\delta-\epsilon>0$.

Form an ordinary graph $H$ on the $m$ variables whose edges are the vertex pairs in full (three-color) good rectangles. **If two vertices have a common neighbor in $H$, their pair is bad or lies in a singleton-palette rectangle.** To see this, if their pair is good we have three parts in distinct ordered intervals. Below write their positions as $i<j<k$; all palette choices are realizable, and every realized triangle is from a closed table.

* If $ij,ik$ are full, a nonzero symbol on $jk$ would exclude a bit pair $(1,b)$. Choose symbols on $ij,ik$ forcing precisely these bits on $j,k$ when $i=1$. This is impossible since $i=1$ occurs. Hence $jk$ has only 0.
* If $ik,jk$ are full, select opposite forced bits at $k$. Then $i=j=1$ cannot occur, so closure requires $ij$ to have symbol $-$. No other symbol can be in its palette.
* If $ij,jk$ are full, choose $+$ on $ij$. Either forced bit at $k$ can now be selected on $jk$, and closure requires the same forced bit on $ik$. No single choice on $ik$ works for both triangles, contradicting its nonempty palette.

Let $T=|E(H)|$ and $S$ count vertex pairs in good singleton rectangles. There are at least $T-m/2$ unordered distinct pairs with a common neighbor. Indeed, for each nonisolated $v$ the union of the neighborhoods of its neighbors has size at least their average degree. Summing these averages contributes $d(u)/d(v)+d(v)/d(u)\ge2$ per edge $uv$, where $d$ denotes degree. Removing $v$ itself from each union costs at most $m$ in total; divide by two to unorder. Thus $T\le S+B+m/2$. In particular, with $a_R$ the palette size in a good rectangle $R$ and $|R|$ its area,
\[
 \sum_R |R|\lg a_R \le \sum_R |R| +T-S \le {m\choose2}+m/2=m^2/2 . \tag{1}
\]
Here the three alphabet costs are $0,1,\lg3\le2$; bad pairs were excluded from the first sum of areas. The estimate only works because the colors describe model projections, not merely clauses of the input presentation.

## Compress a rectangle

We give the size accounting explicitly. All limits below take $n\to\infty$ with $s$ fixed. Set $\eta=1/t$, $L=\lg n$, $b=\lfloor(1-\eta)L/\lg3\rfloor$, $q=\lfloor n^{1-\eta/2}\rfloor$. Only sufficiently large $n$ is needed, so all widths below are positive. Treat each good rectangle as rows (earlier part) by columns (later part). For an irregular cross-interval rectangle use the entire alphabet. For each original interval use one square with rows and columns both that interval, setting the diagonal and the lower triangle to 0. These latter two kinds are called unrestricted; their total area $U$ is at most $2B+m$ (a square on $h$ vertices costs $2{h\choose2}+h$). There are boundedly many matrices independently of $n$, each with at most $n$ rows and columns. Collectively they encode precisely the implications of the table.

In a good rectangle put $a=a_R$, $\alpha=(s+8)/t$, $h=\lg a+\alpha$ and $r=\lfloor(1-\eta)L/h\rfloor$. Divide its columns into consecutive strips of width $r$ and a possible short tail. For full strips, a row word is typical if it has at most $r/t$ positions outside the palette. The number of such words is at most
\[
 a^r\sum_{j\le r/t}{r\choose j}3^j \le a^r t^{r/t}(1+3/t)^r \le 2^{hr}\le n^{1-\eta}.
\]
The sum is over nonnegative integers; use $t^{r/t-j}\ge1$. For the last estimate $(1+3/t)^{t/8}\le\sum_{j\ge0}(3/8)^j=8/5<2$ by the binomial expansion. Precompute for each full strip a fresh dictionary node for each typical word. From it issue implications to the specified column literals, skipping zeros. A row linked by implication to the word node now imposes just that word when the row variable is true. In an unrestricted matrix do the same with width $r=b$, every word typical, and alphabet size three; $3^b\le n^{1-\eta}$.

To halve the main link cost, divide the rows of each matrix into groups of at most $q$ (all but the last full). For every unordered pair of rows in the same group prepare a fresh node implied by each row of the pair. For each full strip, in each group, pair off rows requesting the same typical word disjointly. One implication from a prepared pair node to the word node suffices for two requests; an unpaired row links directly. This is done independently for each word and strip. Thus a matrix of area $D$ uses at most
\[
 D/(2r)+(n+1)(n/q+1)n^{1-\eta}
\]
main links: bound the number of leftovers per strip and group by the dictionary size. The pair preparation costs at most $nq$ implications per matrix; dictionary output costs at most $n\,n^{1-\eta}$ (sum strip widths times word bound).

For atypical requests in a good full strip split its $r$ columns further into $\lceil r/b\rceil$ chunks of size at most $b$, with independent all-word dictionaries. Link the row directly to its word node in each chunk. The number of atypical requests is at most $3\delta D t/r$, since the whole rectangle has at most $3\delta D$ off-palette positions and each such request uses more than $r/t$. The fallback links thus number at most $3\delta tD(1/r+1/b)$. Handle any short tail in either kind of matrix by these chunk dictionaries and direct links, costing at most $n(1+r/b)$ links. Total extra dictionary outputs are at most $n\,n^{1-\eta}$ per matrix since the chunks partition at most $n$ columns. No assumptions on how the rare symbols are distributed are required.

Every implication used is one legal binary clause: the prepared pair nodes and word nodes are all fresh, the former have only positive row inputs, and the latter only imply base literals. For any fixed base assignment, activate exactly the pair nodes with an active input and exactly the word nodes with an active input from a row or activated pair. This satisfies all clauses if the requested implications hold. Conversely each active row forces all its requested nonzero outputs along the constructed paths. This proves projection equivalence even for interval squares where row and column variables overlap. Unused nodes need not occur in the encoding.

## Limit

The preparation, dictionary, leftover and tail costs other than the displayed main and fallback area terms, summed over boundedly many matrices, are $o(n^2/L)$: for large $n$, $q\ge n^{1-\eta/2}/2$, so $n/q+1\le3n^{\eta/2}$, $n+1\le2n$, and $nq\le n^{2-\eta/2}$. The ratio $r/b$ stays bounded for fixed $s$ since $h\ge\alpha>0$. Each positive constant $c$ satisfies $L/n^c\to0$. Restoration costs obey the same little-oh bound. Floors cause no leading loss: $L/r\to h/(1-\eta)$ for good strips, $L/b\to\lg3/(1-\eta)$, with only three possible $h$ values. We have $\alpha\le1$ ($s+8\le2^s$ for $s\ge4$ by induction), so $h\le3$.

Let $C_n$ be the worst minimum encoding size. By (1), $\sum_R |R|h\le(1+\alpha)n^2/2$, and $U\le (1/K+2\epsilon)n^2+n$. Using $\lg3\le2$, $\sum_R|R|\le n^2/2$, and $h+\lg3\le5$ for fallback, we obtain
\[
 \limsup_{n\to\infty}\frac{L C_n}{n^2}
 \le \frac{(1+\alpha)/4+(1/K+2\epsilon)+(15/2)\delta t}{1-\eta}.
\]
Every estimate was uniform over inputs for fixed $s$. Now let $s\to\infty$: $\alpha=(s+8)/2^s\to0$, $\delta t=t^{-2}$, and $1/K,\epsilon,\eta$ all vanish. This gives the asserted coefficient $1/4$. No effective small threshold for the asymptotic estimate is claimed.

## Finite checks

`check.py` is a sanity check, not a finite-size inference of the limit. It checks normalization and restoration by truth tables for every three-variable clause set, the common-neighbor palette rule against all realizable closed triples, the common-neighbor count for all graphs through six vertices, and projection for small row-word dictionaries with pairing and fallback. It checks the finite counting estimates on small words and the parameter inequalities on sample integer scales. The uniform inequalities, regular partition existence and limit are proved above rather than assumed from these experiments.
