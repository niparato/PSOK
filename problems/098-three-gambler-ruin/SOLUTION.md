# Trigger equilibria in two three-gambler ruin games

Source: Ath. Kehagias, G. Gkyzis, A. Karakoulakis and A. Kyprianidis, A Game Theoretic Analysis of the Three-Gambler Ruin Game, arXiv:2406.07878v1, 2024. https://arxiv.org/abs/2406.07878

**Question.** Section 4.4, “Nonstationary Equilibria,” p. 13, poses an unnumbered conjecture (not a numbered question). The passage from “Under the circumstances” to the end of the section reads, with line breaks and mathematical typography normalized:

> Under the circumstances, it is conceivable that, for example, $P_1$ and $P_2$ form an alliance against $P_3$, with the goal of bankrupting him first. For example, $P_1$ and $P_2$ might continuously play against $P_3$, forming in effect a “superplayer” with a higher probability of defeating $P_3$. However, what is required is a mechanism to enforce the alliance. This can be provided by using a “trigger” strategy: $P_1$ selects $P_3$ as long as $P_2$ does the same; if at some round $P_2$ selects $P_1$, then $P_1$ selects $P_2$ in all subsequent rounds. It appears likely that, under appropriate conditions on $\gamma$, this strategy will be a (nonstationary) NE. A “tit-for-tat” strategy might work in similar manner.

**Result.** For $K=4$ and $\mathbf p=(1/2,2/3,1/3)$, the public trigger below is a nonstationary Nash equilibrium of the bankruptcy-penalized game $\Gamma'_3$ for $0<\gamma<7/216$ (removing it destroys equilibrium from $(2,1,1)$ for $0<\gamma<1/108$), and is also a nonstationary Nash equilibrium of the undiscounted winner-only game $\Gamma_3$, in which the no-trigger alliance is itself a stationary Nash equilibrium.

**Source and version check.** The locally supplied the supplied source text explicitly identifies itself as arXiv:2406.07878v1. In that text the quoted suggestion is in §4.4, not the Introduction as The supplied question summary indicates. The vector $\mathbf p$ specifies *contest odds*, not activation probabilities. Section 2 defines state histories and strategies; §4.3 defines the auxiliary discounted winner-only game and §4.4 explicitly adds the bankruptcy cost. I read the entire supplied text, including the remainder of §4.4, §5 (stationary-equilibrium computation), §6 (other variants), and the references (no appendix). It contains no proof of this trigger claim.

An independent review reports a materially different published version: the bankruptcy-penalized game and its §4.4 paragraph were deleted; a nonstationary-equilibrium suggestion remains in §3.2 for the **undiscounted winner-only** game, and a separate discounted-capital-payoff suggestion occurs in §6. The published text is not supplied locally, and no network was used: those version comparisons are attributed to the review, not independently verified bibliographic facts. The quotation above and the first theorem here concern **v1 §4.4 only**. The separate winner-only theorem below concerns precisely the game defined in v1 §2, which is also the payoff setting the review attributes to published §3.2; it does not depend on any unavailable published wording. Nothing here addresses the discounted sum of capitals.

**Comparison with the source's theorems.** Proposition 4.5 quotes Fink's stationary-NE theorem for discounted stochastic games; Proposition 4.6 asserts a deterministic stationary NE in the auxiliary **winner-only discounted** game $\widetilde\Gamma_3$ for every admissible $\mathbf p,K,\gamma$. Corollary 4.7 asserts a deterministic stationary NE in the **undiscounted winner-only** game $\Gamma_3$ for every $\mathbf p,K$. These are existence assertions for stationary profiles, not nonstationary trigger constructions; neither proves the penalty-game theorem here. For $\Gamma_3$, our no-trigger profile supplies a concrete stationary example consistent with Corollary 4.7, whereas our trigger profile is a distinct strategy on admissible histories, with the same clean-path payoffs. We prove its Nash property directly, without using the source's discounted-to-undiscounted argument.

