# Counterexamples to convergence of the MC-UCB Q-function to Q*

Source: Zixuan Dong, Che Wang, Keith Ross, *On the Convergence of Monte Carlo UCB for Random-Length Episodic MDPs*, arXiv:2209.02864v2.

## Question and result

**Question (unnumbered conjecture, §6, “Conclusion”, pp. 10–11).** Quoted with line/page breaks and extraction hyphenation removed:

> Earlier in Bertsekas & Tsitsiklis (1996) and Wang et al. (2022), it was shown that for some non-OPFF environments, the MCES algorithm does not converge. We conjecture that this is also the case for MC-UCB. Finding a counterexample remains an open question.

The abstract specifies the target:

> For such environments, it is an open question whether the Q-function in MC-UCB will converge to the optimal Q function; we conjecture that, unlike Q-learning, it does not converge for all MDPs.

**Result.** For every positive exploration constant, the finite non-OPFF MDP below, with fixed initial state `x`, zero initial estimates, initial policy `b` everywhere and common deterministic tie-breaking toward `b`, has Q(x,b)=0 rather than Q*(x,b)=1 after every episode almost surely, despite infinitely many updates of that pair; independent random tie-breaking also fails with the initialization and coefficient restrictions proved below, and a two-state OPFF reduction already contradicts the Q-convergence assertion of the source's Theorem 1.

**Source and exact scope.** The paper states an OPFF convergence theorem, whereas the OPFF counterexample below contradicts it under the fixed-start pseudocode. The supplied text is arXiv:2209.02864v2 (17 March 2025). We read all of it: §3 gives the negative precedent for **MCES**; §4 states and proves Theorem 1 and then claims its fixed-horizon consequence; §5 gives experiments; §6 leaves the conjecture open; supplementary §§A–B concern a bandit lemma, not a non-OPFF MDP resolution. No network or independent later-literature search was used.

We settle the literal existential failure of almost sure convergence of the **full Q table to Q*** for the permitted **fixed-start** MC-UCB. We do not establish oscillation (failure to converge to any limit), failure for uniform random initial states (UI_MC-UCB), failure with a unique optimal policy, or nonconvergence of state-value averages or nonoptimality of learned greedy policies caused essentially by non-OPFF cycles. These stronger readings remain unsettled here. In particular, no external literature-status claim is made for them.

## Algorithm conventions

Algorithms 1 (§2.1) and 2 (§4) generate an episode with a stored policy table, then update it in the backward sweep. Counts and UCB decisions are **not** recomputed after each forward transition. At a counted visit, the state and pair counts are incremented, the return is appended to Returns(s,a), and Q(s,a) becomes that list's mean. Empty lists have initial estimate zero. The updated policy maximizes

\[
I(s,a)=Q(s,a)+c\sqrt{\ln N(s)/N(s,a)},\qquad c>0,                 \tag{1}
\]

with bonus +infinity for an untried action, as in Appendix A. Here ln is the natural logarithm. Algorithm 1 prints C outside the square root, whereas the surrounding prose and Algorithm 2 put C inside: (1) covers both conventions by c=C and c=sqrt(C), respectively, for **every C>0**, including the Appendix A–B choice C=2 inside the root. The deterministic result also works for any fixed logarithm base greater than one, by rescaling c.

Algorithm 1 counts every visit. Algorithm 2 counts first visits to **pairs**, overrides an action greedily if that pair would form a loop, and uses a cap. Our main capped setting is M>=3 transitions (e.g. M=4, the number of states including the terminal state). We use zero-based transitions t=0,...,T-1, so the loop t<M allows M transitions. On reaching the cap while nonterminal, the backward sweep still runs with G initially zero and uses the rewards actually collected; this is the reading of lines 9–19 of Algorithm 2. Under this reading the argument also covers M=2. It does not identify this rule with stopping training permanently or discarding capped episodes; those interpretations are discussed separately below.

## Non-OPFF MDP and optimal values

Actions are `b,g`, every episode starts at `x`, and entry into `end` terminates with no additional reward. Rewards are deterministic.

