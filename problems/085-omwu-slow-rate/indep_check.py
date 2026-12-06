"""Independent exact checks for the review (standard library only).

Definitions: paper.txt Sections 2, 3, 5 and Assumption 1. Matrix: PROOF (1).
No solver checker is imported, copied or executed. Enormous horizons are NOT
simulated: a universal rational certificate checks their scalar inequalities.
The convexity and other analytic implications are reviewed in REVIEW.md.
"""
from fractions import Fraction as Q
from itertools import product


def must(condition, label):
    if not condition:
        raise ArithmeticError(label)


class Box:
    """Closed rational intervals; no rounding except explicit compact()."""
    def __init__(self, low, high=None):
        self.low = Q(low)
        self.high = Q(low if high is None else high)
        must(self.low <= self.high, "reversed interval")

    @staticmethod
    def of(value):
        return value if isinstance(value, Box) else Box(value)

    def __add__(self, other):
        other = Box.of(other)
        return Box(self.low + other.low, self.high + other.high)

    __radd__ = __add__

    def __neg__(self):
        return Box(-self.high, -self.low)

    def __sub__(self, other):
        return self + -Box.of(other)

    def __rsub__(self, other):
        return Box.of(other) + -self

    def __mul__(self, other):
        other = Box.of(other)
        ends = [a*b for a in (self.low, self.high)
                for b in (other.low, other.high)]
        return Box(min(ends), max(ends))

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = Box.of(other)
        must(other.low * other.high > 0, "interval division by zero")
        return self * Box(1/other.high, 1/other.low)

    def __rtruediv__(self, other):
        return Box.of(other) / self

    def __pow__(self, n):
        must(isinstance(n, int) and n >= 0, "interval power")
        result = Box(1)
        for _ in range(n):
            result = result * self
        return result

    def compact(self):
        scale = 1 << 160
        bottom = (self.low * scale).__floor__()
        top = (self.high * scale).__ceil__()
        return Box(Q(bottom, scale), Q(top, scale))


def at_most(value, bound, label):
    must(Box.of(value).high <= bound, label)


def at_least(value, bound, label):
    must(Box.of(value).low >= bound, label)


RATE = Q(1, 1024)
H = RATE / 4
C = Q(1, 4)
ACTIONS = ((0, 0), (0, 1), (1, 0), (1, 1))


def universal_certificate():
    # r=1/k ranges over this entire real interval, so these checks cover ALL
    # integers k>=1024, rather than presuming a sampled endpoint is worst.
    r = Box(0, Q(1, 1024))
    aa, bb, ss = r**3, r**2, H*r**2
    at_most(RATE, Q(1, 4*(54*4+9)), "Assumption 1 using norm <=4")
    at_most(64*r, Q(1, 16), "S/T=64/k <1")
    at_most(r, Q(1, 1024), "N/S=1/k <1")
    at_most(r**5/64 + 2*H*r**10, H, "mixed score <=s")
    at_most(1+H+ss, 2, "early column log odds >=-2")
    at_least(Q(1, 10)-bb, Q(1, 16), "early v-b >=1/16")
    at_least(1-H-ss, Q(1, 2), "exp(h+s) <=2")
    must(2*H+32 <= 34, "early row mass geometric sum")
    at_least(Q(1, 10)-Q(1, 64)-aa*(H+ss), Q(1, 16),
             "late row score <=-1/(16a)")
    at_most(512*aa, Q(1, 2), "late u<=512a^2<=a/2")
    at_most((Q(69, 2)+H+ss)*r, Q(1, 4),
            "late y: 34+h+s-(k-1)/2 <=-k/4")
    at_most(384*r, Q(1, 2), "late v<=384/k^3<=b/2")
    # ||g_t-g_(t-1)|| <=3s/4; perturbation of each marginal <=s/4.
    error_per_s = 2*Q(1, 4)+Q(1, 4)+Q(3, 4)
    must(error_per_s == Q(3, 2), "rotation error coefficient")
    energy_loss = 2*error_per_s*H  # s^2*S = h, identically.
    initial_lower = 4*(C-Q(1, 2))**2
    nearby_upper = 2*Q(1, 16)**2/(Q(3, 16)*Q(11, 16))
    must(initial_lower == Q(1, 4) and nearby_upper == Q(2, 33),
         "relative entropy constants")
    must(initial_lower-energy_loss > nearby_upper, "early energy separation")
    at_least(Q(1, 16)-ss/4, Q(1, 32), "marginal distance >=1/32")
    at_least((1-aa)/8, Q(1, 16), "late gap divided by b")
    at_least(Q(1, 512)-r**10/2, Q(1, 1024), "perturbed gap divided by b")
    must(Q(1, 2)-Q(2, 5) == Q(1, 10), "exponent separating the rates")

    # Recompute the telescoping identity, including initialization and endpoints.
    count = 0
    for length in range(1, 9):
        for values in product((Q(0), Q(1, 2), Q(1)), repeat=length):
            for offset in (C, Q(1, 1024**2), Q(1, 1024**3)):
                f = [x-offset for x in values]
                expanded = sum(2*f[t]-f[max(0, t-1)] for t in range(length))
                must(expanded == sum(f)+f[-1]-f[0], "history identity")
                must(abs(f[-1]-f[0]) <= 1, "history endpoint correction")
            count += 1
    # Exact polynomial series constants used for exp(1)<3 and delayed recovery.
    must(1+1+Q(1, 2)/(1-Q(1, 2)) == 3, "exp(1) geometric majorant")
    must(2*(16**2) == 512 and 6*(4**3) == 384, "exponential lower series")
    print(f"Universal k>=1024 scalar bounds OK; {count} histories recomputed.")