**Scope.** We settle the existential reading: there are admissible odds and total capital for which a public grim-trigger alliance is a nonstationary NE, with an explicit nonempty discount interval in the penalty game. We also settle existence of such a nonstationary profile for one instance of the undiscounted winner-only game. We do **not** characterize all odds, all $K$, or all admissible discounts (including the endpoints of our sufficient interval). We do not settle stronger demands for nonstationary equilibria at every $\mathbf p,K$, history dependence on the equilibrium path, or payoff/outcome distributions unattainable by stationary equilibria; the winner-only example in fact has stationary clean-path play. Tit-for-tat and the capital-flow-payoff question are not settled here.

## Rules and profile

The capitals are nonnegative integers summing to $K$. In a round a uniformly selected solvent player chooses another solvent player. Between $i$ and $j$, player $i$ takes a dollar from $j$ with probability $p_{ij}$ and gives one to $j$ otherwise, irrespective of who chose whom. Here $(p_{12},p_{23},p_{31})=\mathbf p$ and $p_{ji}=1-p_{ij}$. Thus the allies (players 1 and 2) play fair against each other and each wins with probability $2/3$ against player 3. Zero capital is permanent; with two solvent players the contest is forced, and at monopoly the game ends. In the penalty game, for a player starting strictly between $0$ and $K$, the only payment is $+\gamma^T$ on first reaching $K$ or $-\gamma^T$ on first reaching $0$, where $T$ is the time of that event (initial state at time zero); if neither occurs the payment is zero. In particular the first loser does **not** wait until monopoly to be charged. Winners are paid only once as in §4.3. Players maximize expected payment.

A history is the sequence of states so far. A strategy specifies a distribution on legal opponents given the history and one's activation. Stationarity means dependence on the last state alone. Nash equilibrium means no unilateral change to any admissible strategy, including a randomized history-dependent one, increases expected payoff from the initial state. We start the trigger clean at every initial state and will verify Nash optimality at every such start.

* While all three are solvent, the allies both choose 3 if clean; once triggered they choose each other forever while both choices are legal. Trigger on the first transfer between 1 and 2 in the interior (all three solvent).
* In either phase, player 3 chooses the richer ally, choosing 1 in a tie. With two players left, use the only legal target. Eliminated players and terminal states need no decision.

This is a symmetric completion of the proposed trigger on the paper's **state** histories. A transfer reveals the pair but not the selector. An ally following the clean rule knows that a transfer with the other ally can only have been initiated by the latter. The public rule prescribes both actions after that signal; in particular the nondeviating ally retaliates. We need a Nash equilibrium, not optimality of the retaliator after the signal.

## Incentives

In comparing two continuations, measure time from the current state before the transfer; the activating player can already be known. Discounted payments in these units are multiplied by $\gamma^t>0$ at calendar time $t$. Call a payment *signed* before discounting: $+1$ for a win, $-1$ for elimination, zero in rounds without a payment. In any continuation the total contribution from rounds $d,d+1,\ldots$ has absolute value at most $\gamma^d$: there is at most one payment, and $0<\gamma<1$. Thus ignoring these rounds in a comparison costs at most $2\gamma^d$ in the difference, even for different continuation strategies.

**Player 3.** As long as only player 3 might deviate, the trigger stays clean until the boundary. In every round with $0<s_3<4$, whether in the interior or on the boundary, player 3 plays an ally. Whatever his choice, his capital increases with probability $1/3$ and decreases with probability $2/3$ conditional on the entire past. The law of his capital stopped on reaching 0 or 4 is therefore independent of his strategy: every finite stopped path has the same probability by successive conditioning. In particular the probabilities of either payment at each time are unchanged, hence so is his expected discounted payoff.

**An activated ally in a clean interior.** Compare playing against 3 and continuing with the profile (**C**) to choosing the ally instead and using *any* continuation thereafter (**D**), with both other players following their rules. Because $K=4$, the interior capitals are precisely the permutations of $(2,1,1)$.

