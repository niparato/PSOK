"""Print the members of the symmetry class of a labeling that differ least from pi (the swap
permutation), to describe the class in the paper's terms (1-indexed, as strings like (29)).

  python3 nearest.py <m> <rho as m integers, 0-indexed>
"""
import sys

from classify import dihedral


def main():
    m = int(sys.argv[1])
    rho = list(map(int, sys.argv[2:2 + m]))
    D = dihedral(m)
    pi = tuple(i ^ 1 for i in range(m))
    orb = {tuple(a[rho[b[j]]] for j in range(m)) for a in D for b in D}
    dist = {r: sum(1 for j in range(m) if r[j] != pi[j]) for r in orb}
    best = min(dist.values())
    print(f"class size {len(orb)}, fewest positions differing from pi: {best}")
    for r in sorted(r for r in orb if dist[r] == best):
        print("".join(chr(ord('0') + x + 1) if x < 9 else chr(ord('a') + x - 9) for x in r),
              "differs at", [j + 1 for j in range(m) if r[j] != pi[j]])


if __name__ == "__main__":
    main()
