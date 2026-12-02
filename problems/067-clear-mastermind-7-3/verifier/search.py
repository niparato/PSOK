"""Independent finite decision-tree search; see NOTES.txt for completeness proof."""
from itertools import product


def feedback(guess, secret):
    colours = ['B'] * len(guess)
    remaining = {}
    for i, (a, b) in enumerate(zip(guess, secret)):
        if a == b:
            colours[i] = 'G'
        else:
            remaining[b] = remaining.get(b, 0) + 1
    for i, a in enumerate(guess):
        if colours[i] == 'B' and remaining.get(a, 0):
            colours[i] = 'Y'
            remaining[a] -= 1
    return ''.join(colours)


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


class Search:
    def __init__(self, k, n):
        self.k, self.n = k, n
        self.words = list(product(range(1, k + 1), repeat=n))
        self.size = len(self.words)
        self.full = (1 << self.size) - 1
        self.green = 'G' * n
        codes = {}
        self.rows = []
        self.parts = []
        self.roots = []
        self.max_responses = 0
        for g, guess in enumerate(self.words):
            partition = {}
            row = []
            for s, secret in enumerate(self.words):
                f = feedback(guess, secret)
                if f not in codes:
                    codes[f] = len(codes)
                row.append(codes[f])
                if f != self.green:
                    partition[f] = partition.get(f, 0) | (1 << s)
            self.rows.append(row)
            self.parts.append(sorted(partition.items(),
                                     key=lambda item: -item[1].bit_count()))
            self.max_responses = max(self.max_responses, len(partition) + 1)
            # Only at the full initial state: representatives under letter renaming.
            seen = {}
            canonical = []
            for a in guess:
                if a not in seen:
                    seen[a] = len(seen) + 1
                canonical.append(seen[a])
            if tuple(canonical) == guess:
                self.roots.append(g)
        self.roots.sort(key=lambda g: max((m.bit_count() for _, m in self.parts[g]), default=0))
        self.columns = list(zip(*self.rows))
        self.pair_masks = {}
        self.memo = {}
        self.choice = {}

    def capacity(self, rounds):
        value = 0
        for _ in range(rounds):
            value = 1 + (self.max_responses - 1) * value
            if value >= self.size:
                return self.size
        return value

    def separating(self, a, b):
        key = (a, b)
        if key not in self.pair_masks:
            mask = 0
            for g, (x, y) in enumerate(zip(self.columns[a], self.columns[b])):
                if x != y:
                    mask |= 1 << g
            self.pair_masks[key] = mask
        return self.pair_masks[key]

    def two_rounds(self, state):
        secrets = list(bits(state))
        candidates = self.full
        for i, a in enumerate(secrets):
            for b in secrets[i + 1:]:
                candidates &= self.separating(a, b)
                if not candidates:
                    return None
        return (candidates & -candidates).bit_length() - 1

    def solve(self, state, rounds, root=False):
        if not state:
            return True
        key = (state, rounds)
        if key in self.memo:
            return self.memo[key]
        count = state.bit_count()
        if rounds <= 0 or count > self.capacity(rounds):
            self.memo[key] = False
            return False
        if count <= rounds:
            self.choice[key] = (state & -state).bit_length() - 1
            self.memo[key] = True
            return True
        if rounds == 1:
            self.memo[key] = False
            return False
        if rounds == 2:
            g = self.two_rounds(state)
            self.memo[key] = g is not None
            if g is not None:
                self.choice[key] = g
            return g is not None
        cap = self.capacity(rounds - 1)
        candidates = []
        for g in (self.roots if root else range(self.size)):
            children = [state & m for _, m in self.parts[g]]
            sizes = [s.bit_count() for s in children if s]
            if sizes and max(sizes) > cap:
                continue
            # Necessary capacity bound, accounting for whether the guess is a secret.
            if count > ((state >> g) & 1) + len(sizes) * cap:
                continue
            candidates.append((max(sizes, default=0), sum(s*s for s in sizes), g, children))
        candidates.sort(key=lambda item: item[:3])
        for _, _, g, children in candidates:
            children.sort(key=int.bit_count, reverse=True)
            if all(self.solve(child, rounds - 1) for child in children if child):
                self.memo[key] = True
                self.choice[key] = g
                return True
        self.memo[key] = False
        return False

    def tree(self, state, rounds):
        key = (state, rounds)
        if key not in self.choice:
            assert self.solve(state, rounds)
        g = self.choice[key]
        node = {'guess': list(self.words[g])}
        children = {}
        if rounds > 1:
            for f, mask in self.parts[g]:
                child = state & mask
                if child:
                    children[f] = self.tree(child, rounds - 1)
        if children:
            node['next'] = children
        return node