1. **Own capital 1.** No win of the whole game is possible this round. The expected signed payment in this round is $-1/3$ under C versus $-1/2$ under D. The discounted advantage of C is at least $\gamma(1/6-2\gamma)>0$ since $\gamma<7/216<1/12$.
2. **Own capital 2.** Both opponents have one dollar. There is no first-round payment. Calculate the second-round signed payment by conditioning on the first transfer:
   * Under C a first victory (probability $2/3$) leaves capital 3 facing only the ally. The probability of winning the whole game next is $1/2$, and bankruptcy next is impossible. A first loss (probability $1/3$) leaves own capital 1, ally capital 1 and player 3 capital 2, still clean. A win of the whole game next is impossible. Bankruptcy next requires own activation or activation of player 3 followed by a contest with 3 and a loss. Its conditional probability is at most $(2/3)(1/3)=2/9$, since the ally never chooses the player in question. Hence the expected signed payment in round two is at least $(2/3)(1/2)-(1/3)(2/9)=7/27$.
   * Under D a first victory (probability $1/2$) leaves capital 3 facing only player 3. The next signed payment has expectation $2/3$. A first loss (probability $1/2$) leaves own capital 1, ally capital 2 and player 3 capital 1, now triggered. Again no win of the whole game is possible next. On own activation the loss probability is at least $1/3$ for *any* target; on the ally's activation it is $1/2$ because of retaliation. These disjoint activations each have probability $1/3$, so bankruptcy next has conditional probability at least $(1/3)(1/3+1/2)=5/18$, regardless of player 3's turn. The second-round expectation is at most $(1/2)(2/3)-(1/2)(5/18)=7/36$.

   The discounted advantage of C is thus at least $\gamma^2(7/27-7/36-2\gamma)=\gamma^2(7/108-2\gamma)>0$ by the stated upper bound on $\gamma$.

**From conditional comparisons to Nash equilibrium.** Couple the profile play and an arbitrary unilateral ally deviation with the same activations and contest outcomes until the first different target. Until then play is clean wherever choices exist. Conditional on the past, activation and deviator's decision at the first difference, the impending transfer still has the prescribed odds in each play. The comparisons just proved apply there: even an optimal future deviation cannot outperform C on that branch. Multiply by the calendar discount and average over the disjoint first-difference times and histories; on paths with no difference payoffs coincide. This averaging is valid for an unbounded horizon because payoffs are bounded by one. It includes mixed deviations by conditioning on the deviator's sampled action. With two solvent players there is never a choice again, and at a terminal state no deviation is possible. Together with player 3's indifference this proves the Nash inequalities.

**Nonstationarity.** From initial state $(2,1,1)$, the clean action of 1 is to choose 3. There is also an admissible history $(2,1,1),(1,2,1),(2,1,1)$: first 2 takes a dollar from 1 on 2's activation, then 1 takes it back on 1's activation. All these activations and outcomes have positive probability given the indicated choices. Now 1 chooses 2 at the same state. This second history is off the equilibrium path, as it should be for a grim trigger; stationarity is defined on *all* admissible histories.

**What retaliation does.** Suppose instead both allies always choose 3, and keep player 3's rule fixed. At $(2,1,1)$ consider player 1 choosing 2 just once when activated in the first round, then reverting. The rich-player calculation for C is now exact at $7/27$: after a first loss to 3, player 3 chooses 1 in the tie, so both activations counted in $2/9$ really do expose 1. With the one-time deviation, a first win still gives second-round expectation $2/3$. After a first loss to 2, player 3 chooses the richer player 2, and player 2 chooses 3 rather than retaliating. Only player 1's own activation exposes him, so his probability of bankruptcy next is $(1/3)(1/3)=1/9$. The second-round expectation under the deviation is $(1/2)(2/3)-(1/2)(1/9)=5/18$. The first-round payment is zero in both cases. Thus the conditional gain is at least $\gamma^2(5/18-7/27-2\gamma)=\gamma^2(1/54-2\gamma)>0$ for $0<\gamma<1/108$. Activation of 1 has probability $1/3$ and on the other activations the deviation changes nothing. This proves a strict ex ante gain without the trigger.

## Extension: the undiscounted winner-only game

In this section alone the payoff is 1 for eventual monopoly and 0 otherwise, with **no bankruptcy cost and no discount**. This is $\Gamma_3(\mathbf p,4)$ of v1 §2, not $\Gamma'_3$ with a renamed parameter. Use the same trigger profile, or the stationary no-trigger profile in which both allies always select 3. Player 3 still selects the richer ally, choosing 1 in a tie.

### Absorption, including arbitrary deviations

