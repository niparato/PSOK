//! Sneaky-active cop number c_SA(G) (Chih & Scull, arXiv 2603.13192, Definition 3.1): cops
//! place, then the robber (anywhere, even on a cop); each turn, starting with the cops, every
//! piece MUST move to an adjacent vertex; the robber is caught only when a cop moves onto him
//! (he may move onto a cop). Exact retrograde analysis over (multiset of cop positions,
//! robber vertex): cop-to-move wins if some joint move lands a cop on the robber or reaches
//! a robber-to-move position all of whose robber moves are cop wins; least fixed point.
//!
//!   sacops <graph> <max cops>      graph: cycle:n | path:n | petersen | box:A:B[:C]
//!   where A, B, C are factor graphs written c<n> (cycle) or k<n> (complete), e.g. box:c3:c5

fn factor(s: &str) -> Vec<Vec<usize>> {
    let n: usize = s[1..].parse().unwrap();
    match &s[..1] {
        "c" => (0..n).map(|v| vec![(v + 1) % n, (v + n - 1) % n]).collect(),
        "k" => (0..n).map(|v| (0..n).filter(|&u| u != v).collect()).collect(),
        "p" => (0..n).map(|v| [v.wrapping_sub(1), v + 1].into_iter().filter(|&u| u < n).collect()).collect(),
        _ => panic!("factor {s}"),
    }
}

fn boxprod(fs: &[Vec<Vec<usize>>]) -> Vec<Vec<usize>> {
    let sizes: Vec<usize> = fs.iter().map(|f| f.len()).collect();
    let total: usize = sizes.iter().product();
    let dig = |mut v: usize| sizes.iter().map(|&m| { let d = v % m; v /= m; d }).collect::<Vec<_>>();
    let und = |d: &[usize]| d.iter().rev().zip(sizes.iter().rev()).fold(0, |a, (&x, &m)| a * m + x);
    (0..total)
        .map(|v| {
            let d = dig(v);
            let mut out = vec![];
            for (i, f) in fs.iter().enumerate() {
                for &u in &f[d[i]] {
                    let mut e = d.clone();
                    e[i] = u;
                    out.push(und(&e));
                }
            }
            out
        })
        .collect()
}

fn graph(spec: &str) -> Vec<Vec<usize>> {
    let p: Vec<&str> = spec.split(':').collect();
    match p[0] {
        "cycle" => factor(&format!("c{}", p[1])),
        "path" => factor(&format!("p{}", p[1])),
        "petersen" => {
            let vs: Vec<u32> = (0u32..32).filter(|m| m.count_ones() == 2).collect();
            (0..10).map(|i| (0..10).filter(|&j| vs[i] & vs[j] == 0).collect()).collect()
        }
        "box" => boxprod(&p[1..].iter().map(|s| factor(s)).collect::<Vec<_>>()),
        _ => panic!("graph {spec}"),
    }
}

/// Multisets of k vertices from 0..n, as sorted vectors, with a ranking.
struct Multisets {
    list: Vec<Vec<u8>>,
    index: std::collections::HashMap<Vec<u8>, u32>,
}

impl Multisets {
    fn new(n: usize, k: usize) -> Multisets {
        let mut list = vec![];
        fn go(start: usize, n: usize, k: usize, cur: &mut Vec<u8>, out: &mut Vec<Vec<u8>>) {
            if cur.len() == k {
                out.push(cur.clone());
                return;
            }
            for v in start..n {
                cur.push(v as u8);
                go(v, n, k, cur, out);
                cur.pop();
            }
        }
        go(0, n, k, &mut vec![], &mut list);
        let index = list.iter().enumerate().map(|(i, m)| (m.clone(), i as u32)).collect();
        Multisets { list, index }
    }
}

/// Can k cops win? Returns true iff some placement beats every robber placement.
fn cops_win(adj: &[Vec<usize>], k: usize) -> bool {
    let n = adj.len();
    assert!(n <= 256, "vertex identifiers must fit in u8");
    let ms = Multisets::new(n, k);
    let m = ms.list.len();
    // successors of each cop multiset under one joint move
    let succ: Vec<Vec<u32>> = ms
        .list
        .iter()
        .map(|c| {
            let mut out: Vec<Vec<u8>> = vec![vec![]];
            for &v in c {
                let mut next = vec![];
                for o in &out {
                    for &u in &adj[v as usize] {
                        let mut e = o.clone();
                        e.push(u as u8);
                        next.push(e);
                    }
                }
                out = next;
            }
            let mut ids: Vec<u32> = out.into_iter().map(|mut e| { e.sort(); ms.index[&e] }).collect();
            ids.sort();
            ids.dedup();
            ids
        })
        .collect();
    let has = |cid: u32, r: usize| ms.list[cid as usize].contains(&(r as u8));
    // copwin[c*n + r]: cops to move at (c, r) win; robwin_after[c*n + r]: robber to move at
    // (c, r) and every robber move leads to a cop win.
    let mut copwin = vec![false; m * n];
    let mut after = vec![false; m * n];
    loop {
        let mut changed = false;
        for c in 0..m {
            for r in 0..n {
                if !after[c * n + r] && adj[r].iter().all(|&r2| copwin[c * n + r2]) {
                    after[c * n + r] = true;
                    changed = true;
                }
            }
        }
        for c in 0..m {
            for r in 0..n {
                if copwin[c * n + r] {
                    continue;
                }
                if succ[c].iter().any(|&c2| has(c2, r) || after[c2 as usize * n + r]) {
                    copwin[c * n + r] = true;
                    changed = true;
                }
            }
        }
        if !changed {
            break;
        }
    }
    (0..m).any(|c| (0..n).all(|r| copwin[c * n + r]))
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let adj = graph(&a[1]);
    let kmax: usize = a[2].parse().unwrap();
    let t = std::time::Instant::now();
    for k in 1..=kmax {
        if cops_win(&adj, k) {
            println!("{}: {} vertices, c_SA = {k} | {:.1}s", a[1], adj.len(), t.elapsed().as_secs_f64());
            return;
        }
    }
    println!("{}: {} vertices, c_SA > {kmax} | {:.1}s", a[1], adj.len(), t.elapsed().as_secs_f64());
}
