"""Independent, exact review of the supplied contest and proof.

No solver modules are imported. Coordinates are absolute board points: White
moves up and Black down. Positions 0 and 26 denote bar and off for either side.
"""
from collections import Counter
from functools import lru_cache
from itertools import permutations
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
BAR, OFF = 0, 26


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def own_point(player, absolute):
    if absolute == BAR:
        return 25
    if absolute == OFF:
        return 0
    return 25 - absolute if player == 0 else absolute


def absolute_point(player, own):
    if own == 25:
        return BAR
    if own == 0:
        return OFF
    return 25 - own if player == 0 else own


def initial_position():
    # Standard opening setup, expressed directly in absolute coordinates.
    white = (1,) * 2 + (12,) * 5 + (17,) * 3 + (19,) * 5
    black = (6,) * 5 + (8,) * 3 + (13,) * 5 + (24,) * 2
    return white, black


def single_moves(position, player, die):
    """Enumerate all legal one-die transitions, independently of the score."""
    mine, theirs = position[player], position[1 - player]
    occupied = Counter(theirs)
    sources = {BAR} if BAR in mine else set(mine) - {OFF}
    answer = []
    for source in sorted(sources):
        distance = own_point(player, source)
        landing = distance - die
        if landing > 0:
            target = absolute_point(player, landing)
            if occupied[target] >= 2:
                continue
        else:
            remaining = [own_point(player, p) for p in mine if p != OFF]
            if max(remaining) > 6:
                continue
            if die > distance and max(remaining) > distance:
                continue
            target = OFF
        moved = list(mine)
        moved.remove(source)
        moved.append(target)
        enemy = list(theirs)
        hit = target != OFF and target in enemy
        if hit:
            enemy.remove(target)
            enemy.append(BAR)
        result = [None, None]
        result[player] = tuple(sorted(moved))
        result[1 - player] = tuple(sorted(enemy))
        answer.append((source, target, tuple(result), hit))
    return answer


def turn_optimum(position, player, roll):
    """Exhaust BOTH orders and all legal plays, including forced unused dice.

    The returned lexicographic score enforces maximum dice use and then the
    larger-die rule when just one of two unequal dice can be used.
    """
    dice = roll * 2 if roll[0] == roll[1] else roll

    @lru_cache(None)
    def visit(state, ordered):
        if not ordered:
            return (0, 0)
        die, rest = ordered[0], ordered[1:]
        possibilities = single_moves(state, player, die)
        if not possibilities:
            return visit(state, rest)
        scores = []
        for _, _, next_state, _ in possibilities:
            length, total = visit(next_state, rest)
            scores.append((length + 1, total + die))
        return max(scores)

    results = [visit(position, order) for order in set(permutations(dice))]
    best = max(results)
    return best, visit.cache_info().currsize


def parse_proof():
    text = (ROOT / 'PROOF.md').read_text(encoding='utf-8')
    rows = re.findall(r'^\|(\d+)\|([^|]+)\|([^|]+)\|\s*$', text, re.M)
    require([int(r[0]) for r in rows] == list(range(1, 12)), 'Proof rounds')
    turns = []
    for _, white, black in rows:
        for cell in (white, black):
            roll_text, sources_text = cell.split(';')
            roll = tuple(int(d) for d in roll_text.strip())
            require(len(roll) == 2 and all(1 <= d <= 6 for d in roll), 'Bad roll')
            sources_text = sources_text.strip()
            sources = [] if sources_text == '—' else [int(s) for s in sources_text.split(',')]
            turns.append((roll, sources))
    return turns