| State | Action | Reward | Next state |
|---|---|---:|---|
| x | either | 0 | y |
| y | b | 0 | end |
| y | g | 1 | z |
| z | b | -1 | end |
| z | g | 0 | z or end, each with probability 1/2 |

The return is the undiscounted reward sum until termination. V*(s) is the supremum of its expected value, and Q*(s,a) fixes the first action but permits optimal continuation. All policies, even history-dependent ones, terminate almost surely: `x,y` occur at most once, and conditional on any history at `z`, the chance to stay there one more transition is at most 1/2. Multiplying conditional bounds gives survival for at least j further transitions at most 2^(-j), for every integer j>=0. This also gives finite expected length. For sequential uncapped training, let F_n be the event that the first n episodes finish. Conditional on their history, on F_n the next episode finishes with probability one. Thus P(F_n)=1 by induction and P(intersection over n of F_n)=1. All subsequent uncapped arguments are on this probability-one event.

At `z`, rewards are nonpositive and always taking `g` realizes zero, so V*(z)=0, Q*(z,b)=-1, Q*(z,g)=0. At `y`, Q*(y,b)=0 and Q*(y,g)=V*(y)=1. Either action at `x` gives zero reward and moves to `y`, hence

\[
Q^*(x,b)=Q^*(x,g)=V^*(x)=1.                                  \tag{2}
\]

Taking `g` everywhere is stationary and optimal from every state. From `x` it reaches `z`, which is revisited with probability 1/2 on its next transition. Thus the MDP is not OPFF (OPFF means no state is revisited under any optimal policy). The cycle is reachable under an optimal policy, not a nonterminating exploration trap.

## Synchronization and infinitely many erroneous updates

Initialize the policy to `b` at all states and use the same deterministic argmax tie rule, favoring `b`, at `x,y`. Other choices at `z`, including arbitrary loop overrides, will not affect the following argument.

**Invariant.** At the start of every episode, `x,y` prescribe the same action; their state counts agree; and for each action their pair counts, return lists, and Q estimates agree (including empty lists with estimate zero).

Initially this holds. Assume it holds before an episode. The first two states are `x,y`, each visited exactly once, regardless of the action at `x`. The prefix is not cut off when M>=2. No loop override acts there. The chosen actions have a common label a. If R is the return starting at `y`, the return at `x` is also R, because the reward at `x` is zero. There are exactly two cases:

* a=b: `y` terminates with reward zero, so R=0.
* a=g: `y` contributes 1. The suffix at `z` contributes zero unless `b` is taken, when it contributes -1 and terminates. Therefore R is 0 or 1, also with truncation and any loop override.

Both sweep rules append this same R once to each prefix pair and increment the corresponding counts once. Although `y` is updated first, its local operands in (1) are exactly those subsequently used at `x`. All indices, including infinite ones, agree action by action. The common tie rule therefore gives the same next prescription. This proves the invariant by induction for every finite training history, without assuming independent decisions.

Every sample at (x,b) is consequently zero. It is sampled in episode 1, so Q(x,b)=0 after every episode. To prove infinitely many such updates for **arbitrary c>0**, suppose instead that after some episode n_0 its count is permanently k>=1. After n>=n_0 episodes, N(x)=n and N(x,g)=n-k. Choose n>=n_0 large enough that

\[
n-k\ge4k,\qquad c^2\ln n>4k.
\]

Such n exists since c>0. In particular n-k>=4>0, so the `g` estimate is a defined sample mean and is at most 1. Put u=c sqrt(ln n/k)>2. The `b` index is u, while the `g` index is at most

\[
1+c\sqrt{\ln n/(n-k)}\le1+u/2<u.
\]

This forces `b` in episode n+1, a contradiction. Thus the error at this infinitely updated pair is always exactly 1. UCB explores `b` at `x` but never explores its optimal continuation `g` at `y` conditional on that upstream choice. This proves the asserted failure of convergence to Q*, not necessarily failure of convergence to some other table.

## Independent random tie-breaking

The deterministic proof above needs no arithmetic restriction on c. For the following extension take natural logarithms and **positive algebraic c** (hence it includes either coefficient convention with C=1 or C=2). At each state ties may now be broken independently and uniformly, or in fact by any random rule. Initialize `x,y` to `b` but **z to g**; this change is permitted by both algorithms.

