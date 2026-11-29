//! Backgammon parking functions (Clifton, Harris, Khaqan, arXiv 2611.29890v1): n spots, cars
//! 1..n arrive in order with preferred spots; a car whose spot is taken bumps the parked car, which
//! returns to the start and takes the first free spot. Counts |O_B^{-1}(pi)| (the preference
//! lists with outcome pi) for every pi in S_n by a forward DP over partial outcomes, packed 4 bits
//! per spot into a u64 (car 0 = empty).
//!
//!   bgpark <n>          min over pi of |O_B^{-1}(pi)| and its minimisers (Question 5.1),
//!                       and |O_B^{-1}(1 2 .. k n (n-1) .. (k+1))| for every k (Question 5.2)
//!   bgpark <n> all      also every pi with its count
use std::collections::HashMap;

fn get(s: u64, i: usize) -> u64 {
    (s >> (4 * i)) & 15
}

fn set(s: u64, i: usize, v: u64) -> u64 {
    (s & !(15u64 << (4 * i))) | (v << (4 * i))
}

fn word(s: u64, n: usize) -> String {
    (0..n).map(|i| {
        let c = get(s, i);
        if c < 10 { char::from(b'0' + c as u8).to_string() } else { format!("({})", c) }
    }).collect()
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let n: usize = a[1].parse().unwrap();
    assert!(n <= 15);
    let all = a.get(2).map(|s| s == "all").unwrap_or(false);
    let mut layer: HashMap<u64, u64> = HashMap::new();
    layer.insert(0, 1);
    for car in 1..=n as u64 {
        let mut next: HashMap<u64, u64> = HashMap::with_capacity(layer.len() * 4);
        for (&s, &cnt) in &layer {
            for p in 0..n {
                let occ = get(s, p);
                let t = if occ == 0 {
                    set(s, p, car)
                } else {
                    // car takes spot p; the bumped car occ goes to the first free spot
                    let mut t = set(s, p, car);
                    let free = (0..n).find(|&i| get(t, i) == 0).unwrap();
                    t = set(t, free, occ);
                    t
                };
                *next.entry(t).or_insert(0) += cnt;
            }
        }
        layer = next;
    }
    let total: u64 = layer.values().sum();
    assert_eq!(total, (n as u64).pow(n as u32));
    let min = *layer.values().min().unwrap();
    let max = *layer.values().max().unwrap();
    let mut argmin: Vec<String> = layer.iter().filter(|(_, &c)| c == min).map(|(&s, _)| word(s, n)).collect();
    argmin.sort();
    println!("n={n}: {} outcomes, total {total}, min {min}, max {max}", layer.len());
    println!("  minimisers: {}", argmin.join(" "));
    for k in 0..n {
        // outcome 1 2 .. k n (n-1) .. (k+1): spot i (0-based) holds i+1 for i < k, then n - (i - k)
        let mut s = 0u64;
        for i in 0..n {
            let c = if i < k { i as u64 + 1 } else { (n - (i - k)) as u64 };
            s = set(s, i, c);
        }
        println!("  k={k}: |O^-1({})| = {}", word(s, n), layer.get(&s).copied().unwrap_or(0));
    }
    if all {
        let mut v: Vec<(String, u64)> = layer.iter().map(|(&s, &c)| (word(s, n), c)).collect();
        v.sort();
        for (w, c) in v {
            println!("{w} {c}");
        }
    }
}