def construct(k):
    row_mean, col_mean, perturb = Q(1, k**3), Q(1, k**2), Q(1, k**12)
    game, additive = [], []
    for row_bits in ACTIONS:
        full_row, simple_row = [], []
        for col_bits in ACTIONS:
            first = (row_bits[0]-row_mean)*(col_bits[0]-col_mean)
            second = (row_bits[1]-C)*(col_bits[1]-C)
            simple_row.append((first+col_mean*second)/4)
            full_row.append((first+col_mean*second+perturb*first*second)/4)
        game.append(full_row)
        additive.append(simple_row)
    return row_mean, col_mean, perturb, game, additive


def bilinear_payoffs(matrix, p, q):
    # Enumerate every possible pure deviation, as in Section 2 of the paper.
    row_pay = [sum(matrix[i][j]*q[j] for j in range(4)) for i in range(4)]
    col_pay = [sum(p[i]*matrix[i][j] for i in range(4)) for j in range(4)]
    return row_pay, col_pay


def dual_gap(matrix, p, q):
    losses, gains = bilinear_payoffs(matrix, p, q)
    return max(gains)-min(losses)


def rank(matrix):
    work = [list(row) for row in matrix]
    pivot_row = 0
    for col in range(len(work[0])):
        pivot = next((i for i in range(pivot_row, len(work)) if work[i][col]), None)
        if pivot is None:
            continue
        work[pivot_row], work[pivot] = work[pivot], work[pivot_row]
        divisor = work[pivot_row][col]
        work[pivot_row] = [x/divisor for x in work[pivot_row]]
        for i in range(len(work)):
            if i != pivot_row:
                multiple = work[i][col]
                work[i] = [x-multiple*y for x, y in zip(work[i], work[pivot_row])]
        pivot_row += 1
        if pivot_row == len(work):
            break
    return pivot_row


def all_laws(denominator):
    return [tuple(Q(x, denominator) for x in nums)
            for nums in product(range(denominator+1), repeat=4)
            if sum(nums) == denominator]


def matrix_and_gap_checks(k):
    a, b, epsilon, game, additive = construct(k)
    pstar = [(a if i else 1-a)*(C if r else 1-C) for i, r in ACTIONS]
    qstar = [(b if j else 1-b)*(C if l else 1-C) for j, l in ACTIONS]
    must(sum(pstar) == sum(qstar) == 1 and min(pstar+qstar) > 0,
         "interior product equilibrium")
    losses, gains = bilinear_payoffs(game, pstar, qstar)
    must(losses == gains == [0]*4, "all pure best responses at equilibrium")
    must(rank(game) == 3, "unique normalized left and right null vectors")
    must(rank(game + [[Q(1)]*4]) == 4, "normalized right kernel unique")
    must(rank(list(map(list, zip(*game))) + [[Q(1)]*4]) == 4,
         "normalized left kernel unique")
    must(max(abs(x) for row in game for x in row) <= Q(3, 4), "entry bounds")
    must(sum(x*x for row in game for x in row) <= 16, "spectral <=Frobenius<=4")
    n, s, t = 4096*k**3, 4096*k**4, 64*k**5
    must(0 < n < s < t, "integer time coverage")
    must(H*a*n == 1 and H*a*(s-n) == k-1 and H*t*b == 1/(64*a),
         "time substitutions")
    must(H*H*b*b*s == H, "total energy loss substitution")
    must(b**5*t*t == 4096, "gap/horizon power identity")

    # Full enumeration includes pure, boundary, correlated and product laws.
    laws = all_laws(4)
    # Add interior laws in the much smaller late window, not hit by the coarse grid.
    laws += [tuple(pstar), tuple(qstar),
             ((1-b/2)/2, (1-b/2)/2, b/4, b/4)]
    comparisons = 0
    for p, q in product(laws, repeat=2):
        must(sum(p) == sum(q) == 1 and min(p+q) >= 0, "grid laws")
        u, U, v, V = p[2]+p[3], p[1]+p[3], q[2]+q[3], q[1]+q[3]
        # Binary games are rebuilt and all four pure responses are enumerated.
        two_gaps = []
        for alpha, beta, z, w in ((a, b, u, v), (C, C, U, V)):
            binary = [[(i-alpha)*(j-beta) for j in (0, 1)] for i in (0, 1)]
            row_losses = [sum(binary[i][j]*law for j, law in enumerate((1-w, w)))
                          for i in (0, 1)]
            col_gains = [sum(binary[i][j]*law for i, law in enumerate((1-z, z)))
                         for j in (0, 1)]
            two_gaps.append(max(col_gains)-min(row_losses))
        dg, dg0 = dual_gap(game, p, q), dual_gap(additive, p, q)
        must(min(two_gaps) >= 0 and dg0*4 == two_gaps[0]+b*two_gaps[1],
             "additive gap factorization, including correlated strategies")
        must(abs(dg-dg0) <= epsilon/2, "mixed term gap perturbation")
        if max(abs(U-C), abs(V-C)) >= Q(1, 32) or v <= b/2:
            must(dg >= b/1024, "early/late gap implication")
        comparisons += 1
    return comparisons


