//! m(n): the least k such that the first player (Black, top-bottom) wins n x n Hex
//! (no swap) within k of her own moves, against every defence.
//! Open for n = 6 (Nowakowski, Unsolved problems in combinatorial games, GONC6 2025, B8(2)).
//!
//!   hexmin <n> <k>            fast solver: can Black win within k moves from the empty board?
//!   hexmin <n> <k> plain      same question, brute force (no distance bound, no mustplay, no symmetry)
//!   hexmin <n> scan <k0> <k1> fast solver for k = k0..=k1
//!   hexmin <n> par <k> <threads> <log2 entries> [nomust] [noab]   one thread per first move
//!   hexmin <n> sub <k> <row> <col> <threads> <log2> [nomust] [noab]  one thread per White reply
//!   hexmin <n> lambda <L> <threads> <log2> [nomust]   λ: can Black force a chain of <= L cells?
//!   hexmin <rows> rect <cols> <k> <threads> <log2> [nomust] [noab]   δ on a rows x cols board
//!
//! Cells are r*n + c; (r,c) touches (r-1,c) (r-1,c+1) (r,c-1) (r,c+1) (r+1,c-1) (r+1,c).

use std::collections::HashMap;
use std::time::Instant;

#[derive(Clone, Copy)]
struct Geo {
    n: u32, // columns (the row stride); Black joins the top and bottom rows
    cells: u32,
    full: u64,
    top: u64,
    bottom: u64,
    not_c0: u64,
    not_cl: u64,
}

impl Geo {
    fn new(n: u32) -> Geo {
        Geo::rect(n, n)
    }

    /// rows x cols board (rows between Black's two edges), cell r*cols + c.
    fn rect(rows: u32, cols: u32) -> Geo {
        let cells = rows * cols;
        assert!(rows >= 2 && cols >= 2 && cells <= 64);
        let full = if cells == 64 { !0 } else { (1u64 << cells) - 1 };
        let (mut c0, mut cl) = (0u64, 0u64);
        for r in 0..rows {
            c0 |= 1 << (r * cols);
            cl |= 1 << (r * cols + cols - 1);
        }
        let top = (1u64 << cols) - 1;
        Geo { n: cols, cells, full, top, bottom: top << (cols * (rows - 1)), not_c0: full & !c0, not_cl: full & !cl }
    }

    fn nbr(&self, x: u64) -> u64 {
        let n = self.n;
        let a = (x >> n) | (x << n);
        let b = ((x << 1) & self.not_c0) | ((x >> 1) & self.not_cl);
        let c = ((x >> (n - 1)) & self.not_c0) | ((x << (n - 1)) & self.not_cl);
        (a | b | c) & self.full
    }

    fn flood(&self, seed: u64, within: u64) -> u64 {
        let mut x = seed & within;
        loop {
            let nx = x | (self.nbr(x) & within);
            if nx == x {
                return x;
            }
            x = nx;
        }
    }

    fn connected(&self, b: u64) -> bool {
        self.flood(self.top & b, b) & self.bottom != 0
    }

    /// Cumulative layers S_0 ⊆ S_1 ⊆ ...: S_k = cells reachable from `edge` using at most
    /// k empty cells (black cells are free, white cells blocked). Stops after `limit`.
    fn layers(&self, b: u64, w: u64, edge: u64, limit: u32, out: &mut Vec<u64>) {
        out.clear();
        let empty = self.full & !b & !w;
        let mut s = self.flood(edge & b, b);
        out.push(s);
        for _ in 0..limit {
            let e = (self.nbr(s) | edge) & empty & !s;
            if e == 0 {
                return;
            }
            s = self.flood(s | e, s | e | b);
            out.push(s);
        }
    }

    /// Fewest empty cells Black must fill to connect; > limit means "more than limit".
    fn dist(&self, b: u64, w: u64, limit: u32) -> u32 {
        let empty = self.full & !b & !w;
        let mut s = self.flood(self.top & b, b);
        for k in 0..=limit {
            if s & self.bottom != 0 {
                return k;
            }
            let e = (self.nbr(s) | self.top) & empty & !s;
            if e == 0 {
                return u32::MAX;
            }
            s = self.flood(s | e, s | e | b);
        }
        limit + 1
    }

    /// Empty cells on some connection that uses at most `lim` empty cells, given layers
    /// from both edges computed up to at least `lim`. With lim = dist these are exactly the
    /// cells on shortest connections.
    fn within(&self, b: u64, w: u64, lim: u32, lt: &[u64], lb: &[u64]) -> u64 {
        let empty = self.full & !b & !w;
        let at = |l: &[u64], k: usize| l[k.min(l.len() - 1)];
        let mut res = 0;
        // dt(x) + db(x) - 1 <= lim, where dt, db count x itself on both sides
        for k in 1..=lim as usize {
            res |= at(lt, k) & at(lb, lim as usize + 1 - k);
        }
        res & empty
    }

