# The optimal dice for more than two rolls

**Source.** Shamil Asgarli, Michael Hartglass, Daniel Ostrov and Byron Walden, *A Fair Shake: How close can the sum of n-sided dice be to a uniform distribution?*, arXiv:2304.08501v2, §5, https://arxiv.org/abs/2304.08501.

**Source and question.** Section 5, “Numerical results create two new open questions for multiple dice,” of Asgarli, Hartglass, Ostrov and Walden, arXiv:2304.08501v2, p. 8. The labels are “First open question” and “Second open question,” not conjecture numbers. Here is the first question and the statement and concluding question of the second (math typeset):

> First open question: For two dice, Gasarch and Kruskal suggested that the $n$-sided dice that minimized $D$ had to be symmetric, meaning for the first die that $p_1=p_n$, $p_2=p_{n-1}$, $p_3=p_{n-2}$, etc., and, similarly, for the second die that $q_1=q_n$, $q_2=q_{n-1}$, $q_3=q_{n-2}$, etc. This paper proves that conjecture to be true when $m=2$ dice, but it is an open question as to whether or not this holds for $m>2$ dice. Our numerical experiments always produce symmetric dice results for minimizing $D$, but that is not a proof, of course!

> Second open question: In fact, our experimental results go farther than this, indicating a specific symmetric pattern, which is that the quantity $D$ is minimized when the probabilities on one die (say, the first die, so we are specifying the $p_i$) are given by
> $$p_i=\begin{cases}m/((n-2)(2m-1)+2m)&\text{if }i=1\text{ or }n\\(2m-1)/((n-2)(2m-1)+2m)&\text{if }i=2,3,\ldots,n-1,\end{cases}$$
> while, for the other $m-1$ dice, we have
> $$q_i=r_i=\ldots=\begin{cases}1/2&\text{if }i=1\text{ or }n\\0&\text{if }i=2,3,\ldots,n-1.\end{cases}$$

> For example, in our online appendix, we see that the results for $m=3$ and $n=5$ (three five-sided dice) fit this pattern. That is,
> $$(p_1,p_2,p_3,p_4,p_5)=[3/21,5/21,5/21,5/21,3/21],$$
> $$(q_1,q_2,q_3,q_4,q_5)=[1/2,0,0,0,1/2],$$
> $$(r_1,r_2,r_3,r_4,r_5)=[1/2,0,0,0,1/2].$$
>
> The above symmetric pattern agrees with the results of every other example we ran as well, using a variety of values for $n$ and $m$, but the proof (or refutation) of this pattern when $m>2$ remains an open question.

`problem.md` gives the right pattern; the paper distinguishes its optimality from the necessity of symmetry. I checked the section and theorem statements and the end of the supplied text: Section 3 proves the two-dice result, Section 4 allows signed weights, and the second question is followed by acknowledgments and references, not a later proof or an appended solution. The linked online appendix is described as numerical code and was not accessed.

**Result.** For every $m>2$ and $n\ge2$, the displayed pattern uniquely minimizes $D$ up to permutation of the dice, so in particular every minimizing die is symmetric.

## Reduction to a linear inequality

Subtract one from each face label, write $d=n-1$, and let $c_s$ be the probability of shifted sum $s$, $0\le s\le md$. Each die's vector is nonnegative and sums to one. Independence means that $c$ is the convolution of the vectors, i.e. its generating polynomial is the product of theirs. Since $\sum c_s=1$, the paper's sum of squared deviations from $1/(md+1)$ is $D=\|c\|_2^2-1/(md+1)$.

One may symmetrize any single die. Indeed, write its vector as $a$, its reversal as $a'_i=a_{d-i}$, and the convolution of the other dice as $h$. With zero extension off the supports, the squared norm of $a*h$ is $\sum_{i,j}a_i a_j\sum_t h_t h_{t+i-j}$. The inner sum is even in $i-j$ by reindexing, so $a'*h$ has the same norm. Replacing $a$ by $(a+a')/2$ lowers the squared norm by precisely $\|(a-a')*h\|_2^2/4$, by expansion. This is strictly positive if $a\ne a'$: the product of two nonzero polynomials is nonzero by its leading coefficient, and $h$ has total mass one. Thus it suffices to optimize over symmetric dice, and no nonsymmetric tuple can minimize.

