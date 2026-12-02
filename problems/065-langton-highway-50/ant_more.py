"""Material for the 060 spec: a phase-shifted standard word, and a two-letter swap of the standard word that resets
the heading and drifts but fails Theorem 3.1 (a near-miss canary)."""
import json
import sys

sys.path.insert(0, sys.argv[1])
from ant_check import criterion, path  # noqa: E402  (ant_check runs its own self-check on import)

w = json.load(open(sys.argv[2]))['word']
shifted = w[52:] + w[:52]
print('shifted by 52 passes:', criterion(shifted, 0)[:2])
for i in range(104):
    for j in range(i + 1, 104):
        if w[i] != w[j]:
            v = list(w)
            v[i], v[j] = v[j], v[i]
            v = ''.join(v)
            ps, q = path(v)
            if q == 0 and ps[-1] != (0, 0):
                ok, why, _ = criterion(v, 0)
                if not ok:
                    print('swap', i, j, 'drift', ps[-1], why)
                    print('word', v)
                    sys.exit(0)