    fn rot(&self, x: u64) -> u64 {
        x.reverse_bits() >> (64 - self.cells)
    }

    /// Cells on the shortest top-bottom chain inside `free` (each cell counts 1).
    fn cells_dist(&self, free: u64) -> u32 {
        let mut s = self.top & free;
        let mut k = 1;
        while s != 0 {
            if s & self.bottom != 0 {
                return k;
            }
            let ns = s | (self.nbr(s) & free);
            if ns == s {
                break;
            }
            s = ns;
            k += 1;
        }
        u32::MAX
    }

    /// Size of the largest inclusion-minimal top-bottom chain inside Black's stones b
    /// (every one of its cells is needed). Brute force over subsets; b has few stones here.
    fn max_minimal_chain(&self, b: u64) -> u32 {
        let stones: Vec<u32> = bits(b).collect();
        assert!(stones.len() <= 20);
        let mut best = 0;
        for m in 1u32..(1 << stones.len()) {
            let s = stones.iter().enumerate().filter(|(i, _)| m >> i & 1 == 1).fold(0u64, |acc, (_, &x)| acc | 1 << x);
            if !self.connected(s) || s.count_ones() <= best {
                continue;
            }
            if bits(s).all(|x| !self.connected(s & !(1 << x))) {
                best = s.count_ones();
            }
        }
        best
    }

    /// Non-White cells on some top-bottom chain of at most `lim` non-White cells.
    fn reach_cells(&self, w: u64, lim: u32, lt: &mut Vec<u64>, lb: &mut Vec<u64>) -> u64 {
        let free = self.full & !w;
        self.cells_layers(free, self.top, lim, lt);
        self.cells_layers(free, self.bottom, lim, lb);
        let at = |v: &[u64], k: usize| v[k.min(v.len() - 1)];
        let mut res = 0;
        for k in 0..lim as usize {
            res |= at(lt, k) & at(lb, lim as usize - 1 - k);
        }
        res & free
    }

    /// Cumulative layers: out[k] = cells reachable from `edge` within `free` using k+1 cells.
    fn cells_layers(&self, free: u64, edge: u64, lim: u32, out: &mut Vec<u64>) {
        out.clear();
        let mut s = edge & free;
        out.push(s);
        for _ in 1..lim {
            let ns = s | (self.nbr(s) & free);
            if ns == s {
                return;
            }
            s = ns;
            out.push(s);
        }
    }
}

/// λ(n) (Campbell 2004; Casco et al. arXiv 2607.28138, Definition 1): the least L such that
/// Black can make sure that, when she first connects, her stones contain a top-bottom chain
/// of at most L cells. Connecting first with only longer chains ends the game: a loss. There is
/// no move limit, so a move off every short chain can matter and pruning A is not used.
/// White stones never help Black (they don't change when or how Black connects, they only
/// take cells), so the mustplay argument of the δ solver carries over.
struct Lambda {
    g: Geo,
    l: u32,
    tt: Vec<Ent>, // win_r = 1: Black wins; lose_r1 = 1: Black loses (no move budget here)
    mask: usize,
    nodes: u64,
    nomust: bool,
    noreach: bool, // let Black try every cell (to check the reach restriction)
    d1: bool,      // Campbell's rules: a long connection doesn't end the game
    lt: Vec<u64>,
    lb: Vec<u64>,
}

impl Lambda {
    fn slot(&self, b: u64, w: u64, side: u8) -> usize {
        let mut h = b.wrapping_mul(0x9E37_79B9_7F4A_7C15) ^ w.wrapping_mul(0xC2B2_AE3D_27D4_EB4F) ^ side as u64;
        h ^= h >> 29;
        h = h.wrapping_mul(0xBF58_476D_1CE4_E5B9);
        h ^= h >> 32;
        h as usize & self.mask
    }

    fn canon(&self, b: u64, w: u64) -> (u64, u64, bool) {
        let (rb, rw) = (self.g.rot(b), self.g.rot(w));
        if (rb, rw) < (b, w) { (rb, rw, true) } else { (b, w, false) }
    }

    fn probe(&self, b: u64, w: u64, side: u8) -> Option<(bool, u64)> {
        let (cb, cw, rotd) = self.canon(b, w);
        let e = &self.tt[self.slot(cb, cw, side)];
        if e.used == 0 || e.b != cb || e.w != cw || e.side != side {
            return None;
        }
        let c = if rotd { self.g.rot(e.carrier) } else { e.carrier };
        Some((e.win_r == 1, c))
    }

