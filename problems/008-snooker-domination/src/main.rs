//! Snooker domination game (Fiscus–Hurlbert–Myzelev–Pence, arXiv 2504.03448): players alternately
//! choose an unchosen vertex (dominated or not); the player whose choice makes the chosen set
//! dominating wins. N = first player wins, P = second player wins.
//!
//!   snooker <graph> ...
//!   graph: path:n | cycle:n | grid:k:m | torus:a:b[:c] | kneser:m:t | petersen | edges:0-1,1-2,..

fn graph(spec: &str) -> Vec<u32> {
    let p: Vec<&str> = spec.split(':').collect();
    let nums: Vec<usize> = p[1..].iter().filter_map(|x| x.parse().ok()).collect();
    let mut e: Vec<(usize, usize)> = vec![];
    let n;
    match p[0] {
        "path" => { n = nums[0]; e = (1..n).map(|v| (v - 1, v)).collect(); }
        "cycle" => { n = nums[0]; e = (0..n).map(|v| (v, (v + 1) % n)).collect(); }
        "grid" | "torus" => {
            let dims = nums.clone();
            n = dims.iter().product();
            let wrap = p[0] == "torus";
            for v in 0..n {
                let mut stride = 1;
                for &d in &dims {
                    let c = v / stride % d;
                    if c + 1 < d {
                        e.push((v, v + stride));
                    } else if wrap && d > 2 {
                        e.push((v, v + stride - stride * d));
                    }
                    stride *= d;
                }
            }
        }
        "kneser" | "petersen" => {
            let (m, t) = if p[0] == "petersen" { (5, 2) } else { (nums[0], nums[1]) };
            let vs: Vec<u32> = (0u32..1 << m).filter(|x| x.count_ones() as usize == t).collect();
            n = vs.len();
            for i in 0..n { for j in i + 1..n { if vs[i] & vs[j] == 0 { e.push((i, j)); } } }
        }
        "edges" => {
            e = p[1].split(',').map(|x| { let (a, b) = x.split_once('-').unwrap(); (a.parse().unwrap(), b.parse().unwrap()) }).collect();
            n = e.iter().map(|&(a, b)| a.max(b) + 1).max().unwrap();
        }
        _ => panic!("graph {spec}"),
    }
    assert!(n <= 32);
    let mut closed: Vec<u32> = (0..n).map(|v| 1u32 << v).collect();
    for (a, b) in e {
        closed[a] |= 1 << b;
        closed[b] |= 1 << a;
    }
    closed
}

/// 2-bit memo per chosen set: 0 unknown, 1 = mover wins, 2 = mover loses.
struct Solver {
    closed: Vec<u32>,
    full: u32,
    memo: Vec<u64>,
    states: u64,
}

impl Solver {
    fn dom(&self, mut s: u32) -> u32 {
        let mut out = 0;
        while s != 0 {
            out |= self.closed[s.trailing_zeros() as usize];
            s &= s - 1;
        }
        out
    }

    fn get(&self, s: u32) -> u64 {
        self.memo[(s >> 5) as usize] >> (2 * (s & 31)) & 3
    }

    fn set(&mut self, s: u32, v: u64) {
        self.memo[(s >> 5) as usize] |= v << (2 * (s & 31));
    }

    /// Does the player to move win from chosen set s (not yet dominating)?
    fn wins(&mut self, s: u32) -> bool {
        match self.get(s) {
            1 => return true,
            2 => return false,
            _ => {}
        }
        self.states += 1;
        let d = self.dom(s);
        let free = self.full & !s;
        // an immediate win: some vertex completes the domination
        let mut x = free;
        let mut win = false;
        while x != 0 {
            let v = x.trailing_zeros();
            x &= x - 1;
            if (d | self.closed[v as usize]) == self.full {
                win = true;
                break;
            }
        }
        if !win {
            let mut x = free;
            while x != 0 {
                let v = x.trailing_zeros();
                x &= x - 1;
                if !self.wins(s | 1 << v) {
                    win = true;
                    break;
                }
            }
        }
        self.set(s, if win { 1 } else { 2 });
        win
    }
}

/// Same game for up to 64 vertices with a hash-map memo (for searches that stay small).
struct Sparse {
    closed: Vec<u64>,
    full: u64,
    memo: std::collections::HashMap<u64, bool>,
}

impl Sparse {
    fn wins(&mut self, s: u64) -> bool {
        if let Some(&r) = self.memo.get(&s) {
            return r;
        }
        let mut d = 0;
        let mut x = s;
        while x != 0 {
            d |= self.closed[x.trailing_zeros() as usize];
            x &= x - 1;
        }
        let free = self.full & !s;
        let mut win = (0..self.closed.len()).any(|v| free >> v & 1 == 1 && (d | self.closed[v]) == self.full);
        if !win {
            win = (0..self.closed.len()).any(|v| free >> v & 1 == 1 && !self.wins(s | 1 << v));
        }
        self.memo.insert(s, win);
        win
    }
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.first().map(|s| s == "sparse").unwrap_or(false) {
        // Kneser graphs K(m, t) with up to 64 vertices
        for spec in &args[1..] {
            let t = std::time::Instant::now();
            let p: Vec<usize> = spec.split(':').skip(1).map(|x| x.parse().unwrap()).collect();
            let vs: Vec<u64> = (0u64..1 << p[0]).filter(|x| x.count_ones() as usize == p[1]).collect();
            let n = vs.len();
            assert!(n <= 64);
            let closed: Vec<u64> = (0..n).map(|i| (0..n).filter(|&j| j == i || vs[i] & vs[j] == 0).fold(0, |a, j| a | 1 << j)).collect();
            let full = if n == 64 { !0 } else { (1u64 << n) - 1 };
            let mut s = Sparse { closed, full, memo: Default::default() };
            let r = s.wins(0);
            println!("{spec} ({n} vertices): {} | {} states, {:.1}s", if r { "N (first player wins)" } else { "P (second player wins)" }, s.memo.len(), t.elapsed().as_secs_f64());
        }
        return;
    }
    for spec in args {
        let t = std::time::Instant::now();
        let closed = graph(&spec);
        let n = closed.len();
        let full = ((1u64 << n) - 1) as u32;
        let mut s = Solver { closed, full, memo: vec![0u64; ((1usize << n) >> 5).max(1)], states: 0 };
        let r = s.wins(0);
        println!("{spec} ({n} vertices): {} | {} states, {:.1}s", if r { "N (first player wins)" } else { "P (second player wins)" }, s.states, t.elapsed().as_secs_f64());
    }
}
