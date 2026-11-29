//! Firefighting (Althoetmar–Schürenberg–Schade, arXiv 2505.11082; Bernshteyn–Lee's inspection
//! number): every vertex burns at time 0; each round m firefighters extinguish any m vertices F_t,
//! then the fire spreads, B_t = N[B_{t-1} \ F_t]. ffn(G) = least m that reaches B_T = ∅.
//!
//!   ffire brute <graph> <m>   BFS over burning sets (n <= 26), any graph
//!   ffire bin <d> <m>         complete binary tree B_d (d <= 6, m <= 3): BFS over clean sets up to
//!                             automorphism, trying only firefighter sets that are not dominated
//!   ffire lemma <graph> <m>   right side of Conjecture 7: an induced subgraph H and an i with
//!                             |N_H(W)| >= m for every W ⊆ V(H), |W| = i (n <= 22)
//!
//! graph: bin:d | path:n | cycle:n | complete:n | kab:a:b | spider:l1,l2,.. | edges:0-1,1-2,..

fn graph(spec: &str) -> Vec<Vec<usize>> {
    let p: Vec<&str> = spec.split(':').collect();
    let num = |i: usize| p[i].parse::<usize>().unwrap();
    let mut e: Vec<(usize, usize)> = vec![];
    let n = match p[0] {
        "bin" => {
            let n = (1 << (num(1) + 1)) - 1;
            e = (1..n).map(|v| ((v - 1) / 2, v)).collect();
            n
        }
        "path" => { e = (1..num(1)).map(|v| (v - 1, v)).collect(); num(1) }
        "cycle" => { e = (0..num(1)).map(|v| (v, (v + 1) % num(1))).collect(); num(1) }
        "complete" => { for v in 0..num(1) { for u in 0..v { e.push((u, v)); } } num(1) }
        "kab" => { for a in 0..num(1) { for b in 0..num(2) { e.push((a, num(1) + b)); } } num(1) + num(2) }
        "spider" => {
            let mut n = 1;
            for l in p[1].split(',') {
                let l: usize = l.parse().unwrap();
                for j in 0..l { e.push((if j == 0 { 0 } else { n + j - 1 }, n + j)); }
                n += l;
            }
            n
        }
        "edges" => {
            e = p[1].split(',').map(|x| { let (a, b) = x.split_once('-').unwrap(); (a.parse().unwrap(), b.parse().unwrap()) }).collect();
            e.iter().map(|&(a, b)| a.max(b) + 1).max().unwrap()
        }
        _ => panic!("graph {spec}"),
    };
    let mut adj = vec![vec![]; n];
    for (a, b) in e {
        adj[a].push(b);
        adj[b].push(a);
    }
    adj
}

/// Calls f on every k-subset of `items`, as a bit mask.
fn subsets<T: Copy + Default + std::ops::BitOr<Output = T>>(items: &[T], k: usize, f: &mut impl FnMut(T)) {
    fn go<T: Copy + std::ops::BitOr<Output = T>>(items: &[T], k: usize, start: usize, acc: T, f: &mut impl FnMut(T)) {
        if k == 0 {
            f(acc);
            return;
        }
        for i in start..=items.len() - k {
            go(items, k - 1, i + 1, acc | items[i], f);
        }
    }
    go(items, k, 0, T::default(), f);
}