    fn store(&mut self, b: u64, w: u64, side: u8, win: bool, carrier: u64) -> (bool, u64) {
        let (cb, cw, rotd) = self.canon(b, w);
        let i = self.slot(cb, cw, side);
        let c = if rotd { self.g.rot(carrier) } else { carrier };
        self.tt[i] = Ent { b: cb, w: cw, carrier: c, win_r: win as u8, lose_r1: !win as u8, side, used: 1 };
        (win, carrier)
    }

    /// Empty cells on a shortest top-bottom chain of non-White cells.
    fn shortest(&mut self, w: u64, p: u32) -> u64 {
        let free = self.g.full & !w;
        let (mut lt, mut lb) = (std::mem::take(&mut self.lt), std::mem::take(&mut self.lb));
        self.g.cells_layers(free, self.g.top, p, &mut lt);
        self.g.cells_layers(free, self.g.bottom, p, &mut lb);
        let at = |l: &[u64], k: usize| l[k.min(l.len() - 1)];
        let mut res = 0;
        // cell x with dt(x) = k+1, db(x) = p - k (both count x)
        for k in 0..p as usize {
            let dt = at(&lt, k) & !if k > 0 { at(&lt, k - 1) } else { 0 };
            let j = p as usize - 1 - k;
            let db = at(&lb, j) & !if j > 0 { at(&lb, j - 1) } else { 0 };
            res |= dt & db;
        }
        self.lt = lt;
        self.lb = lb;
        res & free
    }

    /// Non-White cells on some top-bottom chain of at most L non-White cells.
    /// Only these can matter (see black()).
    fn reach(&mut self, w: u64) -> u64 {
        let free = self.g.full & !w;
        let l = self.l as usize;
        let (mut lt, mut lb) = (std::mem::take(&mut self.lt), std::mem::take(&mut self.lb));
        self.g.cells_layers(free, self.g.top, self.l, &mut lt);
        self.g.cells_layers(free, self.g.bottom, self.l, &mut lb);
        let at = |v: &[u64], k: usize| v[k.min(v.len() - 1)];
        let mut res = 0;
        // dt(x) <= k+1 and db(x) <= L-k gives a chain of dt+db-1 <= L cells through x
        for k in 0..l {
            res |= at(&lt, k) & at(&lb, l - 1 - k);
        }
        self.lt = lt;
        self.lb = lb;
        res & free
    }

    fn black(&mut self, b: u64, w: u64) -> (bool, u64) {
        self.nodes += 1;
        let g = self.g;
        let p = g.cells_dist(g.full & !w);
        if p > self.l {
            return (false, 0);
        }
        if let Some(r) = self.probe(b, w, 1) {
            return r;
        }
        let empty = g.full & !b & !w;
        let mut normal = 0u64;
        for x in bits(empty) {
            let bl = g.cells_dist(b | 1 << x);
            if bl <= self.l {
                return self.store(b, w, 1, true, 1 << x);
            }
            // D2: connecting with only long chains loses at once.
            // D1 (Campbell's Hex(n, l)): play just continues.
            if bl == u32::MAX || self.d1 {
                normal |= 1 << x;
            }
        }
        let sp = self.shortest(w, p) & !b;
        let mut cut = 0u64;
        for v in bits(sp) {
            if g.cells_dist(g.full & !(w | 1 << v)) > self.l {
                cut |= 1 << v;
                if cut.count_ones() >= 2 {
                    return self.store(b, w, 1, false, 0);
                }
            }
        }
        // A cell on no chain of <= L non-White cells is irrelevant to both sides for good
        // (chains only disappear as White plays): Black's final short chain can't use it, a
        // White stone there cuts no short chain, and a Black stone there can only cause an
        // early long connection. So playing it is a pass, and a pass only hands White a
        // move; White stones never help Black. Hence a winning position has a winning move
        // inside `reach` (the same reduction as pruning A, without a move budget).
        let reach = if self.noreach { g.full } else { self.reach(w) };
        let (first, rest) = if cut != 0 { (cut & normal, 0) } else { (normal & sp, normal & reach & !sp) };
        for x in bits(first).chain(bits(rest)) {
            let (win, c) = self.white(b | 1 << x, w);
            if win {
                return self.store(b, w, 1, true, c | 1 << x);
            }
        }
        self.store(b, w, 1, false, 0)
    }

