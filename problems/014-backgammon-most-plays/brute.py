"""Brute-force check of the flow count: play out every sequence of four 1-pip moves (hitting the
opponent blots on the way) and count the distinct resulting positions, for random positions
with opponent blots and points; compare with the number of flows (points blocked by the
opponent forbid the flow onto them).

  python3 brute.py [trials]
"""
import random
import sys


def plays(own, opp):
    """own[p], opp[p] for p = 1..24 (opp >= 2 blocks). Distinct positions after 1-1, no bar, no bear-off."""
    seen = {}  # resulting position -> number of moves played

    def rec(own, opp, used):
        moved = False
        if used < 4:
            for p in range(2, 25):
                if own[p] and opp[p - 1] < 2:
                    o, q = own[:], opp[:]
                    o[p] -= 1
                    o[p - 1] += 1
                    q[p - 1] = 0  # a blot there is hit (it goes to the bar)
                    rec(o, q, used + 1)
                    moved = True
        if not moved:
            seen[(tuple(own), tuple(opp))] = used

    rec(own, opp, 0)
    most = max(seen.values())  # the rules require playing as many of the four 1s as possible
    return sum(1 for u in seen.values() if u == most), most


def flows(own, opp, total):
    states = {(0, 0): 1}
    for p in range(24, 1, -1):
        nxt = {}
        for (fin, used), c in states.items():
            top = 0 if opp[p - 1] >= 2 else min(total - used, own[p] + fin)
            for f in range(top + 1):
                nxt[(f, used + f)] = nxt.get((f, used + f), 0) + c
        states = nxt
    return sum(c for (_, used), c in states.items() if used == total)


def main():
    trials = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    rng = random.Random(1)
    bad = short = 0
    for _ in range(trials):
        own, opp = [0] * 25, [0] * 25
        own[rng.randint(11, 24)] = 1  # rules out any bear-off during four ones
        for _ in range(rng.randint(3, 14)):
            own[rng.randint(2, 24)] += 1
        free = [p for p in range(1, 25) if own[p] == 0]
        left = 15
        for p in rng.sample(free, rng.randint(0, len(free))):
            if not left:
                break
            opp[p] = min(left, rng.choice([1, 1, 2]))
            left -= opp[p]
        n, most = plays(own, opp)
        short += most < 4
        bad += n != flows(own, opp, most)
    print(f"{trials} random positions with opponent blots and points ({short} where fewer than four"
          f" 1s can be played): mismatches {bad}")
    if bad:
        sys.exit("flow counts disagree")


if __name__ == "__main__":
    main()
