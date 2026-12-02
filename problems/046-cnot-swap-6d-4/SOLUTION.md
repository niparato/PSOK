# The minimum CNOT count for a remote transposition

**Question (Lizzio Bosco et al., arXiv:2610.37045v1, unnumbered conjecture, Section 3, “Discovery of local primitives”, p. 7, after Theorem 3.1).**

> This evidence leads us to conjecture that the bound is tight, although a general proof of optimality remains open.

**Result.** On every coupling graph, the minimum number of CNOTs implementing one transposition at graph distance \(d>1\) and fixing all other wires is \(6d-4\).

The location left uncertain in `problem.md` is Section 3, not Section 6. Theorem 3.1 is the upper bound. I checked the rest of `paper.txt`: Section 4 searches decompositions *into transpositions*; Section 5 discusses permutation costs relative to that model; Section 6 describes the single-transposition bound as “at most”. The text ends with back matter and references, not an appendix proving a lower bound. The lower bound below is computer-assisted. Its finite tests are independent of both the distance and the number of wires.

## Model, construction and initial counterexample search

Work over the two-element field. The wires are vertices of a finite undirected graph. The current column of wire values is \(M w\) on input \(w\); initially \(M=I\). A CNOT with control \(c\) and target \(t\) is legal if they are adjacent; it left-multiplies by \(E=I+e_t e_c^T\), adding row \(c\) to row \(t\). Here \(e_i\) is a unit column. All inputs, including those on intermediate wires, are arbitrary. The required final matrix \(P\) exchanges the two unit rows at the endpoints \(a,b\) and otherwise agrees with \(I\). This basis-state test suffices since there are no phases. Components away from the endpoints can be discarded: removing their gates preserves the endpoint component's matrix and does not increase cost.

For the upper bound, number a shortest path from 0 to \(d\). At \(d=2\) use `01 10 12 01 21 10 12 01`, in time order, control first. On input \((u,v,w)\) the successive new target values are \(u+v,v,u+v+w,u,v+w,w,u,v\), giving \((w,v,u)\). For \(d>2\), surround the construction on \(1,\ldots,d\) by `01 10 01` on each side. This latter word is the adjacent swap (new targets \(u+v,v,u\)), so conjugation exchanges exactly \(0,d\). The length is \(8+6(d-2)=6d-4\), and no off-path wire is touched.

The previous result settled distances two through four on arbitrary graphs. The smallest remaining case has distance five and six vertices: any geodesic occupies all six, and any chord would shorten it. We first searched this path for a shorter circuit. At each wire record its two endpoint-column bits of \(M\) and of \(M^{-T}=(M^{-1})^T\). The latter matrix updates by \(E^T\) because \(E^{-1}=E\). Breadth-first search backward from the projected goal to radius 25 gives projected start distance 25. Recursively try both directions of every path edge from the identity, with budget 25; retain a successor if its projected distance is at most the remaining budget. Check the actual row masks against \(P\) and memoize by full matrix and remaining budget. Reversibility makes the pruning necessary for any successful completion. There was no counterexample. This search motivates the use of the four bits but is not an assumption about larger graphs.

## A deficit on a bounded list of cuts

Give vertex \(v\) the layer index \(\min(d,\operatorname{dist}(a,v))\). Each edge changes the index by at most one, and the endpoints have indices 0 and \(d\). There are \(d\) cuts between successive layers. Write \(k_h\) for the number of gates crossing cut \(h\), counting both directions. Each gate contributes to at most one count. Thus a strict improvement gives
\[
 \sum_{h=1}^d (6-k_h)\ \ge\ 6d-(6d-5)=5.
\]
Discard the cuts with \(k_h\ge6\); this cannot decrease the sum. Take the remaining cuts in spatial order and stop as soon as the sum reaches or exceeds five. Each increment is positive, so at most five cuts are selected. They split the system into contiguous **blocks**; the two end blocks contain \(a,b\) respectively. Every gate not crossing a selected cut acts inside one block. We will exclude every such list of crossing counts, even with *unlimited* internal gates in these blocks. There is no need to enumerate their sizes or distances between selected cuts.

