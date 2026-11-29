# Six moves across a Hex strip of height five

## Question

Blue moves first and must connect the two boundary rows of an infinite five-row strip. How many Blue stones suffice against every Red defense? [Casco, Pacifico and Sanhueza](https://arxiv.org/abs/2607.28138) bounded this number between six and seven. It counts placements, not just cells on the final path.

## Answer

**Six stones suffice, and five do not.** From the center of a 5-by-7 window Blue can win by the sixth move. In a simulated game, replace any Red move outside the window or onto a fictitious Red stone by a move on a vacant cell inside. Every simulated Blue move remains legal. Conversely, a five-stone crossing would have to use every stone; the opening fixes five columns containing every such crossing. That would give an impossible five-move win on the 5-by-5 board.

[English paper (PDF)](paper/main.pdf) · [Paper sources](paper/) · [Detailed solution](SOLUTION.md). This result has not been peer reviewed.

## Verification

The independent checker tests all 35 openings without symmetry; only (2,3) wins in six moves (zero-based coordinates). [All-opening results](results/check_5x7_k6.txt). From this directory:

```sh
(cd ../../hex/check && cargo build --release)
../../hex/check/target/release/hexcheck 5 7 6 8 22
(cd ../../hex/solver && cargo build --release)
sh strip.sh
```