    fn white(&mut self, b: u64, w: u64) -> (bool, u64) {
        self.nodes += 1;
        let g = self.g;
        let p = g.cells_dist(g.full & !w);
        if p > self.l {
            return (false, 0);
        }
        if let Some(r) = self.probe(b, w, 0) {
            return r;
        }
        let sp = self.shortest(w, p) & !b;
        if bits(sp).any(|v| g.cells_dist(g.full & !(w | 1 << v)) > self.l) {
            return self.store(b, w, 0, false, 0);
        }
        let empty = g.full & !b & !w;
        let (mut must, mut acc);
        if self.nomust {
            must = empty;
            acc = 0;
        } else {
            let (wp, cp) = self.black(b, w);
            if !wp {
                return self.store(b, w, 0, false, 0);
            }
            must = cp & empty;
            acc = cp;
        }
        let mut cand: Vec<(u32, u32)> = bits(must).map(|y| (g.cells_dist(g.full & !(w | 1 << y)), y)).collect();
        cand.sort_by(|x, y| y.0.cmp(&x.0));
        for (_, y) in cand {
            if must & (1 << y) == 0 {
                continue;
            }
            let (win, c) = self.black(b, w | 1 << y);
            if !win {
                return self.store(b, w, 0, false, 0);
            }
            acc |= (1 << y) | c;
            if !self.nomust {
                must &= c;
                if must == 0 {
                    break;
                }
            }
        }
        self.store(b, w, 0, true, acc)
    }
}

/// Can Black guarantee a winning chain of at most L cells? One thread per first move.
fn lambda(n: u32, l: u32, threads: usize, log2: u32, nomust: bool, noreach: bool) {
    use std::sync::atomic::{AtomicUsize, Ordering};
    use std::sync::Mutex;
    let g = Geo::new(n);
    let cells = n * n;
    let moves: Vec<u32> = (0..cells).filter(|&x| x <= cells - 1 - x).collect();
    let next = AtomicUsize::new(0);
    let wins = Mutex::new(vec![]);
    let t0 = Instant::now();
    std::thread::scope(|sc| {
        for _ in 0..threads {
            sc.spawn(|| loop {
                let i = next.fetch_add(1, Ordering::SeqCst);
                if i >= moves.len() {
                    return;
                }
                let x = moves[i];
                let d1 = std::env::var("LAM_D1").map(|v| v == "1").unwrap_or(false);
                let mut s = Lambda { g, l, tt: vec![Ent::default(); 1 << log2], mask: (1 << log2) - 1, nodes: 0, nomust, noreach, d1, lt: vec![], lb: vec![] };
                let t = Instant::now();
                let (win, _) = if g.cells_dist(1 << x) <= l { (true, 0) } else { s.white(1 << x, 0) };
                println!(
                    "lambda n={n} L={l} first ({},{}): {} | nodes {} | {:.1}s",
                    x / n, x % n,
                    if win { "Black WINS" } else { "White holds" },
                    s.nodes,
                    t.elapsed().as_secs_f64()
                );
                if win {
                    wins.lock().unwrap().push(format!("({},{})", x / n, x % n));
                }
            });
        }
    });
    let w = wins.into_inner().unwrap();
    println!(
        "lambda n={n} L={l} nomust={nomust} noreach={noreach}: Black {} | winning first moves: [{}] | {:.1}s total",
        if w.is_empty() { "cannot guarantee it" } else { "CAN guarantee it" },
        w.join(" "),
        t0.elapsed().as_secs_f64()
    );
}

fn bits(mut x: u64) -> impl Iterator<Item = u32> {
    std::iter::from_fn(move || {
        if x == 0 {
            None
        } else {
            let i = x.trailing_zeros();
            x &= x - 1;
            Some(i)
        }
    })
}

#[derive(Clone, Copy, Default)]
struct Ent {
    b: u64,
    w: u64,
    carrier: u64, // in the stored (canonical) orientation
    win_r: u8,    // smallest r proven winning for Black (0 = none)
    lose_r1: u8,  // largest r proven losing for Black, plus 1 (0 = none)
    side: u8,     // 1 = Black to move
    used: u8,
}

struct Solver {
    g: Geo,
    tt: Vec<Ent>,
    mask: usize,
    nodes: u64,
    lt: Vec<u64>,
    lb: Vec<u64>,
    nomust: bool, // try every White move (to check the mustplay pruning)
    noab: bool,   // switch off pruning A and B (to check them)
    lam: u32,     // > 0: λ mode, Black must first connect with a chain of <= lam cells
    strict: bool, // λ mode, reading D3: every minimal chain at that moment must be <= lam
}

enum Probe {
    Win(u64),
    Lose,
    Miss,
}

impl Solver {
    fn new(g: Geo, log2: u32) -> Solver {
        Solver { g, tt: vec![Ent::default(); 1 << log2], mask: (1 << log2) - 1, nodes: 0, lt: vec![], lb: vec![], nomust: false, noab: false, lam: 0, strict: false }
    }

    /// Canonical key under the 180° rotation (it keeps Black's top-bottom goal).
    fn canon(&self, b: u64, w: u64) -> (u64, u64, bool) {
        let (rb, rw) = (self.g.rot(b), self.g.rot(w));
        if (rb, rw) < (b, w) { (rb, rw, true) } else { (b, w, false) }
    }

