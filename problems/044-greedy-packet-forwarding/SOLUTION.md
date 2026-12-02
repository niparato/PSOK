Source: arXiv:2603.06039v2, Section 5, Open Problem.

# Greedy has no constant competitive ratio on the line

**Question.** Section 5, “Open Problem” (unnumbered), of *Forwarding Packets Greedily on the Line* states:

> We conjecture that Greedy has a constant competitive ratio, possibly 2, for online packet routing even when packet lengths are unbounded.

This is the question in the supplied v2 of `paper.txt`; the “possibly even 2” formulation in `problem.md` occurs in Section 1, not Section 3. Section 3 proves its upper bound (Theorem 8) for lengths 1 and 2. Section 4 gives a lower bound for online algorithms; Section 5 states the conjecture and is followed by the references, with no later resolution in the paper.

**Result.** The conjecture is false: for each positive integer $n$, Greedy's asymptotic competitive ratio on a line with $n(n+1)/2$ forwarding routers is at least $(n+1)/2$, for every rule for breaking ties.

The construction uses batches that cross two successive groups of routers, and competing one-hop batches. Offline, while a crossing batch moves right, each source to its left is free to serve its one-hop packets. In Greedy, the previous group's crossing traffic occupies *every* source in the current group until the last one-hop batch there is released. The sources then all send their one-hop batches in parallel: a whole batch interval elapses without starting **any** crossing traffic for the next group. Adding one source per group makes this pattern repeat with a longer delay.

## Slots and priorities

Number the routers from $0$ to $K$, the last being only a receiver. A packet released at integer time $r$ at $s$ must traverse the edges with left endpoints $s,\ldots,d-1$, where $d>s$ and $\ell=d-s$. At each integer slot, each router may send at most one available packet one hop right; a release is available immediately, a transmission arrives one slot later, and storage is unbounded. Completion time $C$ is arrival time at $d$. Write $G$ for Greedy's maximum $C-r$ and $T$ for the minimum such maximum over offline schedules. Greedy sends whenever possible, maximizing $t-r+d-y$ at router $y$ in slot $t$. Thus it minimizes the fixed key $r-d$ among available packets. To be $c$-competitive it must satisfy $G\le cT+b$ for some constant $b$ on all inputs.

We describe slots at router $y$ by the **row** $q=t-y$. If a packet is sent there in row $q$, it arrives at $y+1$ in time to be sent in the same row at that router. There is still one physical slot per hop. A packet with release row $a=r-s$ has key $r-d=a-\ell$. If its last transmission is in row $q$, its flow time is
\[
(q+d)-r=q-a+\ell.
\]
All intervals of rows below are half-open intervals of integers.

## Input

Put $b_i=i(i-1)/2$ for $i\ge1$ and $K=b_{n+1}$. Choose any integer batch size $h>K$. Group $i$, for $1\le i\le n$, consists of the $i$ consecutive sources $b_i\le x<b_{i+1}$; these groups partition the forwarding routers. At each such $x$ release two batches:

| batch | copies | source | release row $a$ | destination |
|---|---:|---:|---:|---:|
| $Y_x$ | $h$ | $x$ | $xh$ | $x+1$ |
| $X_x$ | $h$ | $x$ | $xh+K$ | $\min(K,b_{i+2})$ |

Actual release time is $a+x$. An $X_x$ goes to the end of the following group, or just to router $K$ if $i=n$. In particular all lengths are in $[1,K]$. At source $x$ the key of $Y_x$ is $xh-1$, while the key of $X_x$ is in $[xh,xh+K-1]$ (inclusive). As $h>K$, even the latter key is strictly smaller than $(x+1)h-1$. Hence the strict priority order on batches is $Y_0,X_0,Y_1,X_1,\ldots$, and it does not change at subsequent routers.

## Offline certificate

For each $X_x$, start one copy per row in $[xh+K,(x+1)h+K)$ and send that copy on every edge of its route in its starting row. For $Y_x$, use edge $x$ (the edge out of $x$) in $[(x+1)h+K,(x+2)h+K)$. These slots respect release and travel times. The $X$ intervals for different sources are disjoint. The only $X$ interval that could coincide with the $Y_x$ interval belongs to $X_{x+1}$, if it exists, and that route starts strictly to the right of $x$. Distinct $Y$ batches use distinct edges. This proves feasibility without assuming the schedule is optimal. Its largest flow for $X_x$ is $h-1+\ell\le h-1+K$; for every $Y_x$ it is $2h+K$, including the last hop. Thus $T\le 2h+K$.

