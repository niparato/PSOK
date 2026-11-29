"""Verify the centre-opening strategy without using either search program."""
import json
from pathlib import Path

rows = json.loads(Path(__file__).with_name('strategy.json').read_text())
if any(not isinstance(row, list) or not row or any(type(x) is not int for x in row) for row in rows):
    raise ValueError('each row must contain integer cell and continuation indices')
adj = {i: {5*r+c for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1))
           if 0 <= (r := i//5+dr) < 5 and 0 <= (c := i%5+dc) < 5} for i in range(25)}


def path_lengths(stones):
    def walk(i, seen):
        if i >= 20:
            yield len(seen)
        for j in (adj[i] & stones) - seen:
            yield from walk(j, seen | {j})
    for i in stones & set(range(5)):
        yield from walk(i, {i})


def visit(index, stones):
    """Return every cell possibly played by Black from this entry onward."""
    i, *children = rows[index]
    if not (0 <= i < 25 and i not in stones and len(stones) < 8):
        raise ValueError('illegal or late black move')
    stones = stones | {i}
    lengths = list(path_lengths(stones))
    if lengths:
        if children or max(lengths) > 6:
            raise ValueError('bad first connection')
        return {i}
    if not children or any(not 0 <= j < index for j in children):
        raise ValueError('missing continuation')
    supports = [visit(j, stones) for j in children]
    if set.intersection(*supports):
        raise ValueError('a white move can block every continuation')
    return {i}.union(*supports)


if rows[-1][0] != 12:
    raise ValueError('not the centre opening')
visit(len(rows)-1, set())
print(f'{len(rows)} strategy entries verified: centre wins within 8, all simple paths at first connection have at most 6 cells')