We use the following no-tie fact. If n>=2, k,l>=1, k+l=n, and q>0 is rational, then

\[
c\sqrt{\ln n/k}\ne q+c\sqrt{\ln n/l}.                       \tag{3}
\]

If k=l the two sides differ by q. Otherwise equality would imply

\[
\ln n=\frac{q^2}{c^2(1/\sqrt{k}-1/\sqrt{l})^2},               \tag{4}
\]

an algebraic number. The standard Hermite–Lindemann theorem says that the exponential of a nonzero algebraic number is transcendental. Since exp(ln n)=n is algebraic and ln n is nonzero, ln n is transcendental, a contradiction. This is the only transcendence-theoretic input; we do not claim the checker proves this theorem. For nonalgebraic c no independent-random-tie conclusion is asserted here; the all-c deterministic result is unaffected.

Episode 1 has prefix `b,b`, return zero, and forces the untried `g` at both prefix states. In uncapped Algorithm 1, episode 2 has `g` throughout the `z` suffix because the stored policy there is still its initial `g`. It terminates almost surely, with prefix return 1. For Algorithm 2 with M>=3, let E be the event that the first `z,g` transition in episode 2 goes directly to `end`. It has probability 1/2, encounters no loop and yields return 1 before any nonterminal truncation. With M=2, episode 2 instead necessarily has prefix return 1 by truncation, so E can be the whole sample space.

After this positive-return episode, provided the prefix choices have remained synchronized, Q(b)=0 and Q(g)=q>0 at both states: q is rational, and its numerator cannot decrease when further returns in {0,1} are appended. Counts for both actions are positive. Equation (3) rules out all subsequent ties at these states. Their equal operands therefore force equal prescriptions regardless of independent tie coins, maintaining the invariant forever. The infinite-update argument still applies. Consequently Algorithm 1 fails to converge to Q* almost surely with this initialization, while Algorithm 2 fails with probability at least 1/2 for every M>=3 (and with probability one for M=2 under the specified sweep rule). Positive failure probability already disproves almost sure convergence. No claim is made for all initial policies of the non-OPFF example, or for arbitrary nonalgebraic coefficients with independent tie-breaking.

## Caps, discarded episodes, and stopping training

The principal result uses the pseudocode's backward sweep even after a cap. In particular M=2 counts no visits to `z`; nevertheless it fully executes `x,y`, so the claimed prefix error and infinite updates hold. It is not an example of exploration of every pair in the capped MDP.

For completeness, the **deterministic-tie** result also holds for a variant that discards a nonterminal capped episode without updating, provided M>=3 and training continues. Each attempted episode completes with conditional probability at least 1/2: the `b` prefix terminates after two transitions; the `g` prefix reaches `z` on transition two, where `b` terminates certainly and `g` terminates with probability 1/2 on transition three. No loop override has yet acted at `z`. The probability of r consecutive failed attempts, conditional on any past, is at most 2^(-r). Hence after any finite number of accepted episodes another is accepted almost surely, and by induction infinitely many are accepted almost surely. Discarded episodes do not alter the prefix data or prescriptions. Apply the invariant and the infinite-update proof with n counting **accepted** episodes, not attempts. This claim does not include M=2: there the first `g` episode is forever discarded and infinite `b` updates need not occur. If “terminate the algorithm” in the prose is read as stopping training permanently, there is no infinite training sequence to which our infinite-update assertion applies; we do not claim otherwise.

## Comparison with the source's Theorem 1: an OPFF counterexample

The state `z` supplies non-OPFF status, not the synchronization mechanism. Delete it entirely and replace `(y,g)` by reward 1 followed by `end`. Now there are just two nonterminal states, with transitions `x -> y -> end` for every policy, reward zero at `x`, and rewards 0,1 at `y` for `b,g`. Every episode has exactly two transitions. This MDP is deterministic, OPFF, and has horizon two; its optimal Q table is

\[
(Q^*(x,b),Q^*(x,g),Q^*(y,b),Q^*(y,g))=(1,1,0,1).
\]

