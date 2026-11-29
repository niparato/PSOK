//! Flip-graph search (Kauers–Moosbauer) for low-rank decompositions of small tensors over GF(2):
//! polynomial products (full, truncated mod x^N, cyclic mod x^N − 1) and matrix multiplication.
//! Start from one term per nonzero entry, walk by random flips with greedy reductions, and split a
//! term ("plus") after a long plateau.
//!
//!   tflip <kind> <N> <target rank> <walks> <flips per walk> <threads> [seed]
//!   kind: trunc | full | cyclic | mm (GF(2)); trunc3 | full3 | cyclic3 | nega3 (GF(3), nega3 is
//!   the negacyclic product mod x^N + 1)

mod scheme;
mod scheme3;

use scheme::{Rng, Scheme, Term};
use scheme3::{Scheme3, Term3};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Mutex;

fn tensor(kind: &str, n: usize) -> ([usize; 3], Vec<(usize, usize, usize)>) {
    let mut ent = vec![];
    let dims = match kind {
        "trunc" => {
            for i in 0..n {
                for j in 0..n - i {
                    ent.push((i, j, i + j));
                }
            }
            [n, n, n]
        }
        "full" => {
            for i in 0..n {
                for j in 0..n {
                    ent.push((i, j, i + j));
                }
            }
            [n, n, 2 * n - 1]
        }
        "cyclic" => {
            for i in 0..n {
                for j in 0..n {
                    ent.push((i, j, (i + j) % n));
                }
            }
            [n, n, n]
        }
        "mm" => {
            for i in 0..n {
                for j in 0..n {
                    for k in 0..n {
                        ent.push((i * n + j, j * n + k, k * n + i));
                    }
                }
            }
            [n * n; 3]
        }
        _ => panic!("unknown kind"),
    };
    (dims, ent)
}

/// Expand the decomposition over GF(2) and compare with the tensor entry by entry.
fn verify(dims: [usize; 3], ent: &[(usize, usize, usize)], terms: &[Term]) -> bool {
    for i in 0..dims[0] {
        for j in 0..dims[1] {
            for k in 0..dims[2] {
                let mut v = 0u64;
                for t in terms {
                    v ^= (t[0] >> i) & (t[1] >> j) & (t[2] >> k) & 1;
                }
                if (v == 1) != ent.contains(&(i, j, k)) {
                    return false;
                }
            }
        }
    }
    true
}

fn walk(dims: [usize; 3], start: &[Term], flips: usize, target: usize, rng: &mut Rng) -> Vec<Term> {
    let mut s = Scheme::new(start);
    let mut best = s.t.clone();
    let mut since = 0usize;
    for _ in 0..flips {
        match s.flip(rng) {
            Some(true) => since = 0,
            Some(false) => since += 1,
            None => {
                s.plus(rng, dims);
                since = 0;
            }
        }
        if s.t.len() < best.len() {
            best = s.t.clone();
            if best.len() <= target {
                break;
            }
        }
        if since > 50_000 && s.t.len() <= best.len() + 1 {
            s.plus(rng, dims);
            since = 0;
        }
    }
    best
}

/// GF(3) tensors: entries (i, j, k, value in {1, 2}).
fn tensor3(kind: &str, n: usize) -> ([usize; 3], Vec<(usize, usize, usize, u32)>) {
    let mut ent = vec![];
    let dims = match kind {
        "trunc3" => {
            for i in 0..n {
                for j in 0..n - i {
                    ent.push((i, j, i + j, 1));
                }
            }
            [n, n, n]
        }
        "full3" => {
            for i in 0..n {
                for j in 0..n {
                    ent.push((i, j, i + j, 1));
                }
            }
            [n, n, 2 * n - 1]
        }
        "cyclic3" | "nega3" => {
            for i in 0..n {
                for j in 0..n {
                    let wrap = i + j >= n;
                    ent.push((i, j, (i + j) % n, if wrap && kind == "nega3" { 2 } else { 1 }));
                }
            }
            [n, n, n]
        }
        _ => panic!("unknown kind"),
    };
    (dims, ent)
}

fn verify3(dims: [usize; 3], ent: &[(usize, usize, usize, u32)], terms: &[Term3]) -> bool {
    use scheme3::coef;
    for i in 0..dims[0] {
        for j in 0..dims[1] {
            for k in 0..dims[2] {
                let mut v = 0u32;
                for t in terms {
                    v += t.s as u32 * coef(t.f[0], i) * coef(t.f[1], j) * coef(t.f[2], k);
                }
                let want = ent.iter().find(|e| (e.0, e.1, e.2) == (i, j, k)).map_or(0, |e| e.3);
                if v % 3 != want {
                    return false;
                }
            }
        }
    }
    true
}

fn walk3(dims: [usize; 3], start: &[Term3], flips: usize, target: usize, rng: &mut Rng) -> Vec<Term3> {
    let mut s = Scheme3::new(start);
    let mut best = s.t.clone();
    let mut since = 0usize;
    for _ in 0..flips {
        match s.flip(rng) {
            Some(true) => since = 0,
            Some(false) => since += 1,
            None => {
                s.plus(rng, dims);
                since = 0;
            }
        }
        if s.t.len() < best.len() {
            best = s.t.clone();
            if best.len() <= target {
                break;
            }
        }
        if since > 50_000 && s.t.len() <= best.len() + 1 {
            s.plus(rng, dims);
            since = 0;
        }
    }
    best
}

