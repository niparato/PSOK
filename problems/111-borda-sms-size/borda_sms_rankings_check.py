#!/usr/bin/env python3
"""Check two ranking-profile witnesses using the paper's tournament completions."""

from argparse import ArgumentParser
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations, product


PROFILES = {
    "A": ("0123", "0123", "0123", "2031", "3210"),
    "B": ("0123", "0123", "0123", "2103", "2103"),
}
EXPECTED = {
    "A": ((0, 4, 3, 4), (1, 0, 3, 3), (2, 2, 0, 4), (1, 2, 1, 0)),
    "B": ((0, 3, 3, 5), (2, 0, 3, 5), (2, 2, 0, 5), (0, 0, 0, 0)),
}
CERTIFICATES = {
    "A": ((0, 4, 3, 4), (0, 0, 1, 0), (0, 0, 0, 0), (0, 0, 0, 0)),
    "B": ((0, 3, 3, 5), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 0)),
}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def from_rankings(rankings):
    m = len(rankings[0])
    matrix = [[0] * m for _ in range(m)]
    for ranking in rankings:
        order = tuple(map(int, ranking))
        require(sorted(order) == list(range(m)), f"invalid ranking: {ranking}")
        for i, j in combinations(order, 2):
            matrix[i][j] += 1
    require(all(matrix[i][j] + matrix[j][i] == len(rankings)
                for i, j in combinations(range(m), 2)), "incomplete tally")
    return tuple(map(tuple, matrix))


def limits(matrix, winner):
    rivals = [c for c in range(len(matrix)) if c != winner]
    return tuple((matrix[winner][c],
                  sum(matrix[d][c] for d in rivals if d != c)) for c in rivals)


@cache
def row_search(n, caps):
    """Exact cost for each retained winner row, using disjoint column budgets."""
    N = n * len(caps)
    best, feasible, visited = None, 0, 0
    for row in product(*(range(u + 1) for u, _ in caps)):
        visited += 1
        score = sum(row)
        deficits = tuple(max(0, N - score - x) for x in row)
        if any(d > cap for d, (_, cap) in zip(deficits, caps)):
            continue
        feasible += 1
        cost = score + sum(deficits)
        if best is None or cost < best:
            best = cost
    require(best is not None, "no feasible support")
    return best, visited, feasible


