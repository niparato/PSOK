# The coefficient of the rare-roll term in Chutes & Ladders

**Source.** Vincent Ciarcia and Erik Insko, *Limit Cases and Strategy in Chutes and Ladders*, arXiv:2603.06695v1, §3.5, https://arxiv.org/abs/2603.06695.

**Question.** Ciarcia and Insko, *Limit Cases and Strategy in Chutes & Ladders*, arXiv:2603.06695v1, §3.5, **“Open Question”** (pp. 18–19, no separate question number), ask:

> This begs the question, is it possible to approximate the value of $c$ better than we did in section 3.3 and 3.4 such that $\sigma$ is not involved in the approximation?

**Result.** Yes: counting the destinations of single exceptional rolls and solving for the time cost of each loop gives the exact coefficients $c_4=13819/26815$ and $c_5=77/16$, without using $\sigma$.

### What is being approximated?

Rolls are independent. For $d=\delta\in\{4,5\}$ let $q=1/x$, with $0<q<1$: face $d$ has probability $p=1-q$ and each other face has probability $q/5$ (§§3.3–3.4). Call a non-$d$ roll exceptional. The mean waiting time for one is $x$. The paper's $\psi$ is the number of rolls to win from 0 if every roll is $d$; $\sigma(x)$ is the **actual** expected number of rolls from 0. The approximating function in §3.5 is

$$E_d(x)=p^\psi\psi+(1-p^\psi)c_d x.$$

We seek the coefficient giving the correct **limit**, not equality at finite $x$. Since $(1-p^\psi)x=\sum_{k=0}^{\psi-1}p^k\to\psi$, this coefficient is unique if the limit exists. Section 3.5 fits it using a supplied limiting duration; that is the input we must avoid. After the question I checked §4 (the optional coin changes the game), the references, and §5 (the simulation, matrix and classification code listings through the end). The full matrix there evaluates a fixed die, but no later section determines the limiting coefficients from the board. Unlike the description in `problem.md`, $E_d(x)$ is not the definition of the true mean, and the reported limiting duration for $d=5$ does not follow from the game rules, as shown below.

### Board counts

Use the one-player game of §§1–2. Start at 0, absorb at 100, stay at the old square on an overshoot. Otherwise move to the landing square and immediately take its chute or ladder if present, in the same turn. Explicitly, the nonidentity landing-square map (Fig. 1; §5 Listing 1, `board`) is

```
 1:38   4:14   9:31  16:6   21:42  28:84  36:44  48:26  49:11  51:67
56:53  62:19  64:60  71:91  80:100 87:24  93:73  95:75  98:78
```

Write $F_r(s)$ for the resulting square from $s$ on face $r$, and $D=F_d$. Only squares not on the left of this map can start a turn. Iterating $D$ either wins (label $W$, including 100 itself) or repeats a square, in which case the label is the resulting cycle. These are the paper's win path and loop basins: a chute loop repeats via a chute, a finale loop repeats by overshooting, and an on-ramp feeds a loop without being on it. We use **end-of-turn** squares, so e.g. a chute entrance traversed during a turn is not an extra cycle phase. Write $S$ for the list of pre-roll squares on the all-$d$ path from 0 up to the win, not for the entire basin $W$.

The following are integer counts $n_{Gj}$. For a row $G$ (list $S$ or the squares of a cycle), count the pairs $(s,r)$ with $s\in G$, $r\ne d$, for which $F_r(s)$ has label $j$. The row total is $5|G|$.

* $d=4$: $|S|=31$. In column order after $W$, the cycles are $A=(60)$, $B=(73,77,81,85,89)$, $C=(78,82,86,90,94)$, $D'=(97)$, $E=(99)$.

|$G$|$W$|$A$|$B$|$C$|$D'$|$E$|
|---|---:|---:|---:|---:|---:|---:|
|$S$|113|3|23|12|3|1|
|$A$|2|0|2|1|0|0|
|$B$|15|0|0|10|0|0|
|$C$|19|0|4|0|1|1|
|$D'$|1|0|0|1|2|1|
|$E$|1|0|0|0|0|4|

* $d=5$: $|S|=16$. Now $A=(6,11)$, $B=(73,78,83,88)$, $C=(96)$, $D'=(97)$, $E=(99)$.

|$G$|$W$|$A$|$B$|$C$|$D'$|$E$|
|---|---:|---:|---:|---:|---:|---:|
|$S$|3|51|8|9|0|9|
|$A$|2|6|0|0|0|2|
|$B$|4|3|0|4|1|8|
|$C$|1|0|1|1|1|1|
|$D'$|1|0|1|0|2|1|
|$E$|1|0|0|0|0|4|

Here is a finite enumeration to reproduce both tables, including the exhaustiveness of the cycle lists:

```
for each turn-start square u, and also u = 100:
    L = empty list; s = u
    while s != 100 and s not in L:
        append s to L; s = F_d(s)
    label[u] = W if s == 100 else the set in L from s to the end
    if u == 0: take S = L (in both cases s == 100)
for G in [S] followed by each distinct cycle:
    initialize its row to zero
    for s in G, for r in {1,...,6} except d:
        increment column label[F_r(s)]
```