/// Shortest winning length with m firefighters, or None.
fn brute(adj: &[Vec<usize>], m: usize) -> Option<usize> {
    let n = adj.len();
    assert!(n <= 26);
    let closed: Vec<u32> = (0..n).map(|v| adj[v].iter().fold(1u32 << v, |a, &u| a | 1 << u)).collect();
    let spread = |mut s: u32| {
        let mut out = 0;
        while s != 0 {
            out |= closed[s.trailing_zeros() as usize];
            s &= s - 1;
        }
        out
    };
    let full = ((1u64 << n) - 1) as u32;
    let mut seen = vec![false; 1 << n];
    seen[full as usize] = true;
    let mut frontier = vec![full];
    for t in 1.. {
        let mut next = vec![];
        for &b in &frontier {
            let items: Vec<u32> = (0..n).filter(|&v| b >> v & 1 == 1).map(|v| 1u32 << v).collect();
            let mut won = false;
            subsets(&items, m.min(items.len()), &mut |f| {
                let nb = spread(b & !f);
                if nb == 0 {
                    won = true;
                } else if !seen[nb as usize] {
                    seen[nb as usize] = true;
                    next.push(nb);
                }
            });
            if won {
                return Some(t);
            }
        }
        if next.is_empty() {
            return None;
        }
        frontier = next;
    }
    unreachable!()
}

/// Complete binary tree B_d in preorder layout: the subtree of height h at position p has its
/// children at p + 1 and p + 2^(h-1), so every subtree is a contiguous run of bits.
struct Bin {
    h: usize,
    n: usize,
    open: Vec<u128>,
    closed: Vec<u128>,
    leaves: Vec<(usize, usize, usize)>, // (leaf, parent, sibling)
}

impl Bin {
    fn new(d: usize) -> Bin {
        let h = d + 1;
        let n = (1 << h) - 1;
        let mut open = vec![0u128; n];
        let mut leaves = vec![];
        fn build(p: usize, h: usize, open: &mut Vec<u128>, leaves: &mut Vec<(usize, usize, usize)>) {
            if h == 1 {
                return;
            }
            let (a, b) = (p + 1, p + (1 << (h - 1)));
            for c in [a, b] {
                open[p] |= 1 << c;
                open[c] |= 1 << p;
            }
            if h == 2 {
                leaves.push((a, p, b));
                leaves.push((b, p, a));
            }
            build(a, h - 1, open, leaves);
            build(b, h - 1, open, leaves);
        }
        build(0, h, &mut open, &mut leaves);
        let closed = (0..n).map(|v| open[v] | 1 << v).collect();
        Bin { h, n, open, closed, leaves }
    }

    fn full(&self) -> u128 {
        (1u128 << self.n) - 1
    }

    /// Lexicographically sorted image under the automorphisms (swap the two subtrees anywhere).
    fn canon(&self, s: u128) -> u128 {
        fn go(s: u128, p: usize, h: usize) -> u128 {
            let r = s >> p & 1;
            if h == 1 {
                return r;
            }
            let half = (1usize << (h - 1)) - 1;
            let (a, b) = (go(s, p + 1, h - 1), go(s, p + 1 + half, h - 1));
            let (lo, hi) = if a <= b { (a, b) } else { (b, a) };
            r | lo << 1 | hi << (1 + half)
        }
        go(s, 0, self.h)
    }

    fn nbr(&self, mut s: u128) -> u128 {
        let mut out = 0;
        while s != 0 {
            out |= self.open[s.trailing_zeros() as usize];
            s &= s - 1;
        }
        out
    }

    /// Vertices whose closed neighbourhood lies in d: the clean set after extinguishing d.
    fn interior(&self, d: u128) -> u128 {
        (0..self.n).filter(|&v| self.closed[v] & !d == 0).fold(0, |a, v| a | 1 << v)
    }

