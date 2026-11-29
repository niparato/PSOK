# One backgammon roll can produce 2,226 different final boards

## Question

Count plays by their final positions, not by move order. In the [2002 discussion](https://bkgm.com/rgb/rgb.cgi?view+867), van den Doel found 2,220 plays of double ones and Zare found 2,226. Can any position and roll do better?

## Answer

**No.** For doubles from 1-1 through 6-6 the respective maxima are **2,226, 2,138, 2,052, 1,965, 1,869 and 1,761**. Counting departures along chains of points gives the upper bounds. Unequal dice, bar entry, possible bearing off and doubles with fewer than four usable moves each give at most 680 final boards. Six legal games from the standard start attain the six bounds.

[English paper (PDF)](paper/main.pdf) · [Source and bibliography](paper/) · [Proof in Japanese](SOLUTION.md). This result has not been peer reviewed.

## Verification

From this directory run `python3 doubles.py` to recompute the [upper bounds](results/run_doubles.txt), then `python3 witness.py` to replay the [game records](results/) and enumerate all legal final boards. [Replay output](results/run_witness.txt)