Write $B_j=\binom{m-1}{j}$, zero outside $0\le j\le m-1$, $L=(n-2)(2m-1)+2m$, and $\alpha=m/(2m-1)$. Let $c^*$ be the shifted sum law of the proposed dice, which are normalized by the definition of $L$. The $m-1$ endpoint dice give mass $B_j/2^{m-1}$ to $jd$. Consequently $c_s^*=K w(s/d)$ where $K=(2m-1)/(L2^{m-1})$ and the following function is defined on the whole real interval $[0,m]$:

$$w(x)=\begin{cases}B_j&j<x<j+1,\\ \alpha(B_{j-1}+B_j)&x=j\text{ an integer}.\end{cases}$$

Indeed an interior remainder comes from just one face on the special die, while at a multiple of $d$ its two endpoints contribute. We will show for the sum $X$ of the shifted dice **in units of $d$** that

$$\mathbb E\,w(X)\ \ge\ T:=2^{-(m-1)}\sum_{j=0}^{m-1}B_j^2,\tag{1}$$

with equality for the proposed tuple. This linear test uses the proposed sum law itself, not the uniform law.

## A counting lemma

For integers $N>b\ge1$ with $b=2k-1$ odd, a family of subsets of $[N]=\{1,\dots,N\}$ of pairwise Hamming distance (size of symmetric difference) at most $b$ has size at most

$$H(N,b)=2\sum_{i=0}^{k-1}\binom{N-1}{i}.\tag{2}$$

Here and below binomial coefficients with out-of-range lower index are zero. We give the odd-diameter cube bound's proof. For $b=1$ there are at most two vertices: two different one-coordinate neighbors of a fixed vertex have distance two. For $N=b+1=2k$, complementary sets cannot both occur, so size is at most $2^{N-1}=H(N,b)$ (the lower half of row $2k-1$ of the binomial coefficients sums to half the row).

For the other cases compress the family. A down move on coordinate $j$ deletes $j$ from each set containing it if the resulting set was absent. A left move on coordinates $i<j$ replaces $j$ by $i$ in each set containing $j$ but not $i$ if its replacement was absent. Each operation is simultaneous, injective on the moved sets, and size preserving. Two moved sets keep their distance. The distance from a moved set to an unmoved set can increase only if the latter had the same affected bits as the former before moving (for a swap, the patterns with both bits equal are equidistant from the two swapped patterns). In that case the unmoved set's replacement was already present, and its distance before the move to the original moving set equals the new distance in question. Hence the diameter never increases. Repeat nontrivial moves until none applies: the sum over all sets of the sum of their element indices strictly decreases each time. The final family is closed under deletion and under left replacements.

Split by membership of $N$, deleting $N$ in the containing section. Both resulting sections are closed under deletion. The section without $N$ has diameter at most $b$. The containing section after deletion has diameter at most $b-2$: to check a distance in it, delete the intersection from both sets to get disjoint $A,B$ in that section with the same distance $u=|A|+|B|$. In the full family $A\cup\{N\}$ and $B$ occur, so $u+1\le b<N$. There is an index $i<N$ outside $A\cup B$. By left replacement $A\cup\{i\}$ occurs, and it is disjoint from $B\cup\{N\}$, also present. Thus $u+2\le b$. For $b\ge3$, $N>b+1$, induction on $N$ now bounds the two sizes by $H(N-1,b)$ and $H(N-1,b-2)$. Their sum is $H(N,b)$ by Pascal's identity. This proves (2) including its base cases.

## The linear test on symmetric dice

A symmetric die, in units of $d$, is a mixture of equal-probability pairs $(t,1-t)$ with $0\le t\le1/2$: group each face with its reflection and use their total mass as mixing probability. The central singleton, if present, is a repeated pair. Choose the pairs independently and condition on them. It suffices by averaging to prove (1) for a fixed tuple of pairs. In fact allow real $t$; the two choices for each die, even for repeated pairs, are coded by equally likely bits.

First suppose no bit string yields an integer $X$. Put $J=\lfloor X\rfloor$. For $1\le k\le\lfloor(m-1)/2\rfloor$, any two strings producing $X<k$ have distance strictly less than $2k$: their two sums together include a contribution of one from each differing coordinate, and the remaining terms are nonnegative. Inequality (2) with $N=m$, $b=2k-1$ gives

