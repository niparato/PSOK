Source: arXiv:2503.17273v3, Section 4.4, Conjecture 4.15.

# Real subrank of octonion multiplication

> **Conjecture 4.15.** The real subrank of the 8 × 8 × 8 multiplication tensor of the octonions equals 3.

**Result.** The conjecture is true: there is a real restriction to three independent products, but a restriction to four would force one of two quaternionic normal forms, neither of which admits it.

**Source check.** The quotation is from §4.4, “Typical subranks of 4 × 4 × 4 tensors,” p. 12 of the supplied v3 (spacing restored). The question in `problem.md` agrees with the paper. Checking the octonion mentions and reading from the conjecture through the end of `paper.txt`: Remark 4.14 gives the upper bound 4; §5, Theorem 5.3, gives this again as half the real dimension, and Corollary 5.4 concerns the complex numbers and quaternions only. Remark 5.5 explicitly leaves 3 versus 4 open; only end matter follows, with no appendix.

## Setup and a restriction to three products

By Definition 1.1 the subrank is the largest $r$ for which linear maps on the three tensor factors send the tensor to $I_r=\sum_{j=1}^r e_j\otimes e_j\otimes e_j$, with $e_j$ the standard basis of $\mathbb R^r$. For a bilinear product $m:V\times V\to V$ its tensor belongs to $V^*\otimes V^*\otimes V$. Transposing the first two maps, the condition is exactly that there are input vectors $x_i,y_j\in V$ and a linear output map $P:V\to\mathbb R^r$ with
\[
 P(m(x_i,y_j))=\delta_{ij}e_i\qquad(1\le i,j\le r). \tag{1}
\]
Indeed, use the input vectors as the columns of the transposed maps and evaluate on standard basis pairs. For any witness, $P$ is onto, and each input list is independent: multiplying a relation on one list by a member of the other list and applying $P$ isolates its corresponding coefficient. Invertible linear changes on either input and on the output preserve the existence of a witness (transport the columns and compose the decoder with the inverse output change).

Use the real quaternions $H$ in basis $1,i,j,k$, with $i^2=j^2=k^2=-1$, $ij=k,jk=i,ki=j$, and the reversed products of distinct imaginary units negated. Conjugation (bar) negates the imaginary part. Recall briefly the identities used below: the multiplication is associative (one matrix realization takes $i=\operatorname{diag}(\mathrm i,-\mathrm i)$, $j=\left(\begin{smallmatrix}0&1\\-1&0\end{smallmatrix}\right)$, $k=ij$, and $1$ the identity, over the complex numbers). The table gives $\overline{ab}=\bar b\bar a$, $a\bar a=|a|^2$ the Euclidean norm squared, and $\operatorname{Re}(a\bar b)=\langle a,b\rangle$. Hence $|ab|=|a||b|$ and $a^{-1}=\bar a/|a|^2$ for $a\ne0$. Also $\operatorname{Re}(ab)=\operatorname{Re}(ba)$ by the table, so real parts of associative products are cyclically invariant.

Use the Cayley–Dickson coordinates $\mathbb O=H\oplus H$, with real octonion multiplication
\[
 (x,z)(a,b)=(xa-\bar b z,\; b x+z\bar a).
\]
The squared norm is the sum of the two squared quaternion norms and is multiplicative: on expanding the squared norm of the product the cross terms are $-2\operatorname{Re}(xa\bar z b)$ and $2\operatorname{Re}(bxa\bar z)$, which cancel, leaving $(|x|^2+|z|^2)(|a|^2+|b|^2)$.

Take left inputs $(1,0),(i,0),(j,0)$ and right inputs $(1,0),(-j,-i),(0,1)$. Their products in row-column order are

| | $(1,0)$ | $(-j,-i)$ | $(0,1)$ |
|---|---|---|---|
| $(1,0)$ | $(1,0)$ | $(-j,-i)$ | $(0,1)$ |
| $(i,0)$ | $(i,0)$ | $(-k,1)$ | $(0,i)$ |
| $(j,0)$ | $(j,0)$ | $(1,-k)$ | $(0,j)$ |

Writing the coordinates on each quaternion as subscripts $0,1,2,3$, use $P(a,b)=(a_0+b_3,-a_3,b_2)$. The diagonal entries decode to the three successive unit vectors, all others to zero. This proves the lower bound directly.

