"""Independent small check for 063 (Li & Zhu, "Playing Mastermind with Wordle-like Feedback", arXiv:2209.13147v3).

Feedback as in the source, Section 0.2: Green where x_i = y_i; then for each letter j with n_j unmatched occurrences in
y and m_j in x, the first min(n_j, m_j) unmatched occurrences of j in x are Yellow; the rest Black. F(k, n) is the
fewest guesses that always find the secret, the final correct guess counted (Section 0.3); any word may be guessed.
Plain exhaustive search with memo, no symmetry reduction.

  py -3.12 cm_check.py            F(k, n) for the small (k, n) used as known cases in spec.yaml
  py -3.12 cm_check.py k n d ...  decide only these triples
"""
import itertools
import sys
from collections import Counter


def fb(x, y):
    res = ['G' if a == b else 'B' for a, b in zip(x, y)]
    left = Counter(b for a, b in zip(x, y) if a != b)
    for i, a in enumerate(x):
        if res[i] == 'B' and left[a] > 0:  # unmatched occurrences of a, left to right
            res[i] = 'Y'
            left[a] -= 1
    return ''.join(res)


class Game:
    def __init__(self, k, n, rule=fb):
        self.n = n
        self.words = list(itertools.product(range(1, k + 1), repeat=n))
        self.table = [[rule(x, y) for y in self.words] for x in self.words]
        self.memo = {}

    def cap(self, d):
        # at most 3^n feedback strings; the all-Green class is the guess itself, found in this round
        return 1 if d == 1 else 1 + (3 ** self.n - 1) * self.cap(d - 1)

    def solve(self, s, d, first=None):
        """Tree finding every secret (word indices in the sorted tuple s) within d guesses, or None."""
        if first is None and (s, d) in self.memo:
            return self.memo[(s, d)]
        tree = None
        if len(s) == 1 and d >= 1:
            tree = {'guess': list(self.words[s[0]])}
        elif len(s) > 1 and d >= 2 and len(s) <= self.cap(d):
            for x in range(len(self.words)) if first is None else [self.words.index(tuple(first))]:
                parts = {}
                for y in s:
                    parts.setdefault(self.table[x][y], []).append(y)
                if d == 2 and len(parts) < len(s):
                    continue
                kids = {}
                for code, part in sorted(parts.items()):
                    if code == 'G' * self.n:
                        continue
                    kids[code] = self.solve(tuple(part), d - 1)
                    if kids[code] is None:
                        break
                else:
                    tree = {'guess': list(self.words[x]), 'next': kids}
                    break
        if first is None:
            self.memo[(s, d)] = tree
        return tree

    def every(self):
        return tuple(range(len(self.words)))


def check_tree(tree, k, n, d, rule=fb):
    """None if the tree finds every secret within d guesses under the rule, else the first reason found."""
    def node_ok(node):
        g = node.get('guess') if type(node) is dict else None
        if set(node) - {'guess', 'next'} or type(g) is not list or len(g) != n or type(node.get('next', {})) is not dict:
            return 'bad node'
        if any(type(a) is not int or not 1 <= a <= k for a in g):
            return 'letter out of range'
        for code in node.get('next', {}):
            if len(code) != n or set(code) - set('GYB') or code == 'G' * n:
                return 'bad feedback key %r' % code
        return None

    for y in itertools.product(range(1, k + 1), repeat=n):
        node = tree
        for depth in range(1, d + 1):
            bad = node_ok(node)
            if bad:
                return bad
            if tuple(node['guess']) == y:
                break
            node = node.get('next', {}).get(rule(tuple(node['guess']), y))
            if node is None:
                return 'secret %s has no child' % (list(y),)
        else:
            return 'secret %s not found within %d' % (list(y), d)
    return None


def main():
    if len(sys.argv) > 1:
        nums = list(map(int, sys.argv[1:]))
        for k, n, d in zip(nums[0::3], nums[1::3], nums[2::3]):
            g = Game(k, n)
            t = g.solve(g.every(), d)
            print((k, n, d), 'exists' if t else 'none', check_tree(t, k, n, d) if t else '')
        return
    for k, n in ((1, 3), (2, 2), (3, 2), (4, 2), (6, 2), (2, 3), (3, 3), (4, 3), (5, 3), (6, 3)):
        g = Game(k, n)
        d = 1
        while g.solve(g.every(), d) is None:
            d += 1
        print('F(%d,%d) = %d' % (k, n, d), check_tree(g.solve(g.every(), d), k, n, d))


if __name__ == '__main__':
    main()
