# Fixed circuits with rational preprocessing in characteristic two

Ahle–Knudsen, *Fast Evaluation of Polynomials with Rational Preprocessing*, §6, **“Constructions for characteristic 2”** (unnumbered open problem; mathematical typography restored):

> Our main construction relies on the identity $(a+b)^2 = a^2 + 2ab + b^2$, which fails in characteristic 2 since $2ab = 0$. Does one fixed circuit topology with rational preprocessing achieve $\lfloor n/2\rfloor + 1$ multiplications in characteristic 2? We currently give such fixed constructions, with explicit inverses, only at odd degrees up to 21 (Section A; Section J for degree 5).

**Result.** For every $n\ge1$ one fixed topology uses at most $\lfloor n/2\rfloor+1$ products and has a rational section over $\mathbb F_2$ in the sense of §2, with an everywhere-defined polynomial inverse in the even-degree construction.

**Model and comparison.** In §2 the online circuit takes $x$ and preprocessed parameters; addition, subtraction and multiplication by a *fixed* field constant are free in the multiplication count. Unlike a count charging only nonscalar products, even a parameter times $x$ counts. Preprocessing is a rational section of the map sending the parameters to the nonleading coefficients: substitution must give the prescribed monic polynomial **as a formal polynomial**, not just its values on the field. Section 2 defines a rational section on a Zariski-open set, explicitly distinguishing this from everywhere-defined preprocessing (pp. 4–5). The even constructions have no exceptional inputs; some odd constructions below exclude a hypersurface. All the formulas commute with field extension.

The distinction here is the field and the section, not the finite-field count for octics. The even lift in §2.2 applied to the septic of Appendix A already gives five products for octics over perfect fields. Checking the inverse in Appendix A, Lemma 4, its $b$ pivot requires a square root of the coefficient of degree five of the septic. This is not a rational function of generic coefficients: in a rational-function field the order of a square at the divisor defined by that coefficient is even, whereas the order of the coefficient is one. The coefficient need not even be a square over an imperfect field. Remark 1 explicitly distinguishes this use of inverse Frobenius from rational maps. I checked Theorem 1's field hypothesis, the separate septic base in Appendix C.5.2 (which excludes characteristic two), the degree list and decoders in Appendix A, and the quintic in Appendix J. They do not furnish the polynomial octic section proved here. The text of the v1 PDF that we read (§6, quoted above) says odd degrees up to 21, while the abstract on the arXiv listing page gives schedules, each with an explicit inverse, for every odd degree $n\le25$ and conjectures that $\lfloor n/2\rfloor+1$ multiplications are possible for all $n$. The constructions for the odd degrees 5 to 25 are in the authors' companion repository github.com/thomasahle/fast-polynomials at commit 09a36b0 (13 October 2026), folder `char2/` (`verify_n23.py` and `verify_n25.py` for the largest two). We compare with this larger list. The theorem here answers the question of §6 for every $n$ in the sense of the rational sections of §2: for odd $n$ the section is defined on a dense open set, and an everywhere-defined odd construction is not claimed. The issue in the quoted identity is the *loss of the mixed term*, not failure of the binomial theorem.

### Coverage and comparison

| Degree | Products here | Circuit below | Relation to the paper |
|---|---:|---|---|
| 2, 4, 8 | 2, 3, 5 | Elementary; octic base | 2 and 4 elementary; 8 improves the field/section, as above |
| $n=2m\ge6$, $m$ odd | $m+1$ | Quadratic change of variable | Includes 6, **10**, **14**, 18, 22, 26, … |
| $n=3m\equiv0\pmod{12}$, $m\ge4$ | $3m/2+1$ | Cubic head | Includes 12, 24, 36, … |
| $n=3m+1\equiv4\pmod{12}$, $m\ge5$ | $(3m+3)/2$ | Four high pivots | Includes 16, 28, 40, … |
| $n=3m+2\equiv8\pmod{12}$, $m\ge6$ | $(3m+4)/2$ | Shifted cubic head | Includes 20, 32, 44, … |
| Odd $n=2k+1$ | at most $k+1$ | Small bases; three radix schedules below | Covers the unbounded odd range with rational functions, not inverse Frobenius |