    fn slot(&self, b: u64, w: u64, side: u8) -> usize {
        let mut h = b.wrapping_mul(0x9E37_79B9_7F4A_7C15) ^ w.wrapping_mul(0xC2B2_AE3D_27D4_EB4F) ^ side as u64;
        h ^= h >> 29;
        h = h.wrapping_mul(0xBF58_476D_1CE4_E5B9);
        h ^= h >> 32;
        h as usize & self.mask
    }

    fn probe(&self, b: u64, w: u64, side: u8, r: u32) -> Probe {
        let (cb, cw, rotd) = self.canon(b, w);
        let e = &self.tt[self.slot(cb, cw, side)];
        if e.used == 0 || e.b != cb || e.w != cw || e.side != side {
            return Probe::Miss;
        }
        if e.win_r != 0 && r >= e.win_r as u32 {
            let c = if rotd { self.g.rot(e.carrier) } else { e.carrier };
            return Probe::Win(c);
        }
        if e.lose_r1 != 0 && r + 1 <= e.lose_r1 as u32 {
            return Probe::Lose;
        }
        Probe::Miss
    }

    fn store(&mut self, b: u64, w: u64, side: u8, r: u32, win: bool, carrier: u64) {
        let (cb, cw, rotd) = self.canon(b, w);
        let i = self.slot(cb, cw, side);
        let c = if rotd { self.g.rot(carrier) } else { carrier };
        let e = &mut self.tt[i];
        if e.used == 0 || e.b != cb || e.w != cw || e.side != side {
            *e = Ent { b: cb, w: cw, side, used: 1, ..Ent::default() };
        }
        if win {
            if e.win_r == 0 || (r as u8) < e.win_r {
                e.win_r = r as u8;
                e.carrier = c;
            }
        } else if (r as u8 + 1) > e.lose_r1 {
            e.lose_r1 = r as u8 + 1;
        }
    }

    /// Black to move with r moves left. Returns (Black wins, carrier of the win).
    fn black(&mut self, b: u64, w: u64, r: u32) -> (bool, u64) {
        self.nodes += 1;
        let d = self.g.dist(b, w, r);
        if d == 0 {
            return (true, 0);
        }
        if d > r {
            return (false, 0);
        }
        // λ mode: no chain of <= lam non-White cells left means no short win ever.
        if self.lam > 0 && self.g.cells_dist(self.g.full & !w) > self.lam {
            return (false, 0);
        }
        match self.probe(b, w, 1, r) {
            Probe::Win(c) => return (true, c),
            Probe::Lose => return (false, 0),
            Probe::Miss => {}
        }
        let (mut lt, mut lb) = (std::mem::take(&mut self.lt), std::mem::take(&mut self.lb));
        self.g.layers(b, w, self.g.top, r, &mut lt);
        self.g.layers(b, w, self.g.bottom, r, &mut lb);
        let sp = self.g.within(b, w, d, &lt, &lb);
        // A move on no connection with <= r empty cells is never on Black's final chain,
        // so it can't be needed (pruning A; a strategy using it reduces to a shorter one).
        let mut reach = self.g.within(b, w, r, &lt, &lb);
        if self.lam > 0 {
            // ...and in λ mode a cell on no chain of <= lam cells is never on it either.
            reach &= self.g.reach_cells(w, self.lam, &mut lt, &mut lb);
        }
        self.lt = lt;
        self.lb = lb;
        if d == 1 && self.lam == 0 {
            let x = sp.trailing_zeros();
            self.store(b, w, 1, r, true, 1 << x);
            return (true, 1 << x);
        }
        if self.lam > 0 {
            // Connecting ends the game: a win iff Black's shortest chain is <= lam cells.
            // Only cells in `sp` with d == 1 can connect now; long connections are skipped below.
            if d == 1 {
                // strict (D3): every inclusion-minimal chain must be short, not just one.
                let ok = |s: &Self, nb: u64| {
                    if s.strict { s.g.max_minimal_chain(nb) <= s.lam } else { s.g.cells_dist(nb) <= s.lam }
                };
                if let Some(x) = bits(sp).find(|&x| ok(self, b | 1 << x)) {
                    self.store(b, w, 1, r, true, 1 << x);
                    return (true, 1 << x);
                }
            }
        }
        // Cut cells: a White stone there leaves every connection longer than r. They lie
        // on every shortest connection. Two of them lose (Black fills one, White the
        // other); one of them is Black's only move (pruning B).
        let mut cut = 0u64;
        for v in bits(if self.noab { 0 } else { sp }) {
            if self.g.dist(b, w | 1 << v, r) > r {
                cut |= 1 << v;
                if cut.count_ones() >= 2 {
                    self.store(b, w, 1, r, false, 0);
                    return (false, 0);
                }
            }
        }
        let (first, rest) = if self.noab {
            (sp, self.g.full & !b & !w & !sp)
        } else if cut != 0 {
            (cut, 0)
        } else {
            (sp, reach & !sp)
        };
        // In λ mode, keep only cells that can still be on a short chain (`reach`), and
        // never play a cell that connects with only long chains (that ends the game lost).
        let lam_ok = if self.lam > 0 { reach } else { !0 };
        for x in bits(first & lam_ok).chain(bits(rest & lam_ok)) {
            if self.lam > 0 && d == 1 && self.g.connected(b | 1 << x) {
                continue; // a short one would have been taken above
            }
            let (win, c) = self.white(b | 1 << x, w, r - 1);
            if win {
                let c = c | 1 << x;
                self.store(b, w, 1, r, true, c);
                return (true, c);
            }
        }
        self.store(b, w, 1, r, false, 0);
        (false, 0)
    }

