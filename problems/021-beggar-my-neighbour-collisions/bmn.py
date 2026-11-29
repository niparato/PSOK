"""Exhaustive Beggar-My-Neighbour dynamics for small (N, R)-settings: merges and loop entries.

Source: Andorno, Cernoia, Duiz, Michelangeli, "The Dynamical Landscape of Beggar-My-Neighbour",
arXiv:2602.23406, Section 13: "Construct explicit examples for the currently hypothetical
trajectory types depicted in Figure 15 and not detected (yet?), specifically: merging
trajectories that proceed to a finite termination (collisions), and loops accessible via a single
unique transient history (non-branching entry)."

Rules (Section 2): N cards, 4 copies of each special rank 1..R, the rest ordinary (0). Player A
gets the first N/2 cards, B the rest, A opens the first trick. Players alternate flipping their
top card; a special card of rank r makes its player the challenger and the other must play up to r
cards; a special card during the answer swaps the roles; r ordinary answers end the trick and the
challenger takes the pile, appended in play order under the challenger's deck, and opens the next
trick. A player who must play with an empty deck loses. Calibrated on the example (7.4)-(7.6).

State = start of a trick: (deck A, deck B, opener). F maps a state to the next one. For every
balanced deal the trajectory is followed until it terminates or repeats a state (loop). Reports:
  - merge points: reachable states with two different reachable predecessors (F(x) = F(y), x != y),
    and whether the common future terminates or loops;
  - initial deals with a reachable predecessor (possibly on their own cycle);
  - loops: entering deals, entry points, whether a deal starts on the loop, and loops reached by
    exactly one deal through a transient that no other deal shares (non-branching entry).

  python3 bmn.py <N> <R>
"""
import sys
from collections import defaultdict


def trick(a, b, opener):
    """Play one trick from decks a, b (lists, top first). Returns (a, b, winner) or None at the end."""
    decks = [list(a), list(b)]
    pile = []
    cur = opener
    pending = 0  # cards the current player still owes to a challenge (0 = free play)
    challenger = None
    while True:
        if not decks[cur]:
            return None  # cur must play and cannot: the match ends
        card = decks[cur].pop(0)
        pile.append(card)
        if card > 0:
            challenger = cur
            pending = card
            cur = 1 - cur
            continue
        if challenger is None:
            cur = 1 - cur
            continue
        pending -= 1
        if pending == 0:
            decks[challenger].extend(pile)
            return decks[0], decks[1], challenger
        # cur keeps answering the challenge


def multiset_perms(counts, n):
    """All sequences with counts[v] copies of value v (length n)."""
    seq = [0] * n

    def rec(i):
        if i == n:
            yield tuple(seq)
            return
        for v in range(len(counts)):
            if counts[v]:
                counts[v] -= 1
                seq[i] = v
                yield from rec(i + 1)
                counts[v] += 1

    yield from rec(0)


def key(a, b, p):
    return (bytes(a), bytes(b), p)


def self_test():
    # (7.4) and (7.5) with a legal (16,2) middle block give the same output (7.6).
    mid = [1, 1, 2, 2, 2, 0, 0, 0]
    out1 = trick([1, 0, 0] + mid + [0, 2], [0, 1, 0], 0)
    out2 = trick([0, 1, 0, 0] + mid, [2, 0, 1, 0], 0)
    want = ([0, 0] + mid + [0, 2, 1, 0], [1, 0], 0)
    assert out1 == want and out2 == want, (out1, out2)