More precisely, applying the paper's even lift $xQ+c$ to its odd circuits gives the **count** through 22 over perfect fields. Its odd decoders at 7, 11 and 17 use inverse Frobenius (Appendix A, Lemmas 4, 5 and 8); thus among the small even degrees our field-uniform polynomial section at **8 and 18** does not already follow from those lifts. At 12 a globally polynomial preprocessing already follows from the even lift of another degree-11 circuit of the authors, formalized in Lean in the authors' companion repository github.com/thomasahle/fast-polynomials at commit 09a36b0 (13 October 2026) (`FastPoly/Examples/Char2Degree11Fast*.lean`, with the inverse in `Char2Degree11FastInverse.lean`), so 12 is not an improvement. At 10 and 14 the count *and* polynomial preprocessing already follow from the paper (degree 9 and 13); these are different circuits, not new degree bounds. The same qualification applies at 16, 20 and 22. Degrees 24 and 26 already follow from the even lift applied to the authors' degree-23 and degree-25 circuits (in the authors' companion repository github.com/thomasahle/fast-polynomials at commit 09a36b0 (13 October 2026), `char2/verify_n23.py` and `char2/verify_n25.py`), whose inverses are polynomial; the even range **from 28 onwards** is beyond the paper's list and its even lifts. There is no optimality claim here. The choices of schedules below depend on $n$ alone.

## Base cases: 2, 4, 8

For degree two use $x^2+ax+b$ (two products); for degree four use monic Horner evaluation (three products). Their keys are the coefficients. Here is the degree-eight base case from the first result.

Let $F$ be any field of characteristic two. Use the following five products, in the order shown. The eight independent parameters are $a,e,k,d,h,f,g,i\in F$.

$$
\begin{aligned}
 Y &= x(x+a),\\
 Z &= xY,\\
 T &= (Z+d)(Z+Y+k+d),\\
 U &= (Y+e)(T+f),\\
 V &= (Z+g)(x+h),\qquad P=U+V+i.
\end{aligned}
$$

The two occurrences of $d$ in the third line separate two offsets that would otherwise affect the same coefficient. Indeed, with $B=Z^2+YZ$ and $m=d(k+d)$ the identity is $T=B+kZ+dY+m$. Use auxiliary coordinates $s=f+m$ and $w=i+gh$. Switching between $(s,w)$ and $(f,i)$ in preprocessing is polynomial in either direction. Neither $B$ nor $m$ nor $gh$ is an extra online product. The formal output is

$$
 P=YB+xZ+eB+k(Y+e)Z+d(Y+e)Y+hZ+s(Y+e)+gx+w. \tag{1}
$$

### Octic inverse

Write the target as $D=x^8+\sum_{j=0}^7 c_jx^j$. The polynomials $Y,Z$ are monic of degrees two and three. In $B$, the degree-six coefficient is one and the degree-five coefficient is one: $Z^2$ has no odd powers in characteristic two, while $YZ$ is monic of degree five. Thus $YB+xZ$ is monic of degree eight with degree-seven coefficient $1+a$. The other terms in (1) have degree at most six. Set $a=c_7+1$, form $Y,Z,B$ offline and start the residual $L=D-(YB+xZ)$, of degree at most six.

Use the following rows in order. In a row $(j,u,H)$ set $u=[x^j]L$ and replace $L$ by $L-uH$.

| $j$ | $u$ | $H$ |
|---:|:---:|:---|
| 6 | $e$ | $B$ |
| 5 | $k$ | $(Y+e)Z$ |
| 4 | $d$ | $(Y+e)Y$ |
| 3 | $h$ | $Z$ |
| 2 | $s$ | $Y+e$ |
| 1 | $g$ | $x$ |
| 0 | $w$ | $1$ |

All seven polynomials in the last column are monic of the indicated degrees: adding a constant to $Y$ does not change its leading term, and degrees add for these monic products. Each column entry uses only already recovered data (in particular $e$ is known before it is used). Consequently each update zeros its indicated coefficient without changing any higher coefficient. This induction works also for a zero residual or a zero pivot *value*: there is no division by the value. After the last row $L=0$. Return $f=s+d(k+d)$ and $i=w+gh$, keeping the other six parameters. Equation (1) now gives $P=D$. Conversely each row was forced for any parameters yielding $D$, so this is even a two-sided polynomial inverse. The count is $5=\lfloor8/2\rfloor+1$. No restriction on the size of $F$ or its square map was used. This finishes the octic base.