class CompletionOracle:
    """Bitsets of literal completions in which the winner is strictly beaten."""

    def __init__(self, m, n, winner):
        self.pairs = tuple(combinations(range(m), 2))
        width = (n + 1) ** len(self.pairs)
        exact = [[bytearray((width + 7) // 8) for _ in range(n + 1)]
                 for _ in self.pairs]
        self.bad_count = 0
        for k, weights in enumerate(product(range(n + 1), repeat=len(self.pairs))):
            scores = [0] * m
            for (i, j), a in zip(self.pairs, weights):
                scores[i] += a
                scores[j] += n - a
            if scores[winner] < max(scores):
                self.bad_count += 1
                for by_weight, a in zip(exact, weights):
                    by_weight[a][k // 8] |= 1 << (k % 8)
        self.all_bad = 0
        self.intervals = []
        for row in exact:
            masks = tuple(int.from_bytes(bits, "little") for bits in row)
            intervals = {}
            for lo in range(n + 1):
                mask = 0
                for hi in range(lo, n + 1):
                    mask |= masks[hi]
                    intervals[lo, hi] = mask
            self.all_bad = intervals[0, n]
            self.intervals.append(intervals)
        self.n = n
        self.count = width

    def bad_extensions(self, support):
        mask = self.all_bad
        for (i, j), intervals in zip(self.pairs, self.intervals):
            mask &= intervals[support[i][j], self.n - support[j][i]]
        return mask.bit_count()

    def below_certificate(self, matrix, certificate, size):
        """Count supports one unit smaller without using the score-gap lemma.

        Any still smaller support could be extended inside the input to this
        budget, preserving necessity. Thus checking the exact budget suffices.
        """
        require(sum(map(sum, certificate)) == size, "certificate size")
        require(all(0 <= certificate[i][j] <= matrix[i][j]
                    for i in range(len(matrix)) for j in range(len(matrix))),
                "certificate not contained in input")
        require(self.bad_extensions(certificate) == 0, "certificate fails")
        choices = [tuple((a + b, intervals[a, self.n - b])
                         for a in range(matrix[i][j] + 1)
                         for b in range(matrix[j][i] + 1))
                   for (i, j), intervals in zip(self.pairs, self.intervals)]

        def visit(p, remaining, bad):
            if p == len(choices):
                require(remaining == 0, "wrong enumeration budget")
                return 1, int(bad == 0)
            tested, passed = 0, 0
            capacity = (len(choices) - p - 1) * self.n
            for used, mask in choices[p]:
                left = remaining - used
                if 0 <= left <= capacity:
                    t, k = visit(p + 1, left, bad & mask)
                    tested += t
                    passed += k
            return tested, passed

        return visit(0, size - 1, self.all_bad)


def small_profiles():
    """Finite cross-check, including every tied winner and repeated ballot."""
    collisions = set()
    for m in range(2, 5):
        pairs = tuple(combinations(range(m), 2))
        orders = tuple(permutations(range(m)))
        ballots = tuple(tuple(int(order.index(i) < order.index(j)) for i, j in pairs)
                        for order in orders)
        for n in range(1, 6):
            tallies = set()
            profiles = 0
            for profile in combinations_with_replacement(ballots, n):
                profiles += 1
                tallies.add(tuple(map(sum, zip(*profile))))
            groups = {}
            for tally in tallies:
                matrix = [[0] * m for _ in range(m)]
                for (i, j), a in zip(pairs, tally):
                    matrix[i][j], matrix[j][i] = a, n - a
                scores = tuple(map(sum, matrix))
                for w, score in enumerate(scores):
                    if score != max(scores):
                        continue
                    caps = tuple(sorted(limits(matrix, w)))
                    key = (score, caps[0][0])
                    groups.setdefault(key, set()).add(row_search(n, caps)[0])
            split = {key: sorted(sizes) for key, sizes in groups.items() if len(sizes) > 1}
            collisions.update((m, n, key, tuple(sizes)) for key, sizes in split.items())
            print(f"m={m}, n={n}: {profiles} ballot multisets, "
                  f"{len(tallies)} distinct tallies, split groups={split}")
    require(collisions == {(4, 5, (11, 3), (12, 13))}, "unexpected small-profile scan")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--minimality", action="store_true", help="also scan m=2..4, n=1..5")
    args = parser.parse_args()
    oracle = CompletionOracle(m=4, n=5, winner=0)
    print(f"Literal completions: {oracle.count}, with candidate 0 beaten: {oracle.bad_count}")
    for label, profile in PROFILES.items():
        matrix = from_rankings(profile)
        require(matrix == EXPECTED[label], f"{label} tally")
        scores = tuple(map(sum, matrix))
        require(scores[0] == 11 and scores[0] > max(scores[1:]) and min(matrix[0][1:]) == 3,
                f"{label} winner or summary statistics")
        caps = limits(matrix, 0)
        size, visited, feasible = row_search(len(profile), caps)
        require(size == {"A": 12, "B": 13}[label], f"{label} row minimum")
        tested, passed = oracle.below_certificate(matrix, CERTIFICATES[label], size)
        require(tested > 0 and passed == 0, f"{label} literal completion cross-check")
        print(f"{label}: profile={profile}, matrix={matrix}, Borda={scores}")
        print(f"  winner rows: {visited} ({feasible} feasible), SMS={size}")
        print(f"  support of size {size}: no bad completions")
        print(f"  supports of size {size - 1}: {tested}; necessary-winner supports: {passed}")
    if args.minimality:
        small_profiles()
    print("PASS")


if __name__ == "__main__":
    main()
