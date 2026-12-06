# A counterexample at the second horizon

Source: Natalia Cardona-Tobón, Anja Sturm and Jan M. Swart, “A min-max random game on a graph that is not a tree”, arXiv:2409.02660v1.

**Question (unnumbered conjecture immediately after Proposition 1, §1.1, “Main results”).** In the paper's words, with the mathematical typesetting restored:

> We conjecture that similarly $P^{\mathrm{ab}}_n(p) \le P^{\mathrm{aB}}_n(p)$ and $P^{\mathrm{ab}}_n(p) \ge P^{\mathrm{Ab}}_n(p)$, but we have not been able to prove this.

The quantifiers are “for all $p\in[0,1]$ and $n\ge1$,” as stated in §1.4, “Discussion and open problems.” The critical-value conjecture (1.34) is a separate question. To check the status within the paper, I traced the comparisons through §2.2: Proposition 1 compares $\mathrm{Ab}$ and $\mathrm{aB}$ with $\mathrm{AB}$, not with $\mathrm{ab}$. I also checked the subsequent proof sections through the closing summary and proofs in §2.8; they do not establish the quoted conjecture, and there is no appendix after them.

**Result.** The conjecture is false: $P^{\mathrm{ab}}_2(p)>P^{\mathrm{aB}}_2(p)$ for $0<p<1/597$, in particular for $p=1/1000$.

## Proof

Alice moves first, and she and Bob alternate until each has made $n$ binary moves. Write the moves as bits. A terminal label has one coordinate per player: the player's word in an uppercase position ($\mathrm A$ or $\mathrm B$), or the total number of ones in a lowercase position ($\mathrm a$ or $\mathrm b$). At fixed length this count specifies the counts of both moves. Mark each distinct terminal label independently with probability $p$. Bob wins a play if its label is marked; $P_n$ with the corresponding superscript is the probability that, given the markings, Bob can ensure a win against every choice of Alice. Equivalently the indicators at terminal labels propagate backwards by OR at Bob nodes and AND at Alice nodes: at a Bob node one winning continuation suffices, whereas at an Alice node Bob must win whichever child she chooses. This induction also gives a strategy depending only on the current state, by choosing a winning child whenever one exists.

For $n=1$, words and counts are in bijection, so the games coincide in law. Now fix $n=2$ and compare $\mathrm{ab}$ and $\mathrm{aB}$. Arrange their terminal labels in three rows indexed by Alice's final count $i\in\{0,1,2\}$. If a row is empty of marks, Alice can play a word of that count regardless of Bob, so Bob cannot force a win. Hence at least three marks are necessary. With exactly three, there must be a unique mark in each row; denote its Bob coordinate by $c_i$. We count which triples give a Bob win.

* **Counts for Bob ($\mathrm{ab}$).** If Alice starts with $a\in\{0,1\}$, her final row can be $a$ or $a+1$. Bob must then choose his first bit $b\in\{0,1\}$ before knowing which row she will pick. He can reach either $b$ or $b+1$ on his second move. Thus he can answer this opening if and only if $c_a,c_{a+1}$ belong to the same one of $\{0,1\},\{1,2\}$. This is equivalent to $|c_a-c_{a+1}|\le1$ for counts in $\{0,1,2\}$. Both openings must admit an answer, and if they do, Bob chooses the corresponding $b$ and then plays the bit needed in the actual row. For $c_1=0,1,2$ respectively, each of $c_0,c_2$ has $2,3,2$ choices respectively, with no constraint between them. There are $2^2+3^2+2^2=17$ winning triples among the nine labels.
* **Words for Bob ($\mathrm{aB}$).** To answer opening $a$, Bob needs the first bits of words $c_a$ and $c_{a+1}$ to agree; this is necessary since he moves before Alice picks the final row, and sufficient since he moves again afterwards. For both openings to work, all three words must have the same first bit. Either common bit works and the three second bits are free, so there are $2\cdot 2^3=16$ winning triples among the twelve labels.

Put $q=1-p$. In $\mathrm{ab}$ the exact-three configurations counted above are disjoint, each of probability $p^3 q^6$ by independence. Thus $P^{\mathrm{ab}}_2(p)\ge17p^3 q^6$. In $\mathrm{aB}$ the corresponding probability is $16p^3q^9\le16p^3$. Any other Bob win in that game requires at least four marks. A union bound over the $\binom{12}{4}=495$ four-element subsets gives probability at most $495p^4$ for this last event, since each specified four labels are all marked with probability $p^4$. Finally $q^6\ge1-6p$ by a union bound for any mark among six independent labels. Consequently, throughout $[0,1]$,

$$
P^{\mathrm{ab}}_2(p)-P^{\mathrm{aB}}_2(p)
\ \ge\ p^3\big[17(1-6p)-16-495p\big]
\ =\ p^3(1-597p).
$$

This is strictly positive on the claimed open interval. At $p=1/1000$ it is at least $403/10^{12}$. One failure of the first inequality disproves the conjunction; no failure of the second inequality is asserted.

**Exact check.** `check.py` enumerates all terminal markings at $n=1,2$ for the three games in the conjecture and evaluates the root by backward induction on moves. It checks the label and winning-triple counts (including the middle-row breakdown), the elementary numerical constants in the bounds, and the exact probabilities and bounds at the specified counterexample. The interval conclusion uses the displayed union bounds, not sampling at values of $p$.

## Independent verification and scope

The independent checker `indep_check.py` was written from the source definitions and agrees with the stated finite checks; its recorded output is `results/indep_check.txt`. The first checker output is `results/check.txt`. Neither finite computation replaces the general proof above.

The first inequality is false. The second inequality by itself and the separate critical-value conjecture remain open here.