## Filtering cut words by two primal and two dual bits

At each wire let \(x\) be its row of \(M\) restricted to columns \(a,b\), and \(z\) its row of \(M^{-T}\) on the same columns. Call \((x,z)\) its color. At a crossing event, the control's \(x\) and the target's \(z\) are unchanged: the former adds to the target's low row, the latter to the control's high row. Label the event by \((o,x,z)\) consisting of its direction (0 rightward, 1 leftward) and these two *sent* rows. The label stays the same if the step is undone. The labels in chronological order on one cut form its word.

Use this summary of all slots (wires) in a block:
\[
 (U,V,Q)=\left(\operatorname{span}\{x_i\},\ \operatorname{span}\{z_i\},\ \sum_i z_i^T x_i\right).
\]
An internal gate is invisible: row operations preserve each span; if \(X,Z\) have rows \(x_i,z_i\), then \(Z^T X\) is unchanged by \((X,Z)\mapsto(LX,L^{-T}Z)\) for invertible \(L\). The empty summary has both spans zero and matrix zero. Define `put(R,(x,z))` to adjoin a slot to summary \(R\): adjoin the rows to the respective spans and add \(z^Tx\) to the matrix. Starting at the empty summary, close under `put` with all sixteen colors. This finite closure contains every possible summary by induction on the number of slots.

For a given label at a block, enumerate **all** splits of its summary as `put(R,c)` by scanning the closure and colors. On the source side require the low row of \(c\) to equal the sent \(x\), add the sent \(z\) to its high row, and put the changed color back with \(R\). On the target side require its high row to equal \(z\), add \(x\) to its low row and put it back. These rules include the actual gate, taking \(R\) from all unchosen slots. They may give spurious transitions because we forget slot identities and dimensions. Retain unchanged summaries as well: such a crossing still costs one. The rules reverse with the same label and residual \(R\).

For a **single cut**, combine everything to its left into one block and everything to its right into another. Initially their summaries are those of single colors \(((1,0),(1,0))\) and \(((0,1),(0,1))\); additional zero slots do not matter. Finally the two summaries are exchanged. To compute \(T_k\), the allowed words of length \(k\), start with the empty word at the initial pair, and for every step append every label and transition on both blocks. Accept at the final pair only. The checker splits this recurrence after \(\lfloor k/2\rfloor\) steps, joining forward prefixes to reversed backward prefixes at equal pairs. It obtains:

| \(k\) | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| \(|T_k|\) | 0 | 0 | 0 | 2 | 80 | 2548 |

For **two consecutive selected cuts**, the block between them starts and ends at the empty summary: it contains neither endpoint. Say words \(l,r\) are compatible if some interleaving of them (in their own orders) moves this middle summary from empty to empty. Use the one-block split rule, with the block on the right of the left cut and on the left of the right cut. For sets of words define \(I(L,R)=\{r\in R:\exists l\in L\text{ compatible with }r\}\). Actual neighboring words must pass this test, since all other gates are internal or outside. We need only necessity, not an assertion that independently chosen interleavings are jointly realizable.

Here is the finite pattern computation. From an empty list and deficit zero, try appending \(k=3,4,5\). For the first cut keep \(W=T_k\); thereafter keep \(W=I(W_{\rm old},T_k)\). Discard empty sets. Increase the deficit by \(6-k\), recording the pattern and stopping that branch when the deficit is at least five. This covers the stopping rule above by induction. For each recorded pattern, filter its word sets from left to right by the same image recurrence, then from right to left by compatibility with the retained right words. The latter image can be computed by exchanging left with right and flipping each direction bit (not reversing time). The entire output is below. The final column comes from the separate matrix test in the next section.