    /// White to move; Black then has r moves left.
    fn white(&mut self, b: u64, w: u64, r: u32) -> (bool, u64) {
        self.nodes += 1;
        let d = self.g.dist(b, w, r);
        if d > r {
            return (false, 0);
        }
        if self.lam > 0 && self.g.cells_dist(self.g.full & !w) > self.lam {
            return (false, 0);
        }
        match self.probe(b, w, 0, r) {
            Probe::Win(c) => return (true, c),
            Probe::Lose => return (false, 0),
            Probe::Miss => {}
        }
        // A single White stone that pushes every connection past r ends it now; such a
        // cell is on every shortest connection.
        let (mut lt, mut lb) = (std::mem::take(&mut self.lt), std::mem::take(&mut self.lb));
        self.g.layers(b, w, self.g.top, d, &mut lt);
        self.g.layers(b, w, self.g.bottom, d, &mut lb);
        let sp = self.g.within(b, w, d, &lt, &lb);
        self.lt = lt;
        self.lb = lb;
        if !self.noab && bits(sp).any(|v| self.g.dist(b, w | 1 << v, r) > r) {
            self.store(b, w, 0, r, false, 0);
            return (false, 0);
        }
        let empty = self.g.full & !b & !w;
        let (mut must, mut acc);
        if self.nomust {
            must = empty;
            acc = 0;
        } else {
            // If Black wins even when White passes, White must play inside that win's
            // carrier: a stone elsewhere acts like a pass for the same Black strategy.
            let (wp, cp) = self.black(b, w, r);
            if !wp {
                self.store(b, w, 0, r, false, 0);
                return (false, 0);
            }
            must = cp & empty;
            acc = cp;
        }
        // Try moves that push Black's distance up first.
        let mut cand: Vec<(u32, u32)> = bits(must).map(|y| (self.g.dist(b, w | 1 << y, r + 1), y)).collect();
        cand.sort_by(|a, b| b.0.cmp(&a.0));
        for (_, y) in cand {
            if must & (1 << y) == 0 {
                continue;
            }
            let (win, c) = self.black(b, w | 1 << y, r);
            if !win {
                self.store(b, w, 0, r, false, 0);
                return (false, 0);
            }
            acc |= (1 << y) | c;
            if !self.nomust {
                must &= c;
                if must == 0 {
                    break;
                }
            }
        }
        self.store(b, w, 0, r, true, acc);
        (true, acc)
    }
}

/// Brute force: no distance bound, no mustplay, no symmetry; exact-r memo only.
struct Plain {
    g: Geo,
    memo: HashMap<(u64, u64, u8, u8), bool>,
    nodes: u64,
}

impl Plain {
    fn black(&mut self, b: u64, w: u64, r: u32) -> bool {
        self.nodes += 1;
        if self.g.connected(b) {
            return true;
        }
        if r == 0 {
            return false;
        }
        if let Some(&v) = self.memo.get(&(b, w, 1, r as u8)) {
            return v;
        }
        let empty = self.g.full & !b & !w;
        let v = bits(empty).any(|x| {
            let nb = b | 1 << x;
            self.g.connected(nb) || self.white(nb, w, r - 1)
        });
        self.memo.insert((b, w, 1, r as u8), v);
        v
    }

    fn white(&mut self, b: u64, w: u64, r: u32) -> bool {
        self.nodes += 1;
        if r == 0 {
            return false;
        }
        if let Some(&v) = self.memo.get(&(b, w, 0, r as u8)) {
            return v;
        }
        let empty = self.g.full & !b & !w;
        // `all` over no moves would be vacuously true; a full board means Black lost.
        let v = empty != 0 && bits(empty).all(|y| self.black(b, w | 1 << y, r));
        self.memo.insert((b, w, 0, r as u8), v);
        v
    }
}

