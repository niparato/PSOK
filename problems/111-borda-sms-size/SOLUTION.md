# Borda smallest supports: correction to Theorem 15

C. Contet, U. Grandi and J. Mengin, “Explaining Tournament Solutions with Minimal Supports”, Proceedings of the AAAI Conference on Artificial Intelligence 40(20) (2026), 16770–16778, [doi:10.1609/aaai.v40i20.38720](https://doi.org/10.1609/aaai.v40i20.38720); extended version [arXiv:2509.09312v5](https://arxiv.org/abs/2509.09312v5), 21 January 2026, §4.4. This is a counterexample to a printed theorem, not a question posed as open in that paper. The proceedings states the theorem for a partial tournament, whereas v5 says complete; the counterexamples are complete.

The sentence preceding Theorem 15 reads: “We show that the size of an SMS for BO only depends on the Borda score of the winner and its worst performance against the other candidates.” Theorem 15 in arXiv:2509.09312v5 states: “Given n voters, a complete n-weighted tournament G = (C, μ) with |C| = m, and a winning candidate w in BO(G) with a Borda score of σ_w, for all SMSs X for w in BO(G): if σ_w ≤ n(m−1) − min_{c ≠ w} μ(w, c) then |X| = (m−1)(n(m−1) − σ_w); else |X| = n(m−1) − min(⌊n(1 − 1/m)⌋, min_{c ≠ w} μ(w, c)).”

## Definitions and necessary-winner condition

For n ≥ 1 and m ≥ 2, a partial n-weighted tournament has integer weights μ(x,y) between 0 and n, diagonal zero, and μ(x,y)+μ(y,x) ≤ n. It is complete if equality holds for every distinct pair. A completion of X is any complete n-weighted tournament containing X entrywise. Although a support must be contained in the original input G, its completions are not required to be contained in G. Nor are completions restricted to tournaments realizable by ranking profiles, even when the input itself is realizable. The Borda score is the sum of a row, and BO consists of all maximal-score candidates, including ties. A necessary winner wins in every completion. A minimal support (MS) of w in a complete tournament G is an entrywise inclusion-minimal partial tournament contained in G in which w is a necessary winner. Its size is the sum of all entries; an SMS is an MS of minimum size. A globally smallest support is inclusion-minimal, hence has the SMS size.

Put N=n(m−1), s=σ_w, u_c=μ(w,c), l=min_c u_c. In a partial X put x_c=μ_X(w,c), S=Σ_c x_c and O_c=Σ_{d∉{w,c}} μ_X(d,c). Exactly when

    S + x_c + O_c ≥ N   for every c ≠ w,                         (1)

w is a necessary winner. Indeed, to minimize w's score difference against c, each unordered pair can be completed independently: put w's entries at their recorded lower bounds, and c's entries at n minus their reverse recorded entries. The pair {w,c} contributes twice to the difference. No other entries affect (1), so a smallest support has no other positive entries. With L_c=Σ_{d∉{w,c}} μ(d,c), we have σ_c=N−u_c−L_c; since w wins, L_c≥N−s−u_c. The O_c can be chosen independently as any integer from 0 to L_c: their cells are distinct and bounded by the original complete tournament.

## Counterexamples

**B (strict interior, from rankings).** Take n=m=3, candidates w,a,b and rows in that order (0,3,1), (0,0,1), (2,2,0). The scores are 4,1,4. The rankings w>a>b, b>w>a, b>w>a give these weights. Here N=6, l=1, s=4<5=N−l, and the printed formula gives 4. Condition (1) for b is x_a+2x_b+μ_X(a,b)≥6. The three terms are bounded by 3,2,1 respectively, so all must attain their maxima. Thus every support has size at least 5. The entries w→a:3, w→b:1, a→b:1 give a support of size 5: b's inequality is equality and a's is 4+3≥6. Hence the SMS size is 5, not 4.

**A (boundary).** For n=2, m=3, take rows (0,2,1), (0,0,0), (1,2,0); rankings w>b>a and b>w>a yield these weights. Scores are 3,0,3, and s=3=N−l, with N=4 and l=1. The printed value is 2. The b condition x_a+2x_b+μ_X(a,b)≥4 forces x_a=2, x_b=1, since μ_X(a,b)=0. These two entries alone satisfy the a condition 3+2≥4. The SMS size is 3.

The separate verifier's witness has rows (0,1,3), (2,0,0), (0,3,0), winner 0, scores (4,2,3), printed size 4 and actual size 5. It is allowed by the weighted-tournament model but cannot come from rankings: all three voters would have 0>2>1, forcing μ(0,1)=3.

## Correct formula and proof

For every complete input and Borda winner, the SMS size is

    s + Σ_{c≠w} max(0,N−s−u_c)             if s ≤ N−l,
    N − min(⌊N/m⌋,l)                       if s ≥ N−l.             (2)

At the boundary s=N−l, the inequality s=Σ_{c≠w} u_c≥(m−1)l gives l≤⌊N/m⌋. Since every u_c≥l=N−s, all positive-part terms in the first expression vanish, and both expressions equal s. In the first case take x_c=u_c, so S=s, and O_c=max(0,N−s−u_c); the winner condition ensures enough capacity L_c. This attains the first expression. For the lower bound write x_c=u_c−δ_c, Δ=Σδ_c and a_c=N−s−u_c. Every support has size at least s−Δ+Σ max(0,a_c+Δ+δ_c). For a candidate c₀ with u_c₀=l, a_c₀≥0, so its term is at least a_c₀+Δ; each other term is at least max(0,a_c). The lower bound follows.

For both cases, (1) at c₀ implies size ≥ N−x_c₀ ≥ N−l. Summing (1) gives mS+ΣO_c≥(m−1)N. If S≥(m−1)N/m then size is at least that quantity; otherwise size ≥ (m−1)(N−S)>(m−1)N/m. Integrality gives size ≥ N−min(l,⌊N/m⌋). In the second case set T=min(l,⌊N/m⌋), S*=N−T. Choose integer T≤x_c≤u_c with sum S*: the lower endpoints sum to at most S*, and s≥S*. The latter is immediate when T=l; otherwise l≥⌊N/m⌋+1 and s≥(m−1)l≥N−⌊N/m⌋. Put all O_c=0. Then S*+x_c≥N for every c, proving attainment, including at the boundary.

In the first case, the corrected size exceeds the printed size by Σ_{c≠w} max(0,s+u_c−N). The printed size is therefore correct precisely when u_c≤N−s for every c≠w. In the second case it is correct. In particular it is always correct for n=1 or m=2: for n=1, l=1 puts w in the second case, and l=0 gives s≤N−1 and u_c≤1≤N−s; for m=2 the boundary is the only possible first-case winner and both expressions agree.

The sentence preceding the theorem also fails. Let m=4, n=5, C={0,1,2,3}, and w=3, with rows and columns indexed in the order 0,1,2,3. The matrices

    (0,0,0,0)  (5,0,1,2)  (5,4,0,2)  (5,3,3,0)
    (0,0,0,1)  (5,0,0,2)  (5,5,0,1)  (4,3,4,0)

both have s=11 and l=3, but their SMS sizes are 13 and 12, respectively, whereas the printed formula gives 12 for both. Both matrices are complete 5-weighted tournaments in the paper’s model. The first is realizable by five strict rankings, but the second is not; the model does not require ranking-profile realizability.

## Ranking-realizable comparison (9 December 2026)

Both tournaments in the following comparison are realized by five strict rankings. These are distinct from the preceding examples A and B. A ballot such as `0123` lists candidates from most to least preferred. The weight $\mu(i,j)$ is the number of ballots ranking $i$ ahead of $j$. With row and column order $0,1,2,3$, the tallies are

```text
A_rank: (0123, 0123, 0123, 2031, 3210)   B_rank: (0123, 0123, 0123, 2103, 2103)
        (0,4,3,4)                              (0,3,3,5)
        (1,0,3,3)                              (2,0,3,5)
        (2,2,0,4)                              (2,2,0,5)
        (1,2,1,0)                              (0,0,0,0)
```

The scores are respectively $(11,7,8,4)$ and $(11,10,9,0)$. Thus $w=0$ is the unique Borda winner of each input, with $s=11$, $l=3$ and $N=15$. The inputs lie strictly in the first case ($s=11<12=N-l$), so Theorem 15 prints $3(15-11)=12$ for both. Only the input is asserted to come from rankings. In the support problem the completions are those of §3.2 of the paper, and $w$ need only belong to the Borda winner set of each completion.

**Direct SMS certificates.** For any support $X$, take $x_c$, $S$, and $O_c$ as in (1). Condition (1) follows from the original completion definition: for each rival $c$ separately, one can simultaneously make the score of 0 equal to $S$ and that of $c$ equal to $15-x_c-O_c$, by giving all unrecorded comparisons away from 0 and all unrecorded comparisons involving $c$ to $c$. These choices agree on the pair $\{0,c\}$, and other pairs can be filled arbitrarily. This gives the following lower bounds without invoking either size formula.

- **$A_{\rm rank}$.** The condition for rival 2 yields $|X|\ge S+O_2\ge15-x_2\ge12$ because $x_2\le3$. Retaining the full row $(4,3,4)$ and $\mu_X(1,2)=1$ attains 12. The three values $S+x_c+O_c$ are $(15,15,15)$.
- **$B_{\rm rank}$.** Adding the conditions for rivals 1 and 2 gives $2S+x_1+x_2+O_1+O_2\ge30$. As $x_1+x_2\le6$ and $S\le11$, it follows that $|X|\ge S+O_1+O_2\ge24-S\ge13$. Retaining the full row $(3,3,5)$ and $\mu_X(2,1)=\mu_X(1,2)=1$ attains 13. The three values $S+x_c+O_c$ are $(15,15,16)$.

Every specified weight is available in the input. Non-specified weights are zero. Since decreasing any positive retained weight decreases size, these global minima are also inclusion-minimal and hence are SMSs. The pair disproves the claimed dependence on $(s,l)$ even for strict ranking profiles with a unique Borda winner.

**Minimality of the comparison.** Keep $m$ and $n$ fixed and compare complete tournaments with the same $s$ and $l$. By (2), the SMS size depends only on the multiset of $u_c$. If $m\le3$, there are at most two $u_c$, and their sum and minimum determine that multiset for every $n$. For a bound on the voter count independent of $m$, put $t=N-s$ and $v_c=n-u_c$. Then $\sum_c v_c=t$ and $\max_c v_c=n-l$. The second case of (2) already depends only on $(s,l)$. In the first case, (2) can be rewritten as

$$|X|=(m-1)t+\sum_{c\ne w}\max(0,n-t-v_c).$$

If $t\ge n$ the sum vanishes. If $n\le4$ and $t<n$, then $t\le3$. The multiset of positive losses $v_c$ is determined by their sum and maximum: a maximum of 1 forces all positives to be 1, and a maximum of at least 2 leaves at most 1 after its removal. If the maximum is zero there are no positive losses. The number of zeros is determined by $m-1$. Thus no comparison with different SMS sizes is possible for $n\le4$, irrespective of $m$. This argument does not require realizability or a unique winner. It establishes separate lower bounds of four candidates and five voters, both attained here. It is not a minimality claim for a single counterexample to the printed size formula.

At $(m,n)=(4,5)$ the only remaining possibility is $t=4$ with maximum loss 2. Only then can the loss multisets differ: $(0,2,2)$ and $(1,1,2)$. They give $(s,l)=(11,3)$ and are precisely the multisets in $B_{\rm rank}$ and $A_{\rm rank}$, respectively.

**Independent computation.** [borda_sms_rankings_check.py](borda_sms_rankings_check.py) first tallies the ballots and visits all 100 and 96 possible retained winner rows for $A_{\rm rank}$ and $B_{\rm rank}$ respectively. For a fixed row it minimizes each rival column separately, rejecting the row if a deficit exceeds the available capacity. In a second check that does not use (1) or (2), it enumerates all $6^6=46{,}656$ complete 5-weighted tournaments. A partial support restricts the weight for each pair to an interval. Intersecting these interval masks for completions where candidate 0 is strictly beaten directly determines necessity. The proposed supports admit no such completion. No support of size 11 for $A_{\rm rank}$ (104,889 candidates) or size 12 for $B_{\rm rank}$ (28,730 candidates) passes. Any still smaller support could be extended within the input to the checked size without losing necessity, so the checks exclude all smaller sizes.

With `--minimality`, the same script scans all unordered multisets of strict ballots in $2\le m\le4$, $1\le n\le5$, grouping winners (including ties) by $(s,l)$ at fixed $(m,n)$. The only group with different SMS sizes is $(m,n,s,l)=(4,5,11,3)$. This finite scan complements the unrestricted argument above. See the [execution log](results/borda_sms_rankings_check.txt).

## Error in the proof of Lemma 27

The error responsible for the first branch occurs at the beginning of the proof of Lemma 27. The assumption s≤N−min_{c≠w} u_c does not imply δ(c)=s−N+u_c≤0 for every rival c. The latter statement is equivalent to s≤N−max_{c≠w} u_c. In Example B, δ(a)=1 and δ(b)=−1.

Starting with the full outgoing row of w, a rival whose incoming recorded weight already exceeds N−s retains that excess. The printed count omits the total excess Σ_{c≠w} max(0,s+u_c−N).

Merely replacing min by max in the theorem’s branch condition does not repair the theorem: the intermediate region N−max_c u_c<s≤N−min_c u_c still requires the positive-part formula.

Lemma 31 of the appendix is also false as stated, reading its X as a smallest minimal support. For n = m = 3 and all three voters ranking w > a > b, N = 6, s = 6 > N − l = 3, and X = {w→a: 2, w→b: 2} is an SMS with δ(c, X) = 0 for both rivals, yet every support has size at least ceil((m−1)N/m) = 4 > N − l, so no MS of size at most N − l exists. The second case of Theorem 15 is nevertheless correct here (6 − min(2, 3) = 4); the bound in the lemma has to be N − min(l, floor(N/m)).

## Corollaries and scope

Corollary 16's bounds ceil(n(m−1)²/m) ≤ |X| ≤ (m−1) floor(N/2) do hold for m≥3. The lower bound follows from the preceding universal bound. For the upper bound, in the second case |X|≤N≤(m−1) floor(N/2). In the first case put t=N−s≤floor(N/2), since a winner scores at least the average N/2. Let P={c:u_c<t}, Q its complement; (2) is Σ_Q u_c+|P|t. If Q is empty this is (m−1)t. If |Q|=1, it is at most n+(m−2)floor(N/2), which is at most the desired bound. If |Q|≥2, it is at most N−t+(m−1−|Q|)t ≤ N+max(0,m−4)floor(N/2), also at most the bound for m≥3. Here N=2n when m=3, and N≤3 floor(N/2) for m≥4.

For m=2 the SMS size is ceil(n/2), violating Corollary 16's upper bound for odd n. Corollary 20 likewise fails at n=1, m=2: size 1 versus upper bound 0. The original Theorem 15 formula is correct for complete inputs at n=1. Corollary 19, identifying Copeland with Borda at n=1, is unaffected by the formula correction. This note concerns the Borda necessary-winner condition, the size formula in Theorem 15, and the consequences for Corollaries 16, 19, and 20. The positive-deficit construction in the first part of Algorithm 2 is cited as prior work. No claim is made here about the correctness of the entire printed algorithm, Proposition 18, the weighted uncovered set definition or its path characterization, or results beyond those explicitly addressed. These results have not been reviewed by a person. A literature and source-code check on 7 December 2026, including the AAAI PDF, arXiv v1–v5, the authors’ public interactive page and Borda code, and accessible related and subsequent literature, found no explicit correction of Theorem 15, statement of the corrected formula, or presentation of the same counterexamples among the sources checked. However, the construction that adds only positive deficits already appears in the first part of Algorithm 2 (lines 1–7 of the box in the arXiv v5 appendix) and in rules/borda.js on the authors’ public page clemcnt.github.io/ms_tournaments, which uses the same construction when s<N−l. No novelty is claimed for this construction. This note identifies its discrepancy with the printed size formula and supplies the corrected formula and proof. The literature check is limited to the accessible public sources examined and does not establish the absence of all other correction notices or citing work.

## Computation

Run `py -3.12 verify.py --params params.json --artifacts target` and `py -3.12 borda_sms_check.py` from this folder. The verifier exhausts all possible recorded w-row vectors for its witness; for each, it computes the exact minimum feasible column deficits using (1). The brute-force checker enumerates complete tournaments, tied winners, and supports in its stated finite ranges. It enumerates completions directly for m=2, 1≤n≤6; m=3, 1≤n≤3; and (m,n)=(4,1). It uses the exact pairwise worst case for m=3, 4≤n≤6; m=4, n∈{2,3}; and (m,n)=(5,1). Its ranges are m=2, n≤6; m=3, n≤6; m=4, n≤3; and m=5, n=1. Results are in `results/`. The log results/verify.txt records VERIFIED: PASS, and results/borda_sms_check.txt records the finite exhaustive-check counts. These computational records complement the general proof above.