| crossing counts in order | numbers of retained words, by cut | matrix test |
|:---|:---|:---|
| 5,3,5 | 2,2,2 | UNSAT |
| 4,5,5,5 | 2,8,8,2 | UNSAT |
| 5,4,5,5 | 2,10,20,2 | UNSAT |
| 5,5,4,5 | 2,20,10,2 | UNSAT |
| 5,5,5,4 | 2,8,8,2 | UNSAT |
| 5,5,5,5,5 | 14,84,60,84,14 | UNSAT |

To reproduce an image, start with two empty prefixes and the empty middle summary. Extend either prefix by one valid next letter and take all corresponding middle transitions. At half the combined word length stop; do the complementary number of steps from the other end on reversed words. Join on equal middle summary and matching prefix/suffix of **each** word (an integer bit set indexes possible left words for each right prefix and summary). This enumerates exactly the interleavings in the definition, by splitting them at that step. `layers.py` implements these recurrences. For the integer encoding, each two-bit row is the coefficient of \(a\) plus twice that of \(b\); a slot is \(x+4z\) and a letter is \(x+4z+16o\) in this notation. A span is the four-bit membership mask on row values. The two rows of the outer product occupy the low and high bit pairs of its matrix mask.

## A width-independent matrix test on the surviving lists

It does not suffice to test endpoint labels alone: the other input data must not leak across blocks. We derive Boolean constraints on just the crossing events, using the actual circuit as a putative witness. Number the blocks from 0 to \(q\) for \(q\) selected cuts. For event \(i\) write \(s_i,t_i\) for its source and target blocks, and \(x_i,z_i\) for its two sent rows. They are determined by the chosen words. Choose a total chronological order \(\prec\) on events extending each word's order.

**Remove internal gates by a change of coordinates.** At any prefix write the actual matrix as \(L N\), with \(L\) invertible block diagonal, initially \(L=N=I\). An internal gate updates only \(L\). A crossing \(I+e_t e_c^T\) updates only \(N\), by left multiplication by
\[
 I+v_i u_i,\qquad v_i=L^{-1}e_t,\qquad u_i=e_c^T L .
\]
Here \(v_i\) is supported on \(t_i\) and the covector \(u_i\) on \(s_i\). They pair to zero, so the inverse-transpose update on the dual is \(I+u_i^T v_i^T\). The measured low row \(x_i\) is exactly \(u_i N\) on the endpoint columns just before the event; the high row \(z_i\) is \(v_i^T N^{-T}\) on those columns since \((L N)^{-T}=L^{-T}N^{-T}\). Thus the labels did not change in these coordinates. At the end we necessarily have
\[
 N_f=L_f^{-1}P,\qquad N_f^{-T}=L_f^T P.
\]
In particular, for each of the two matrices the endpoint columns are supported in the respective opposite blocks. Also \(N_f\) has zero block from input \(h\) to output \(g\) whenever \(h\ne g\) and \(\{h,g\}\ne\{0,q\}\): this holds of \(P\), and left multiplication by a block-diagonal matrix preserves it.

**Message equations.** Introduce bits \(A_{ik}=u_i v_k\), necessarily zero unless \(s_i=t_k\). Split \(A=B+C\), where \(B_{ik}=A_{ik}\) if \(k\prec i\) and zero otherwise, and \(C_{ik}=A_{ik}\) if \(i\prec k\) and zero otherwise. The diagonal is zero. For an input column \(w\), let \(m_i\) be the scalar sent by \(u_i\) just before event \(i\). Each event \(k\) adds \(v_k m_k\) to the data. Evaluating \(u_i\) before \(i\) and at the end gives
\[
 m_i=u_i w+\sum_k B_{ik}m_k,\qquad u_i N_f w=m_i+\sum_k C_{ik}m_k.\tag{1}
\]
Similarly for a dual input \(w\), if \(n_i\) is the scalar sent by \(v_i^T\), each event adds \(u_k^T n_k\). Hence
\[
 n_i=v_i^T w+\sum_k C_{ki}n_k,\qquad v_i^T N_f^{-T}w=n_i+\sum_k B_{ki}n_k.\tag{2}
\]
These identities use characteristic two, and the event's own contribution to these evaluations is zero. Neither formula assumes any independence of the sent messages.

