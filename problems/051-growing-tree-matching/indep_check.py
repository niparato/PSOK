"""Independent exact audit of the current PROOF.md; no solver-module imports.

Finite tests are evidence for, not a substitute for, the all-prefix argument.
Run: py -3.12 tools/indep_check.py
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from random import Random

FLOOR = F(99, 200)
EXTRA = F(1, 100)
JUMP = F(3, 2)
COVER = F(301, 600)
TRIM = F(4, 297)
CLAIM = F(9917, 19800)
LABELS = frozenset(range(200))
COUNTS = Counter()


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def brute_matchings(edges):
    """Every subset, including empty; return exact optimum and its witness."""
    best, witness = F(0), ()
    for subset in range(1 << len(edges)):
        occupied = set()
        value = F(0)
        chosen = []
        for i, (parent, weight) in enumerate(edges):
            if subset & (1 << i):
                if parent in occupied or i + 1 in occupied:
                    break
                occupied.update((parent, i + 1))
                value += weight
                chosen.append(i)
        else:
            if value > best:
                best, witness = value, tuple(chosen)
    return best, witness


def allocation_step(edges, previous):
    """Transcribe the mathematical rule using rational masses, not grid units."""
    mass = list(previous) + [F(0)]
    u, weight = edges[-1]
    if weight <= 0:
        COUNTS['nonpositive'] += 1
        return tuple(mass)
    old_children = [i for i, (p, _) in enumerate(edges[:-1]) if p == u]
    positive = [i for i in old_children if edges[i][1] > 0]
    champion = min(positive, key=lambda i: (-edges[i][1], i)) if positive else None
    maximum = edges[champion][1] if champion is not None else F(0)
    incoming = u - 1 if u else None
    if incoming is not None and mass[incoming] > FLOOR:
        relation = 'equal' if weight == TRIM * edges[incoming][1] else (
            'above' if weight > TRIM * edges[incoming][1] else 'below')
        COUNTS['trim_' + relation] += 1
        if weight >= TRIM * edges[incoming][1]:
            mass[incoming] = FLOOR
    free = incoming is None or mass[incoming] <= FLOOR
    if weight > maximum:
        preserve = free and maximum > 0 and weight <= JUMP * maximum
        for i in old_children:
            mass[i] = EXTRA if preserve and i == champion else F(0)
        mass[-1] = FLOOR
        if free and weight > JUMP * maximum:
            mass[-1] += EXTRA
        COUNTS['record_free' if free else 'record_constrained'] += 1
        if maximum and weight == JUMP * maximum:
            COUNTS['record_equality'] += 1
    elif free and weight >= maximum / JUMP:
        for i in old_children:
            mass[i] = FLOOR if i == champion else F(0)
        mass[-1] = EXTRA
        COUNTS['backup_update'] += 1
        if weight == maximum / JUMP:
            COUNTS['backup_equality'] += 1
        if weight == maximum:
            COUNTS['tied_champion'] += 1
    else:
        COUNTS['ignored_positive'] += 1
    return tuple(mass)


def color_step(edges, mass, previous):
    """Maintain explicit sets of labels; deliberately use different tie choices."""
    labels = []
    for i, old_set in enumerate(previous):
        number = mass[i] * 200
        require(number.denominator == 1, 'off-grid old allocation')
        labels.append(frozenset(sorted(old_set, reverse=True)[:int(number)]))
        require(labels[-1] <= old_set, 'an old edge re-entered a color')
    parent = edges[-1][0]
    occupied = set()
    for i, (p, _) in enumerate(edges[:-1]):
        if parent in (p, i + 1):
            require(occupied.isdisjoint(labels[i]), 'pre-insertion color collision')
            occupied.update(labels[i])
    number = mass[-1] * 200
    require(number.denominator == 1, 'off-grid new allocation')
    available = sorted(LABELS - occupied, reverse=True)
    require(len(available) >= number, 'not enough colors at old endpoint')
    labels.append(frozenset(available[:int(number)]))
    used = [set() for _ in range(len(edges) + 1)]
    for i, ((p, _), colors) in enumerate(zip(edges, labels)):
        require(F(len(colors), 200) == mass[i], 'wrong edge marginal')
        for v in (p, i + 1):
            require(used[v].isdisjoint(colors), 'not a matching in some color')
            used[v].update(colors)
    # Sum over all 200 integral outputs, using exact multiplicities.
    integral_sum = sum((len(s) * e[1] for s, e in zip(labels, edges)), F(0))
    fractional = sum((x * e[1] for x, e in zip(mass, edges)), F(0))
    require(integral_sum == 200 * fractional, 'incorrect expected value')
    return tuple(labels)


def audit_prefix(edges, state):
    old_mass, old_ever, old_labels = state
    require(all(0 <= u <= i for i, (u, _) in enumerate(edges)), 'not growing-tree arrival')
    mass = allocation_step(edges, old_mass)
    require(all(a <= b for a, b in zip(mass, old_mass)), 'old mass increased')
    require(all(x in (0, EXTRA, FLOOR, FLOOR + EXTRA) for x in mass), 'unexpected mass')
    ever = old_ever + (mass[-1] > FLOOR,)
    labels = color_step(edges, mass, old_labels)
    n = len(edges) + 1
    children = [[i for i, (p, _) in enumerate(edges) if p == v] for v in range(n)]
    maxima, credit, exceptional, champions = [], [], [], []
    for v, child_edges in enumerate(children):
        positive = [i for i in child_edges if edges[i][1] > 0]
        champ = min(positive, key=lambda i: (-edges[i][1], i)) if positive else None
        champions.append(champ)
        maximum = edges[champ][1] if champ is not None else F(0)
        maxima.append(maximum)
        c = sum((mass[i] * edges[i][1] for i in child_edges), F(0))
        credit.append(c)
        bad = bool(v and ever[v - 1] and maximum <= JUMP * TRIM * edges[v - 1][1])
        exceptional.append(bad)
        load = sum((mass[i] for i in child_edges), F(0)) + (mass[v - 1] if v else 0)
        require(0 <= load <= 1, 'vertex capacity violated')
        require(c >= FLOOR * maximum, 'champion credit bound failed')
        if champ is not None:
            require(mass[champ] in (FLOOR, FLOOR + EXTRA), 'champion lost floor')
            backups = [i for i in child_edges if i != champ and mass[i] > 0]
            require(len(backups) <= 1, 'multiple backups')
            if backups:
                require(mass[champ] == FLOOR and mass[backups[0]] == EXTRA, 'backup masses')
                require(edges[backups[0]][1] >= maximum / JUMP, 'backup too light')
                COUNTS['coverage_backup'] += 1
            elif not bad:
                require(ever[champ], 'unprotected nonexceptional champion')
                require(all(i == champ or edges[i][1] <= maximum / JUMP for i in child_edges),
                        'missing comparable backup')
                COUNTS['coverage_untrimmed' if mass[champ] > FLOOR else 'coverage_trimmed'] += 1
                if mass[champ] == FLOOR:
                    child = champ + 1
                    child_max = max([F(0)] + [edges[i][1] for i in children[child]])
                    require(child_max >= TRIM * maximum, 'trim had no paying child edge')
        history = [i for i in child_edges if ever[i]]
        for j, i in enumerate(history):
            prior_max = max([F(0)] + [edges[k][1] for k in child_edges if k < i])
            require(edges[i][1] > JUMP * prior_max, 'surplus was not a strict record jump')
            require(j == 0 or edges[i][1] > JUMP * edges[history[j - 1]][1], 'record spacing')
        require(sum((edges[i][1] for i in history), F(0)) <= 3 * maximum, 'geometric bound')
    alg = sum(credit, F(0))
    require(alg == sum((x * e[1] for x, e in zip(mass, edges)), F(0)), 'credit identity')
    for i, (p, weight) in enumerate(edges):
        if weight > 0:
            deficit = (COVER - FLOOR) * maxima[p] if exceptional[p] else F(0)
            require(credit[p] + credit[i + 1] + deficit >= COVER * weight, 'edge coverage')
    bad_sum = sum((w for w, bad in zip(maxima, exceptional) if bad), F(0))
    require(bad_sum <= 3 * JUMP * TRIM * sum(maxima, F(0)), 'historical exceptional charge')
    for v in range(1, n):
        if exceptional[v]:
            require(ever[v - 1] and maxima[v] <= JUMP * TRIM * edges[v - 1][1], 'wrong charge map')
            COUNTS['exceptional_discarded' if mass[v - 1] == 0 else 'exceptional_present'] += 1
    # Actually construct the two path-alternation matchings, not just their weight bound.
    parity = [0] * n
    path_matchings = [set(), set()]
    path_vertices = [set(), set()]
    for i, (p, _) in enumerate(edges):
        if champions[p] == i:
            color = parity[p]
            ends = {p, i + 1}
            require(path_vertices[color].isdisjoint(ends), 'path alternation collision')
            path_vertices[color].update(ends)
            path_matchings[color].add(i)
            parity[i + 1] = 1 - color
    opt, matching = brute_matchings(edges)
    for indices in path_matchings:
        require(sum((edges[i][1] for i in indices), F(0)) <= opt, 'path matching beats OPT')
    require(sum(maxima, F(0)) <= 2 * opt, 'champion path bound')
    charged = sum((maxima[edges[i][0]] for i in matching if exceptional[edges[i][0]]), F(0))
    require(charged <= bad_sum, 'exceptional parent charged twice')
    require(alg >= COVER * opt - (COVER - FLOOR) * charged, 'matching credit summation')
    require(alg >= CLAIM * opt, 'claimed competitive ratio failed')
    COUNTS['prefixes'] += 1
    return mass, ever, labels


EMPTY = ((), (), ())


def exhaustive(alphabet, depth):
    def visit(edges, state):
        if len(edges) == depth:
            return
        for p in range(len(edges) + 1):
            for w in alphabet:
                extension = edges + ((p, F(w)),)
                try:
                    successor = audit_prefix(extension, state)
                except AssertionError as exc:
                    raise AssertionError(f'{exc}; history={extension}') from exc
                visit(extension, successor)
    before = COUNTS['prefixes']
    visit((), EMPTY)
    return COUNTS['prefixes'] - before


def history_check(history):
    state, edges = EMPTY, ()
    for p, w in history:
        edges += ((p, F(w)),)
        try:
            state = audit_prefix(edges, state)
        except AssertionError as exc:
            raise AssertionError(f'{exc}; history={edges}') from exc


def special_histories():
    epsilon = F(1, 10000)
    # Both sides and exact equality of every numerical decision boundary.
    for d in (-epsilon, F(0), epsilon):
        history_check(((0, 297), (1, 4 + d), (1, 6), (0, 446), (1, 3)))
        history_check(((0, 3), (0, 2 + d), (0, 3), (0, F(9, 2) + d), (4, F(2, 33))))
        history_check(((0, 297), (1, 6 + d), (0, 446), (1, 2)))
    # Historical surpluses discarded at the parent, multiple record jumps, negative
    # arrivals whose fresh vertices are later used, repeated equal champions.
    history_check(((0, 297), (1, 3), (0, 446), (3, 5), (0, 670), (5, 8),
                   (0, 1006), (7, 13), (1, 4), (3, 7), (5, 10)))
    history_check(((0, -9), (1, 297), (2, 3), (2, 4), (1, 198), (1, 198),
                   (0, 0), (7, 2), (2, 6), (1, 446), (10, 6)))
    # Deterministic stress with exact rationals; subset OPT is recomputed at every prefix.
    rng = Random(241021727)
    for _ in range(120):
        history = []
        for i in range(11):
            p = rng.randrange(i + 1)
            if history and rng.randrange(2):
                reference = history[rng.randrange(i)][1]
                w = reference * rng.choice((TRIM, JUMP * TRIM, 1 / JUMP, JUMP, F(1)))
                w += rng.choice((-epsilon, F(0), epsilon))
            else:
                w = F(rng.choice((-1, 0, 1, 2, 3, 4, 198, 297, 446, 1000)))
            history.append((p, w))
        history_check(history)


def finite_grid_game():
    """Independent AND/OR search, allowing decreases on ALL old edges.

    A response may fill the residual parent capacity: weights are positive,
    and surplus can always be deleted at the next arrival. Only existence of
    a policy is asserted. No claim of grid optimality is made.
    """
    policy = {}
    moves_checked = 0

    @lru_cache(None)
    def optimum(edges):
        return brute_matchings(edges)[0]

    def legal(edges, allocation):
        return all(sum(x for i, ((p, _), x) in enumerate(zip(edges, allocation))
                       if v in (p, i + 1)) <= 6 for v in range(len(edges) + 1))

    def meets(edges, allocation):
        return 12 * sum(x * w for x, (_, w) in zip(allocation, edges)) >= 42 * optimum(edges)

    @lru_cache(None)
    def win(edges, allocation):
        nonlocal moves_checked
        if len(edges) == 4:
            return True
        for p in range(len(edges) + 1):
            for w in (1, 2, 3):
                extended = edges + ((p, w),)
                moves_checked += 1
                for kept in product(*(range(x + 1) for x in allocation)):
                    load = sum(x for i, ((parent, _), x) in enumerate(zip(edges, kept))
                               if p in (parent, i + 1))
                    response = kept + (6 - load,)
                    if meets(extended, response) and win(extended, response):
                        policy[(edges, allocation, p, w)] = response
                        break
                else:
                    return False
        return True

    require(win((), ()), 'no finite 7/12 grid policy found')
    # Replay the resulting shared-prefix policy against every adversary sequence.
    replayed = 0

    def replay(edges, allocation):
        nonlocal replayed
        if len(edges) == 4:
            return
        for p in range(len(edges) + 1):
            for w in (1, 2, 3):
                response = policy[(edges, allocation, p, w)]
                extended = edges + ((p, w),)
                require(all(0 <= x <= 6 for x in response), 'grid mass range')
                require(all(x <= old for x, old in zip(response, allocation)), 'grid re-matching')
                require(legal(extended, response), 'grid vertex capacity')
                require(meets(extended, response), 'grid stopping-prefix ratio')
                replayed += 1
                replay(extended, response)
    replay((), ())
    require(replayed == 2127, 'finite game missed an adversary prefix')
    print(f'Finite game: 7/12 policy on sixths verified on all {replayed} nonempty prefixes; '
          f'{moves_checked} search moves, {win.cache_info().currsize} cached states.')


def main():
    require(0 < EXTRA < FLOOR and 2 * FLOOR + EXTRA == 1, 'capacity constants')
    require(COVER == FLOOR + EXTRA / JUMP and COVER <= JUMP * FLOOR, 'coverage constants')
    require(TRIM == (COVER - FLOOR) / FLOOR and JUMP * TRIM == F(2, 99), 'trim constants')
    require(JUMP / (JUMP - 1) == 3, 'geometric constant')
    require(COVER - 6 * JUMP * TRIM * (COVER - FLOOR) == CLAIM, 'final ratio arithmetic')
    require(CLAIM == F(1, 2) + F(17, 19800), 'strict improvement arithmetic')
    original = exhaustive((0, 2, 3, 4, 297, 300), 4)
    independent = exhaustive((-1, 0, F(4, 297), F(2, 3), 1, F(3, 2)), 4)
    require(original == independent == 32478, 'exhaustive tree count')
    special_histories()
    for category in ('trim_below', 'trim_equal', 'trim_above', 'record_free',
                     'record_constrained', 'record_equality', 'backup_equality',
                     'tied_champion', 'coverage_backup', 'coverage_untrimmed',
                     'coverage_trimmed', 'exceptional_discarded', 'exceptional_present',
                     'nonpositive'):
        require(COUNTS[category] > 0, 'untested case: ' + category)
    print(f'Rule: {original} original-alphabet and {independent} independent-alphabet '
          f'exhaustive prefixes; {COUNTS["prefixes"]} total audited prefixes.')
    print('Checked subset OPT, all capacities, no old-edge increases, all 200 color matchings, '
          'credits, coverage cases, historical charges, record sums and path matchings.')
    print('Case counters:', ', '.join(f'{k}={v}' for k, v in sorted(COUNTS.items()) if k != 'prefixes'))
    finite_grid_game()
    print(f'PASS: every independent finite check survived; exact claimed ratio {CLAIM} > 1/2. '
          'The infinite-input conclusion additionally uses the analytic proof.')


if __name__ == '__main__':
    main()