## Exact Greedy trace

At any router, all packets that have arrived from the left and need further service have strictly higher priority than the local releases. At most one such packet arrives per slot. By induction on the slot, starting with no through packet queued, Greedy sends that arrival immediately if there is one, leaving no through packet queued for the next slot. Thus every copy of $X_x$ traverses its entire path in the row in which it starts. This fact holds even if there are arbitrarily many local packets waiting.

We claim that at each source $x$ of group $i$ the starting rows are exactly
\[
\begin{array}{ll}
Y_x: & [(b_{i+1}-1)h,\ b_{i+1}h),\\
X_x: & [(x+i)h,\ (x+i+1)h).
\end{array}
\]
Prove this from left to right, assuming the claim for all earlier sources. Only $X$ packets from group $i-1$ or from earlier sources in group $i$ can require service at $x$ after starting elsewhere: one-hop packets do not transit, and groups before $i-1$ have destinations at most $b_i$. Every $X$ packet from group $i-1$ does need to cross $x$. By the induction hypothesis and immediate forwarding, these batches occupy consecutive row intervals of size $h$ there starting at $(b_{i-1}+i-1)h=b_i h$ if $i>1$. There are $i-1$ of them, so their union is
\[
[b_i h,\ (b_{i+1}-1)h).
\]
For $i=1$ this interval is empty, as required. In exactly the same way the earlier sources $b_i,\ldots,x-1$ of the current group occupy
\[
[b_{i+1}h,\ (x+i)h),
\]
since $b_i+i=b_{i+1}$; this interval is empty when $x=b_i$. These are all the rows taken by through traffic, including at $x=0$ where both intervals are empty.

There is no local release before $b_i h$. By row $(b_{i+1}-1)h$, the whole batch $Y_x$ is available, since $x\le b_{i+1}-1$. It could not have been served earlier because of the first through interval. It has priority over $X_x$, so it takes exactly the $h$ rows between the two through intervals. The entire batch $X_x$ is available by $b_{i+1}h$, since $xh+K<(x+1)h\le b_{i+1}h$. After the second through interval, $X_x$ therefore gets the next $h$ rows. This proves both formulas, also establishing the base of the induction. Only equal copies within one batch can tie, so no choice among ties affects the trace.

The maximum flow in $Y_x$ is $(b_{i+1}-x)h\le ih$, and in $X_x$ it is $(i+1)h-K+\ell-1$. For $i<n$ the latter is at most $nh-1$. In group $n$ the maximum length is $n$, attained at $b_n$, and the corresponding maximum flow exceeds $nh$ because $h>K$. We conclude that
\[
 G=(n+1)h-K+n-1,\qquad T\le 2h+K.
\]
For example $n=4,h=40$ gives $G=193$ and a schedule of cost $90$. A finite ratio alone is not the disproof: for each fixed $n$ and each $1\le c<(n+1)/2$,
\[
G-cT\ \ge\ (n+1-2c)h-(1+c)K+n-1\ \longrightarrow\ +\infty
\]
as the integer $h$ grows. (For $n=1$ the claimed lower bound is just $1$.) Thus no additive constant works for such $c$, even on this fixed line. Taking $n$ arbitrarily large rules out every constant competitive ratio. This does not contradict either the paper's result for lengths at most two or the previous upper bound depending on the number of destinations: in this family both permitted length and number of destinations grow with $n$.

## Exact checks

Before constructing the family, the follow-up search tested five-packet multisets on four forwarding routers, with release times in $\{0,1,2\}$, all four destinations represented and at least one length greater than two. `check.py` enumerates all 24,948 such inputs, maximizing over Greedy ties and minimizing the feasible offline flow bound by searching simultaneous physical sends, including offline idles. The maximum observed ratio is 1. The script retains the earlier small searches and two-destination schedule tests as regressions.

For the new family the script checks all $1\le n\le12$ at both $h=K+1$ and $h=4K$. It expands every proposed offline hop into physical slots, checks releases, travel and edge capacity, and computes the cost. A separate ordinary-time priority-queue simulation uses releases and next-slot arrivals (not the predicted trace) to choose Greedy's sends. It checks every hop against its claimed batch interval and checks the resulting maximum flow. These tests do not infer unboundedness from finite data; that conclusion follows from the trace and the fixed-$n$ limit above.