## Normalizing the first input space

Suppose (1) holds for $r=4$. This suffices for contradiction: any larger restriction gives one of size four by retaining the first four input columns and output coordinates. We first show that the four-dimensional span of the $x_i$ may be assumed to be $H\oplus0$. This is a symmetry of the *tensor*, not a claim about algebra automorphisms.

Write $L_v$ for the real matrix of left octonion multiplication by $v$ in Euclidean coordinates, and $t$ for transpose in superscripts. Norm multiplicativity gives $L_v^t L_v=|v|^2 I$ by polarization in the right input. For $v\ne0$ this square matrix $L_v$ is invertible, so also $L_v L_v^t=|v|^2 I$ (true for zero as well). Polarizing the latter identity gives $L_u L_v^t+L_v L_u^t=2\langle u,v\rangle I$. For unit $u$, multiplication on the right by $L_u$ yields
\[
 L_{r_u v}=L_u L_v^t L_u,\qquad r_u v=2\langle u,v\rangle u-v.
\]
It follows that $L_{r_u r_w v}=L_u L_w^t L_v L_w^t L_u$ for unit $u,w$. In particular for a pair of hyperplane reflections $(-r_u)(-r_w)=r_u r_w$ the transformation of $v$ only left- and right-multiplies $L_v$ by fixed invertible matrices. The same holds for products of such pairs by substitution.

For clarity, in any Euclidean dimension every orthogonal map is a product of hyperplane reflections: successively match its images of an orthonormal basis to that basis, at each mismatched unit vector reflecting in the hyperplane normal to the difference of its current and desired vectors. This exchanges those two vectors and fixes all previously matched ones, which are orthogonal to their difference. Inverting the sequence gives the assertion. For determinant $+1$ the number of reflections is even since each has determinant $-1$. There exists a determinant-$+1$ orthogonal map $F$ carrying the given four-plane onto $H\oplus0$: match adapted orthonormal bases, flipping one target basis sign if needed. Thus $L_{Fv}=A L_v B$ with fixed invertible $A,B$. Replacing $x_i,y_j,P$ by $Fx_i,B^{-1}y_j,P A^{-1}$ preserves (1). From now on identify the normalized $x_i$ with a basis of $H$; the multiplication in use is
\[
 m(x,(a,b))=(xa,bx),\qquad x\in H.
\]

## The second input space must be a graph of a similarity, or a single summand

Write $y_j=(a_j,b_j)$ and let $D_j=\{(x a_j,b_j x):x\in H\}$. Its parameter map is injective since $y_j\ne0$ and each nonzero quaternion is invertible. The three off-diagonal products in column $j$ therefore span a three-plane in $D_j\cap\ker P$. The kernel has dimension $8-4=4$, so for each pair of distinct columns these three-planes intersect in dimension at least $3+3-4=2$. In particular $D_i\cap D_j$ contains a nonzero vector.

If any $b_i=0$, then every $b_j=0$: a column with $b_j\ne0$ has no nonzero product in $H\oplus0$. If any $a_i=0$, then every $a_j=0$ by the first coordinate instead. In either case all products lie in one four-dimensional summand, on which $P$ must be onto and hence injective by the four required diagonal outputs. But an off-diagonal product is nonzero and decodes to zero. This excludes both single-summand cases.

Thus every $a_j,b_j$ is nonzero. From a nonzero common vector of $D_i,D_j$ obtain nonzero $x,w\in H$ with $xa_i=w a_j$ and $b_i x=b_j w$. Substituting $w=x a_i a_j^{-1}$ gives
\[
 b_j^{-1}b_i=x(a_i a_j^{-1})x^{-1}.
\]
Conjugate quaternions in this similarity sense have equal norm and equal real part by multiplicativity and cyclic invariance, respectively. The norms give $|b_i|/|b_j|=|a_i|/|a_j|$, so there is one $c>0$ with $|b_j|=c|a_j|$ for all $j$. The real parts give
\[
 \langle b_i,b_j\rangle/|b_j|^2=\langle a_i,a_j\rangle/|a_j|^2.
\]
Consequently $(a_j)$ and $(b_j/c)$ have identical Gram matrices, including on the diagonal. A relation on the $a_j$ is a relation on the $b_j$ since the squared norms of the corresponding combinations of $a_j$ and $b_j/c$ agree. It would be a relation on the independent $y_j$. Thus the $a_j$ form a basis of $H$, and the map $f$ taking $a_j$ to $b_j/c$ is orthogonal. The second input space is exactly $\{(a,c f(a)):a\in H\}$.