def main():
    self_test()
    N, R = int(sys.argv[1]), int(sys.argv[2])
    counts = [N - 4 * R] + [4] * R
    preds = defaultdict(set)  # state -> set of predecessor states (None for an initial deal)
    succ = {}  # state -> next state or "END"
    initial = []
    for deal in multiset_perms(counts, N):
        s = key(deal[: N // 2], deal[N // 2:], 0)
        initial.append(s)
        preds[s].add(None)
        seen = set()
        while s not in seen:
            seen.add(s)
            if s in succ:
                t = succ[s]
                if t == "END":
                    break
                preds[t].add(s)
                s = t
                continue
            out = trick(list(s[0]), list(s[1]), s[2])
            if out is None or not out[0] or not out[1]:
                succ[s] = "END"
                break
            t = key(*out)
            succ[s] = t
            preds[t].add(s)
            s = t
    # outcome of every state: terminates or the loop it falls into
    outcome = {}

    def resolve(s):
        path = []
        while s not in outcome:
            if s in path:
                cyc = path[path.index(s):]
                tag = ("loop", min(cyc), len(cyc))
                for x in cyc:
                    outcome[x] = tag
                break
            path.append(s)
            t = succ[s]
            if t == "END":
                outcome[s] = ("end",)
                break
            s = t
        for x in reversed(path):
            if x not in outcome:
                outcome[x] = outcome[succ[x]]
        return outcome[path[0]] if path else outcome[s]

    for s in initial:
        resolve(s)
    init_set = set(initial)
    merges = [(s, ps) for s, ps in preds.items() if len([p for p in ps if p is not None]) >= 2]
    merges_end = [m for m in merges if outcome[m[0]][0] == "end"]
    with_predecessor = [s for s in initial if any(p is not None for p in preds[s])]
    print(f"({N},{R}): {len(initial)} deals, {len(succ)} reachable states, "
          f"{len(merges)} merge points ({len(merges_end)} with a terminating future), "
          f"{len(with_predecessor)} deals with a reachable predecessor")
    # Shortest collision: two deals whose trajectories meet at a non-initial state and then end.
    first = {}  # state -> (steps from its first deal, that deal)
    for d in initial:
        for i, x in enumerate(trajectory(d, succ)):
            if x not in first or i < first[x][0]:
                first[x] = (i, d)
    best = None
    for s, ps in merges_end:
        if s in init_set:
            continue
        real = sorted((first[p][0], first[p][1]) for p in ps if p is not None)
        (i1, d1), (i2, d2) = real[0], real[1]
        total = i1 + i2 + len(trajectory(s, succ))
        if best is None or total < best[0]:
            best = (total, d1, d2, s)
    if best:
        _, d1, d2, s = best
        print("  shortest collision (two balanced deals, trajectories until the end):")
        for d in (d1, d2):
            print("   ", " -> ".join(fmt(x) for x in trajectory(d, succ)), "-> END")
        print("    common state", fmt(s))
    loops = defaultdict(list)
    for s in initial:
        o = outcome[s]
        if o[0] == "loop":
            loops[o[1]].append(s)
    print(f"  loops reached: {len(loops)}")
    for cyc, deals in sorted(loops.items(), key=lambda kv: len(kv[1])):
        cyc_states = {x for x, o in outcome.items() if o[0] == "loop" and o[1] == cyc and succ.get(x) != "END"
                      and outcome[x] == ("loop", cyc, o[2]) and x in loop_members(cyc, succ)}
        on_loop = [s for s in deals if s in cyc_states]
        entering = [s for s in deals if s not in cyc_states]
        # transient states of the entering deals (outside the loop)
        trans = set()
        for s in entering:
            x = s
            while x not in cyc_states:
                trans.add(x)
                x = succ[x]
        branching = any(len([p for p in preds[x] if p is not None and p not in cyc_states]) >= 2 for x in trans | cyc_states)
        entries = {x for x in cyc_states if any(p is not None and p not in cyc_states for p in preds[x])}
        print(f"  loop {len(cyc_states)} tricks: {len(deals)} deals ({len(on_loop)} start on it), "
              f"{len(entries)} entry points, branching {branching}")
        if len(deals) == 1 and len(entering) == 1 and not branching:
            print("    non-branching entry: deal", fmt(entering[0]))
        if len(deals) >= 2 and len(entering) == len(deals) and not branching and len(entries) == len(deals):
            print(f"    separate entries at {len(entries)} distinct points, no merging before the loop:")
            for s in entering:
                path = trajectory(s, succ)
                k = next(i for i, x in enumerate(path) if x in cyc_states)
                print(f"      deal {fmt(s)} enters after {k} tricks at {fmt(path[k])}")


def trajectory(s, succ):
    """States from s until the match ends or a state repeats."""
    path, seen = [], set()
    while s != "END" and s not in seen:
        seen.add(s)
        path.append(s)
        s = succ[s]
    return path


_members = {}


def loop_members(cyc, succ):
    if cyc not in _members:
        out = {cyc}
        x = succ[cyc]
        while x != cyc:
            out.add(x)
            x = succ[x]
        _members[cyc] = out
    return _members[cyc]


def fmt(s):
    sym = lambda v: "C" if v == 0 else str(v)
    return "[" + "".join(map(sym, s[0])) + "]/[" + "".join(map(sym, s[1])) + "]" + ("A" if s[2] == 0 else "B")


if __name__ == "__main__":
    main()