fn fast(n: u32, k: u32, nomust: bool) -> bool {
    let g = Geo::new(n);
    let mut s = Solver::new(g, 26);
    s.nomust = nomust;
    let t = Instant::now();
    let mut winners = vec![];
    let cells = n * n;
    for x in 0..cells {
        if cells - 1 - x < x {
            continue; // 180° twin already tried
        }
        let (win, _) = s.white(1 << x, 0, k - 1);
        if win {
            winners.push(format!("({},{})", x / n, x % n));
        }
    }
    let win = !winners.is_empty();
    println!(
        "n={n} k={k}: Black {} within {k} moves | winning first moves (up to 180°): [{}] | nodes {} | {:.2}s",
        if win { "WINS" } else { "cannot win" },
        winners.join(" "),
        s.nodes,
        t.elapsed().as_secs_f64()
    );
    win
}

/// Every first move (up to 180°) on its own thread with its own table; prints each
/// result as it lands, so the per-move table is part of the record.
fn par(n: u32, k: u32, threads: usize, log2: u32, nomust: bool, noab: bool) {
    par_rect(n, n, k, threads, log2, nomust, noab, 0)
}

#[allow(clippy::too_many_arguments)]
fn par_rect(rows: u32, n: u32, k: u32, threads: usize, log2: u32, nomust: bool, noab: bool, lam: u32) {
    use std::sync::atomic::{AtomicUsize, Ordering};
    use std::sync::Mutex;
    let g = Geo::rect(rows, n);
    let cells = rows * n;
    let mut moves: Vec<u32> = (0..cells).filter(|&x| x <= cells - 1 - x).collect();
    // Central openings first: they are the likely winners.
    let off = |x: u32| {
        let (r, c) = ((x / n) as i32 * 2 - (rows as i32 - 1), (x % n) as i32 * 2 - (n as i32 - 1));
        r * r + c * c + r * c
    };
    moves.sort_by_key(|&x| off(x));
    let next = AtomicUsize::new(0);
    let wins = Mutex::new(vec![]);
    let t0 = Instant::now();
    std::thread::scope(|sc| {
        for _ in 0..threads {
            sc.spawn(|| loop {
                let i = next.fetch_add(1, Ordering::SeqCst);
                if i >= moves.len() {
                    return;
                }
                let x = moves[i];
                let mut s = Solver::new(g, log2);
                s.nomust = nomust;
                s.noab = noab;
                s.lam = lam;
                // LAM_STRICT=1 selects reading D3 (all minimal chains short)
                s.strict = std::env::var("LAM_STRICT").map(|v| v == "1").unwrap_or(false);
                let t = Instant::now();
                let (win, _) = s.white(1 << x, 0, k - 1);
                println!(
                    "{rows}x{n} k={k} lam={lam} first ({},{}): {} | nodes {} | {:.1}s",
                    x / n,
                    x % n,
                    if win { "Black WINS" } else { "White holds" },
                    s.nodes,
                    t.elapsed().as_secs_f64()
                );
                if win {
                    wins.lock().unwrap().push(format!("({},{})", x / n, x % n));
                }
            });
        }
    });
    let w = wins.into_inner().unwrap();
    println!(
        "{rows}x{n} k={k} lam={lam}: Black {} within {k} moves | winning first moves: [{}] | {:.1}s total",
        if w.is_empty() { "cannot win" } else { "WINS" },
        w.join(" "),
        t0.elapsed().as_secs_f64()
    );
}

/// Check one first move x: every White reply y must leave Black a win within k-1 more
/// moves. One job per reply, so the mustplay-free check (nomust) can use every core.
fn sub(n: u32, k: u32, x: u32, threads: usize, log2: u32, nomust: bool, noab: bool) {
    use std::sync::atomic::{AtomicUsize, Ordering};
    use std::sync::Mutex;
    let g = Geo::new(n);
    // ONLY="r,c r,c ..." restricts the check to those replies (to resume an interrupted run)
    let only: Option<Vec<u32>> = std::env::var("ONLY").ok().map(|s| {
        s.split_whitespace()
            .map(|rc| {
                let (r, c) = rc.split_once(',').unwrap();
                r.parse::<u32>().unwrap() * n + c.parse::<u32>().unwrap()
            })
            .collect()
    });
    let replies: Vec<u32> = (0..n * n).filter(|&y| y != x && only.as_ref().map_or(true, |o| o.contains(&y))).collect();
    let next = AtomicUsize::new(0);
    let holds = Mutex::new(vec![]);
    let t0 = Instant::now();
    std::thread::scope(|sc| {
        for _ in 0..threads {
            sc.spawn(|| loop {
                let i = next.fetch_add(1, Ordering::SeqCst);
                if i >= replies.len() {
                    return;
                }
                let y = replies[i];
                let mut s = Solver::new(g, log2);
                s.nomust = nomust;
                s.noab = noab;
                // LAM=<L> checks the timed λ question instead of δ (LAM_STRICT=1: reading D3)
                s.lam = std::env::var("LAM").ok().and_then(|v| v.parse().ok()).unwrap_or(0);
                s.strict = std::env::var("LAM_STRICT").map(|v| v == "1").unwrap_or(false);
                let t = Instant::now();
                let (win, _) = s.black(1 << x, 1 << y, k - 1);
                println!(
                    "first ({},{}) reply ({},{}): {} | nodes {} | {:.1}s",
                    x / n, x % n, y / n, y % n,
                    if win { "Black wins" } else { "WHITE HOLDS" },
                    s.nodes,
                    t.elapsed().as_secs_f64()
                );
                if !win {
                    holds.lock().unwrap().push(format!("({},{})", y / n, y % n));
                }
            });
        }
    });
    let h = holds.into_inner().unwrap();
    println!(
        "n={n} k={k} first ({},{}) nomust={nomust} noab={noab}: {} | {:.1}s total",
        x / n,
        x % n,
        if h.is_empty() { "Black wins against every reply".to_string() } else { format!("White holds with [{}]", h.join(" ")) },
        t0.elapsed().as_secs_f64()
    );
}

