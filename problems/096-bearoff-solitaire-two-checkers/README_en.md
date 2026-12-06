# Two checkers and one two-faced die

## Question

Shalosh B. Ekhad and Doron Zeilberger, How to Play Backgammon (if you must) and how to Research it (if you have time), The Personal Journal of Shalosh B. Ekhad and Doron Zeilberger, November 15, 2005. [Official article page](https://sites.math.rutgers.edu/~zeilberg/mamarim/mamarimhtml/sheshbesh.html), [paper PDF](https://sites.math.rutgers.edu/~zeilberg/mamarim/mamarimPDF/sheshbesh.pdf). The original question is quoted in [SOLUTION.md](SOLUTION.md).

## Answer and method

For two checkers and a fair two-faced die, we give exact optimal expected lifetimes under both early-bearoff and all-home rules. A pooled-distance lower bound and a pathwise policy prove the early-bearoff formula; a recurrence handles the exceptional all-home strip. See the complete proof in [SOLUTION.md](SOLUTION.md) and the paper in [paper/](paper/).

## Reproduction

Run from this folder:

```text
py -3.12 check.py
py -3.12 indep_check.py
```

Outputs are in [results/](results/).

## Checks and reviews

Both checkers pass. The independent audit checks 861 symmetry-reduced states per rule setting (3,444 across four settings), 6,880 state/roll pairs, scalar identities through 200, 10,923 exhaustive start/string cases through total distance 10, and 43,692 legal policy runs. These finite checks supplement, rather than replace, the proof.

The round-2 source-correspondence issue is resolved by the public [Sulam source](https://sites.math.rutgers.edu/~zeilberg/tokhniot/Sulam): `Moves` generates exactly the early-bearoff, usual-oversize successors; `BestMove` minimizes the continuation cost; `EL` averages these minima and adds one, with terminal value zero. Induction on total distance proves equality of all values, not just the checked positions. The article's printed `max` differs from the implementation's minimization: at (1,2), the respective values are 5/2 and 9/4. We do not assert an author-issued correction.

The review compared Zeilberger's 2013 [Experimental Mathematics: Games! materials](https://sites.math.rutgers.edu/~zeilberg/math640_13.html): February 21 uses checker counts at two home points, while February 25 gives dynamic programming for more general configurations. It also compared Ross–Benjamin–Munson, *Estimating Winning Probabilities in Backgammon Races*, on ordinary races, single-checker approximations and winning probabilities. No matching closed form was found in those comparisons or within the review's search; this is not a proof of priority. Details and links are in [SOLUTION.md](SOLUTION.md).

## Limitations

We settle the explicitly mentioned two-faced-die case for all nonnegative distances, not the general-r request. The all-home theorem is an explicitly defined extension: `BearoffOneDie` instead inputs a vector of home-point checker counts and uses its length as the number of die faces, so we do not identify it with our arbitrary-distance all-home game. No person has peer reviewed this work.
