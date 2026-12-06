# Optimal MPC terminal values encode a vertex order

Source: Reinforcement Learning with Multi-Step Lookahead Information Via Adaptive Batching, arXiv:2601.10418v2.

**Question.** Nadav Merlis, *Reinforcement Learning with Multi-Step Lookahead Information Via Adaptive Batching*, §5, “Conclusions and Future Work,” p. 10 (unnumbered conjecture):

> Alternatively, after showing the failure of backwards-induced MPC schemes, it would be interesting to study whether there are tractable global approaches for computing better values. We conjecture that calculating the optimal values is NP-hard, since they may depend delicately on the entire structure of the environment.

**Result.** Computing a terminal-value table maximizing expected MPC return from a fixed start is NP-hard even for lookahead 2, horizon 3, two actions, and explicitly listed finite rational laws.

### Model and scope of the question

In §2 the environment is a finite episodic tabular MDP: at time \(h\) in state \(s\), action \(a\) earns \(R_h(s,a)\in[0,1]\) and takes the agent to a successor with law \(P_h(\cdot\mid s,a)\). Realizations are independent between timesteps; different state-action pairs at one timestep can be correlated. A convenient explicit input is a probability list of deterministic reward/successor arrays for each timestep. A sampled entry for a given time, state and action is the same wherever that triple occurs in the episode. For depth \(\ell\), put \(d=\min(\ell,H-h+1)\). The lookahead (eq. (1)) shows the realized trajectories of length \(d\) from the current state under all deterministic time-and-state policies, including the state reached after the last action, but not its next reward.

The MPC rule in Appendix I.2, eq. (37), maximizes **realized reward sum over these trajectories plus \(V_{h+d}\) of the endpoint**, executes just the first action, and replans at the next time using the extended observation. The post-episode value is zero (in the construction all trajectories end at the same terminal state anyway). The objective for choosing the table \(V\) is the expectation of the actual sum of rewards, not of the maximized planning score. Entries can depend on the entire known environment. We use ordinary exact computation on rational input; a computed table has explicit, comparable entries (in particular, rational entries suffice on the hard instances). No tie convention is needed for the result: it holds for any choice among maximizing plans based on available information.

**Source check.** The supplied paper identifies itself as v2. I checked its MPC and hardness passages, the later section and appendix headings, and in particular the complexity analysis (Appendix F, for AL-UCB) and the full MPC claim and its examples (I.2–I.3). Sections 3–4 work with adaptive batching, not global MPC table optimization. Claim 2.2 (formal Claim I.1, not 3.2) gives a performance separation, not a complexity lower bound. More precisely than the gloss in `problem.md`, its formal Assumption 2 restricts values of *semi-terminal* states (all actions lead to the zero-reward absorbing state) to a function of time and the joint local reward law. The separation does not restrict the tables in the conjecture. The paper attributes hardness of unrestricted lookahead planning to [19], distinct from the approximation work [20]; neither the citation as used here nor the appendices settle the quoted conjecture.

### Reduction

Use the classical NP-complete **Feedback Arc Set** decision problem: for a finite loopless digraph \(D=(U,E)\) and integer \(k\), can at most \(k\) arcs be deleted to leave no directed cycle? Write \(n=|U|, m=|E|\); take \(m\ge1\) (the empty case is trivial), so \(n\ge2\). For a total order of the vertices, call \((u,v)\) forward if \(u\) precedes \(v\). Let \(F\) be the largest forward count. Deleting the nonforward arcs leaves only arcs advancing strictly in the order, hence no cycle. Conversely, any acyclic remainder admits an order with all its arcs forward: repeatedly remove and list a vertex of indegree zero; if none existed in a nonempty remainder, repeatedly following an incoming arc would revisit a vertex and give a cycle. Thus the minimum deletion count is \(m-F\).

Set \(\epsilon=1/(2n)\). Use a fixed start \(s\), distinct branch states \(g_e,b_e\) for each arc, a state for each vertex, and a common absorbing state \(z\). There are two actions, 0 and 1, throughout. The three timestep arrays are as follows:

1. Draw a uniform arc \(e=(u,v)\). At \(s\), action 0 gives reward 0 and goes to \(g_e\); action 1 gives \(\epsilon\) and goes to \(b_e\). The **same** draw supplies both successors.
2. At \(g_e\) the two actions go respectively to \(u,v\); at \(b_e\) both go to \(v\). These transitions are deterministic for every arc, with reward zero.
3. Draw a uniform vertex \(J\) independently of the arc. At each vertex \(w\) both actions give \(\mathbf 1_{w=J}\) and go to \(z\).

Every unspecified entry gives zero and goes to \(z\), including at \(z\). Thus the only correlations used are within a timestep, and the rewards are allowed since \(0<\epsilon\le1/4\). The state count is \(S=n+2m+2\); the three lists contain respectively \(m,1,n\) arrays with \(2S\) reward/successor pairs each. The probabilities are \(1/m,1,1/n\) respectively. All lists and rational numbers can be written in polynomial time. In particular, the reduction does not hide a counting problem in the input encoding of a law.

### What a table can implement

Write \(x_w=V_3(w)\). Conditional on \(e=(u,v)\), the initial depth-two observation includes the two branch states and their vertex destinations, not \(J\). Applying (37), the best scores among plans beginning with actions 0 and 1 respectively are
\[
  Q_g=\max(x_u,x_v),\qquad Q_b=\epsilon+x_v.
\]
Indeed these list all possible endpoints for each first action and the only nonzero prefix reward is the payment for action 1. If \(x_u-x_v>\epsilon\) then \(g_e\) is selected; if it is less, \(b_e\) is selected; at equality either may be selected. In particular, selecting \(g_e\) **always** implies \(x_u>x_v\), even at a plan tie.

Now the agent replans. At step 2 the lookahead reaches the common terminal state and shows step 3's rewards. At \(g_e\) the actual remaining reward is one if \(J\in\{u,v\}\), zero otherwise: (37) picks a maximizing endpoint and its reward is collected regardless of the last action. At \(b_e\) it is one if \(J=v\), zero otherwise. Because \(u\ne v\) and \(J\) is uniform independently of the first observation and decision, the respective conditional **total** returns in expectation are
\[
 G=2/n,\qquad B=\epsilon+1/n=3/(2n),\qquad G-B=1/(2n)>0.
\]
The advantage of \(g_e\) is the option to choose between two vertices *after* seeing their rewards. Its initial plan need not use the vertex eventually chosen.

Let \(p_e\) be the probability of selecting \(g_e\) given \(e\) (allowing randomized ties). Uniformity of the arc gives the exact expected return
\[
 R(V)=B+\frac{1}{2nm}\sum_{e\in E}p_e.
\]
Sort the vertices by decreasing \(x_w\), breaking equalities arbitrarily. Every arc with \(p_e>0\) is forward by the strict implication above. Since \(0\le p_e\le1\), the sum is bounded by the forward count of **this** order, hence by \(F\).

Conversely, given any order \(w_1,\ldots,w_n\), take \(x_{w_i}=(n-i)/n\) and all other entries zero. For a forward arc the difference is at least \(1/n>\epsilon\); for a nonforward arc it is at most \(-1/n<\epsilon\). Thus the first action selects \(g_e\) exactly on the forward arcs, with no first-action tie. This realizes the order's count as \(\sum_e p_e\), with all table entries in \([0,1]\).

Taking a maximizing order proves that the optimum is **attained** and equals \(B+F/(2nm)\). In particular, deciding if the optimum is at least \(B+(m-k)/(2nm)\) decides Feedback Arc Set. Crucially, even an algorithm that returns *only a maximizing table* would suffice: for any such output, \(F=\sum_e p_e\le\text{forward count of the sorted output}\le F\). Sort its vertex entries and count the nonforward arcs; the answer is yes exactly when this count is at most \(k\). These operations are polynomial on an explicit table and do not require evaluating its policy. This proves the claimed search hardness, not merely hardness of evaluating a given controller.

### Finite checks

`check.py` enumerates the nonempty simple loopless digraphs on two and three labeled vertices. It simulates (37) by enumerating action paths, executing the first action and replanning on each arc/vertex realization. It checks the input sizes and reward ranges, both branch scores and returns, the return identity, the sorted-order bound and its attainment by rank tables. It includes exact score ties and tests both extremal first-action tie choices. It checks the optimal return and the decision thresholds against direct arc deletion and cycle testing. These are small-instance checks; the inequalities and reduction for arbitrary input size are proved above.