    /// Firefighter sets worth trying from clean set c (m <= 3). A member f of F matters only if f
    /// lies in N[C'] for C' = Int(C ∪ F); then f is within distance 2 of C, or F contains the
    /// closed neighbourhood of a vertex not adjacent to C ("island": a leaf and its parent, plus
    /// possibly the sibling leaf, or the root and both children). Dropping the other members leaves
    /// C' unchanged, so these sets dominate all others.
    fn moves(&self, c: u128, m: usize, f: &mut impl FnMut(u128)) {
        let nc = self.nbr(c) & !c;
        let x = (nc | self.nbr(nc)) & !c;
        let bits = |s: u128| (0..self.n).filter(|&v| s >> v & 1 == 1).map(|v| 1u128 << v).collect::<Vec<_>>();
        let xs = bits(x);
        subsets(&xs, m.min(xs.len()), f);
        for &(leaf, parent, sib) in &self.leaves {
            if self.closed[leaf] & c == 0 && m >= 2 {
                let island = 1u128 << leaf | 1 << parent;
                let extra = bits((x | 1 << sib) & !island & !c);
                subsets(&extra, (m - 2).min(extra.len()), &mut |g| f(island | g));
            }
        }
        if self.closed[0].count_ones() as usize <= m && self.closed[0] & c == 0 {
            f(self.closed[0]);
        }
    }

    /// BFS over clean sets; Some(rounds) if m firefighters extinguish B_d.
    fn solve(&self, m: usize) -> Option<usize> {
        assert!(m <= 3);
        let full = self.full();
        let mut seen = std::collections::HashSet::new();
        seen.insert(0u128);
        let mut frontier = vec![0u128];
        for t in 1.. {
            let mut next = vec![];
            for &c in &frontier {
                let mut succ: Vec<u128> = vec![];
                self.moves(c, m, &mut |f| {
                    let c2 = self.interior(c | f);
                    if c2 & !c != 0 {
                        succ.push(c2);
                    }
                });
                if succ.iter().any(|&s| s == full) {
                    return Some(t);
                }
                // keep only successors not contained in another successor
                succ.sort_unstable_by_key(|s| std::cmp::Reverse(s.count_ones()));
                succ.dedup();
                let mut kept: Vec<u128> = vec![];
                for s in succ {
                    if !kept.iter().any(|&k| s & !k == 0) {
                        kept.push(s);
                    }
                }
                for s in kept {
                    let s = self.canon(s);
                    if seen.insert(s) {
                        next.push(s);
                    }
                }
            }
            eprintln!("  round {t}: {} new clean sets, {} seen", next.len(), seen.len());
            if next.is_empty() {
                return None;
            }
            frontier = next;
        }
        unreachable!()
    }
}

/// Is there an induced subgraph H and an i with |N_H(W)| >= m for all i-subsets W of V(H)?
fn lemma(adj: &[Vec<usize>], m: u32) -> Option<(u32, u32)> {
    let n = adj.len();
    assert!(n <= 22);
    let open: Vec<u32> = (0..n).map(|v| adj[v].iter().fold(0u32, |a, &u| a | 1 << u)).collect();
    let mut nb = vec![0u32; 1 << n];
    for w in 1usize..1 << n {
        nb[w] = nb[w & (w - 1)] | open[w.trailing_zeros() as usize];
    }
    for h in 1u32..(1u32 << n) {
        let k = h.count_ones() as usize;
        let mut low = vec![u32::MAX; k + 1];
        let mut w = h;
        loop {
            let b = (nb[w as usize] & h & !w).count_ones();
            let i = w.count_ones() as usize;
            low[i] = low[i].min(b);
            if w == 0 {
                break;
            }
            w = (w - 1) & h;
        }
        if let Some(i) = (1..=k).find(|&i| low[i] >= m) {
            return Some((h, i as u32));
        }
    }
    None
}

/// Sizes of W (bit j = some W with |W| = j) for a rooted subtree, by the root's status
/// (0: root in W, 1: root not in W but next to a child in W, 2: root not in W, no child in W)
/// and by the number b < m of boundary vertices N(W) inside the subtree.
#[derive(Clone)]
struct Tab {
    size: u32,
    t: [[u64; 3]; 3],
    shape: String,
}

fn sumset(a: u64, mut b: u64) -> u64 {
    let mut out = 0;
    while b != 0 {
        out |= a << b.trailing_zeros();
        b &= b - 1;
    }
    out
}