With initial prefix policy `b,b` and common deterministic tie-breaking, the preceding invariant applies for **every c>0**, now with R=0 for `b` and R=1 for `g`. It proves Q(x,b)=0 forever and infinitely many updates. Both algorithms coincide here, with M>=2, no repeated pairs, no truncation and no override. Thus this is a direct counterexample to the **Q-convergence assertion**, not necessarily the V-convergence assertion, of §4 Theorem 1, which states:

> Suppose the MDP is OPFF. Then V_n(s) converges to V*(s) w.p.1, for all s in S; Q_n(s,a) converges to Q*(s,a) w.p.1, for all s in S and a in A.

(Mathematical notation normalized from the extracted text.) It also contradicts the fixed-horizon Q-convergence consequence in the paragraph following that proof, p. 9; this consequence is not separately numbered. Time-augmentation changes nothing in this example since `x` always occurs at time zero and `y` at time one. Fixed starts are explicitly allowed in §2.1 and both algorithms. The statement imposes neither unique optimal actions nor random starts. This contradiction cannot be avoided by appealing to the OPFF hypothesis, reachability, missed pair exploration, or a cap.

For algebraic c>0 and ln, the OPFF example is even independent of **all four** choices of initial prefix actions and of **any** subsequent tie rule. To see this, let f be the permutation of the two labels sending the initial action at `x` to the initial action at `y` (identity if they agree, swap if they differ). Couple lists under `(x,a) <-> (y,f(a))`. Episode 1 updates these matched pairs; the other pair at each state is untried, so episode 2 necessarily takes the other matched pair. Each pair has now been sampled once. At `y`, the means are exactly 0,1, and the corresponding means at `x` are 0,1 under f. Thereafter all matched operands agree and (3), with q=1, makes each maximizer unique, preserving this correspondence. All samples at `(x,f^(-1)(b))` are zero, although its optimal value is 1. Both labels are sampled infinitely often by the same bounded-mean UCB argument. Thus random initialization and independent random tie coins do not repair this OPFF example for the stated algebraic coefficients. This does not remove the restriction to a fixed **initial state**.

The precise gap in the paper's induction is on p. 6, immediately before (3): it asserts that the downstream returns selected by an upstream pair have optimal mean because the downstream state's overall average converges and the selected transition occurs infinitely often. An infinite adaptively selected subsequence need not have the same limiting average. Here the subsequence of visits to `y` following `(x,b)` consists entirely of action `b` returns, all zero. Both actions at `x` are truly optimal, so the invalid step already occurs in the proof's optimal-action case. Another displayed strict-gap assertion later in the source, for every action different from a chosen optimal action, also needs care when optimal actions tie; the earlier subsequence inference is already invalid without needing that later step.

## Exact verification and what is analytic

`check.py` uses only integers and fractions. It checks transition normalization, all stationary deterministic policies and optimal Q values in both MDPs, the optimal self-return probability 1/2, and survival strings through length eight. It enumerates capped traces for M=2,...,5 and their concatenations through three episodes for both visit rules, checks backward returns/counts/estimates and the invariant, and verifies the positive-return initialization and the cap/discard distinctions. It checks the OPFF correspondence for both label permutations, all four initial policies and both sweep rules. Additional finite OPFF runs select the actual UCB maximizer using certified rational bounds for ln and square roots, for c^2 in {1/4,1,2,4}; no floating-point comparison is used. Algebraic coefficient identities from the no-tie argument are checked exactly on small integer count pairs and rational means.

The all-c induction, the existence of arbitrarily large thresholds in the infinite-update argument, the probability-one and positive-probability statements, and the no-tie theorem (including Hermite–Lindemann) are analytic arguments above, not conclusions extrapolated from finite checks. The finite enumerations deliberately permit more suffix choices than the algorithms require, testing the pathwise invariant rather than assuming independence or approximating UCB ties.

## Independent verification and scope

The independent checker `indep_check.py` was written from the source definitions and agrees with the stated finite checks; its recorded output is `results/indep_check.txt`. The first checker output is `results/check.txt`. Neither finite computation replaces the general proof above.

The result is failure to converge to the optimal Q table, not necessarily failure to converge to any table. The further limitations on starts, caps, tie-breaking and learned policies are stated above.