Use the following three tests, all with the *same* bits \(A\) and order:

1. For each \(w=e_a,e_b\) in turn, set \(m_i\) to its bit of \(x_i\). Enforce the first equality of (1) with \(u_i w=0\) whenever \(s_i\) is not the initial block of \(w\). Enforce the second with left side zero whenever \(s_i\) is not the final (opposite) block of that column. In the omitted cases impose no equality.
2. Do the same in (2) with \(n_i\) the bit of \(z_i\), using \(t_i\) for the support tests. These are necessary conditions on the labels, both forward and backward.
3. For **every** event \(j\), use the input probe \(w=v_j\) in (1). Introduce a fresh scalar \(m_i\) for every \(i\) in this probe. Enforce the first equality with \(u_i w=A_{ij}\) for all \(i\). If \(s_i\ne t_j\) and \(\{s_i,t_j\}\ne\{0,q\}\), enforce \(m_i+\sum_k C_{ik}m_k=0\) by the zero-block property of \(N_f\). This probes restoration of data other than just the two named bits. It works even though the vectors \(v_j\) need not be unit columns: *every* vector supported in the input block obeys the zero-block property.

This is a relaxation: for example, it is not necessary to require the bits \(A_{ij}\) to factor in prescribed block dimensions. The crucial direction is that a legal circuit supplies values satisfying **all** these tests, by the derivation above.

**Exact Boolean check.** `full.py` encodes these finite constraints as follows. Take a tag per retained word with a clause requiring at least one tag per cut. Each selected tag implies its event direction and four label bits. For each unordered pair of events use complementary ordering literals for the two directions, fixed on same-cut pairs. Forbid both directed cycles on every triple; these clauses express transitivity of the strict tournament order. Force \(A_{ij}=0\) for non-matching blocks (including the diagonal); form \(B,C\) by AND with the respective ordering literals. Form the sums in (1),(2) by XOR and the products by AND. In tests conditional on block membership, add the condition's negation to the equality clauses. Concretely, \(c=a\land b\) has clauses \((\neg a,\neg b,c),(a,\neg c),(b,\neg c)\); \(c=a\oplus b\) forbids the four inconsistent truth triples. Constants and complementary literals may be simplified. Thus the formulas depend only on the table's finite lists, not the original graph.

The last column of the table is computed by generating a refutation for each formula with Glucose through `python-sat`. The checker also verifies clause implications independently: ignore deletions; for each added clause, assume all its literals false and propagate unit clauses to a conflict before accepting it. A unit step is forced in every satisfying assignment, so a conflict under the assumptions proves the clause. A conflict without assumptions in the accumulated clauses proves unsatisfiability of the input. `verify_rup` requires such a contradiction; merely failing to find a satisfying assignment is not accepted.

A strict improvement would give a selected list. The summary recurrence forces its pattern into the table, and the circuit's own coordinates give a satisfying witness for its matrix test. Every row instead gives a contradiction. This proves the lower bound \(6d-4\); the path word attains it. No induction from small verified distances or assumption of a path-shaped optimal circuit is needed.

**Reproduction.** Run `py -3.12 check.py`. Besides the six-wire counterexample search, it retains the prior distance-two-through-four searches (projected balls and path products), checks the upper-bound words in those examples and at distance five, computes the cut-word counts and patterns, tests the matrix encoding on legal circuits both with and without merged layers, and checks all six Boolean refutations. The two tables, with the rules above and the executable finite checks, are the computational part of the general proof.
