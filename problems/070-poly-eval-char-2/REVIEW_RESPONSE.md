# Response to the outside review

The review found no gap in the mathematics and asked for three corrections of the comparison with earlier results.
All three are made in SOLUTION.md; the theorem for every degree is unchanged.

1. **Odd degrees in the paper.** The proof said the paper reports odd degrees "through 21, not 25". The quoted §6
   text says 21, but the abstract of the same arXiv version (v1) gives a schedule with an explicit inverse for every
   odd degree up to 25 and conjectures that every degree is possible. SOLUTION.md now states both and compares with
   the list up to 25.
2. **Even degrees 24 and 26.** The proof said the even range from 24 onwards is beyond the paper. Degrees 24 and 26
   already follow from the even lift applied to the paper's degree-23 and degree-25 circuits, whose inverses are
   polynomial. SOLUTION.md now says that the even range beyond the paper starts at 28.
3. **Degree 12.** The proof listed 12 among the small even degrees where its polynomial section is new. A globally
   polynomial degree-12 preprocessing already follows from the paper's other degree-11 circuit. SOLUTION.md now lists
   only 8 and 18 there.

## Second review

The second review again found no defect in the constructions and asked for these changes, now made:

4. **Scope of the claim.** The claim said "every monic polynomial", which goes beyond the odd construction. It now says, as the Result does, that the rational section is defined on a dense open set, and everywhere for even degrees; SOLUTION.md says the question of §6 is answered in the sense of the rational sections of §2.
5. **21 and 25.** SOLUTION.md now says that the v1 PDF text says 21 and the abstract on the arXiv listing page says 25.
6. **Sources of the earlier constructions.** SOLUTION.md cites the authors' companion repository at a fixed commit: `char2/verify_n23.py` and `char2/verify_n25.py` for degrees 23 and 25 (hence 24 and 26), and the Lean files `FastPoly/Examples/Char2Degree11Fast*.lean` for the degree-11 circuit behind degree 12.
7. **A comment in check.py** called 23 the first unlisted odd degree; it now says that the first odd degree beyond the paper's list is 27. The checks themselves are unchanged.

claim: In characteristic two, for every degree n >= 1 there is one fixed circuit topology with at most floor(n/2)+1 multiplications and a rational section in the sense of the paper's §2 (defined on a dense open set of monic polynomials of degree n) such that the circuit computes every monic polynomial in the domain of the section; for even n the section is a polynomial map defined on all monic polynomials.