fn conv(x: &[u64; 3], y: &[u64; 3], m: usize) -> [u64; 3] {
    let mut out = [0u64; 3];
    for b1 in 0..m {
        for b2 in 0..m - b1 {
            out[b1 + b2] |= sumset(x[b1], y[b2]);
        }
    }
    out
}

/// Table of a vertex whose children (in H) have tables `kids`.
fn join(kids: &[&Tab], m: usize) -> Tab {
    let mut win = [1u64, 0, 0];
    let (mut on, mut ob) = ([1u64, 0, 0], [0u64; 3]);
    for k in kids {
        // the root in W: a child outside W with no W-child becomes a boundary vertex
        let c: [u64; 3] = std::array::from_fn(|b| k.t[0][b] | k.t[1][b] | if b >= 1 { k.t[2][b - 1] } else { 0 });
        win = conv(&win, &c, m);
        let cin = k.t[0];
        let cout: [u64; 3] = std::array::from_fn(|b| k.t[1][b] | k.t[2][b]);
        let nb_ = conv(&ob, &cout, m);
        let nb2 = conv(&ob, &cin, m);
        let nb3 = conv(&on, &cin, m);
        ob = std::array::from_fn(|b| nb_[b] | nb2[b] | nb3[b]);
        on = conv(&on, &cout, m);
    }
    let mut t = [[0u64; 3]; 3];
    for b in 0..m {
        t[0][b] = win[b] << 1;
        t[2][b] = on[b];
        if b + 1 < m {
            t[1][b + 1] = ob[b];
        }
    }
    let shape = format!("({})", kids.iter().map(|k| k.shape.as_str()).collect::<Vec<_>>().join(""));
    Tab { size: 1 + kids.iter().map(|k| k.size).sum::<u32>(), t, shape }
}

/// Lemma 1.1 sizes missing for subtree H: i in [1, |H| - m] with no W, |W| = i, |N_H(W)| < m.
fn missing(tab: &Tab, m: usize) -> Vec<u32> {
    let all = (0..3).fold(0u64, |a, s| (0..m).fold(a, |a, b| a | tab.t[s][b]));
    (1..=tab.size.saturating_sub(m as u32)).filter(|&i| all >> i & 1 == 0).collect()
}

/// Every connected subtree of B_d up to automorphism (each is a rooted subtree below its top
/// vertex): does one of them certify ffn(B_d) > m through Lemma 1.1? A disconnected certificate
/// would make its largest component one too, so subtrees suffice.
fn binlemma(d: usize, m: usize) {
    assert!(d <= 5 && m <= 3);
    let mut level: Vec<Tab> = vec![join(&[], m)];
    let (mut checked, mut found) = (0u64, 0u64);
    for h in 1..=d + 1 {
        if h > 1 {
            let mut next = vec![];
            for i in 0..=level.len() {
                for j in i..=level.len() {
                    let kids: Vec<&Tab> = [i, j].iter().filter(|&&x| x > 0).map(|&x| &level[x - 1]).collect();
                    next.push(join(&kids, m));
                }
            }
            level = next;
        }
        for tab in &level {
            checked += 1;
            let miss = missing(tab, m);
            if !miss.is_empty() {
                found += 1;
                if found <= 5 {
                    println!("  certificate: H = {} ({} vertices), sizes i = {:?}", tab.shape, tab.size, miss);
                }
            }
        }
        eprintln!("  height {h}: {} rooted subtrees", level.len());
    }
    println!("B_{d}, m = {m}: {checked} subtrees checked, {found} certify ffn > {m} by Lemma 1.1");
}

/// Min-plus convolution of two size-indexed arrays (u8::MAX = impossible).
fn minplus(x: &[u8], y: &[u8]) -> Vec<u8> {
    let mut out = vec![u8::MAX; x.len() + y.len() - 1];
    for (i, &a) in x.iter().enumerate() {
        if a == u8::MAX {
            continue;
        }
        for (j, &b) in y.iter().enumerate() {
            if b != u8::MAX && a + b < out[i + j] {
                out[i + j] = a + b;
            }
        }
    }
    out
}

