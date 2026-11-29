//! Stotting Maker–Breaker games (Carmesin–Mogge, arXiv 2605.29851): the board is claimed in
//! turns of two moves; in the classical game Breaker moves first in every turn, in the stotting
//! game Breaker decides before every turn who moves first in it. (An odd last element goes to
//! whoever moves first in the last turn.) Maker wins by claiming a whole winning set.
//!
//!   stott <game> [variant ...]     variants: classic (default), stotting, makerfirst,
//!                                  lastswitch (Maker first in every turn but the last)
//!   game: tri:n | k4:n | c4:n | ham:n | pm:n | span:n (spanning trees = connectivity game)
//!         | ttt:r:c:k (k in a row, rows/columns/diagonals) | sets:a.b.c,d.e,... (explicit)

use std::collections::HashMap;

struct Game {
    m: usize,         // board size
    sets: Vec<u64>,   // winning sets
}

fn edges(n: usize) -> Vec<(usize, usize)> {
    (0..n).flat_map(|a| (a + 1..n).map(move |b| (a, b))).collect()
}

fn edge_mask(es: &[(usize, usize)], list: &[(usize, usize)]) -> u64 {
    list.iter().fold(0, |acc, &(a, b)| {
        let (a, b) = (a.min(b), a.max(b));
        acc | 1 << es.iter().position(|&e| e == (a, b)).unwrap()
    })
}

fn permutations(v: Vec<usize>) -> Vec<Vec<usize>> {
    if v.len() <= 1 {
        return vec![v];
    }
    let mut out = vec![];
    for i in 0..v.len() {
        let mut rest = v.clone();
        let x = rest.remove(i);
        for mut p in permutations(rest) {
            p.insert(0, x);
            out.push(p);
        }
    }
    out
}

fn game(spec: &str) -> Game {
    let p: Vec<&str> = spec.split(':').collect();
    let num = |i: usize| p[i].parse::<usize>().unwrap();
    let mut sets: Vec<u64> = vec![];
    let m;
    match p[0] {
        "tri" | "k4" | "c4" | "ham" | "pm" | "span" => {
            let n = num(1);
            let es = edges(n);
            m = es.len();
            assert!(m <= 64);
            match p[0] {
                "tri" => for a in 0..n { for b in a + 1..n { for c in b + 1..n { sets.push(edge_mask(&es, &[(a, b), (b, c), (a, c)])); } } },
                "k4" => for a in 0..n { for b in a + 1..n { for c in b + 1..n { for d in c + 1..n {
                    sets.push(edge_mask(&es, &[(a, b), (a, c), (a, d), (b, c), (b, d), (c, d)]));
                } } } },
                "c4" => for a in 0..n { for b in 0..n { for c in 0..n { for d in 0..n {
                    let q = [a, b, c, d];
                    if a < b && a < c && a < d && b < d && q.iter().collect::<std::collections::HashSet<_>>().len() == 4 {
                        sets.push(edge_mask(&es, &[(a, b), (b, c), (c, d), (d, a)]));
                    }
                } } } },
                "ham" => for perm in permutations((1..n).collect()) {
                    if perm[0] < perm[n - 2] {
                        let mut cyc = vec![(0, perm[0])];
                        for w in perm.windows(2) { cyc.push((w[0], w[1])); }
                        cyc.push((perm[n - 2], 0));
                        sets.push(edge_mask(&es, &cyc));
                    }
                },
                "pm" => {
                    fn go(left: Vec<usize>, cur: &mut Vec<(usize, usize)>, es: &[(usize, usize)], out: &mut Vec<u64>) {
                        if left.is_empty() { out.push(edge_mask(es, cur)); return; }
                        for i in 1..left.len() {
                            let rest: Vec<usize> = left.iter().enumerate().filter(|&(j, _)| j != 0 && j != i).map(|(_, &x)| x).collect();
                            cur.push((left[0], left[i]));
                            go(rest, cur, es, out);
                            cur.pop();
                        }
                    }
                    go((0..n).collect(), &mut vec![], &es, &mut sets);
                }
                _ => {
                    // spanning trees: every (n-1)-edge subset that connects all vertices
                    let k = n - 1;
                    let mut idx: Vec<usize> = (0..k).collect();
                    loop {
                        let mut root: Vec<usize> = (0..n).collect();
                        fn find(r: &mut Vec<usize>, x: usize) -> usize { if r[x] != x { let y = find(r, r[x]); r[x] = y; } r[x] }
                        let mut comps = n;
                        for &i in &idx {
                            let (a, b) = es[i];
                            let (ra, rb) = (find(&mut root, a), find(&mut root, b));
                            if ra != rb { root[ra] = rb; comps -= 1; }
                        }
                        if comps == 1 { sets.push(idx.iter().fold(0, |acc, &i| acc | 1 << i)); }
                        let mut i = k;
                        while i > 0 && idx[i - 1] == m - k + i - 1 { i -= 1; }
                        if i == 0 { break; }
                        idx[i - 1] += 1;
                        for j in i..k { idx[j] = idx[j - 1] + 1; }
                    }
                }
            }
        }
        "ttt" => {
            let (r, c, k) = (num(1), num(2), num(3));
            m = r * c;
            for y in 0..r as i64 {
                for x in 0..c as i64 {
                    for (dx, dy) in [(1i64, 0i64), (0, 1), (1, 1), (1, -1)] {
                        let cells: Vec<(i64, i64)> = (0..k as i64).map(|t| (x + t * dx, y + t * dy)).collect();
                        if cells.iter().all(|&(a, b)| a >= 0 && b >= 0 && a < c as i64 && b < r as i64) {
                            sets.push(cells.iter().fold(0, |acc, &(a, b)| acc | 1 << (b as usize * c + a as usize)));
                        }
                    }
                }
            }
        }
        "spang" | "trig" => {
            // spanning trees (connectivity game) or triangles of an explicit graph "0-1.1-2..."
            let es: Vec<(usize, usize)> = p[1].split('.').map(|e| { let (a, b) = e.split_once('-').unwrap(); let (a, b): (usize, usize) = (a.parse().unwrap(), b.parse().unwrap()); (a.min(b), a.max(b)) }).collect();
            let n = es.iter().map(|&(_, b)| b + 1).max().unwrap();
            m = es.len();
            assert!(m <= 64);
            if p[0] == "trig" {
                for a in 0..n { for b in a + 1..n { for c in b + 1..n {
                    let tri = [(a, b), (b, c), (a, c)];
                    if tri.iter().all(|e| es.contains(e)) { sets.push(edge_mask(&es, &tri)); }
                } } }
            } else {
                let k = n - 1;
                let mut idx: Vec<usize> = (0..k).collect();
                loop {
                    let mut root: Vec<usize> = (0..n).collect();
                    fn find(r: &mut Vec<usize>, x: usize) -> usize { if r[x] != x { let y = find(r, r[x]); r[x] = y; } r[x] }
                    let mut comps = n;
                    for &i in &idx {
                        let (a, b) = es[i];
                        let (ra, rb) = (find(&mut root, a), find(&mut root, b));
                        if ra != rb { root[ra] = rb; comps -= 1; }
                    }
                    if comps == 1 { sets.push(idx.iter().fold(0, |acc, &i| acc | 1 << i)); }
                    let mut i = k;
                    while i > 0 && idx[i - 1] == m - k + i - 1 { i -= 1; }
                    if i == 0 { break; }
                    idx[i - 1] += 1;
                    for j in i..k { idx[j] = idx[j - 1] + 1; }
                }
            }
        }
        "sets" => {
            sets = p[1].split(',').map(|s| s.split('.').fold(0u64, |acc, x| acc | 1 << x.parse::<u32>().unwrap())).collect();
            m = sets.iter().map(|&s| 64 - s.leading_zeros() as usize).max().unwrap();
        }
        _ => panic!("game {spec}"),
    }
    sets.sort();
    sets.dedup();
    Game { m, sets }
}

