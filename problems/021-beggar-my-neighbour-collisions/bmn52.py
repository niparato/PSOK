"""Collisions in the standard (52,4) Beggar-My-Neighbour by backward reconstruction.

For a random balanced deal d1 and each state s_k on its trajectory, enumerate predecessors x of
s_k other than s_{k-1} (un-play the last trick: the pile is a suffix of the winner's deck, the
previous leader is A or B, the card owners follow from the rules; every candidate is re-checked
with the forward trick). From each such x search backwards (depth-first, bounded) for a balanced
configuration with A to move, i.e. another deal d2. Then d1 and d2 collide at s_k; the script
only reports nonterminal merges with a terminating future verified by forward play.

  python3 bmn52.py <deals to try> <max backward depth> <seed>
"""
import random
import sys

from bmn import trick

N, R = 52, 4


def unplay(a, b, w):
    """All (a0, b0, leader) with trick(a0, b0, leader) == (a, b, w)."""
    out = []
    win = a if w == 0 else b
    for L in range(2, len(win) + 1):
        pile, rest = win[-L:], win[: len(win) - L]
        for q in (0, 1):
            played = ([], [])
            cur, pending, boss, ok = q, 0, None, True
            for idx, c in enumerate(pile):
                played[cur].append(c)
                if c > 0:
                    boss, pending, cur = cur, c, 1 - cur
                elif boss is None:
                    cur = 1 - cur
                else:
                    pending -= 1
                    if pending == 0:
                        ok = idx == L - 1 and boss == w
                        break
            else:
                ok = False
            if not ok:
                continue
            if w == 0:
                a0, b0 = played[0] + rest, played[1] + b
            else:
                a0, b0 = played[0] + a, played[1] + rest
            if trick(list(a0), list(b0), q) == (list(a), list(b), w):
                out.append((tuple(a0), tuple(b0), q))
    return out


def forward(s, limit=5000):
    """Return distinct nonterminal states and stop reason. On limit, len(path)-1 tricks ran."""
    path = [s]
    seen = {s}
    for _ in range(limit):
        o = trick(list(s[0]), list(s[1]), s[2])
        if o is None or not o[0] or not o[1]:
            return path, "end"
        s = (tuple(o[0]), tuple(o[1]), o[2])
        if s in seen:
            return path, "loop"
        seen.add(s)
        path.append(s)
    print(f"forward search stopped at limit after {len(path) - 1} tricks")
    return path, "limit"


def find_deal(x, depth, budget):
    """Backward DFS from x to a balanced A-to-move state; returns it or None."""
    stack = [(x, 0)]
    seen = {x}
    while stack and budget[0] > 0:
        s, d = stack.pop()
        budget[0] -= 1
        if len(s[0]) == len(s[1]) == N // 2 and s[2] == 0:
            return s
        if d == depth:
            continue
        for p in unplay(list(s[0]), list(s[1]), s[2]):
            if p not in seen:
                seen.add(p)
                stack.append((p, d + 1))
    return None


def show(s):
    f = lambda d: "".join("C" if v == 0 else str(v) for v in d)
    return f"[{f(s[0])}]/[{f(s[1])}]{'AB'[s[2]]}"


def main():
    tries, depth, seed = map(int, sys.argv[1:4])
    rng = random.Random(seed)
    cards = [0] * (N - 4 * R) + [r for r in range(1, R + 1) for _ in range(4)]
    for t in range(tries):
        rng.shuffle(cards)
        d1 = (tuple(cards[: N // 2]), tuple(cards[N // 2:]), 0)
        path, how = forward(d1)
        if how != "end":
            continue
        for k in range(1, len(path)):
            for x in unplay(list(path[k][0]), list(path[k][1]), path[k][2]):
                if x == path[k - 1]:
                    continue
                d2 = find_deal(x, depth, [20000])
                if d2 is None or d2 == d1:
                    continue
                p2, how2 = forward(d2)
                if how2 == "end" and path[k] in p2[1:] and path[k - 1] not in p2:
                    j = p2.index(path[k])
                    print(f"try {t}: collision at trick {k} of d1 and trick {j} of d2; "
                          f"common future {how} after {len(path)} tricks of d1")
                    print("  d1 =", show(d1))
                    print("  d2 =", show(d2))
                    print("  common state =", show(path[k]))
                    return
    print("no collision found")


if __name__ == "__main__":
    main()
