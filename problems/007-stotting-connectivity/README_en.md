# Choosing the order changes the winner of the connectivity game

## Question

Maker tries to claim the edges of a spanning tree. Each player claims one free edge per round. Ordinary Breaker plays first; stotting Breaker chooses before **each** round who plays first. [Carmesin and Mogge, Section 3](https://arxiv.org/abs/2605.29851v1) ask whether a natural ordinary Maker win can become a stotting loss.

## Answer

**Yes, already on the complete graph on four vertices.** More generally, if the edges of a graph on $n\ge4$ vertices partition into two spanning trees, ordinary Maker wins but stotting Breaker wins. Parallel edges are allowed. Maker has exactly $n-1$ claims and cannot afford a cycle. With three Maker components and five free edges, Breaker can either isolate a component or reserve an internal edge for Maker's last move. The argument uses the freedom to choose the order adaptively; it does not compare threshold biases.

[English paper (PDF)](paper/main.pdf) · [Paper sources](paper/) · [Endgame proof](SOLUTION.md). This result has not been peer reviewed.

## Verification

The [Python checker](check.py) verifies the separation on the four-vertex connectivity board and on the five-vertex triangle board by minimax over both round orders. [Recorded output](results/run_check.txt). The [48 sampled tight boards](results/run_random_tight.txt) also show the separation; the samples are not needed for the theorem. From this directory:

```sh
python3 check.py
cargo build --release
sh connectivity.sh
sh natural.sh
python3 random_tight.py target/release/stott 5 8 12 1
```
