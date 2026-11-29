//! A scheme over GF(2) with, for each slot (A, B, C), a hash index from factor to the terms that
//! have it, so a flip partner and a reduction are found in time proportional to the bucket size.

use std::collections::HashMap;

pub type Term = [u64; 3];

pub struct Rng(pub u64);
impl Rng {
    pub fn next(&mut self) -> u64 {
        self.0 ^= self.0 >> 12;
        self.0 ^= self.0 << 25;
        self.0 ^= self.0 >> 27;
        self.0.wrapping_mul(0x2545F4914F6CDD1D)
    }
    pub fn below(&mut self, n: usize) -> usize {
        (self.next() % n as u64) as usize
    }
}

pub struct Scheme {
    pub t: Vec<Term>,
    idx: [HashMap<u64, Vec<u32>>; 3],
}

impl Scheme {
    pub fn new(terms: &[Term]) -> Scheme {
        let mut s = Scheme { t: vec![], idx: [HashMap::new(), HashMap::new(), HashMap::new()] };
        for &x in terms {
            s.push(x);
        }
        s.reduce_all();
        s
    }

    fn push(&mut self, x: Term) {
        let i = self.t.len() as u32;
        self.t.push(x);
        for q in 0..3 {
            self.idx[q].entry(x[q]).or_default().push(i);
        }
    }

    fn unindex(&mut self, i: usize, q: usize) {
        let v = self.t[i][q];
        let b = self.idx[q].get_mut(&v).unwrap();
        let pos = b.iter().position(|&x| x as usize == i).unwrap();
        b.swap_remove(pos);
        if b.is_empty() {
            self.idx[q].remove(&v);
        }
    }

    fn reindex(&mut self, i: usize, q: usize) {
        self.idx[q].entry(self.t[i][q]).or_default().push(i as u32);
    }

    fn set(&mut self, i: usize, q: usize, v: u64) {
        self.unindex(i, q);
        self.t[i][q] = v;
        self.reindex(i, q);
    }

    /// Remove term i (swap with the last term and fix the index of the moved term).
    fn remove(&mut self, i: usize) {
        for q in 0..3 {
            self.unindex(i, q);
        }
        let last = self.t.len() - 1;
        if i != last {
            for q in 0..3 {
                self.unindex(last, q);
            }
            self.t.swap(i, last);
            self.t.pop();
            for q in 0..3 {
                self.reindex(i, q);
            }
        } else {
            self.t.pop();
        }
    }

    /// If term i has a zero factor, or shares two factors with another term, simplify around it.
    /// Returns true if the rank dropped.
    fn reduce_at(&mut self, i: usize) -> bool {
        if i >= self.t.len() {
            return false;
        }
        if self.t[i].iter().any(|&f| f == 0) {
            self.remove(i);
            return true;
        }
        for q in 0..3 {
            let (u, v) = ((q + 1) % 3, (q + 2) % 3);
            // terms sharing slot u with i that also share slot v: merge slot q
            let cand: Option<usize> = self.idx[u].get(&self.t[i][u]).and_then(|b| {
                b.iter().map(|&x| x as usize).find(|&j| j != i && self.t[j][v] == self.t[i][v])
            });
            if let Some(j) = cand {
                let merged = self.t[i][q] ^ self.t[j][q];
                self.set(j, q, merged);
                // remove the higher index first so the other index stays valid
                if merged == 0 {
                    let (a, b) = if i > j { (i, j) } else { (j, i) };
                    self.remove(a);
                    self.remove(b);
                } else {
                    self.remove(i);
                    let j2 = if j == self.t.len() { i } else { j };
                    self.reduce_at(j2);
                }
                return true;
            }
        }
        false
    }

    pub fn reduce_all(&mut self) {
        let mut i = 0;
        while i < self.t.len() {
            if self.reduce_at(i) {
                i = 0;
            } else {
                i += 1;
            }
        }
    }

    /// One random flip. Returns Some(rank dropped?) if a flip was made, None if no partner found.
    pub fn flip(&mut self, rng: &mut Rng) -> Option<bool> {
        let r = self.t.len();
        for _ in 0..8 {
            let i = rng.below(r);
            let q = rng.below(3);
            let b = &self.idx[q][&self.t[i][q]];
            if b.len() < 2 {
                continue;
            }
            let mut j = b[rng.below(b.len())] as usize;
            if j == i {
                j = b[(b.iter().position(|&x| x as usize == i).unwrap() + 1) % b.len()] as usize;
            }
            let (mut u, mut v) = ((q + 1) % 3, (q + 2) % 3);
            if rng.next() & 1 == 1 {
                std::mem::swap(&mut u, &mut v);
            }
            // a⊗b⊗c + a⊗b'⊗c' = a⊗(b+b')⊗c + a⊗b'⊗(c+c')
            let nu = self.t[i][u] ^ self.t[j][u];
            let nv = self.t[j][v] ^ self.t[i][v];
            self.set(i, u, nu);
            self.set(j, v, nv);
            let (hi, lo) = if i > j { (i, j) } else { (j, i) };
            let dropped = self.reduce_at(hi) | self.reduce_at(lo.min(self.t.len().saturating_sub(1)));
            return Some(dropped);
        }
        None
    }

    /// Split a random term in a random slot (rank + 1).
    pub fn plus(&mut self, rng: &mut Rng, dims: [usize; 3]) {
        let i = rng.below(self.t.len());
        let q = rng.below(3);
        let mask = if dims[q] == 64 { !0 } else { (1u64 << dims[q]) - 1 };
        let other = rng.next() & mask;
        if other == 0 || other == self.t[i][q] {
            return;
        }
        let mut x = self.t[i];
        x[q] = other;
        let rest = self.t[i][q] ^ other;
        self.set(i, q, rest);
        self.push(x);
    }
}
