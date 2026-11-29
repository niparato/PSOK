# SignSGD can diverge with affine variance constant below $2n^2$

## Question

SignSGD samples one of $n$ smooth component losses uniformly and takes a step of length $\eta_0/\sqrt{k}$ opposite the sampled gradient sign on the line. The mean loss $\ell$ is bounded below, and the sum of squared component gradients is bounded by $D_1\|\nabla\ell\|^2+D_0$. Can the algorithm diverge for $n<D_1<2n^2$? [Zhang, Remark 5](https://arxiv.org/abs/2608.16760v1)

## Answer

**Yes.** For $n=3$, take quadratic losses with gradient coefficients $51/50,-1/100,-1/100$. The mean is $x^2/6$ and the variance bound holds with $D_0=0$, $D_1=46827/5000$. Two of the three signs point against the mean gradient. Starting at $x_1=\pi$ with $\eta_0=1$, the distance from zero divided by $\sqrt{k}$ tends to $2/3$ almost surely. Both loss and mean gradient magnitude tend to infinity.

For $n\ge3$, let $p=\lceil n/2\rceil-1$. On the line this gradient-divergence event is possible above $D_1=n^2/p$ and has probability zero below it. At equality, divergence is possible for every $D_0>0$, but not for $D_0=0$. The exclusion does **not** imply bounded iterates. In two dimensions, tied coordinate votes give examples for every even $n\ge4$ and $D_1>2n$, including $n=4$, $D_1=13$. These results concern the sign update, not Adam with positive second-moment memory. [English paper (PDF)](paper/main.pdf) · [Paper sources](paper/) · [Japanese proof](SOLUTION.md). This result has not been peer reviewed.

## Verification

From this directory run the following with Python 3 (standard library only):

```sh
python3 signsgd.py
```

The script computes the quadratic ratios with exact fractions. It also reports finite trajectories and random slope tests; those illustrate the proof but cannot establish an almost-sure limit. [Checker and simulations](signsgd.py) · [Recorded output](results/run.txt)
