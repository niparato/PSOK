# A six-cell winning path in five-by-five Hex

## Question

What is the least number of cells in a path Black can guarantee? In Campbell's length-limited Hex a long connection need not stop play. This differs from minimizing the number of moves to an ordinary Hex win.

## Answer

**$\lambda(5)=6$.** Campbell ruled out five. Starting in the centre, Black can connect by the eighth black move against every defence, with *all* simple crossings at first connection of length at most six. No other opening guarantees a short path, and seven moves do not suffice. This contradicts Campbell's Conjecture 19 at five and [Casco et al., v1, Theorem A](https://arxiv.org/abs/2607.28138v1); the ordinary move bound is $\delta(5)=7$. [English paper (PDF)](paper/main.pdf) · [Paper sources](paper/)

## Verification and reproduction

From this directory run:

```sh
python3 verify.py
node check_losses.js
```

The [strategy](strategy.json) gives a response avoiding every White reply. The separate [loss search](results/d1_losses.txt) uses all 106 minimal short crossings and allows play to continue after a long connection.