def parse_paper():
    """Read the ORIGINAL compact score, not a second copy of the proof table.

    Expand multi-die paths and (n) repetitions; keep printed hit annotations
    grouped, because '10/4*(2)' denotes two arrivals but only one hit.
    """
    turns = {}
    for line in (ROOT / 'paper.txt').read_text(encoding='utf-8').splitlines():
        match = re.match(r'^\s*(\d+)\.\s+(.+)$', line)
        if not match:
            continue
        round_number = int(match[1])
        cells = [c.strip() for c in match[2].split('\t') if c.strip()]
        continuation = cells[0] == '. . .'
        if continuation:
            cells = cells[1:]
        for index, cell in enumerate(cells):
            player = 1 if continuation else index
            roll_text, notation = cell.split(':', 1)
            roll = tuple(int(d) for d in roll_text.strip().split('-'))
            dice = roll * 2 if roll[0] == roll[1] else roll
            endpoints, groups = [], []
            notation = notation.strip()
            if notation != '—':
                for token in notation.split(','):
                    token = token.strip()
                    repeated = re.search(r'\((\d+)\)$', token)
                    repeats = int(repeated[1]) if repeated else 1
                    if repeated:
                        token = token[:repeated.start()]
                    nodes = token.split('/')
                    edge_indices = [[] for _ in nodes[1:]]
                    for _ in range(repeats):
                        source = 25 if nodes[0] == 'bar' else int(nodes[0])
                        for edge, node in enumerate(nodes[1:]):
                            clean = node.rstrip('*')
                            target = 0 if clean == 'off' else int(clean)
                            # Only doubles have compressed multi-die traversals.
                            while True:
                                die = dice[len(endpoints)]
                                next_point = max(0, source - die)
                                edge_indices[edge].append(len(endpoints))
                                endpoints.append((source, next_point))
                                source = next_point
                                if source == target:
                                    break
                                require(source > target > 0, 'Unexpandable paper path')
                    for edge, node in enumerate(nodes[1:]):
                        groups.append((edge_indices[edge], node.endswith('*')))
            key = (round_number, player)
            require(key not in turns, 'Duplicate paper row')
            turns[key] = (roll, endpoints, groups)
    require(set(turns) == {(r, p) for r in range(1, 12) for p in (0, 1)}, 'Paper score incomplete')
    return [turns[(r, p)] for r in range(1, 12) for p in (0, 1)]


def check_lower_bound():
    # Distance bands built as explicit sets rather than a ceiling formula.
    bands = ({0}, set(range(1, 7)), set(range(7, 13)), set(range(13, 26)))
    weight = {point: level for level, band in enumerate(bands) for point in band}
    transitions = 0
    for source in range(1, 26):
        for die in range(1, 7):
            target = max(0, source - die)
            high = 13 <= target <= 24
            require(weight[source] - weight[target] <= (0 if high else 1), 'Potential inequality')
            transitions += 1
        require(weight[25] >= weight[source], 'Opponent hit must not reduce weight')
    require(weight[0] == 0, 'Off weight')

    # Enumerate labelled first departures of the five original midpoint men.
    # Returning already-hit men and other arrivals are omitted: their presence
    # can only obstruct a first hit, so this is a valid upper-bound relaxation.
    pending = [(frozenset(range(5)), 0)]
    terminal_hits = []
    departures = 0
    while pending:
        remaining, hits = pending.pop()
        if not remaining:
            terminal_hits.append(hits)
            continue
        for label in remaining:
            rest = remaining - {label}
            pending.append((rest, hits))  # ordinary forward departure
            departures += 1
            if len(remaining) == 1:
                pending.append((rest, hits + 1))  # a first hit at the origin
                departures += 1
    require(max(terminal_hits) == 1, 'At most one first hit at the midpoint')
    white, black = initial_position()
    high_required = sum(p >= 13 for p in white) + white.count(12) - max(terminal_hits)
    work_required = sum(weight[p] for p in black)
    require((high_required, work_required) == (12, 32), 'Lower-bound totals')
    capacities = {}
    for first in (0, 1):
        maximum = 0
        for length in range(1, 22):
            black_turns = [t for t in range(length) if (first + t) % 2 == 1]
            capacity = sum(2 if t == 0 else 4 for t in black_turns)
            maximum = max(maximum, capacity)
            require(capacity < high_required + work_required, 'Short game not excluded')
        capacities[first] = maximum
    require(capacities == {0: 40, 1: 42}, 'Opening-order capacities')
    print(f'Lower bound: {transitions} point/die cases, 25 hit cases; '
          f'{len(terminal_hits)} labelled departure histories ({departures} edges).')
    print('Required Black steps: 12 high + 32 other = 44; <=21-turn capacities: 40 / 42.')
    return weight