fn main3(kind: &str, n: usize, target: usize, walks: usize, flips: usize, threads: usize, seed: u64) {
    let (dims, ent) = tensor3(kind, n);
    assert!(dims.iter().all(|&d| d <= 32));
    let start: Vec<Term3> = ent.iter().map(|&(i, j, k, v)| Term3 { f: [1u64 << i, 1u64 << j, 1u64 << k], s: v as u8 }).collect();
    assert!(verify3(dims, &ent, &start));
    let next = AtomicUsize::new(0);
    let best: Mutex<Option<Vec<Term3>>> = Mutex::new(None);
    let hist = Mutex::new(std::collections::BTreeMap::<usize, usize>::new());
    let t0 = std::time::Instant::now();
    std::thread::scope(|sc| {
        for _ in 0..threads {
            sc.spawn(|| loop {
                let w = next.fetch_add(1, Ordering::SeqCst);
                if w >= walks {
                    return;
                }
                if best.lock().unwrap().as_ref().map_or(false, |b| b.len() <= target) {
                    return;
                }
                let mut rng = Rng(seed.wrapping_mul(0x9E3779B97F4A7C15) ^ (w as u64 + 1).wrapping_mul(0xD1B54A32D192ED03));
                let from = if w >= threads { best.lock().unwrap().clone().unwrap_or_else(|| start.clone()) } else { start.clone() };
                let s = walk3(dims, &from, flips, target, &mut rng);
                assert!(verify3(dims, &ent, &s), "a flip broke the decomposition");
                *hist.lock().unwrap().entry(s.len()).or_default() += 1;
                let mut b = best.lock().unwrap();
                if b.as_ref().map_or(true, |x| s.len() < x.len()) {
                    eprintln!("  walk {w}: rank {} ({:.1}s)", s.len(), t0.elapsed().as_secs_f64());
                    *b = Some(s);
                }
            });
        }
    });
    let b = best.into_inner().unwrap().unwrap();
    println!("{kind} N={n} over GF(3): best rank {} (verified {}) | walks by final rank {:?} | {:.1}s",
        b.len(), verify3(dims, &ent, &b), hist.into_inner().unwrap(), t0.elapsed().as_secs_f64());
    for t in &b {
        let f = |x: u64, d: usize| (0..d).map(|i| char::from(b'0' + scheme3::coef(x, i) as u8)).collect::<String>();
        println!("  {} {} {} {}", t.s, f(t.f[0], dims[0]), f(t.f[1], dims[1]), f(t.f[2], dims[2]));
    }
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let kind = a[1].as_str();
    let p = |k: usize| a[k].parse::<usize>().unwrap();
    let (n, target, walks, flips, threads) = (p(2), p(3), p(4), p(5), p(6));
    let seed: u64 = a.get(7).map(|s| s.parse().unwrap()).unwrap_or(1);
    if kind.ends_with('3') {
        return main3(kind, n, target, walks, flips, threads, seed);
    }
    let (dims, ent) = tensor(kind, n);
    assert!(dims.iter().all(|&d| d <= 64));
    let start: Vec<Term> = ent.iter().map(|&(i, j, k)| [1u64 << i, 1u64 << j, 1u64 << k]).collect();
    let next = AtomicUsize::new(0);
    let best: Mutex<Option<Vec<Term>>> = Mutex::new(None);
    let hist = Mutex::new(std::collections::BTreeMap::<usize, usize>::new());
    let t0 = std::time::Instant::now();
    std::thread::scope(|sc| {
        for _ in 0..threads {
            sc.spawn(|| loop {
                let w = next.fetch_add(1, Ordering::SeqCst);
                if w >= walks {
                    return;
                }
                if best.lock().unwrap().as_ref().map_or(false, |b| b.len() <= target) {
                    return;
                }
                let mut rng = Rng(seed.wrapping_mul(0x9E3779B97F4A7C15) ^ (w as u64 + 1).wrapping_mul(0xD1B54A32D192ED03));
                // after the first round of walks, continue from the best decomposition found so far
                let from = if w >= threads { best.lock().unwrap().clone().unwrap_or_else(|| start.clone()) } else { start.clone() };
                let s = walk(dims, &from, flips, target, &mut rng);
                assert!(verify(dims, &ent, &s), "a flip broke the decomposition");
                *hist.lock().unwrap().entry(s.len()).or_default() += 1;
                let mut b = best.lock().unwrap();
                if b.as_ref().map_or(true, |x| s.len() < x.len()) {
                    eprintln!("  walk {w}: rank {} ({:.1}s)", s.len(), t0.elapsed().as_secs_f64());
                    *b = Some(s);
                }
            });
        }
    });
    let b = best.into_inner().unwrap().unwrap();
    println!("{kind} N={n} over GF(2): best rank {} (verified {}) | walks by final rank {:?} | {:.1}s",
        b.len(), verify(dims, &ent, &b), hist.into_inner().unwrap(), t0.elapsed().as_secs_f64());
    for t in &b {
        let f = |x: u64, d: usize| (0..d).map(|i| if (x >> i) & 1 == 1 { '1' } else { '0' }).collect::<String>();
        println!("  {} {} {}", f(t[0], dims[0]), f(t[1], dims[1]), f(t[2], dims[2]));
    }
}
