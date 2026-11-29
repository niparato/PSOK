"""Independent check of the two (12,1) examples, written separately from bmn.py.

The trick is played with deques and an explicit "who owes how many cards" counter; states are
strings like "1CC1CC/C1CC1C/A". Checks:
  1. the paper's example (7.4)-(7.6) (two different inputs, same output);
  2. Table 5's three (12,1) decks never terminate;
  3. collision: the deals 1CCC11/CCCC1C and CCCC11/C1CC1C reach the same state from different
     predecessors, and the match then ends;
  4. non-branching entry: the deal 1CC1CC/C1CC1C enters a 2-trick loop after one trick, and no
     other of the 495 balanced (12,1) deals ever visits the loop or that deal's first state.

  python3 verify_bmn.py
"""
import itertools
from collections import deque


def play_trick(state):
    """state 'deckA/deckB/X' -> next state string, or 'END'."""
    a, b, lead = state.split("/")
    hands = {"A": deque(a), "B": deque(b)}
    other = {"A": "B", "B": "A"}
    pile = []
    turn, owed, boss = lead, None, None  # owed: cards the current player must still answer
    while True:
        if not hands[turn]:
            return "END"
        c = hands[turn].popleft()
        pile.append(c)
        if c != "C":  # special card: its player becomes the challenger
            boss, owed, turn = turn, int(c), other[turn]
        elif boss is None:
            turn = other[turn]
        else:
            owed -= 1
            if owed == 0:
                hands[boss].extend(pile)
                if not hands["A"] or not hands["B"]:
                    return "END"
                return "".join(hands["A"]) + "/" + "".join(hands["B"]) + "/" + boss


def run(state, limit=100000):
    """Full list of states before END or the first repetition, plus the stopping state."""
    seen, path = set(), []
    while state != "END" and state not in seen and len(path) < limit:
        seen.add(state)
        path.append(state)
        state = play_trick(state)
    if state != "END" and state not in seen:
        raise RuntimeError("trick limit reached")
    return path, state


def main():
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    mid = "11222CCC"
    o1, o2 = play_trick("1CC" + mid + "C2/C1C/A"), play_trick("C1CC" + mid + "/2C1C/A")
    assert o1 == o2 == "CC" + mid + "C21C/1C/A"
    print("(7.4), (7.5) ->", o1, o2, "equal and as (7.6):", o1 == o2 == "CC" + mid + "C21C/1C/A")

    cycles = []
    for a, b, pre in [("CCC11C", "1CC1CC", 1), ("11CC1C", "CCCC1C", 0), ("C1CC1C", "CCC11C", 0)]:
        path, last = run(f"{a}/{b}/A")
        assert last in path and path.index(last) == pre and len(path) == pre + 16
        cycles.append(set(path[pre:]))
        print(f"Table 5 {a}/{b}: terminates {last == 'END'}, repeats {last} after {len(path)} tricks")

    assert cycles[0] == cycles[1] == cycles[2]
    path, last = run("C" * 14 + "1C/C1CCCCCC1CCCCC1C/A")
    sizes = [len(s.split("/")[0]) for s in path]
    assert sizes == [16, 13, 6] and last == "END"
    print("Table 5 (32,1):", sizes, "-> END")

    p1, e1 = run("1CCC11/CCCC1C/A")
    p2, e2 = run("CCCC11/C1CC1C/A")
    common = [s for s in p1 if s in p2]
    s = common[0]
    i1, i2 = p1.index(s), p2.index(s)
    assert (i1, i2) == (1, 2) and p1[i1-1] != p2[i2-1] and e1 == e2 == "END"
    print("collision:", " -> ".join(p1), "| END" if e1 == "END" else e1)
    print("          ", " -> ".join(p2), "| END" if e2 == "END" else e2)
    print(f"  first common state {s}, predecessors {p1[i1 - 1]} and {p2[i2 - 1]} differ:",
          p1[i1 - 1] != p2[i2 - 1], "| both end:", e1 == e2 == "END")

    # The standard (52,4) game: a collision found by bmn52.py, re-checked here.
    d1 = "4C1CC1CCCCC42CC33C21C4CCCC/CCCCCCC3CC2C3CCC2CCCCCC41C/A"
    d2 = "4CC4C1CC1CCCCC42CC33C21C4C/1CCCCCCCCC3CC2C3CCC2CCCCCC/A"
    for d in (d1, d2):
        a, b, _ = d.split("/")
        counts = sorted((ch, (a + b).count(ch)) for ch in set(a + b))
        assert len(a) == len(b) == 26 and counts == [(c, 4) for c in "1234"] + [("C", 36)]
        print(f"(52,4) deal {d}: sizes {len(a)}/{len(b)}, counts {counts}")
    q1, f1 = run(d1)
    q2, f2 = run(d2)
    common = [s for s in q1 if s in q2]
    s = common[0]
    i1, i2 = q1.index(s), q2.index(s)
    assert s == "C1CC1CCCCC42CC33C21C4CCCC4CCCC/CCC3CC2C3CCC2CCCCCC41C/A"
    assert (i1, i2) == (1, 2) and q1[i1-1] != q2[i2-1] and q1[i1:] == q2[i2:]
    assert (len(q1), len(q2)) == (25, 26) and f1 == f2 == "END"
    print(f"  first common state after tricks {i1} and {i2}: {s}")
    print(f"  predecessors differ: {q1[i1 - 1] != q2[i2 - 1]}; d1 ends after {len(q1)} tricks: {f1 == 'END'};"
          f" d2 ends after {len(q2)} tricks: {f2 == 'END'}; same tail: {q1[i1:] == q2[i2:]}")

    deal = "1CC1CC/C1CC1C/A"
    path, rep = run(deal)
    loop = path[path.index(rep):]
    transient = path[: path.index(rep)]
    print(f"loop entry: {' -> '.join(path)} -> {rep}; loop length {len(loop)}, transient {transient}")
    assert transient == [deal] and loop == ["CC1CC1C/1CC1C/A", "1CC1C/CC1CC1C/B"]
    hits = []
    for ones in itertools.combinations(range(12), 4):
        cards = ["1" if i in ones else "C" for i in range(12)]
        d = "".join(cards[:6]) + "/" + "".join(cards[6:]) + "/A"
        if d == deal:
            continue
        p, _ = run(d)
        if any(x in loop or x in transient for x in p):
            hits.append(d)
    assert not hits, hits
    print(f"other deals touching the loop or its transient: {len(hits)}")


if __name__ == "__main__":
    main()