/// Vertex boundary-width of the whole tree B_d: best[s] = min |N(W)| over |W| = s, by the
/// same three root states as Tab, using that all subtrees at one depth are equal.
fn bwidth(d: usize) -> Vec<u8> {
    let inf = u8::MAX;
    let mut fin = vec![inf, 0]; // root in W
    let mut fob = vec![inf, inf]; // root out of W, next to a W-child (already counted)
    let mut fon = vec![0, inf]; // root out of W, no W-child
    let add = |v: &[u8], k: u8| v.iter().map(|&x| if x == inf { inf } else { x + k }).collect::<Vec<u8>>();
    let mn = |a: &[u8], b: &[u8]| a.iter().zip(b).map(|(&x, &y)| x.min(y)).collect::<Vec<u8>>();
    for _ in 0..d {
        let g = mn(&mn(&fin, &fob), &add(&fon, 1));
        let cout = mn(&fob, &fon);
        let mut nin = vec![inf];
        nin.extend(minplus(&g, &g));
        let mut non = minplus(&cout, &cout);
        let mut nob = add(&mn(&minplus(&fin, &cout), &minplus(&fin, &fin)), 1);
        non.push(inf);
        nob.push(inf);
        (fin, fob, fon) = (nin, nob, non);
    }
    mn(&mn(&fin, &fob), &fon)
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let t = std::time::Instant::now();
    match a[1].as_str() {
        "binlemma" => binlemma(a[2].parse().unwrap(), a[3].parse().unwrap()),
        "bwidth" => {
            for d in 1..=a[2].parse::<usize>().unwrap() {
                let best = bwidth(d);
                let bw = *best.iter().max().unwrap();
                let at: Vec<usize> = (0..best.len()).filter(|&s| best[s] == bw).collect();
                let pw = (d + 1) / 2;
                println!(
                    "B_{d} ({} vertices): boundary-width {bw} at sizes {:?}; pathwidth {pw}{} | {:.1}s",
                    best.len() - 1, &at[..at.len().min(8)],
                    if bw as usize >= pw { format!(" -> Lemma 1.1 gives ffn >= {} = upper bound", pw + 1) } else { String::new() },
                    t.elapsed().as_secs_f64()
                );
            }
        }
        "brute" => {
            let adj = graph(&a[2]);
            let m: usize = a[3].parse().unwrap();
            match brute(&adj, m) {
                Some(r) => println!("{} ({} vertices): {m} firefighters WIN in {r} rounds | {:.1}s", a[2], adj.len(), t.elapsed().as_secs_f64()),
                None => println!("{} ({} vertices): {m} firefighters cannot win | {:.1}s", a[2], adj.len(), t.elapsed().as_secs_f64()),
            }
        }
        "bin" => {
            let d: usize = a[2].parse().unwrap();
            let m: usize = a[3].parse().unwrap();
            let b = Bin::new(d);
            match b.solve(m) {
                Some(r) => println!("B_{d} ({} vertices): {m} firefighters WIN in {r} rounds | {:.1}s", b.n, t.elapsed().as_secs_f64()),
                None => println!("B_{d} ({} vertices): {m} firefighters cannot win | {:.1}s", b.n, t.elapsed().as_secs_f64()),
            }
        }
        "lemma" => {
            let adj = graph(&a[2]);
            let m: u32 = a[3].parse().unwrap();
            match lemma(&adj, m) {
                Some((h, i)) => println!("{}: subgraph {:#b} with i = {i} has every |N_H(W)| >= {m} (so ffn > {m}) | {:.1}s", a[2], h, t.elapsed().as_secs_f64()),
                None => println!("{}: no induced subgraph certifies ffn > {m} by Lemma 1.1 | {:.1}s", a[2], t.elapsed().as_secs_f64()),
            }
        }
        _ => panic!("mode"),
    }
}