$$\Pr(J<k)\le 2^{-(m-1)}\sum_{i=0}^{k-1}B_i.$$

Complementing every bit sends $X$ to $m-X$, hence $J$ to $m-1-J$ in this noninteger case. If $Y$ has probabilities $B_i/2^{m-1}$, its law has the same reflection symmetry. Subtracting the two disjoint tails shows $\Pr(k\le J\le m-1-k)\ge\Pr(k\le Y\le m-1-k)$. Now for any index $j\in[0,m-1]$ the weight $B_j$ is $B_0$ plus the sum of $B_k-B_{k-1}$ over the above $k$ with $k\le j\le m-1-k$, by symmetry and telescoping. The increments are nonnegative because $B_k/B_{k-1}=(m-k)/k\ge1$. Taking expectations gives $\mathbb E\,w(X)=\mathbb E B_J\ge\mathbb E B_Y=T$.

Next suppose there is an integer outcome but at least one pair is not the endpoint pair. For this coordinate $0<t<1$ and $0<1-t<1$. Consider two tuples, replacing $t$ by $t+\epsilon$ or $t-\epsilon$ and keeping the reflected face complementary (the order of the pair is immaterial). Choose $\epsilon$ to be half the minimum of $t,1-t$ and the distances of all noninteger outcomes to the nearest integer, omitting that last list if empty. The finite minimum is positive. Each old sum yields two perturbed sums displaced by $\pm\epsilon$. Old nonintegers remain in their original interval, while old integers $j$ (necessarily $0<j<m$) split between the adjacent intervals. Thus neither tuple has integer outcomes. At a split, the average new weight $(B_{j-1}+B_j)/2$ is at most $w(j)$ since $\alpha\ge1/2$. The old expectation is at least the average of the two new expectations, proving (1) by the preceding case.

Finally if all pairs are endpoints then $\Pr(X=j)=2^{-m}\binom mj$. By Pascal's identity and $\sum_j\binom aj^2=\binom{2a}a$ (take the coefficient of $z^a$ in $(1+z)^a(1+z)^a$),

$$\mathbb E w(X)=\alpha 2^{-m}\binom{2m}m=2^{-(m-1)}\binom{2m-2}{m-1}=T,$$

where the middle equality follows by cancelling factorials. For the proposed tuple, conditioning on the pair of its special die gives either this all-endpoint case or a strictly interior pair. In the latter case the other dice sum to an integer with law $Y$ and the interior face adds strictly between zero and one. Hence $J$ has law $Y$ and equality again holds. This includes $n=2$, for which only the endpoint case occurs.

## Minimum and equality

For symmetric dice (1) reads $\langle c,c^*\rangle\ge KT=\langle c^*,c^*\rangle$. Expanding $\|c\|_2^2$ around $c^*$ gives $\|c\|_2^2\ge\|c^*\|_2^2+\|c-c^*\|_2^2$. Together with strict improvement under symmetrization of a nonsymmetric die this proves optimality, and forces every optimal sum law to equal $c^*$. In particular

$$D_{\min}=\frac{(2m-1)\binom{2m-2}{m-1}}{L\,4^{m-1}}-\frac1{md+1}.$$

To recover the dice, the generating polynomial of $c^*$ contains $((1+z^d)/2)^{m-1}$ as a factor. At $\zeta=\exp(i\pi/d)$ its zero therefore has multiplicity at least $m-1$. For any die polynomial $\sum_{i=0}^d a_i z^i$ the terms at $1\le i<d$ have strictly positive imaginary part at $\zeta$ whenever $a_i>0$, and the endpoint terms are real. Thus vanishing requires all interior weights zero, and then $a_0-a_d=0$ requires equal endpoints. This reasoning also works when the interior is empty. Such a die's zero is simple because $d\zeta^{d-1}/2\ne0$. Since multiplicities add in the product, at least $m-1$ of the dice must be these endpoint dice. Cancelling their polynomials leaves exactly the proposed special die. This proves uniqueness as claimed.

**Exact checks.** `check.py` enumerates small cube families for (2), tests (1) on all tuples of reflected pairs in its small parameter ranges, and directly convolves small rational dice (including asymmetric ones) to check strict symmetrization, the optimum and its equality condition. It also computes $c^*$, its squared norm and $D$ directly to check the formulas, including the paper's three-five-sided-dice example. These are finite cross-checks, not assumptions in the proof.