### Why these counts suffice

Let $m_q(s)$ be the true mean remaining duration and $h_q(s)=q m_q(s)$; both vanish at 100. The means are finite for $0<q<1$: on a winning deterministic orbit just follow it; on any other orbit follow it to a cycle phase with an exceptional roll into $W$ (every cycle row has a positive $W$ entry), take that roll and follow the winning orbit. At most 100 rolls are needed to first reach a specified accessible cycle phase, since no nonterminal square need repeat; at most 100 are needed on the winning orbit. Thus from any square the probability of winning within 201 rolls is at least $a=\min(p,q/5)^{201}>0$. By conditioning in blocks, the probability of still playing after $201k$ rolls is at most $(1-a)^k$, bounding the mean by $201/a$.

Write $A_s h=\frac15\sum_{r\ne d}h(F_r(s))$. First-step conditioning gives the exact linear equations

$$h_q(s)-p h_q(Ds)-q A_s h_q=q\qquad(s\ne100).\tag{1}$$

Simply setting $q=0$ here loses the cost of the loops. Instead, for each cycle $G$, replace one of its rows by the **sum of its rows divided by $q|G|$**. This is equivalent for $q>0$ since the omitted equation can be recovered. Because $D$ permutes $G$, the new row is

$$\frac1{|G|}\sum_{s\in G}\big(h_q(s)-A_s h_q\big)=1.\tag{2}$$

In particular the modified system has coefficients continuous at zero. At $q=0$ its unchanged rows equate each square's value to its deterministic successor's. On a cycle, even with one equality missing, the remaining edges connect all phases (for a singleton no equality is needed). Hence the limiting system has just one unknown value $H_G$ per cycle, inherited by its on-ramp, and value $H_W=0$ on every winning orbit by the terminal condition. Equation (2) becomes

$$H_G=1+\sum_{j\ne W}\frac{n_{Gj}}{5|G|}H_j.\tag{3}$$

This reduction also proves nonsingularity: for the homogeneous system, omit the 1 in (3). In both tables $n_{GW}/(5|G|)\ge1/5$ for every cycle. The largest absolute cycle value $M$ must then satisfy $M\le(4/5)M$, so every cycle value and hence every square value is zero. The modified square system at zero therefore has nonzero determinant. By the determinant formula for a linear system its solutions at positive $q$ converge to its solution at zero. In particular $h_q(s)\to H_{\mathrm{label}(s)}$ **also on on-ramps**: no assumption forbidding successive exceptional rolls has been made.

For the starting path write $s_k=D^k(0)$, $0\le k<\psi=|S|$. Unroll (1) divided by $q$ along that path, using $m_q(100)=0$:

$$m_q(0)=\sum_{k=0}^{\psi-1}p^k\big(1+A_{s_k}h_q\big).$$

The first term in parentheses pays for the roll, the second for the continuation if it is exceptional; ordinary continuations give the successive summands. Taking the limit in this *finite* sum gives $\psi+\sum_{j\ne W} n_{Sj}H_j/5$. Comparing with the limit of $E_d(x)$ shows that the requested coefficient is the board average

$$\boxed{\displaystyle c_d=\sum_{j\ne W}\frac{n_{Sj}}{5\psi}H_j.}\tag{4}$$

Thus the weights that multiply the loop costs are the exceptional destinations **from the starting path**, not the proportion of time spent in loops in a repeatedly restarted game.

### Evaluation

For $d=4$ the vector in column order solving (3) is $(343/173,285/173,280/173,670/173,5)$, as is verified by multiplying each row of (3) by its row total and substituting the first table. Uniqueness was proved above. Equation (4) gives

$$c_4=\frac{3(343)+23(285)+12(280)+3(670)+5(173)}{5\cdot31\cdot173}=\frac{13819}{26815}.$$

For $d=5$ exactly one fifth of each cycle row goes to $W$, so the constant vector with all entries 5 satisfies (3), since $1+(4/5)5=5$. The second table gives

$$c_5=\frac{(51+8+9+0+9)5}{5\cdot16}=\frac{77}{16}.$$

Both give zero limiting coefficient error, whereas the paper's respective approximations $(12394/39209)(12394/6401)$ and $(77/93)5$ differ from (4). As **outputs**, not inputs, the limiting mean durations $\psi(1+c_d)$ are $40634/865$ (rounds to 46.98) and $93$. In particular the paper's reported estimate 82.37 for the latter limit is inconsistent with its board.

**Exact checks.** `check.py` compares the board's face-by-face transitions with the paper's Listing 2 matrix, traces every deterministic orbit for both dice, checks the two starting lengths, cycle lists and every cell and row total above by exhaustive enumeration, and checks the escape-probability bound. It solves (3) over the rationals and checks the vectors, (4), the comparisons and the limiting durations. As a separate sanity check it solves the full one-roll mean equations at $q=10^{-6}$ in each case and verifies absolute distance less than $1/100$ from the stated limit. That finite-bias test is not used to infer either limit.