def exp_rational(x):
    """Enclose exp(x) using a positive Taylor series and a rigorous tail."""
    x = Q(x)
    if x < 0:
        return (1/exp_rational(-x)).compact()
    if x > 1:
        half = exp_rational(x/2)
        return (half*half).compact()
    term, partial = Q(1), Q(1)
    degree = 20
    for j in range(1, degree+1):
        term = term*x/j
        partial += term
    # The next term and all following terms have ratio <=x/(degree+2).
    tail = (term*x/(degree+1))/(1-x/(degree+2))
    return Box(partial, partial+tail).compact()


def exp_box(box):
    box = Box.of(box)
    return Box(exp_rational(box.low).low, exp_rational(box.high).high)


def logistic(box):
    return 1/(1+exp_box(-Box.of(box)))


def feedback(matrix, opponent):
    return [sum((opponent[j]*row[j] for j in range(4)), Box(0)) for row in matrix]


def update(law, now, previous, sign):
    # Literal primal OMWU update of Section 3, with separate old feedback.
    weights = [law[i]*exp_box(sign*RATE*(2*now[i]-previous[i])) for i in range(4)]
    normalizer = sum(weights, Box(0))
    return [(weight/normalizer).compact() for weight in weights]


def direct_updates(k, steps):
    a, b, _, matrix, _ = construct(k)
    transpose = list(map(list, zip(*matrix)))
    p = [Box(C) for _ in range(4)]
    q = [Box(C) for _ in range(4)]
    previous_loss, previous_gain = feedback(matrix, q), feedback(transpose, p)
    prev_marginals = [Box(Q(1, 2)) for _ in range(4)]
    scores = [Box(0) for _ in range(4)]
    targets = (b, a, C, C)
    speeds = (-H, H, -H*b, H*b)
    for time in range(steps+1):
        marginals = [p[2]+p[3], q[2]+q[3], p[1]+p[3], q[1]+q[3]]
        for marginal, score in zip(marginals, scores):
            low = logistic(score-H*b)
            high = logistic(score+H*b)
            must(marginal.low >= low.high and marginal.high <= high.low,
                 f"conditional-odds marginal estimate at t={time}")
        row_loss, col_gain = feedback(matrix, q), feedback(transpose, p)
        gap_lower = max(x.low for x in col_gain)-min(x.high for x in row_loss)
        must(gap_lower >= b/1024, f"literal OMWU gap at t={time}")
        must(all(x.low > 0 for x in p+q), "fully mixed computed iterates")
        if time == steps:
            break
        nextp = update(p, row_loss, previous_loss, -1)
        nextq = update(q, col_gain, previous_gain, 1)
        # Score order is x,y,X,Y, whereas their driving marginals are v,u,V,U.
        reordered = [marginals[i] for i in (1, 0, 3, 2)]
        old = [prev_marginals[i] for i in (1, 0, 3, 2)]
        scores = [(score+speed*(2*z-zold-target)).compact()
                  for score, speed, z, zold, target
                  in zip(scores, speeds, reordered, old, targets)]
        prev_marginals = marginals
        previous_loss, previous_gain = row_loss, col_gain
        p, q = nextp, nextq


def main():
    universal_certificate()
    for k in (1024, 1025, 2048, 4096):
        count = matrix_and_gap_checks(k)
        direct_updates(k, 32)
        print(f"k={k}: matrix bounds, unique interior saddle, {count} strategy pairs, "
              "and t=0..32 literal interval updates OK.")
    print("PASS: no contradiction found; universal scalar certificate covers "
          "min_{1<=t<=64*k^5} DG >= 1/(1024*k^2).")
    print("Analytic dependencies, rather than a full long-horizon simulation, "
          "are explicitly audited in REVIEW.md.")


if __name__ == "__main__":
    main()