def check_replay(weight):
    proof, paper = parse_proof(), parse_paper()
    require(len(proof) == len(paper) == 22, 'Turn count')
    require(proof[0][0][0] != proof[0][0][1], 'Opening doubles forbidden')
    state = initial_position()
    doubles = high = other = passes = searched = 0
    black_hits = white_hits = 0
    for turn, ((roll, sources), (original_roll, endpoints, hit_groups)) in enumerate(zip(proof, paper)):
        player = turn % 2
        require(all(side.count(OFF) < 15 for side in state), 'Play after game end')
        require(roll == original_roll, f'Roll differs from paper at turn {turn + 1}')
        dice = roll * 2 if roll[0] == roll[1] else roll
        doubles += roll[0] == roll[1]
        require(len(sources) in (0, len(dice)), 'Unexpected partial certificate turn')
        expected = [(p, max(0, p - d)) for p, d in zip(sources, dice)]
        require(expected == endpoints, f'Proof path differs from paper at turn {turn + 1}')
        optimum, visited = turn_optimum(state, player, roll)
        searched += visited
        used_score = (len(sources), sum(dice[:len(sources)]))
        require(used_score == optimum, f'Maximum-use / higher-die rule at turn {turn + 1}')
        hits = []
        before = sum(weight[own_point(1, p)] for p in state[1])
        for source, die in zip(sources, dice):
            options = [move for move in single_moves(state, player, die)
                       if move[0] == absolute_point(player, source)]
            require(len(options) == 1, f'Illegal source {source}, die {die}, turn {turn + 1}')
            _, target, state, hit = options[0]
            hits.append(hit)
            if player == 1:
                high += 13 <= target <= 24
                other += not (13 <= target <= 24)
                black_hits += hit
            else:
                white_hits += hit
            require(all(len(side) == 15 for side in state), 'Inventory changed')
            require(not ((set(state[0]) & set(state[1])) - {BAR, OFF}), 'Opposing occupancy')
        for indices, marked in hit_groups:
            require(sum(hits[i] for i in indices) == int(marked), f'Paper hit marks at turn {turn + 1}')
        if not sources:
            passes += 1
            require(BAR in state[player], 'Claimed bar pass without bar checkers')
            require(all(not single_moves(state, player, d) for d in dice), 'False forced pass')
            blocked = {d for d in set(dice)
                       if state[1 - player].count(absolute_point(player, 25 - d)) >= 2}
            require(blocked == set(dice), 'Claimed entry blocks')
        after = sum(weight[own_point(1, p)] for p in state[1])
        require(after >= before if player == 0 else before - after <= sum(q < 13 for _, q in endpoints),
                'Replay potential accounting')
    require(state[0] == (BAR,) * 15 and state[1] == (OFF,) * 15, 'Not an ultimate finish')
    require((doubles, high, other, passes) == (15, 12, 32, 7), 'Claimed counts')
    print(f'Replay: 22 turns, {doubles} doubles, {passes} forced passes; '
          f'Black {high} high / {other} other steps; hits Black/White {black_hits}/{white_hits}.')
    print(f'Original paper paths and hit marks match; exhaustive legal-turn enumeration: {searched} cached subproblems.')
    print('Final: Black 15 off, White 15 on bar. All independent checks PASS; minimum = 22 turns.')


def main():
    weight = check_lower_bound()
    check_replay(weight)


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print(f'FAIL: {type(error).__name__}: {error}')
        raise
