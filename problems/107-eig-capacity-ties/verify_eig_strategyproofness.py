#!/usr/bin/env python3
"""Independent exhaustive checks of the repaired PSOK 107 EIG (Python 3.12+).

No imports from PSOK; no floating-point arithmetic. Every report vector is
labeled, even though truthful profiles are sorted by permutation symmetry.
Run: py -3.12 verify_eig_strategyproofness.py > results/eig_strategyproofness_results.json
"""
import json
import sys
from collections import Counter
from functools import cache
from itertools import combinations_with_replacement, product

GRID = (0, 1, 2, 3)
if not __debug__:
    raise SystemExit("Run without -O; assertions are verification checks.")


def capacities(n):
    for small in range(n // 2, n):
        for large in range(small, n):
            if small + large >= n:
                yield small, large


@cache
def repair(r, small, large, tie):
    """Return (ordered positions, assigned positions by ID, capacities by side).

    Compute the full-load version of the rank-count repair, independently of
    the original implementation. For right ties, use right ties both in
    calculating the loads and in assigning agents. At co-location place the
    large capacity left and fill it first by ID (the costs are invariant).
    """
    n = len(r)
    s = sorted(r)
    a, b = s[n - large - 1], s[large]
    if a == b:
        side = tuple(i >= large for i in range(n))
        cap = (large, small)
    else:
        # 0 = left, 1 = right; nearest REPORT, not actual location.
        side = tuple(
            int(abs(t - b) < abs(t - a)
                or (tie == "right" and abs(t - b) == abs(t - a)))
            for t in r
        )
        right = sum(side)
        left = n - right
        # Cross-check the rank-count formula (one-based bounds in SOLUTION).
        q = n - large - 1
        if tie == "left":
            n1 = sum(2*s[j] <= a+b for j in range(n-large-1, n))
            n2 = sum(2*s[j] > a+b for j in range(large+1))
        else:
            n1 = sum(2*s[j] < a+b for j in range(n-large-1, n))
            n2 = sum(2*s[j] >= a+b for j in range(large+1))
        assert (n1, n2) == (left-q, right-q)
        cap = (large, small) if left >= right else (small, large)
    right = sum(side)
    assert n-right <= cap[0] and right <= cap[1], (r, cap, side)
    assert sorted(cap) == [small, large]
    assigned = tuple((a, b)[j] for j in side)
    assert all(abs(t-y) == min(abs(t-a), abs(t-b))
               for t, y in zip(r, assigned))
    return (a, b), assigned, cap


def costs(x, assigned):
    return tuple(abs(t-y) for t,y in zip(x, assigned))


def rank_projection(t, others, k):
    """Projection for one-based rank k, with unbounded end intervals."""
    s = sorted(others)
    if k > 1:
        t = max(t, s[k-2])
    if k <= len(s):
        t = min(t, s[k-1])
    return t


def check_witnesses(x, r, old, new, before, after, changed):
    """Check the count-crossing lemma, not merely the GSP conclusion."""
    for old_k, new_k in zip(old, new):
        if new_k < old_k:
            if not any(x[i] >= old_k and r[i] <= new_k
                       and after[i] > before[i] for i in changed):
                return False
        elif new_k > old_k:
            if not any(x[i] <= old_k and r[i] >= new_k
                       and after[i] > before[i] for i in changed):
                return False
    return True


def masks_containing(base, allmask):
    extra = allmask ^ base
    subset = extra
    while True:
        mask = base | subset
        if mask:
            yield mask
        if subset == 0:
            break
        subset = (subset - 1) & extra


def check_grid(tie, grid=GRID, ns=range(2, 6)):
    result = []
    for n in ns:
        tally = Counter({key: 0 for key in (
            "profile_pairs", "nonidentity_pairs", "unilateral_deviations",
            "SP_violations", "indifferent_unilateral_deviations",
            "coalition_deviations", "weak_GSP_violations",
            "strong_GSP_violations", "endpoint_changes",
            "endpoint_witness_failures", "cost_nonbossiness_violations",
            "all_changers_weak_pairs", "all_changers_weak_strict_benefit_pairs",
        )})
        report_vectors = list(product(grid, repeat=n))
        allmask = (1 << n) - 1
        for small, large in capacities(n):
            for x in combinations_with_replacement(grid, n):
                old, assigned, _ = repair(x, small, large, tie)
                before = costs(x, assigned)
                for r in report_vectors:
                    new, assigned_r, _ = repair(r, small, large, tie)
                    after = costs(x, assigned_r)
                    tally["profile_pairs"] += 1
                    changed = [i for i in range(n) if x[i] != r[i]]
                    if not changed:
                        assert old == new and before == after
                        continue
                    tally["nonidentity_pairs"] += 1
                    d = sum(1 << i for i in changed)
                    weak = sum(1 << i for i in range(n) if after[i] <= before[i])
                    strict = sum(1 << i for i in range(n) if after[i] < before[i])
                    if len(changed) == 1:
                        i = changed[0]
                        tally["unilateral_deviations"] += 1
                        tally["SP_violations"] += after[i] < before[i]
                        tally["indifferent_unilateral_deviations"] += after[i] == before[i]
                        others = x[:i] + x[i+1:]
                        for k, y, yp in zip((n-large, large+1), old, new):
                            assert y == rank_projection(x[i], others, k)
                            assert yp == rank_projection(r[i], others, k)
                            assert abs(x[i]-y) <= abs(x[i]-yp)
                    if old != new:
                        tally["endpoint_changes"] += 1
                        tally["endpoint_witness_failures"] += not check_witnesses(
                            x, r, old, new, before, after, changed
                        )
                    if d & weak == d:
                        tally["all_changers_weak_pairs"] += 1
                        tally["all_changers_weak_strict_benefit_pairs"] += bool(strict)
                        tally["cost_nonbossiness_violations"] += (
                            old != new or before != after
                        )
                    # Enumerate every actual coalition C containing every changed
                    # identity, including truthful members and beneficiaries.
                    for c in masks_containing(d, allmask):
                        tally["coalition_deviations"] += 1
                        tally["weak_GSP_violations"] += c & strict == c
                        tally["strong_GSP_violations"] += (
                            c & weak == c and bool(c & strict)
                        )
        for key in ("SP_violations", "weak_GSP_violations",
                    "strong_GSP_violations", "endpoint_witness_failures",
                    "cost_nonbossiness_violations",
                    "all_changers_weak_strict_benefit_pairs"):
            assert tally[key] == 0, (tie, n, key, tally[key])
        result.append({"n": n, "capacity_pairs": list(capacities(n)), **tally})
    return result


def boundary_examples(tie):
    """Explicit examples of stronger, false notions; same identities throughout."""
    # Both coalition members change reports. Allowing self-selection of
    # the nearest facility to the TRUE location changes the model.
    x, r, c = (1, 2, 2, 2), (0, 1, 2, 2), (0, 1)
    old, a, _ = repair(x, 2, 2, tie)
    new, b, _ = repair(r, 2, 2, tie)
    before, actual_after = costs(x, a), costs(x, b)
    free_after = tuple(min(abs(t-y) for y in new) for t in x)
    assert all(free_after[i] <= before[i] for i in c)
    assert any(free_after[i] < before[i] for i in c)
    assert any(actual_after[i] > before[i] for i in c)
    # Side payments/aggregate improvement: all 3 coalition members misreport.
    x2, r2, c2 = (0, 4, 4, 8), (0, 3, 5, 5), (1, 2, 3)
    _, a2, _ = repair(x2, 2, 3, tie)
    _, b2, _ = repair(r2, 2, 3, tie)
    pre2, post2 = costs(x2, a2), costs(x2, b2)
    assert sum(post2[i] for i in c2) < sum(pre2[i] for i in c2)
    assert any(post2[i] > pre2[i] for i in c2)
    # Indifferent agent can alter capacity placement/assignment.
    x3, r3 = (0, 1, 2), (0, 2 if tie == "left" else 0, 2)
    old3, a3, cap3 = repair(x3, 1, 2, tie)
    new3, b3, cap3p = repair(r3, 1, 2, tie)
    assert old3 == new3 and costs(x3, a3) == costs(x3, b3)
    assert a3 != b3 and cap3 != cap3p
    return {
        "free_true_nearest_not_strong_GSP": {
            "x": x, "r": r, "capacities": (2, 2), "coalition_0_based": c,
            "old_endpoints": old, "new_endpoints": new,
            "before": before, "assigned_after": actual_after, "free_after": free_after,
        },
        "aggregate_coalition_cost_not_strategyproof": {
            "x": x2, "r": r2, "capacities": (2, 3), "coalition_0_based": c2,
            "before": pre2, "after": post2,
        },
        "strict_truthfulness_and_full_outcome_nonbossiness_false": {
            "x": x3, "r": r3, "capacities": (1, 2),
            "before": costs(x3, a3), "after": costs(x3, b3),
            "old_assignment_positions": a3, "new_assignment_positions": b3,
            "old_capacity_placement": cap3, "new_capacity_placement": cap3p,
        },
    }


def main():
    data = {"python": sys.version.split()[0], "grid": GRID,
            "n": [2, 3, 4, 5],
            "counts_include_identity_profile_pairs": True,
            "coalition_counts_exclude_identity_profile_pairs": True,
            "results": {}}
    for tie in ("left", "right"):
        rows = check_grid(tie)
        keys = [k for k in rows[0] if k not in ("n", "capacity_pairs")]
        totals = {key: sum(row[key] for row in rows) for key in keys}
        assert totals["profile_pairs"] == 316_320
        data["results"][tie] = {"by_n": rows, "totals": totals,
                                "boundary_examples": boundary_examples(tie)}
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
