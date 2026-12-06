# Blotfest: the last die rules out 14 and 15

**Source.** Timothy Chow, *Blotfest puzzle*, BGOnline Forums, 29 August 2009, unnumbered closing Remark, https://bkgm.com/rgb/rgb.cgi?view+1493.

**Question (Timothy Chow, “Blotfest puzzle,” unnumbered “For extra credit” in the closing Remark).** From `paper.txt`, page 1, with line wrapping removed:

> Alice was playing backgammon. She was not on the bar. She rolled the dice and discovered that, no matter how she played the roll, she would end up with 13 blots. What was the position and the roll?
>
> Remark: I used the word "the" but actually the solution is not unique. For extra credit: Can 13 be increased to 14 or even 15? I don't think so, but I don't have a proof.

`problem.md` gives the same extra-credit question. The source is a forum archive entry, not a numbered conjecture. Reading from the Remark to the end of `paper.txt` finds Richard Munitz's diagrams for 13, then the archive index and navigation, not a solution for 14 or 15; there are no later sections or appendices.

**Result.** No position with Alice off the bar and no roll forces exactly 14 blots or forces exactly 15 blots, even without requiring the starting position to be reachable.

## Rules and reduction

Use standard backgammon: 15 checkers per side; on each of the 24 points at most one side is present. A blot is a checker alone on a point. Use indices 0 through 23 for Alice's points 1 through 24, so her home board has indices 0 through 5. Write `a[i]` for her count at `i`, and `B` for the points with at least two opposing checkers. Thus `|B| <= floor(15/2) = 7`. For a die `d` from 1 through 6, a checker at `i` can go to `j=i-d` if `j>=0` and `j` is not in `B`. A lone opposing checker there is hit (sent to its bar). If all Alice's on-board checkers are home, she can also bear off from `i` when `j=-1`, or when `j<-1` and `i` is her highest occupied index. A borne-off checker never moves again. There is no bar entry to consider: Alice starts with none on the bar and cannot hit her own checkers. In particular `B` is **constant during her turn**, and `(a,B)` suffices to compute every move, regardless of opposing blots, bar or bearoff. Allowing every disjoint `B` of size at most 7 only enlarges the search.

For unequal dice use one of each in either order; for doubles use four copies. One must use the maximum possible number of dice, and if only one of two unequal dice can be used one must prefer the larger. Equivalently among sequences maximize the pair (number used, sum used) lexicographically: when the lengths tie, sums differ only in the one-unequal-die case. A pass has length zero.

Fix a proposed target `n` in `{14,15}`. In a final board with `n` blots there are exactly `n` checkers on points: any additional on-board non-blots would require at least two more checkers, exceeding 15. So every on-board checker is single. No play reaching that board bears off during the turn: from the first bearoff onwards all remaining checkers would stay in the six home points, giving at most six blots. Thus throughout such a play `sum(a)=n`, including the case where Alice had already borne one off in an earlier turn.

A pass cannot force the target. On a board with `n` singles, for any die `d`, at most `d` of their sources have negative destination and at most `|B|` have a destination in `B` (translation is injective). Since `d+|B| <= 6+7 = 13 < n`, at least one move exists. This uses no assumption that a legal move must preserve the singles.

## Last-step filter

Suppose all legal plays force `n`. Choose one such play of positive maximum length `L` and call its last die `d`. Immediately before that die, **every** possible `d`-move must yield `n` singles: substituting the move retains the length and pip sum, and there can be no further extension since `L` was maximum. In particular the following two types exhaust that pre-last board. In both, `S` denotes the set of singly occupied points; say `S` is *independent for d* when it contains no two indices differing by `d`.

