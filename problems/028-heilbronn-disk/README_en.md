# A lower bound for 17 points in a disk of area one

## Question

Place 17 points in the closed disk of area one. How large can the smallest of their 680 triangle areas be? Write $H(17)$ for the optimum.

## Answer

We give 17 points with rational coordinates whose smallest triangle has area strictly greater than **0.01699707165858357**. Fitting their minimum enclosing circle to the disk gives a configuration attaining 0.016997071658583579724…. These are lower bounds on $H(17)$. The optimum remains open. This manuscript has not been peer reviewed.

| Configuration | Minimum triangle area in the disk of area one |
|---|---|
| Lystad's published disk table, v1.2 | About 0.013683467539 |
| Stead's public 18 points, fitted to a disk and with any point deleted | Greater than 0.01693690811377 |
| Affine image of Stead's older 17-point coordinates | About 0.01696954567 |
| Present 17 points fitted to their minimum enclosing circle | 0.016997071658583579724… |

Lystad gives 0.042987881095… for a disk of radius one, which must be divided by $\pi$ here. The two Stead comparisons use coordinates originally published for the convex-region problem. See [Lystad's archive](https://doi.org/10.5281/zenodo.21751173), [Stead's 18-point file](https://math.tejstead.com/heilbronn/convex/18/points.csv) and the [fixed 17-point file](https://raw.githubusercontent.com/tejstead/heilbronn-site/05ceee7c0ee97ce9bf29f98671234a5716c93c9b/tests/fixtures/golden/convex-n17/coordinates.txt).

## Proof and verification

Exact determinants for every triple give exactly two minimizing triangles, $(6,11,14)$ and $(10,14,16)$. The circumcircle of points 3, 13 and 15 contains all 17 points. Its center is inside the triangle they span, proving that it is the minimum enclosing circle. The independent checker verifies all containments, the minimum over all 680 triangles, and the rescaled area using rational bounds on $\pi$. See the [paper](paper/main.pdf), [manuscript files](paper/), [proof](SOLUTION.md), [coordinates](results/points.json), [checker](check.py) and [reference output](results/run_check.txt).

## Reproduction

From this folder run the following command with Python 3.10 or later. It uses the standard library and reports the final area enclosure on its last line.

~~~sh
python3 check.py
~~~
