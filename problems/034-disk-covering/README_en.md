# Covering a disk with 45 or 57 congruent disks

Let $r(n)$ be the smallest common radius of $n$ freely placed closed disks covering the entire closed unit disk.

| Quantity | Earlier comparison | Certified here |
|---|---:|---:|
| Upper bound for 57 disks | 0.155455925 | 0.155328568064343211212451 |
| Upper bound for 45 disks | 0.175675625 | 0.175675624315663134838443 |
| Lower bound for 45 disks | 0.1709627633873856 | 0.171120001 |

The upper comparisons use the small-disk radii and centers in the October 2026 MinMax Arena archive. The 45-center construction refines the archived coordinates. A specific point in the unit disk is farther than 0.175675624670 from every old center, so the difference survives rounding of the published radius. The earlier 45-disk lower bound is the value obtained by specializing a general area inequality from work on 100 disks. The same inequality gives $r(57)>0.151115615647101$. Both optimal radii remain open. These bounds have not undergone peer review. [Frozen coordinates and radii](https://minmaxarena.com/data/editions/2026-10/circles-cover-disc.json) · [Earlier area inequality, Section 2](https://github.com/cjt42554-crypto/disk100-covering-certificates/blob/67ebf1c5776f72a7b7786a8655eed5463429ae55/certified_bounds_11323/working/disk100_certification_20261004/original/disk100_continued_proof/PROOF.md) · [Paper (PDF)](paper/main.pdf) · [Paper source](paper/main.tex)

The upper checker bisects closed rectangles until each lies inside a covering disk or strictly outside the unit disk. It needs 15,358 splits for 57 disks and 13,090 for 45. For the 45-disk lower bound, the verifier excludes all 42 possible boundary-arc counts, from 3 to 44. Three counts require a joint area estimate for adjacent arcs. [Proof and witness points](SOLUTION.md) · [45 centers](results/centers45.csv) · [57 centers](results/centers57.csv) · [Upper log](results/upper-results.jsonl) · [Lower log](results/lower-results.jsonl)

From this problem directory, run

```bash
python3 upper.py
python3 -m venv .venv
.venv/bin/python -m pip install python-flint==0.9.0
.venv/bin/python lower.py
```

Both verifiers write their summaries to standard output. The lower verifier also regenerates the angle-box records for 21, 22 and 23 arcs in `results/`. [Integer upper checker](upper.py) · [Interval lower checker](lower.py)
