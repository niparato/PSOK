# A correction to the size of Borda smallest minimal supports

Theorem 15 of Contet, Grandi and Mengin, [AAAI 2026](https://doi.org/10.1609/aaai.v40i20.38720), has an incorrect first-case formula. The quoted theorem in [SOLUTION.md](SOLUTION.md) and the [paper](paper/main.pdf) is the text of [arXiv:2509.09312v5](https://arxiv.org/abs/2509.09312v5): the proceedings says partial rather than complete, but the conditions and formulas are the same. This is a published theorem, not an open question posed by the paper. The corrected formula applies to complete inputs with n≥1, m≥2 and a Borda winner. Supports lie within the input, but their completions need not; completions need not come from rankings even when the input does.

Three rankings give a strict first-case example where the printed size is 4 and the actual size is 5. The second case remains valid, including the boundary. The claimed dependence only on score and worst performance also fails: the earlier pair of four-candidate matrices in [SOLUTION.md](SOLUTION.md#correct-formula-and-proof) have candidates and row and column labels 0,1,2,3, winner 3, and SMS sizes 13 and 12. Both are complete weighted tournaments, but only the first comes from rankings.

## Ranking-realizable comparison (9 December 2026)

Both inputs below come from five strict rankings of four candidates, with `0123` denoting $0\succ1\succ2\succ3$.

| Profile | Rankings | Candidate 0's weights against 1, 2, 3 | Borda scores in candidate order | SMS size |
|---|---|---|---|---:|
| $A_{\rm rank}$ | `0123, 0123, 0123, 2031, 3210` | $(4,3,4)$ | $(11,7,8,4)$ | 12 |
| $B_{\rm rank}$ | `0123, 0123, 0123, 2103, 2103` | $(3,3,5)$ | $(11,10,9,0)$ | 13 |

Candidate 0 is the unique Borda winner in both inputs, with score 11 and worst head-to-head weight 3. Both are strictly inside the first case of Theorem 15, which prints 12 for both. To certify candidate 0, the complete winner row needs one additional defeat recorded for candidate 2 in $A_{\rm rank}$, but one each for candidates 1 and 2 in $B_{\rm rank}$. The [proof](SOLUTION.md#ranking-realizable-comparison-9-december-2026) gives matching lower bounds for arbitrary supports. Completions still range over all complete weighted tournaments, as in the paper, and ties for first count as wins in those completions.

This pair is minimal for the claim about dependence on score and worst performance. At least four candidates and at least five voters are required, even if input tournaments need not come from rankings. Run `py -3.12 borda_sms_rankings_check.py --minimality` for winner-row enumeration, a separate exhaustive check against literal tournament completions, and a finite scan of ranking profiles. See the [output](results/borda_sms_rankings_check.txt).

## Proof and verification notes

The appendix proof of Lemma 27 incorrectly infers that all deficits δ(c)=s−N+u_c are nonpositive from a condition involving the minimum u_c; this would require the maximum instead. Lemma 31 is also false as stated, reading X as an SMS: with three voters all ranking w>a>b, N=s=6 and l=3, X={w→a:2,w→b:2} is an SMS with δ(c,X)=0 for both rivals, yet every support has size at least 4>N−l=3. The second formula correctly gives 4; the lemma's bound must be N−min(l,floor(N/m)).

The independent verifier checks a different weighted-tournament witness, which does not come from rankings, by enumerating winner-row vectors and minimizing the remaining deficits. Brute force checks finite ranges and complements the general proof. Run `py -3.12 verify.py --params params.json --artifacts target` and `py -3.12 borda_sms_check.py`; outputs are in [results](results/).

For complete inputs Corollary 16 remains true for m≥3, but its upper bound fails for m=2 and odd n; Corollary 20 fails at n=1, m=2. The original formula is correct for complete inputs at n=1 and Corollary 19 is unaffected. This note concerns the Borda necessary-winner condition, Theorem 15's size formula, and consequences for Corollaries 16, 19 and 20. It makes no claim about the entire printed algorithm, Proposition 18, the weighted uncovered set definition or its path characterization, or results beyond those explicitly addressed.

These results have not been reviewed by a person. A literature and source-code check on 7 December 2026 examined the AAAI PDF, arXiv v1–v5, the authors' public interactive page and Borda code, and accessible related and subsequent literature. No explicit correction of Theorem 15, corrected formula, or presentation of the same counterexamples was found among those sources. The positive-deficit construction already appears in the first part of Algorithm 2 (lines 1–7 of the box in the arXiv v5 appendix) and in `rules/borda.js` on the authors' [public page](https://clemcnt.github.io/ms_tournaments), which uses the same construction when s<N−l. No novelty is claimed for that construction; the contribution is its discrepancy with the printed formula, the corrected formula and proof. The check is limited to accessible public sources and does not establish the absence of all correction notices or citing work.