* **Singles only.** `|S|=n`, and `S` is independent for `d`: otherwise moving between the two points is possible and leaves a stack. Here `B` can be any set disjoint from `S` with size at most 7.
* **One double at `x`.** Reversing the last non-bearing move from an all-single board can make only a double, not a larger stack or a second one. Here `|S|=n-2`. The chosen move must split the double, so `x>=d`, and `x` and `x-d` are distinct from `S` and outside `B`. No single can have an on-board move with `d`, since the double would remain. Thus `M = {i-d : i in S, i>=d}` must be contained in `B`. In particular `S` is independent for `d`. Discard `|M|>7`; forbid `M` at `x` and `x-d`; take `B=M` plus any subset of the points outside `M`, `S`, `{x,x-d}` of size at most `7-|M|`.

These conditions need only be necessary. They permit a small exact enumeration instead of searching all initial boards.

## Finite calculation

Here are the sets and recursions for the calculation in `check.py`. Counts below are of distinct `(a,B)` pairs. For each `n,d`, generate the two cases above (`seeds`), discarding states with no `d`-move. To enumerate independent sets of required size `t`, start with the empty set and lower bound `h=0`. If `t=0`, output the set; otherwise take each `i` from `h` through `24-t` with `i-d` not yet selected, insert it and recurse with `h=i+1,t=t-1`. This lists each independent set once in increasing order; a larger next `i` would leave too few points. In the double case try every `x` from `d` through 23. The block choices in each case are just combinations without replacement. This gives the following last-step sets `T`:

| `n` \\ last die `d` | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| 14 | 0 | 0 | 0 | 0 | 3104 | 0 |
| 15 | 0 | 0 | 0 | 0 | 0 | 0 |

For clarity, the rest of the exhaustive test is specified below. `moves(a,B,f)` tries each occupied point once with die `f` by the rules above. For a set `U`, `pred(U,e)` takes each `(a,B)` in `U` and each occupied `i` with `i+e<=23` and `i+e` outside `B`, and transfers one checker from `i` back to `i+e`, keeping `B`. Take the union of all the resulting states. This includes every possible predecessor by a non-bearing `e`-move: reversing a move that hit an opposing blot also leaves `B` unchanged.

```
for each n, last die d, and companion die e = 1,...,6:
    dice = [d,d,d,d] if e=d else [e,d]
    U = T[n,d]
    for k = 1,...,len(dice):
        if k > 1:
            U = pred(U,e)
            if e=d:
                discard from U any state admitting a path of k d-moves
                ending with a blot count different from n
        for each (a,B) in U:
            test whether the roll has maximum length k and
            every play of optimal (length,sum) ends with n blots
```

**Why this covers the starting board.** Trace the chosen optimal play backwards. Its suffix of length one starts in `T`. If unequal dice were both used, the sole preceding move used `e`; if the roll was a double, every preceding move used `e=d`. If only one die was used there is no predecessor step. Since the play had no bearoff, at each length `k<=L` the start of its suffix is in the indicated union of predecessors, inductively. The double-only discard cannot remove that state: a bad path of exactly `k` identical steps substituted after the same prefix would make a bad play of length `L`, also optimal. Shorter paths do not justify discarding a state. Thus at `k=L` the forward test must succeed for any forcing position.

**How the two forward tests are computed.** For the discard test (`bad_path`), at depth zero return whether the blot count differs from `n`; otherwise take the logical OR over children for one `d` (false for no children). For the optimal-play test (`outcomes`, `forced`), branch over each distinct remaining die and each legal source, removing one copy of that die. When no extension exists, record length, sum, and the number of entries of `a` equal to one. These are exactly the unextendible sequences by recursion on dice remaining; a sequence admitting extension cannot be optimal. Keep the greatest rank seen and AND the blot-count tests among leaves of that rank, resetting on a greater rank. Fail immediately if any path uses more than `k` dice, or if a path using the entire roll is bad (it has greatest possible rank). At the end require both the requested length and the blot test. This explicitly handles different orders, partial use of doubles and the larger-die rule.

The finite calculation returns **no successful forward test**. It uses just the set enumeration and integer recursions above; `py -3.12 check.py` verifies the table and the empty result, and as a positive control checks the legal plays in Munitz's first 5-5 diagram for 13. Combined with the pass case this excludes both increases asked for, on static boards and hence also on reachable ones.
