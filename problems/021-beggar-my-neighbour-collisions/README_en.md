# A terminating collision and a single-entry cycle in Beggar-My-Neighbour

## Question

Can two different trick-boundary states have the same successor in a game that *ends*? Can a cycle be reached by only one transient path from balanced deals with A leading? These are two trajectory types in [Andorno et al., Figure 15](https://arxiv.org/abs/2602.23406v2).

## Answer

**Both occur.** Two standard 52-card deals merge after one and two tricks, then play the same 24 tricks to termination. Terminating collisions also exist for every single-rank deck of size $4m$, $m\ge2$. With 12 cards, `1CC1CC/C1CC1C/A` (A's deck/B's deck/leader, top first) enters a known two-trick loop after one trick. None of the other 494 balanced A-leading deals reaches it. The uniqueness claim is for 12 cards, not the standard deck. [English paper with the deals (PDF)](paper/main.pdf) · [Paper sources](paper/)

## Verification and reproduction

Run `python3 verify_bmn.py` from this directory to replay the deals and check every 12-card start. `python3 bmn.py 12 1` gives the full small census; `python3 bmn52.py 50 12 1` repeats the bounded standard-deck search. [Replay](results/verify.txt) · [Census](results/run_census.txt)