## A shared chain for two monic polynomials

The useful saving is that a chain for a monic polynomial can also encode a *second* monic polynomial, one degree lower, with no further product. In this lemma use a formal variable $y$; later it can itself be the output of a gate. All signs in the proof are plus in characteristic two. Write $[j]B=[y^j]B$ (or $[x^j]B$ when the variable is $x$).

**Pair lemma.** For $m\ge2$ set
\[
 C_1=y,\qquad C_j=(y+t_j)(C_{j-1}+v_j)\quad(2\le j\le m),\qquad t_2=0.
\]
The outputs $A=C_m+e$ and $L=\sum_{i=1}^{m-1} C_i+h$ parametrize with polynomial inverse **all** pairs monic of degrees $m,m-1$, respectively. There are $m-1$ products. Here and below a fixed zero is not a key.

To invert, put $D_i=C_i+C_i(0)$, and $w_j=C_{j-1}(0)+v_j$. Then
\[
 D_j=(y+t_j)D_{j-1}+w_j y.
\]
Start with $D_m=A+A(0)$ and $V=L$. For $j=m,m-1,\ldots,3$, $V$ represents $\sum_{i<j}D_i$ up to a constant. Its coefficient at $j-2$ is $[j-2]D_{j-1}+1$, since $D_{j-2}$ is monic. The coefficient $[j-1]D_j$ is $[j-2]D_{j-1}+t_j$ (here $j-1>1$). Thus set
\[
 t_j=[j-1]D_j+[j-2]V+1.
\]
Divide $D_j$ by $y+t_j$ with remainder. Its monic quotient is $D_{j-1}+w_j$: take its constant as $w_j$, clear that constant to obtain $D_{j-1}$, and add $D_{j-1}$ to $V$. This reconstruction works even for arbitrary input pairs: the remainder in this division is forced by $D_j(0)=D_{j-1}(0)=0$, so the displayed identity for $D_j$ holds. The update cancels the leading term of $V$ and leaves coefficient one at $j-2$ by the choice of $t_j$. Thus at $j=2$ we have a monic quadratic $D_2$ of constant zero and $V=y+\text{constant}$; take $w_2=[1]D_2$ and $D_1=y$. Now in increasing order return $v_j=w_j+C_{j-1}(0)$ with $C_1(0)=0$, $C_j(0)=t_j w_j$. Return $e=A(0)+C_m(0)$ and $h=L(0)+\sum_{i<m} C_i(0)$. The identities reconstruct both outputs including constants, and each choice was forced. All quotient operations here and below are long divisions by **monic** polynomials: they use only additions and multiplications in the coefficients.

### Degrees twice an odd number

Let $n=2m$ with odd $m\ge3$. Use the pair circuit in $y=x(x+\alpha)$ and return $A(y)+xL(y)$. This takes $1+(m-1)+1=m+1$ products. For target $P$, set $\alpha=[2m-1]P+1$. Indeed $y^m$ contributes $m\alpha=\alpha$ at that row and $xL(y)$ contributes one. Repeated monic division by $y=x^2+\alpha x$ (as a polynomial in $x$) writes $P$ uniquely in powers of $y$ with remainders $a_i+x l_i$ of degree less than two. The last quotient after $m$ divisions is 1. Grouping the remainders gives $P=A(y)+xL(y)$ with $A$ monic of degree $m$, and $L$ of degree at most $m-1$. Comparing the coefficient at $2m-1$ shows $l_{m-1}=1$. Apply the pair inverse. In particular no root extraction was used to split into the two components.

## Multiples of four: common parts of the three schedules

After the base cases let $4\mid n$, $n\ge12$, and write $n=3m+\delta$ with $\delta\in\{0,1,2\}$. The minimal $m$'s are respectively $4,5,6$ and the parities are even, odd, even. Use the chain of the pair lemma with $y=x$ and additionally **fix $t_m=0$**. We have available
\[
 S=C_{m-1}+v_m,\qquad H=C_m=xS,\qquad L=\sum_{i<m}C_i+h.
\]
Use one product for a monic degree-$m$ correction $R=(x+z)L+r$. The output always has the form $P=A K+R$ for a monic $A$ of degree $m$. The following rules are used in each inverse.