fn plain(n: u32, k: u32) -> bool {
    let g = Geo::new(n);
    let mut p = Plain { g, memo: HashMap::new(), nodes: 0 };
    let t = Instant::now();
    let win = p.black(0, 0, k);
    println!(
        "n={n} k={k}: plain says Black {} | nodes {} | {:.2}s",
        if win { "WINS" } else { "cannot win" },
        p.nodes,
        t.elapsed().as_secs_f64()
    );
    win
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let n: u32 = a[1].parse().unwrap();
    match a[2].as_str() {
        "par" => {
            // hexmin <n> par <k> <threads> <log2 table entries per thread> [nomust] [noab]
            let k: u32 = a[3].parse().unwrap();
            let th: usize = a[4].parse().unwrap();
            let lg: u32 = a[5].parse().unwrap();
            let has = |f: &str| a[6..].iter().any(|s| s == f);
            par(n, k, th, lg, has("nomust"), has("noab"));
        }
        "rect" => {
            // hexmin <rows> rect <cols> <k> <threads> <log2> [nomust] [noab]
            let cols: u32 = a[3].parse().unwrap();
            let k: u32 = a[4].parse().unwrap();
            let th: usize = a[5].parse().unwrap();
            let lg: u32 = a[6].parse().unwrap();
            let has = |f: &str| a[7..].iter().any(|s| s == f);
            par_rect(n, cols, k, th, lg, has("nomust"), has("noab"), 0);
        }
        "lamk" => {
            // hexmin <rows> lamk <cols> <L> <k> <threads> <log2> [nomust] [noab]
            // Can Black force a first connection with a chain of <= L cells within k moves?
            // A yes proves λ <= L.
            let cols: u32 = a[3].parse().unwrap();
            let l: u32 = a[4].parse().unwrap();
            let k: u32 = a[5].parse().unwrap();
            let th: usize = a[6].parse().unwrap();
            let lg: u32 = a[7].parse().unwrap();
            let has = |f: &str| a[8..].iter().any(|s| s == f);
            par_rect(n, cols, k, th, lg, has("nomust"), has("noab"), l);
        }
        "lambda" => {
            // hexmin <n> lambda <L> <threads> <log2> [nomust] [noreach]
            let l: u32 = a[3].parse().unwrap();
            let th: usize = a[4].parse().unwrap();
            let lg: u32 = a[5].parse().unwrap();
            let has = |f: &str| a[6..].iter().any(|s| s == f);
            lambda(n, l, th, lg, has("nomust"), has("noreach"));
        }
        "sub" => {
            // hexmin <n> sub <k> <row> <col> <threads> <log2> [nomust] [noab]
            let k: u32 = a[3].parse().unwrap();
            let x = a[4].parse::<u32>().unwrap() * n + a[5].parse::<u32>().unwrap();
            let th: usize = a[6].parse().unwrap();
            let lg: u32 = a[7].parse().unwrap();
            let has = |f: &str| a[8..].iter().any(|s| s == f);
            sub(n, k, x, th, lg, has("nomust"), has("noab"));
        }
        "scan" => {
            let (k0, k1): (u32, u32) = (a[3].parse().unwrap(), a[4].parse().unwrap());
            for k in k0..=k1 {
                fast(n, k, false);
            }
        }
        k => {
            let k: u32 = k.parse().unwrap();
            match a.get(3).map(|s| s.as_str()) {
                Some("plain") => {
                    plain(n, k);
                }
                Some("nomust") => {
                    fast(n, k, true);
                }
                _ => {
                    fast(n, k, false);
                }
            }
        }
    }
}