Under any admissible strategies, conditional on any nonterminal history, monopoly occurs within the next six transfers with probability at least $9^{-6}=1/531441$. Indeed, select a solvent player (capital at most 3), and require that he be activated and lose until bankruptcy. Each required transfer has conditional probability at least $(1/3)(1/3)=1/9$, independently of the target chosen or randomization. This takes at most three transfers. If two players remain, require one of them to be activated and lose until bankruptcy, again at most three transfers with the same lower bound. Starting on a two-player boundary needs only the latter stage. Products of the conditional lower bounds give the stated six-transfer bound; if monopoly happens earlier the remaining requirements are vacuous. Thus the monopoly time $T$ satisfies

$$\Pr(T>6m)\leq(1-9^{-6})^m\quad(m=0,1,\ldots),$$

so $T$ is finite almost surely, even under arbitrary randomized history-dependent deviations.

On a two-player boundary, a surviving player with capital $a$ and contest win probability $p$ has winning probability

$$B_p(a)=\begin{cases}a/4,&p=1/2,\\ (1-q^a)/(1-q^4),\quad q=(1-p)/p,&p\ne1/2.\end{cases}$$

This follows by substituting into $B_p(a)=pB_p(a+1)+(1-p)B_p(a-1)$ with $B_p(0)=0,B_p(4)=1$; absorption proves uniqueness and the probabilistic interpretation by stopping this bounded harmonic function. For an eliminated player set the boundary value to 0, and for a monopolist set it to 1. The probabilities used are $p=1/2$ against the other ally, $p=2/3$ for an ally against 3, and $p=1/3$ for 3 against an ally.

### Rational Bellman certificates

Write $A=(1,1,2)$, $B=(1,2,1)$, $C=(2,1,1)$. Let $W_n(s)$ be the no-trigger profile's candidate value; $U_n(s)$ is an upper-bound certificate for a deviator against triggered opponents. Their interior values are:

| State | $W_1$ | $W_2$ | $W_3$ | $U_1$ | $U_2$ | $U_3$ |
|---|---|---|---|---|---|---|
| $A$ | $28/69$ | $136/345$ | $1/5$ | $1746/4205$ | $248/615$ | $1/5$ |
| $B$ | $194/621$ | $1928/3105$ | $1/15$ | $4018/12615$ | $8153/12915$ | $1/15$ |
| $C$ | $1936/3105$ | $962/3105$ | $1/15$ | $2667/4205$ | $818/2583$ | $1/15$ |

On boundaries both use the values $B_p$ just specified. These are separate unilateral certificates; in particular the $U_n$ need not sum to 1, since different players' bounds allow different deviations.

Here are the full verification equations and action gaps. They also provide a reproducible finite-arithmetic proof of the certificate without relying on policy enumeration. For an activated $i$ and target $j$, let $s^{i+ j-}$ denote giving one dollar from $j$ to $i$, and define

$$Q^V_n(s,r;i,j)=p_{ij}V_n(s^{i+ j-},r')+(1-p_{ij})V_n(s^{i- j+},r'),$$

where the flag in each outcome is updated by the public trigger rule (and is irrelevant on a boundary). For the no-trigger certificate $V=W$ and the flag is always clean. For the trigger certificate take $V(s,\mathrm{clean})=W(s)$ and $V(s,\mathrm{triggered})=U(s)$. Let $j_i(s,r)$ be the prescribed opponent. For each ally $n$ choose $j_n^*=3$ in **both** phases; for $n=3$ choose the prescribed richer ally. Direct substitution of the table and boundary formula gives, for every interior state and each player,

$$3V_n(s,r)=\sum_{i\ne n}Q^V_n(s,r;i,j_i(s,r))+Q^V_n(s,r;n,j_n^*).\tag{1}$$

For allies, the difference between their own-activation value for choosing 3 and that for choosing the other ally is as follows (it does not include the activation factor $1/3$):

| State | No trigger, $n=1$ | No trigger, $n=2$ | Trigger clean, $n=1$ | Trigger clean, $n=2$ | Trigger fired, $n=1$ | Trigger fired, $n=2$ |
|---|---|---|---|---|---|---|
| $A$ | $146/9315$ | $26/1863$ | $146/9315$ | $26/1863$ | $96/4205$ | $808/38745$ |
| $B$ | $67/3105$ | $61/6210$ | $409/25230$ | $3797/594090$ | $409/25230$ | $27/2870$ |
| $C$ | $77/6210$ | $71/3105$ | $16267/1740870$ | $457/25830$ | $21/1682$ | $457/25830$ |