1. **Leading cube rule.** Let $M$ be an unknown monic polynomial of positive degree $d$, and $F$ a known monic polynomial of degree $s$. The row at $s+2d+j$ of $FM^3$, for $0\le j<d$, equals $[j]M$ plus its baseline evaluated with coefficients of $M$ at degrees $\le j$ zero. In fact a change $D$ of degree $\le j$ contributes $F(M^2D+MD^2+D^3)$, since $3=1$ in the field. Only the first term can reach that row, and its coefficient there is $[j]D$, since $d+2j,3j<2d+j$. Thus descending subtraction of the baseline is an explicit polynomial inverse for as many leading rows as specified, even when $[j]D=0$.
2. **Recover the low chain.** Once $A,H$ are known, $R=A+\operatorname{rem}(P,A)$ is the unique monic degree-$m$ polynomial congruent to $P$ modulo $A$, and $K=(P+R)/A$. Put
\[
 z=[m-1]R+[m-1]H+1.
\]
Divide $R$ by $x+z$ to get $L$ and scalar remainder $r$. This $L$ is monic of degree $m-1$, with $[m-2]L=[m-1]H+1$. Therefore the pair inverse on $(H,L)$ **does** produce $t_m=0$; its final constant $e=0$ since $H(0)=C_m(0)=0$. This gives all chain keys and $h,z,r$. Conversely these formulas are forced for the given circuit. In particular $S=H/x$ is known in preprocessing (just drop a zero constant); it costs no online product to take the sum $C_{m-1}+v_m$.
3. **Paired offsets.** For any even-length index interval $I=[l,h']$ below, pair its ends, working inwards. Use one product per pair, and write
\[
 U_I=k+\sum_{i<j,\ i+j=l+h',\ i,j\in I}(C_i+u_i)(C_j+v'_i),\qquad B_I=\sum_{\rm pairs} C_i C_j.
\]
Only $U_I$ is used online. Offline $U_I+B_I$ has one arbitrary scalar times each $C_i$, $i\in I$, plus the constant $k+\sum u_i v'_i$. The scalar on $C_j$ is $u_i$, that on $C_i$ is $v'_i$. For any specified monic column of degree $i$, to **peel** it from a residual of degree $\le i$ take the residual's coefficient at $i$ as the scalar and subtract that multiple of the column. It leaves degree $<i$. After peeling all the indicated columns and accounting for any other specified constant, add $\sum u_i v'_i$ to the final constant to recover $k$. In particular we never divide by an offset. Each term of $B_I$ is monic of degree $l+h'$, even if their sum cancels there.

In the following formulas all lower-case offsets (except those fixed explicitly) are independent circuit parameters. All baselines, quotients, coefficient extractions and peeling steps are **offline**.

### $\delta=0$: $n=3m$

Take $A=H$, $I=[2,m-1]$, and
\[
 K=(H+u)(H+x+u+q)+U_I.
\]
In $P$ the terms of degree $>2m$ are exactly those of $H^3$ up to one correction: add $1+(m-2)/2$ in the field to row $2m+1$. Indeed $xH^2$ contributes one there and each $H C_i C_j$ contributes one there; all other terms have degree at most $2m$. Use the leading cube rule for $H$, down to its linear coefficient, setting its constant to zero. Recover the low chain. From $K$ subtract $H(H+x)+B_I$. The residual is
\[
 qH+ux+u(u+q)+(U_I+B_I).
\]
Peel $H$ at $m$, all pair columns descending from $m-1$ to 2, and $x$ at 1. Correct the constant by $u(u+q)$ and the pair constants. These rows invert the circuit for every target: clearing the high rows left exactly the degree-$\le m$ residual after division and subtraction. The count is $m-1+1+1+(m-2)/2+1=3m/2+1$ (chain, $R$, inner product gate, pairs, outer product).

### $\delta=2$: $n=3m+2$

Use $A=H+e$, $I=[1,m-2]$, and
\[
 J=x(A+b),\qquad K=(J+u)(J+S+q+u)+U_I.
\]
Here $S=(A+e)/x$. At rows $\ge2m+2$, $P$ agrees with $(x^2+1)A^3$. Indeed its two high terms are $x^2 A^3+x A^2 S=(x^2+1)A^3+e A^2$. In $K$ the other terms besides $(xA)(xA+S)$ have degree at most $m+1$: the largest possible offset column is $xA$ and the pair baselines have degree $m-1$. Use the cube rule down to $[0]A$, set $e=A(0)$, $H=A+e$, and recover the low chain.

From $K$ subtract $(xA)(xA+S)+B_I$. Expansion leaves
\[
 q xA+b xS+uS + b^2 x^2+qb x+u(u+q)+(U_I+B_I).
\]
Peel $xA,xS,S$ at degrees $m+1,m,m-1$. The explicit quadratic correction is lower ($2<m-1$), so can now be subtracted. Peel the remaining pair columns at $m-2,\ldots,1$ and correct the constant. For arbitrary targets the residual before peeling has degree at most $m+1$ by the matched high rows. Including $J$, the gate count is $m-1+1+1+1+(m-2)/2+1=(3m+4)/2$.

### $\delta=1$: $n=3m+1$

This case needs four independent offsets visible **before** decoding the low chain. Put $G=x^2+x+1$, $A=H+f$, $I=[1,m-3]$. Use the gates
\[
 J=x(H+b)+H+S+p,\qquad K=J(H+S+q)+U_I.
\]
Thus the product in $P$ apart from the paired correction is
\[
 (xS+f)((x+1)S+q)(GS+bx+p).
\]
The notation $G$ explains the choice of wiring; it is not a gate. The coefficient of $S^3$ in this expansion is $x(x+1)G=x^4+x$. The terms linear in offsets give $S^2 W$, where
\[
 W=f(x+1)G+q xG+(bx+p)x(x+1),\qquad \deg W\le3.
\]
The terms with two or three offsets have degree at most $m+1$: the largest unperturbed factor has degree $m+1$, and when the degree-one offset $bx+p$ is used, the remaining unperturbed factor has degree at most $m$. Meanwhile $A U_I$ has degree at most $2m-2$, with coefficient $(m-3)/2$ at that row because each pair has index sum $m-2$. As $m\ge5$, $m+1<2m-2$.

Now use the cube rule on $(x^4+x)S^3$ through row $2m+2$ to recover *all* of $S$: the $S^2W$ term has degree at most $2m+1$. Obtain $H=xS$. Subtract $(x^4+x)S^3+((m-3)/2)x^{2m-2}$ from the target and divide by $S^2$ taking the quotient. It is $W$, by the degree bounds and $\deg S^2=2m-2$. For any input it has degree at most three. Recover
\[
 f=W(0),\qquad q=W(1),\qquad bx+p=\frac{W+f(x+1)G+q xG}{x(x+1)}.
\]
Indeed $G(0)=G(1)=1$ and the numerator vanishes at both 0 and 1, so this is exact monic division with a quotient of degree at most one. This is why a quadratic with **neither** linear factor was used. We now know $A$, so recover $R,K$ and the chain as above. Subtract $J(H+S+q)+B_I$ from $K$, peel $C_{m-3},\ldots,C_1$ and correct the constant. For arbitrary targets this subtraction leaves degree at most $m-3$: the discrepancy in $P$ after subtracting the triple product, $AB_I$ and $R$ has degree $<2m-2$ by the definition of $W$, and is divisible by the monic degree-$m$ polynomial $A$. The count is $m-1+1+1+1+(m-3)/2+1=(3m+3)/2$.

These constructions use only unit leading coefficients, not generic nonvanishing conditions. In each case the decoder both recovers any original keys and constructs keys matching arbitrary target rows, including the constant. The schedules exhaust the even degrees because a multiple of four is $0,4$ or $8$ modulo 12. Appending a Horner gate to these even circuits would exceed the next odd budget. For odd degrees we instead use the following constructions.

## Odd degrees: decode the constant by taking a remainder

Write $n=3m+s$, $0\le s\le2$. In this section the three cases are respectively $m$ odd $\ge3$, $m$ even $\ge4$, and $m$ odd $\ge5$. This leaves just $1,3,5,7,11$, treated below. The online chain is the pair lemma in $x$, **without** fixing $t_m$. We distinguish a centered monic $M$ of degree $m$, $M(0)=0$, from the actual outer divisor $A=M+e$. Centering a gate means adding a preprocessing slot for its constant coefficient, not extracting a coefficient online. The second pair output is $L=\sum_{i<m}C_i+h$. For $s=0,1$ the two prescribed pair outputs are $M,L$; for $s=2$ they are $A,L$. In either case adding a preprocessed scalar supplies the desired constant in degree $m$.

Use the end-pair formula above defining $U_I,B_I$, now pairing the smallest and largest **remaining** indices of a set $I$ until none remain. Each construction below uses $P=A K+R$. The following are all online products in addition to the chain:

| $s$ | $I$ | $J$ | $K$ | $R$ |
|---:|---|---|---|---|
| 0 | $1,\ldots,m-1$ | — | $M(M+q)+U_I$ | $L$ |
| 1 | $1,\ldots,m-1$ except 2 | $x(M+b)$ | $(J+u)(M+x+q)+U_I$ | $L$ |
| 2 | $1,\ldots,m-1$ | $x(A+b)$ | $(J+u)(J+A+C_2+u+q)+U_I$ | $J+L$ |

Each schedule is monic of the indicated degree by its top product. Counting chain, $J$ if present, inner product, pairs, and outer product gives respectively $m-1+2+(m-1)/2$, $m-1+3+(m-2)/2$, and $m-1+3+(m-1)/2$. Each equals $(n+1)/2$.

**High rows.** Set $F=1,x,x^2+x$ for $s=0,1,2$, respectively. Recover $M$ by the leading cube rule for $FM^3$, descending through $j=m-1,\ldots,1$, with $M(0)=0$. In cases 1 and 2 (i.e. $s=1,2$) add one to the target row at $2m+s+1$ before the comparison. To verify these rules and the rest of the inverse, here are the expansions:

* For $s=0$, $P-M^3$ has degree at most $2m$: the pair baselines in $K$ have degree $m$ and their variable columns are lower.
* For $s=1$, write $K=xM(M+x)+B_I+V$. Then
  \[
  V=(q+b)xM+uM+b x^2+(u+bq)x+uq+(U_I+B_I).
  \]
  Each pair has index sum at most $m+1$ (deleting 2 increases the later lower-end indices by one). Thus, above $2m+1$, the only correction to $xM^3$ is the leading one of $x^2 M^2$ at $2m+2$.
* For $s=2$, write $K=(xA)(xA+A+C_2)+B_I+V$. Direct multiplication gives
  \[
  V=(b+q)xA+uA+b x C_2+u C_2+b^2x^2+qb x+u(u+q)+(U_I+B_I).
  \]
  Here the index sums are $m$. Consequently above $2m+1$, $P$ agrees with $FA^3+x C_2 A^2$. Write $C_2=x^2+a x$. Replacing $A$ by $M$ in the cube changes only rows at most $2m+2$; thus above $2m+2$ the sole correction to $FM^3$ is the leading one of $x^3 A^2$ at $2m+3$.

**The rational pivot.** Given any target, the preceding algorithm matches the specified high rows, regardless of whether it came from keys. By two monic divisions write uniquely
\[
 P=FM^3+B M^2+C M+D,\qquad \deg C,\deg D<m.
\]
The high-row match gives $\deg B\le 0,2,3$ respectively (the zero polynomial is allowed). In all three cases both $\deg F$ and this bound are strictly below $m-1$. Modulo $M+e$ we can substitute $M=e$, so the remainder is **exactly** $F e^3+B e^2+C e+D$, already of degree $<m$. Its coefficient at $m-1$ must be one: it is the leading coefficient of $L$, also when $R=J+L$ because $J\equiv b x$. Hence set
\[
 e=\frac{1+[m-1]D}{[m-1]C}.
\]
This is the only field inversion. Its domain is a nonempty dense open set: changing the target by $v x^{2m-1}$ leaves $M$ fixed and changes $[m-1]C$ by $v$, since the first monic division gives a quotient of degree $m-1$ with leading coefficient $v$ for that perturbation. In particular the domain is nonempty even on binary points. Define $A=M+e$ and $N=\operatorname{rem}(P,A)$, now monic of degree $m-1$.

**Recover the pair.** For $s=0,1$ use the pair lemma on $(M,N)$, setting $L=N$. For $s=2$ first read
\[
 a=[2m+2](P+FA^3+x^3 A^2).
\]
We need $C_2=x^2+a x$ and $L=N+b x$. Run the pair inverse on $(A,N)$ provisionally and denote its $[1]C_2$ by $a_*$. Take $b=a+a_*$ and rerun on $(A,N+b x)$. Indeed adding $b x$ to the second input leaves every backward step with $j\ge4$ unchanged except for carrying $b x$ along in the tail $V$ (those steps inspect $[j-2]V$). At $j=3$ it adds $b$ to $t_3$, leaving $D_3$ unchanged. The subleading coefficient of the monic quotient of $D_3$ by $x+t_3$ is $[2]D_3+t_3$, so $[1]C_2$ changes by exactly $b$. This proves the claimed compatibility without solving a polynomial equation. Compute $J,R$ in this case. We now have $R\equiv P\pmod A$ in every case, and obtain the required $K=(P+R)/A$ by exact division.

**Fill the quotient rows.** Subtract the baseline $M^2+B_I$, $xM(M+x)+B_I$, or $(xA)(xA+A+C_2)+B_I$ from $K$. In case 0 the discrepancy has degree at most $m$, since the matched rows in the numerator leave degree at most $2m$. In case 1 the match including $2m+2$ leaves degree at most $2m+1$ before dividing by $A$. In case 2, in addition to the high-row match the choice of $a$ matches $2m+2$, again leaving at most $2m+1$. The degree bounds for $AB_I$ used here are exactly the index-sum bounds above. Thus the discrepancy has degree at most $m+1$ in cases 1 and 2.

In case 0 peel $M$ at $m$ for $q$, then every pair column down to 1. In case 1 peel $xM,M$ for $q+b,u$, then the pair columns down through 3. Peel $x^2$ at 2 for $b$, obtain $q$, subtract $(u+bq)x+uq$, and peel the pair column $C_1=x$. In case 2, $b$ is already known: peel $xA,A$ for $q+b,u$, subtract $b x C_2+u C_2+b^2x^2+qb x+u(u+q)$, then peel the pair columns from $m-1$ to 1. The explicit correction has degree at most $3<m$. In each case take the constant of the final residual corrected by the pair-offset products as the slot $k$ of $U_I$. This constructs the required $K$ by the expansions above and hence constructs the prescribed $P$. Everything other than the displayed rational pivot is polynomial in prior data.

## Small odd bases

Degree 1 is free, and degree 3 uses $(x+t)(x^2+u)+v$ with the quadratic and linear coefficients giving $t,u$ and the constant giving $v+tu$. For 5 use the paper's $Y=x^2$, $Z=(Y+a)(Y+x+b)$, $P=(x+c)(Z+d)+e$. Writing $p_i=[i]P$, read $c=p_4+1$, $a+b=p_3+c$, $a=p_2+c(a+b)$, $d=p_1+ca+ab$, $e=p_0+c(d+ab)$ by expansion. This costs three products.

For 7 let $y=x(x+z)$, and use the pair of degrees 3 and 2 in $y$, returning $(x+t)A(y)+L(y)$. Cost: $1+2+1=4$. With $u=[y^2]A$, the top three nonleading rows are $p_6=z+t$, $p_5=z^2+tz+u$, $p_4=z^3+tz^2+tu+1$. Thus
\[
 z=(p_4+p_6 p_5+1)/(p_5+p_6^2),\qquad t=p_6+z.
\]
The domain is dense since $p_5$ is free. Successive monic division by $y$ writes the target uniquely as $xA(y)+E(y)$, with $A$ monic cubic. Take $L=E+tA$. The coefficient at 6 forces cancellation of its cubic term; the row at 5 fixes $u$, and the row at 4 forces $[y^2]L=1$ by the three comparisons just made. The pair lemma finishes. This gives rational functions even over imperfect fields, unlike the paper's square-root septic.

**Degree 11, everywhere.** For centered polynomials $S,T$ (constant zero), use the notation $[S,T;p,q]=ST+pS+qT$. This is one online product $(S+q)(T+p)$ plus the offline constant $pq$. This convention is also used when $p,q$ are fixed linear combinations of keys. Use keys $a,b,d,e,f,g,h,i,j,k,r$ and the six products
\[
\begin{aligned}
 Y&=x(x+a),& Z&=[x,x+Y;b,0],\\
 W&=[x+Y,Y;d+e,e],& V&=[Y,Y+Z;f,g],\\
 H&=[U,U';h+i,i],& U&=x+Y+Z+W,\quad U'=Z+W,\\
 G&=[D,E;j,k],&D&=x+Z,\quad E=Y+Z+V+H,\qquad P=G+W+x+r .
\end{aligned}
\]
In particular $W=(x+Y)Y+d(x+Y)+ex$. Here $Z=x^3+(a+1)x^2+b x$, $W$ is monic quartic with cubic coefficient 1, so $U'$ is monic quartic with cubic coefficient zero. The part of $H$ above degree four comes from $(U')^2+(x+Y)U'$; its rows at $8,7,6,5$ are $1,0,1,a+1$. Since $V$ is monic of degree five the corresponding rows of $E$ are $1,0,1,a$. Expanding $P=(D+k)E+jD+W+x+r$ gives $p_{10}=a+1$, $p_9=b$, $p_8=1+k$, recovering these three keys.

Reduce $P+x+(x+Y)Y$ modulo the now known monic cubic $D+k$. Since $D\equiv k$, the result equals $d(x+Y)+ex$ up to a scalar, so its quadratic and linear rows give $d$ then $e$. Now $W,U,U'$ are known. Subtract the circuit baseline with $f,g,h,i,j,r$ zero and divide by $D+k$, taking the quotient. It is
\[
 hU+g(Y+Z)+fY+i(x+Y)+j,
\]
since $jD+r$ has quotient $j$. Peel monic degrees four and three for $h,g$, two for $f+i$ on $Y$, one for $i$ on $x$, and zero for $j$. Return $r=p_0$. These steps work on arbitrary inputs: the top three rows match, so the last quotient has degree at most four; the remainder had its two nonconstant rows matched, and the final constant matches at zero. This is a polynomial section with six products, with no perfectness assumption.

The odd constructions exhaust the missing parity. The all-degree assertion is about **rational preprocessing as defined in §2**, not an everywhere-defined odd-degree inverse, an addition or height bound, or optimality.


## Exact checks

`py -3.12 check.py` uses no sampled evaluation points. Its symbolic checks expand the centered chain gate, paired offsets, cube perturbation, both square-gate variants and the four-coefficient recovery block with indeterminates for the earlier values (so these identities do not depend on the chain length). It also constructs the entire coefficient map on independent formal keys, counts its online products, and runs the inverse on it for every even degree from 2 through 34. The octic check separately verifies its third-gate expansion. Coefficients are sparse ordinary polynomials over $\mathbb F_2$, **not** Boolean polynomials with idempotent variables.

In the other direction the script decodes and re-encodes every monic target of every even degree through 34 over $\mathbb F_2$ and through 16 over $\mathbb F_4$. For the batched tests, a bit position is one target, and two bit planes implement $\mathbb F_2[u]/(u^2+u+1)$ (this quadratic has no binary root). The low input bits cycle through all patterns across bit positions; the batch index supplies every choice of high bits. Equality is tested on all coefficients of the formal output, without reduction in $x$. The induction and degree bounds above, not extrapolation of those enumerations, justify the unbounded degree statement.

For the odd schedules the checker counts charged gates and inverts the full symbolic output on independent key indeterminates for every odd degree through 25. At a rational pivot it verifies that the denominator is not the zero polynomial and that its product with the recovered-key candidate is exactly the numerator. The exhaustive test in the other direction runs over all binary coefficient vectors in those degrees and all $\mathbb F_4$ vectors in odd degrees through 11. It tests the denominator on every vector and requires exact re-encoding on every vector in the stated domain. Singular lanes of a batch are filled with a nonsingular control target; they are not counted as successful inversions. The asserted domain sizes follow from the free coefficient in the denominator (all $q^n$ targets in the polynomial bases, $(q-1)q^{n-1}$ in the one-division cases).

As a counterexample screen, the checker separately exhausts the three binary high-window keys of $(x+t)A(y)+L(y)$, $y=x(x+z)$, at degrees 7 and 23, using formal polynomial multiplication. Here $\deg_y A=m$, $\deg_y L=m-1$, both monic. Only $z,t,[y^{m-1}]A$ affect the first three nonleading rows. For any fixed choice of these keys every lower-row completion is possible: monic division in $y$ gives the two components, and agreement of the three rows fixes the required leading coefficients, as in the septic proof. The missing binary windows are exactly $000$ and $111$ at both sizes. This rejects that topology as an everywhere-defined solution at those sizes; a missed vector for one topology is not a counterexample to the existence of a rational section. The all-degree proof instead constructs such a section.
