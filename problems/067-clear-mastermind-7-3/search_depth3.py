"""Run the verifier's exhaustive search (verifier/search.py) for 7 letters, 3 positions and at most 3 guesses.
Expected output: (7, 3, 3) none, that is, no strategy finds every secret within 3 guesses."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "verifier"))
from search import Search  # noqa: E402

s = Search(7, 3)
print("(7, 3, 3)", "exists" if s.solve(s.full, 3, root=True) else "none")