All entries are strictly positive. For player 3 the two own-activation values coincide in every row and phase. One can also see his equality from $V_3(s,r)=(2^{s_3}-1)/15$: a transfer not involving 3 leaves this unchanged, and a transfer involving 3 preserves its conditional mean since $p_{3j}=1/3$. As a sample calculation for the no-trigger profile at $C$, player 1's two action values are

$$Q^W_1(C;1,3)=\tfrac23\tfrac34+\tfrac13\tfrac{28}{69}=\tfrac{263}{414},\qquad
Q^W_1(C;1,2)=\tfrac12\tfrac{14}{15}+\tfrac12\tfrac{194}{621}=\tfrac{1934}{3105},$$

whose difference is $77/6210$. Formula (1), the displayed tables, and the explicit $Q$ formula cover every interior state, activation and legal action. There are no choices on boundaries.

Consequently $V_n$ is superharmonic under either action of a unilateral deviator, and under any mixture by linearity. It is bounded in $[0,1]$. Iterating the conditional-mean inequality up to $T\wedge t$ and taking $t\to\infty$ by bounded convergence shows that every unilateral strategy has winning probability at most $V_n$ at the start. For the no-trigger profile, (1) is equality under the actual prescribed actions at every state, so its payoff equals $W_n$. For the trigger profile started clean, the flag stays clean under profile play; again equality holds throughout, and its payoff equals $W_n$. Thus both profiles are Nash equilibria at every clean interior start. Boundary starts have no strategic choices and are equilibria as well. The earlier history witness proves that the trigger profile is nonstationary in this game too, but its equilibrium path and payoffs coincide with those of the stationary no-trigger profile.

At $C$, player 1 choosing 2 just once conditional on first-round activation, then reverting to no-trigger play, has gain **$-77/6210$**, not a positive gain; before activation the gain is $-77/18630$. This is the difference of the two action values above, with a factor $1/3$ before activation. Thus the penalty-game claim that removing retaliation destroys equilibrium must not be transferred to the winner-only game.

## Equilibrium concept and remaining limitations

Neither construction is asserted subgame perfect. In the penalty game, at a triggered interior history where an ally has capital 1, changing the next target from the ally to 3 improves the immediate expected signed payment by $1/6$. Even allowing the worst tail difference, the discounted gain is at least $\gamma(1/6-2\gamma)>0$ throughout our interval. Such a history is reachable, for example at the intermediate state of the nonstationarity witness. Hence that profile is **not** subgame perfect. In the winner-only game the strictly positive triggered action gaps in the certificate concern an optimal continuation, not the prescribed retaliatory continuation; we make no subgame-perfection claim. Both proofs establish Nash optimality against arbitrary unilateral history-dependent randomized deviations from clean starts, not optimality of the threatened retaliation after a betrayal.

## Exact checks

`check.py` generates unit transfers from the contest odds, enumerates every interior allocation, activated ally, target and second-round response in the penalty-game comparisons, and checks the signed-payment bounds, discount thresholds, no-trigger calculation, nonstationarity witness and immediate-payment obstruction to subgame perfection. It checks player 3's clean increment law at every state where his payoff is unresolved. As a separate full-horizon check at $\gamma=1/216$, it enumerates all $3\cdot2^6=192$ pure unilateral policies on the interior states with a clean/triggered flag and solves their discounted first-hit equations by rational elimination, comparing payoffs at all clean interior starts. This finite enumeration is a cross-check, not the justification for arbitrary history-dependent deviations or the whole discount interval.

For the winner-only extension it separately verifies the boundary ruin recurrence, the uniform absorption constants and transfer-probability lower bounds, every entry in both certificate tables, all harmonic identities (1), and all 54 Bellman action inequalities (three settings: no trigger, trigger clean, trigger fired; three states; three players; two targets). It also checks the exact one-time-deviation gains. The stopping/superharmonic argument, rather than a finite policy search, establishes the claims for arbitrary randomized and history-dependent deviations. All numerical checks use integers and `fractions.Fraction`; source-version reports are textual attributions, not claims verified by the checker.
