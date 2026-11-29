//! Independent check of ffn(B_d) <= m, sharing no code with ../src: heap layout (children of v
//! are 2v+1, 2v+2), states are BURNING sets, every m-subset of the burning set is tried as the
//! firefighter set (no pruning of moves), and B' = N[B \ F]. With "sym", states are merged when
//! their invariant code (recursively sorted subtree codes, computed from the heap layout) agrees.
//!
//!   ffcheck <d> <m> [sym]
//!   ffcheck cert <d> <m> <i> <threads>   Lemma 1.1 certificate on B_d by brute force over S

use std::collections::HashMap;

/// Lemma 1.1 certificate check on B_d: no W with |W| = i has |N(W)| <= m - 1. Such a W is a
/// union of components of B_d - S for S = N(W), so try every S with |S| <= m - 1 (multithreaded
/// over the first vertex of S) and every subset sum of the component sizes.
fn cert(d: usize, m: usize, i: usize, threads: usize) {
    let n = (1usize << (d + 1)) - 1;
    let adj: Vec<Vec<usize>> = (0..n)
        .map(|v| {
            let mut a = vec![];
            if v > 0 { a.push((v - 1) / 2); }
            for c in [2 * v + 1, 2 * v + 2] { if c < n { a.push(c); } }
            a
        })
        .collect();
    let words = (n + 64) / 64;
    // true if size i is a subset sum of the component sizes of B_d - s
    let reachable = |s: &[usize], removed: &mut Vec<bool>, stack: &mut Vec<usize>| -> bool {
        for &x in s { removed[x] = true; }
        let mut seen = removed.clone();
        let mut sums = vec![0u64; words];
        sums[0] = 1;
        for start in 0..n {
            if seen[start] { continue; }
            seen[start] = true;
            stack.push(start);
            let mut size = 0;
            while let Some(v) = stack.pop() {
                size += 1;
                for &u in &adj[v] { if !seen[u] { seen[u] = true; stack.push(u); } }
            }
            // sums |= sums << size
            let (ws, bs) = (size / 64, size % 64);
            for w in (0..words).rev() {
                let mut x = if w >= ws { sums[w - ws] << bs } else { 0 };
                if bs > 0 && w >= ws + 1 { x |= sums[w - ws - 1] >> (64 - bs); }
                sums[w] |= x;
            }
        }
        for &x in s { removed[x] = false; }
        sums[i / 64] >> (i % 64) & 1 == 1
    };
    let next = std::sync::atomic::AtomicUsize::new(0);
    let hits = std::sync::Mutex::new(vec![]);
    let tried = std::sync::atomic::AtomicU64::new(0);
    if reachable(&[], &mut vec![false; n], &mut vec![]) { hits.lock().unwrap().push(vec![]); }
    std::thread::scope(|sc| {
        for _ in 0..threads {
            sc.spawn(|| {
                let (mut removed, mut stack) = (vec![false; n], vec![]);
                loop {
                    let a0 = next.fetch_add(1, std::sync::atomic::Ordering::SeqCst);
                    if a0 >= n { return; }
                    // all S = {a0} ∪ T with T ⊆ (a0, n), |T| <= m - 2
                    let mut cur = vec![a0];
                    fn rec(cur: &mut Vec<usize>, from: usize, left: usize, n: usize, f: &mut dyn FnMut(&[usize])) {
                        f(cur);
                        if left == 0 { return; }
                        for x in from..n { cur.push(x); rec(cur, x + 1, left - 1, n, f); cur.pop(); }
                    }
                    rec(&mut cur, a0 + 1, m - 2, n, &mut |s| {
                        tried.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                        if reachable(s, &mut removed, &mut stack) { hits.lock().unwrap().push(s.to_vec()); }
                    });
                }
            });
        }
    });
    let hits = hits.into_inner().unwrap();
    println!("B_{d}: {} sets S with |S| <= {} tried; size {i} has some W with |N(W)| <= {}: {}{}", tried.into_inner() + 1, m - 1, m - 1, !hits.is_empty(),
        hits.first().map(|s| format!(" (S = {s:?})")).unwrap_or_default());
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    if a[1] == "cert" {
        let p = |k: usize| a[k].parse::<usize>().unwrap();
        cert(p(2), p(3), p(4), p(5));
        return;
    }
    let d: usize = a[1].parse().unwrap();
    let m: usize = a[2].parse().unwrap();
    let sym = a.get(3).map(|s| s == "sym").unwrap_or(false);
    let n = (1usize << (d + 1)) - 1;
    assert!(n <= 64);
    let mut closed = vec![0u64; n];
    for v in 0..n {
        closed[v] |= 1 << v;
        for c in [2 * v + 1, 2 * v + 2] {
            if c < n {
                closed[v] |= 1 << c;
                closed[c] |= 1 << v;
            }
        }
    }
    let full: u64 = if n == 64 { !0 } else { (1u64 << n) - 1 };
    // code of the subtree at v: a string of '0'/'1' in canonical preorder
    fn code(b: u64, v: usize, n: usize) -> String {
        let mut s = String::from(if b >> v & 1 == 1 { "1" } else { "0" });
        if 2 * v + 1 < n {
            let x = code(b, 2 * v + 1, n);
            let y = code(b, 2 * v + 2, n);
            if x <= y { s += &x; s += &y; } else { s += &y; s += &x; }
        }
        s
    }
    let key = |b: u64| if sym { code(b, 0, n) } else { format!("{b:x}") };
    let mut seen: HashMap<String, ()> = HashMap::new();
    seen.insert(key(full), ());
    let mut frontier = vec![full];
    let t0 = std::time::Instant::now();
    for t in 1.. {
        let mut next = vec![];
        for &b in &frontier {
            let burning: Vec<usize> = (0..n).filter(|&v| b >> v & 1 == 1).collect();
            let k = m.min(burning.len());
            let mut idx: Vec<usize> = (0..k).collect();
            loop {
                let f = idx.iter().fold(0u64, |acc, &i| acc | 1 << burning[i]);
                let rest = b & !f;
                let nb = (0..n).filter(|&v| rest >> v & 1 == 1).fold(0u64, |acc, v| acc | closed[v]);
                if nb == 0 {
                    println!("B_{d}: {m} firefighters WIN in {t} rounds ({} states, sym={sym}) | {:.1}s", seen.len(), t0.elapsed().as_secs_f64());
                    return;
                }
                let kk = key(nb);
                if !seen.contains_key(&kk) {
                    seen.insert(kk, ());
                    next.push(nb);
                }
                // next k-combination of 0..burning.len()
                let mut i = k;
                while i > 0 && idx[i - 1] == burning.len() - k + i - 1 {
                    i -= 1;
                }
                if i == 0 {
                    break;
                }
                idx[i - 1] += 1;
                for j in i..k {
                    idx[j] = idx[j - 1] + 1;
                }
            }
        }
        eprintln!("  round {t}: {} new, {} seen, {:.1}s", next.len(), seen.len(), t0.elapsed().as_secs_f64());
        if next.is_empty() {
            println!("B_{d}: {m} firefighters cannot win ({} states, sym={sym}) | {:.1}s", seen.len(), t0.elapsed().as_secs_f64());
            return;
        }
        frontier = next;
    }
}
