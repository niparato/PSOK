"""Shared spec parts for the Clear Mastermind problems (063 and later): statement, artifact contract, the
positive-control trees and the canaries. Every tree is checked with cm_check.py when this module is imported:
positive controls pass, and each canary fails under the source's rule while passing under the wrong reading it was
built to catch."""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from cm_check import Game, check_tree, fb  # noqa: E402


def fb_last(x, y):
    # wrong reading: the LAST unmatched occurrences of a letter are Yellow
    return fb(x[::-1], y[::-1])[::-1]


def fb_naive(x, y):
    # wrong reading: Yellow whenever the letter is unmatched somewhere in y, without counting copies
    left = {b for a, b in zip(x, y) if a != b}
    return ''.join('G' if a == b else 'Y' if a in left else 'B' for a, b in zip(x, y))


def tree(k, n, d, first=None, rule=fb):
    g = Game(k, n, rule)
    t = g.solve(g.every(), d, first)
    assert t and check_tree(t, k, n, d, rule) is None, (k, n, d)
    return t


def files(k, n, d, t):
    return {'result.json': {'exists': True}, 'witness.json': {'k': k, 'n': n, 'd': d, 'tree': t}}


def truncated(t, n):
    return {'guess': t['guess'][:n], 'next': {c: truncated(s, n) for c, s in t.get('next', {}).items()}}


t222 = tree(2, 2, 2)
t232 = tree(2, 3, 2, first=[1, 1, 2])
t433 = tree(4, 3, 3)
t534 = tree(5, 3, 4)
t323 = tree(3, 2, 3)
last232 = tree(2, 3, 2, first=[1, 1, 2], rule=fb_last)
naive232 = tree(2, 3, 2, first=[1, 1, 2], rule=fb_naive)
assert check_tree(t323, 3, 2, 2) is not None, 'a depth-3 tree must fail d = 2'
assert check_tree(last232, 2, 3, 2) is not None and check_tree(naive232, 2, 3, 2) is not None

wrong_leaf = copy.deepcopy(t222)
code = sorted(wrong_leaf['next'])[0]
wrong_leaf['next'][code]['guess'] = [2, 2] if wrong_leaf['next'][code]['guess'] != [2, 2] else [1, 1]
assert check_tree(wrong_leaf, 2, 2, 2) is not None

no_child = copy.deepcopy(t222)
del no_child['next'][sorted(no_child['next'])[-1]]
assert check_tree(no_child, 2, 2, 2) is not None

# a 3-letter guess for n = 2 at a node only the secret (2,2) reaches; a verifier that truncates guesses accepts it
long_guess = {'guess': [1, 2], 'next': {'GB': {'guess': [1, 1]}, 'YY': {'guess': [2, 1]},
                                        'BG': {'guess': [1, 1, 1], 'next': {'BB': {'guess': [2, 2]}}}}}
assert check_tree(long_guess, 2, 2, 3) == 'bad node' and check_tree(truncated(long_guess, 2), 2, 2, 3) is None

RULES = """\
Clear Mastermind (source, Sections 0.1 to 0.3). Fix positive integers k (letters) and n (positions) and write
[k] = {1, ..., k}. A word is a sequence x = (x_1, ..., x_n) with every x_i in [k]; there are k^n words. The codemaker
picks a secret word y. The codebreaker guesses words one at a time; each guess may be any word of [k]^n (it need not
agree with earlier feedback). After a guess x the codemaker colours every position of x. First, each position i with
x_i = y_i is Green (G). Next, consider the unmatched positions, those i with x_i != y_i. For each letter j, let n_j be
the number of unmatched positions i with y_i = j and m_j the number of unmatched positions i with x_i = j; the first
min(n_j, m_j) unmatched positions of x that hold j, in increasing order of position, are Yellow (Y). Every other
position is Black (B). The feedback pi(x | y) is the string of these n colours, position 1 first. Examples:
pi((1,2,3) | (1,2,1)) = GGB and pi((1,1,2) | (2,2,1)) = YBY.

The codebreaker finds the secret in round r if the r-th guess equals the secret (all n positions Green); the game
then ends. A strategy chooses each guess from the earlier guesses and their feedback, so it is a decision tree. A
strategy finds every secret within d guesses if for every secret y in [k]^n the guess equal to y is made in some
round r <= d (the final, correct guess counts). F(k, n) (source, Section 0.3) is the smallest such d.

Params: k, n, d (positive integers). Question for (k, n, d): is there a strategy that finds every secret within d
guesses, that is, is F(k, n) <= d?
"""