/// Phase 0: start of a turn; 1: Maker moves second in the turn; 2: Breaker moves second.
struct Solver<'a> {
    g: &'a Game,
    stotting: bool,
    maker_first: bool,
    schedule: bool,
    memo: HashMap<(u64, u64, u8), bool>,
}

impl Solver<'_> {
    fn win(&mut self, mk: u64, br: u64, phase: u8) -> bool {
        let live: Vec<u64> = self.g.sets.iter().copied().filter(|&s| s & br == 0).collect();
        if live.iter().any(|&s| s & !mk == 0) {
            return true;
        }
        if live.is_empty() {
            return false;
        }
        let free = !(mk | br) & if self.g.m == 64 { !0 } else { (1u64 << self.g.m) - 1 };
        if free == 0 {
            return false;
        }
        if let Some(&r) = self.memo.get(&(mk, br, phase)) {
            return r;
        }
        // order the free elements by how many live sets they are in
        let mut cand: Vec<(usize, u32)> = (0..self.g.m).filter(|&e| free >> e & 1 == 1).map(|e| (live.iter().filter(|&&s| s >> e & 1 == 1).count(), e as u32)).collect();
        cand.sort_unstable_by(|a, b| b.cmp(a));
        let r = match phase {
            0 => {
                if self.schedule {
                    // fixed order: Maker first in every turn, Breaker first in the last turn
                    if cand.len() <= 2 { self.breaker_move(mk, br, &cand, 1) } else { self.maker_move(mk, br, &cand, 2) }
                } else if self.maker_first {
                    self.maker_move(mk, br, &cand, 2)
                } else if !self.stotting {
                    self.breaker_move(mk, br, &cand, 1)
                } else {
                    // Breaker picks the order that is worse for Maker
                    self.breaker_move(mk, br, &cand, 1) && self.maker_move(mk, br, &cand, 2)
                }
            }
            1 => self.maker_move(mk, br, &cand, 0),
            _ => self.breaker_move(mk, br, &cand, 0),
        };
        self.memo.insert((mk, br, phase), r);
        r
    }

    fn maker_move(&mut self, mk: u64, br: u64, cand: &[(usize, u32)], next: u8) -> bool {
        cand.iter().any(|&(_, e)| self.win(mk | 1 << e, br, next))
    }

    fn breaker_move(&mut self, mk: u64, br: u64, cand: &[(usize, u32)], next: u8) -> bool {
        cand.iter().all(|&(_, e)| self.win(mk, br | 1 << e, next))
    }
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let g = game(&a[1]);
    let variants: Vec<&str> = if a.len() > 2 { a[2..].iter().map(|s| s.as_str()).collect() } else { vec!["classic", "stotting"] };
    let mut out = vec![];
    for v in variants {
        let t = std::time::Instant::now();
        let mut s = Solver { g: &g, stotting: v == "stotting", maker_first: v == "makerfirst", schedule: v == "lastswitch", memo: HashMap::new() };
        let r = s.win(0, 0, 0);
        out.push(format!("{v}: {} ({} states, {:.1}s)", if r { "Maker wins" } else { "Breaker wins" }, s.memo.len(), t.elapsed().as_secs_f64()));
    }
    println!("{} [{} elements, {} winning sets]: {}", a[1], g.m, g.sets.len(), out.join(" | "));
}
