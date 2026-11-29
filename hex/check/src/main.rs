//! Independent re-check of "can Black (first player, top-bottom) force a win on n x n Hex
//! within k of her own moves?". Shares no code with hexmin: neighbours come from
//! coordinates, distance is a plain deque 0-1 BFS, and the only pruning is the obvious one
//! (if more empty cells are needed than moves remain, that side of the search fails).
//! No mustplay, no symmetry, no pruning A/B.
//!
//!   hexcheck <rows> <cols> <k> <threads> <log2 table entries per thread> [lam [row col]]
//! Prints the result for every first move (or only <row col>). With lam > 0 it decides
//! Campbell's Hex(n, lam) within k moves: Black wins once her stones contain a chain of at
//! most lam cells; a longer connection does not end the game.

use std::collections::VecDeque;
use std::time::Instant;

struct Board {
    rows: usize,
    n: usize, // columns
    nb: Vec<Vec<usize>>,
}

impl Board {
    fn new(rows: usize, n: usize) -> Board {
        let mut nb = vec![vec![]; rows * n];
        for r in 0..rows as i32 {
            for c in 0..n as i32 {
                for (dr, dc) in [(-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0)] {
                    let (rr, cc) = (r + dr, c + dc);
                    if rr >= 0 && rr < rows as i32 && cc >= 0 && cc < n as i32 {
                        nb[(r * n as i32 + c) as usize].push((rr * n as i32 + cc) as usize);
                    }
                }
            }
        }
        Board { rows, n, nb }
    }

    /// Fewest empty cells on a top-to-bottom chain avoiding White (Black cells are free).
    fn dist(&self, b: u64, w: u64) -> u32 {
        let n = self.n;
        let mut d = vec![u32::MAX; self.rows * n];
        let mut q = VecDeque::new();
        for c in 0..n {
            if w >> c & 1 == 0 {
                let cost = if b >> c & 1 == 1 { 0 } else { 1 };
                d[c] = cost;
                if cost == 0 { q.push_front(c) } else { q.push_back(c) }
            }
        }
        let mut best = u32::MAX;
        while let Some(u) = q.pop_front() {
            let du = d[u];
            if u / n == self.rows - 1 {
                best = best.min(du);
            }
            for &v in &self.nb[u] {
                if w >> v & 1 == 1 {
                    continue;
                }
                let nd = du + if b >> v & 1 == 1 { 0 } else { 1 };
                if nd < d[v] {
                    d[v] = nd;
                    if b >> v & 1 == 1 { q.push_front(v) } else { q.push_back(v) }
                }
            }
        }
        best
    }

    /// Cells on the shortest top-to-bottom chain using only cells of `set` (plain BFS).
    fn chain_len(&self, set: u64) -> u32 {
        let n = self.n;
        let mut d = vec![u32::MAX; self.rows * n];
        let mut q = VecDeque::new();
        for c in 0..n {
            if set >> c & 1 == 1 {
                d[c] = 1;
                q.push_back(c);
            }
        }
        while let Some(u) = q.pop_front() {
            if u / n == self.rows - 1 {
                return d[u];
            }
            for &v in &self.nb[u] {
                if set >> v & 1 == 1 && d[v] == u32::MAX {
                    d[v] = d[u] + 1;
                    q.push_back(v);
                }
            }
        }
        u32::MAX
    }
}

#[derive(Clone, Copy, Default)]
struct E {
    b: u64,
    w: u64,
    side: u8,
    win_min: u8,  // Black wins with this many moves (0 = unknown)
    lose_max: u8, // Black fails with this many moves, plus 1 (0 = unknown)
}

struct Check<'a> {
    bd: &'a Board,
    full: u64,
    tt: Vec<E>,
    mask: usize,
    nodes: u64,
    lam: u32,
}