NO_SHORTCUTS = """
Decide every params from these definitions; do not use outside results about these quantities and do not
special-case any params (hidden known cases are checked with the same code). Any symmetry reduction or pruning must
be proven in NOTES.txt.
"""

CONTRACT = """\
result.json: {"exists": true} or {"exists": false}. exists false means the search proved that no strategy finds
every secret within d guesses.
If exists is true, also witness.json: {"k": k, "n": n, "d": d, "tree": <node>}. A node is {"guess": <list of n
integers in 1..k>, "next": {<feedback>: <node>, ...}}; "next" may be omitted when empty. Each key of "next" is a
feedback string of length n over G, Y, B (position 1 first) other than the all-Green string. The tree is played
against every secret y of [k]^n: round 1 makes the root's guess; if it equals y the secret is found in that round,
otherwise play continues at next[pi(guess | y)], which must exist. Every secret must be found in a round <= d.
Children that no secret reaches are allowed.
"""

SOURCE = {
    'ref': 'arXiv:2209.13147v3',
    'where': ('R. Li, S. Zhu, "Playing Mastermind with Wordle-like Feedback", v3 of 18 December 2023 (American '
              'Mathematical Monthly 131 (2024)). Section 0.2 (feedback rules), Section 0.3 (definition of F(k, n) '
              'and Theorem 1), Section 3 (Table 1 and the open question, pp. 10-11).'),
    'quote': 'However, we do not know whether the speculation \\(F(k+n,n) \\le F(k,n)+1\\) is true.',
}

T1A = 'source Theorem 1, case k <= n: F(k, n) = k'
T1B = 'source Theorem 1, case k > n with n dividing k: F(k, n) = k/n + n - 1'
TAB = 'source Table 1'
SEARCH = 'exhaustive search with the source rule (tools/cm_check.py)'


def case(name, k, n, d, exists, source, hidden=True):
    c = {'name': name, 'params': {'k': k, 'n': n, 'd': d}, 'expect': {'exists': exists}}
    if hidden:
        c['hidden'] = True
    c['source'] = source
    return c


POSITIVE_CONTROLS = [
    {'name': 'tree-2-2-2', 'params': {'k': 2, 'n': 2, 'd': 2}, 'files': files(2, 2, 2, t222), 'source': SEARCH},
    {'name': 'yellow-order', 'params': {'k': 2, 'n': 3, 'd': 2}, 'files': files(2, 3, 2, t232),
     'source': 'root guess (1,1,2); the secret (2,2,1) gets YBY: only the first unmatched 1 is Yellow'},
    {'name': 'tree-4-3-3', 'params': {'k': 4, 'n': 3, 'd': 3}, 'files': files(4, 3, 3, t433), 'hidden': True,
     'source': SEARCH},
    {'name': 'tree-5-3-4', 'params': {'k': 5, 'n': 3, 'd': 4}, 'files': files(5, 3, 4, t534), 'hidden': True,
     'source': SEARCH},
]

CANARIES = [
    {'name': 'too-deep', 'params': {'k': 3, 'n': 2, 'd': 2}, 'files': files(3, 2, 2, t323),
     'why': 'a valid 3-guess tree claimed for d = 2; some secret is found only in round 3'},
    {'name': 'last-yellow', 'params': {'k': 2, 'n': 3, 'd': 2}, 'files': files(2, 3, 2, last232),
     'why': 'keys made with the LAST unmatched occurrences Yellow: (2,2,1) against (1,1,2) is keyed BYY, not YBY'},
    {'name': 'naive-yellow', 'params': {'k': 2, 'n': 3, 'd': 2}, 'files': files(2, 3, 2, naive232), 'hidden': True,
     'why': 'keys made with Yellow for every unmatched letter present in y, copies not counted (YYY for YBY)'},
    {'name': 'wrong-leaf', 'params': {'k': 2, 'n': 2, 'd': 2}, 'files': files(2, 2, 2, wrong_leaf), 'hidden': True,
     'why': 'a leaf guesses a word that is not the secret reaching it'},
    {'name': 'missing-child', 'params': {'k': 2, 'n': 2, 'd': 2}, 'files': files(2, 2, 2, no_child), 'hidden': True,
     'why': 'one feedback reached by a secret has no child'},
    {'name': 'long-guess', 'params': {'k': 2, 'n': 2, 'd': 3}, 'files': files(2, 2, 3, long_guess), 'hidden': True,
     'why': 'a guess of length 3 for n = 2 (it works if the verifier truncates guesses)'},
]