Each orthogonal map of $H$ has one of the forms $f(a)=p a q$ or $f(a)=p\bar a q$ for unit quaternions $p,q$. Indeed a hyperplane reflection with unit normal $u$ is $a\mapsto-u\bar a u$ since $u\bar a+a\bar u=2\langle u,a\rangle$. Such maps generate the orthogonal group by the basis argument above, and the two displayed forms together are closed under composition by the reversal rule for conjugation (and include the identity).

## Excluding the two graph forms

Parameterize the right input by $a$. Set $x'=q x$ on the left and change output coordinates by $(v,w)\mapsto(qv,p^{-1}w/c)$. Dropping the prime, the restricted multiplication is now either $(xa,ax)$ or $(xa,\bar a x)$. The transformed left columns still form a basis $x_1,\ldots,x_4$ of $H$, the right parameters $a_1,\ldots,a_4$ form a basis of $H$, and some linear decoder $P$ must satisfy (1) on these bases.

**Case $(xa,ax)$.** All products belong to the seven-dimensional hyperplane $S=\{(v,w):\operatorname{Re} v=\operatorname{Re} w\}$. The decoder on $S$ is onto by (1), so $K=S\cap\ker P$ has dimension three. In each row $i$ the three off-diagonal products are independent by their first coordinates $x_i a_j$ for $j\ne i$. They therefore span the *same* $K$ in every row. In particular $K$ lies in the intersection of the four row images
\[
 \{(v,x_i^{-1}v x_i):v\in H\},\qquad i=1,\ldots,4.
\]
In this intersection $x_i^{-1}v x_i=x_1^{-1}v x_1$, so $v$ commutes with each $x_i x_1^{-1}$. These form a basis, hence $v$ commutes with all quaternions. Only real scalars do: commuting with $i$ kills the $j,k$ coefficients and then commuting with $j$ kills the $i$ coefficient. The intersection consists precisely of $(v,v)$ for real $v$, of dimension one, too small to contain $K$.

**Case $(xa,\bar a x)$.** Conjugate the second output to get $(xa,\bar x a)$, then apply $(v,w)\mapsto((v+w)/2,(v-w)/2)$. These are invertible real changes, giving the form $(\operatorname{Re}(x)a,\operatorname{Im}(x)a)$ where $\operatorname{Im}(x)=x-\operatorname{Re}(x)$. For each nonzero purely imaginary $x$, varying $a$ gives exactly the fixed output space $0\oplus H$, since $a\mapsto xa$ is bijective. After any fixed decoder the map in $a$ must thus have constant rank on the nonzero vectors of the imaginary three-plane.

But writing $x=\sum_i t_i x_i$, (1) says that the decoded map sends $a_j$ to $t_j e_j$, so its rank is the number of nonzero coordinates of $t$. The imaginary three-plane corresponds in $t$-coordinates to a three-dimensional subspace $E\subset\mathbb R^4$. The number of nonzero coordinates cannot be constant on $E\setminus\{0\}$. Indeed call a coordinate active if its functional on $E$ is not identically zero. For a basis $h_1,h_2,h_3$ of $E$, each active coordinate of $h_1+s h_2+s^2 h_3$ is a nonzero polynomial, so one can choose a real $s$ outside their finite union of root sets, attaining all active coordinates at once. Yet the kernel in $E$ of any one active coordinate has dimension two, hence contains a nonzero vector missing that coordinate. There is at least one active coordinate since $E\ne0$. This rank variation is the required contradiction.

Both possibilities have failed, proving the upper bound three and hence the equality.

**Exact check.** `check.py` builds the multiplication from the quaternion table and doubling formula, verifies the norm-polarization matrix identities on all basis pairs, and computes the nine products and all decoded coordinates of the lower-bound witness. It brute-forces a small family of three-column candidates containing the witness and checks all coordinate-basis four-column matchings with unrestricted linear decoder. It also checks the hyperplane span and common row-image dimension for the standard basis in the first graph form and the pure-imaginary row images on basis axes in the second. These finite tests check the arithmetic, not the quantification over real input spaces; the two normal-form arguments above give that quantification.