impl Check<'_> {
    fn slot(&self, b: u64, w: u64, side: u8) -> usize {
        let h = (b ^ w.rotate_left(29) ^ (side as u64) << 63).wrapping_mul(0xD6E8_FEB8_6659_FD93);
        (h ^ h >> 32) as usize & self.mask
    }

    fn get(&self, b: u64, w: u64, side: u8, r: u32) -> Option<bool> {
        let e = self.tt[self.slot(b, w, side)];
        if e.b != b || e.w != w || e.side != side {
            return None;
        }
        if e.win_min != 0 && r >= e.win_min as u32 {
            return Some(true);
        }
        if e.lose_max != 0 && r < e.lose_max as u32 {
            return Some(false);
        }
        None
    }

    fn put(&mut self, b: u64, w: u64, side: u8, r: u32, win: bool) {
        let i = self.slot(b, w, side);
        let e = &mut self.tt[i];
        if e.b != b || e.w != w || e.side != side {
            *e = E { b, w, side, ..E::default() };
        }
        if win {
            if e.win_min == 0 || r < e.win_min as u32 {
                e.win_min = r as u8;
            }
        } else if r + 1 > e.lose_max as u32 {
            e.lose_max = r as u8 + 1;
        }
    }

    /// Has Black won? δ: she is connected. λ (Campbell's Hex(n, l)): her stones contain a
    /// top-bottom chain of at most `lam` cells; a longer connection does not end the game.
    fn won(&self, b: u64) -> bool {
        if self.lam == 0 { self.bd.dist(b, !b) == 0 } else { self.bd.chain_len(b) <= self.lam }
    }

    /// Black can't win any more: no moves left, a connection needs more empty cells than
    /// she has moves, or (λ) every chain avoiding White is longer than `lam`.
    fn hopeless(&self, b: u64, w: u64, r: u32) -> bool {
        r == 0
            || self.full & !b & !w == 0
            || self.bd.dist(b, w) > r
            || (self.lam > 0 && self.bd.chain_len(self.full & !w) > self.lam)
    }

    /// Black to move, r moves left.
    fn black(&mut self, b: u64, w: u64, r: u32) -> bool {
        self.nodes += 1;
        if self.won(b) {
            return true;
        }
        if self.hopeless(b, w, r) {
            return false;
        }
        if let Some(v) = self.get(b, w, 1, r) {
            return v;
        }
        let empty = self.full & !b & !w;
        let mut win = false;
        for x in 0..self.bd.rows * self.bd.n {
            if empty >> x & 1 == 1 && self.white(b | 1 << x, w, r - 1) {
                win = true;
                break;
            }
        }
        self.put(b, w, 1, r, win);
        win
    }

    /// White to move; Black then has r moves left.
    fn white(&mut self, b: u64, w: u64, r: u32) -> bool {
        self.nodes += 1;
        if self.won(b) {
            return true;
        }
        if self.hopeless(b, w, r) {
            return false;
        }
        if let Some(v) = self.get(b, w, 0, r) {
            return v;
        }
        let empty = self.full & !b & !w;
        // Try the replies that leave Black farthest from connecting first.
        let mut ys: Vec<(u32, usize)> = (0..self.bd.rows * self.bd.n)
            .filter(|&y| empty >> y & 1 == 1)
            .map(|y| (self.bd.dist(b, w | 1 << y), y))
            .collect();
        ys.sort_by(|p, q| q.0.cmp(&p.0));
        let mut win = true;
        for (_, y) in ys {
            if !self.black(b, w | 1 << y, r) {
                win = false;
                break;
            }
        }
        self.put(b, w, 0, r, win);
        win
    }
}

fn main() {
    use std::sync::atomic::{AtomicUsize, Ordering};
    let a: Vec<String> = std::env::args().collect();
    let rows: usize = a[1].parse().unwrap();
    let n: usize = a[2].parse().unwrap();
    let k: u32 = a[3].parse().unwrap();
    let threads: usize = a[4].parse().unwrap();
    let lg: u32 = a[5].parse().unwrap();
    // optional: <lam> (0 = δ) and a single first move <row> <col>
    let lam: u32 = a.get(6).map(|s| s.parse().unwrap()).unwrap_or(0);
    let only: Option<usize> = a.get(8).map(|c| a[7].parse::<usize>().unwrap() * n + c.parse::<usize>().unwrap());
    let bd = Board::new(rows, n);
    let cells = rows * n;
    let full = if cells == 64 { !0 } else { (1u64 << cells) - 1 };
    let firsts: Vec<usize> = match only {
        Some(x) => vec![x],
        None => (0..cells).collect(),
    };
    let next = AtomicUsize::new(0);
    let wins = AtomicUsize::new(0);
    let t0 = Instant::now();
    std::thread::scope(|sc| {
        for _ in 0..threads {
            sc.spawn(|| loop {
                let i = next.fetch_add(1, Ordering::SeqCst);
                if i >= firsts.len() {
                    return;
                }
                let x = firsts[i];
                let mut c = Check { bd: &bd, full, tt: vec![E::default(); 1 << lg], mask: (1 << lg) - 1, nodes: 0, lam };
                let t = Instant::now();
                let win = c.white(1 << x, 0, k - 1);
                if win {
                    wins.fetch_add(1, Ordering::SeqCst);
                }
                println!(
                    "check {rows}x{n} k={k} lam={lam} first ({},{}): {} | nodes {} | {:.1}s",
                    x / n,
                    x % n,
                    if win { "Black WINS" } else { "White holds" },
                    c.nodes,
                    t.elapsed().as_secs_f64()
                );
            });
        }
    });
    println!(
        "check {rows}x{n} k={k} lam={lam}: {} winning first moves out of {} | {:.1}s",
        wins.load(Ordering::SeqCst),
        firsts.len(),
        t0.elapsed().as_secs_f64()
    );
}
