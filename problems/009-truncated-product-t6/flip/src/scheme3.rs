//! Decompositions over GF(3) for the flip graph. A vector over GF(3) of length <= 32 is packed as
//! `p | n << 32` (bit i of p: coefficient 1, of n: coefficient 2 = −1). A term is σ·a⊗b⊗c with
//! a, b, c in canonical form (up to a scalar: the smaller of v and −v) and σ ∈ {1, 2}; with all
//! factors canonical, "sharing a factor up to a scalar" is plain equality.

use crate::scheme::Rng;
use std::collections::HashMap;

pub type V3 = u64;
const LO: u64 = 0xffff_ffff;

#[inline]
pub fn neg(x: V3) -> V3 {
    (x >> 32) | ((x & LO) << 32)
}

#[inline]
pub fn add(x: V3, y: V3) -> V3 {
    let (xp, xn, yp, yn) = (x & LO, x >> 32, y & LO, y >> 32);
    let (xz, yz) = (xp | xn, yp | yn);
    let p = (xp & !yz) | (yp & !xz) | (xn & yn);
    let n = (xn & !yz) | (yn & !xz) | (xp & yp);
    p | (n << 32)
}

#[inline]
pub fn scale(x: V3, s: u8) -> V3 {
    if s == 2 {
        neg(x)
    } else {
        x
    }
}

/// (canonical vector, scalar s) with x = s · canonical.
#[inline]
pub fn canon(x: V3) -> (V3, u8) {
    let m = neg(x);
    if m < x {
        (m, 2)
    } else {
        (x, 1)
    }
}

/// Coefficient of x at position i, in {0, 1, 2}.
#[inline]
pub fn coef(x: V3, i: usize) -> u32 {
    (((x >> i) & 1) + 2 * ((x >> (32 + i)) & 1)) as u32
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub struct Term3 {
    pub f: [V3; 3],
    pub s: u8,
}

fn mk(f: [V3; 3], s: u8) -> Option<Term3> {
    if f.iter().any(|&x| x == 0) {
        return None;
    }
    let mut s = s;
    let mut g = [0; 3];
    for k in 0..3 {
        let (c, t) = canon(f[k]);
        g[k] = c;
        s = ((s as u32 * t as u32) % 3) as u8;
    }
    Some(Term3 { f: g, s })
}

pub struct Scheme3 {
    pub t: Vec<Term3>,
    idx: [HashMap<V3, Vec<u32>>; 3],
}

impl Scheme3 {
    pub fn new(terms: &[Term3]) -> Scheme3 {
        let mut s = Scheme3 { t: vec![], idx: [HashMap::new(), HashMap::new(), HashMap::new()] };
        for &x in terms {
            s.push(x);
        }
        s.reduce_all();
        s
    }

    fn push(&mut self, x: Term3) {
        let i = self.t.len() as u32;
        self.t.push(x);
        for q in 0..3 {
            self.idx[q].entry(x.f[q]).or_default().push(i);
        }
    }

    fn unindex(&mut self, i: usize) {
        for q in 0..3 {
            let v = self.t[i].f[q];
            let b = self.idx[q].get_mut(&v).unwrap();
            let pos = b.iter().position(|&x| x as usize == i).unwrap();
            b.swap_remove(pos);
            if b.is_empty() {
                self.idx[q].remove(&v);
            }
        }
    }

    fn reindex(&mut self, i: usize) {
        for q in 0..3 {
            self.idx[q].entry(self.t[i].f[q]).or_default().push(i as u32);
        }
    }

    fn replace(&mut self, i: usize, x: Term3) {
        self.unindex(i);
        self.t[i] = x;
        self.reindex(i);
    }

    fn remove(&mut self, i: usize) {
        self.unindex(i);
        let last = self.t.len() - 1;
        if i != last {
            self.unindex(last);
            self.t.swap(i, last);
            self.t.pop();
            self.reindex(i);
        } else {
            self.t.pop();
        }
    }

    /// Merge term i with a term sharing two factors (same canonical vectors). True if the rank dropped.
    fn reduce_at(&mut self, i: usize) -> bool {
        if i >= self.t.len() {
            return false;
        }
        for q in 0..3 {
            let (u, v) = ((q + 1) % 3, (q + 2) % 3);
            let ti = self.t[i];
            let cand = self.idx[u].get(&ti.f[u]).and_then(|b| b.iter().map(|&x| x as usize).find(|&j| j != i && self.t[j].f[v] == ti.f[v]));
            if let Some(j) = cand {
                let tj = self.t[j];
                // σi a⊗b⊗ci + σj a⊗b⊗cj = a⊗b⊗(σi ci + σj cj) with a, b in slots u, v
                let merged = add(scale(ti.f[q], ti.s), scale(tj.f[q], tj.s));
                let (hi, lo) = if i > j { (i, j) } else { (j, i) };
                if merged == 0 {
                    self.remove(hi);
                    self.remove(lo);
                } else {
                    let mut f = ti.f;
                    f[q] = merged;
                    let nt = mk(f, 1).unwrap();
                    self.remove(hi);
                    self.replace(lo, nt);
                    self.reduce_at(lo);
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

    /// One random flip; Some(rank dropped?) or None if no partner was found.
    pub fn flip(&mut self, rng: &mut Rng) -> Option<bool> {
        let r = self.t.len();
        for _ in 0..8 {
            let i = rng.below(r);
            let q = rng.below(3);
            let b = &self.idx[q][&self.t[i].f[q]];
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
            let (ti, tj) = (self.t[i], self.t[j]);
            // T_i = a⊗B⊗C, T_j = a⊗B'⊗C' (scalars moved into slot u):
            // flip to a⊗(B + λB')⊗C + a⊗B'⊗(C' − λC), λ ∈ {1, 2}
            let lam: u8 = if rng.next() & 1 == 1 { 2 } else { 1 };
            let (bb, bp) = (scale(ti.f[u], ti.s), scale(tj.f[u], tj.s));
            let (cc, cp) = (ti.f[v], tj.f[v]);
            let nb = add(bb, scale(bp, lam));
            let nc = add(cp, neg(scale(cc, lam)));
            let mut fi = ti.f;
            fi[u] = nb;
            let mut fj = tj.f;
            fj[u] = bp;
            fj[v] = nc;
            let (ni, nj) = (mk(fi, 1), mk(fj, 1));
            let (hi, lo) = if i > j { (i, j) } else { (j, i) };
            match (ni, nj) {
                (Some(x), Some(y)) => {
                    self.replace(i, x);
                    self.replace(j, y);
                    let dropped = self.reduce_at(hi) | self.reduce_at(lo.min(self.t.len().saturating_sub(1)));
                    return Some(dropped);
                }
                (x, y) => {
                    // a factor vanished: the term is zero, the rank drops
                    let keep_i = x.is_some();
                    let keep_j = y.is_some();
                    if keep_i {
                        self.replace(i, x.unwrap());
                    }
                    if keep_j {
                        self.replace(j, y.unwrap());
                    }
                    if !keep_i && !keep_j {
                        self.remove(hi);
                        self.remove(lo);
                    } else if !keep_i {
                        self.remove(i);
                    } else {
                        self.remove(j);
                    }
                    self.reduce_all();
                    return Some(true);
                }
            }
        }
        None
    }

    /// Split a random term: a⊗b⊗c = a⊗b'⊗c + a⊗(b − b')⊗c in a random slot.
    pub fn plus(&mut self, rng: &mut Rng, dims: [usize; 3]) {
        let i = rng.below(self.t.len());
        let q = rng.below(3);
        let mask = if dims[q] >= 32 { LO } else { (1u64 << dims[q]) - 1 };
        let (p, n) = (rng.next() & mask, rng.next() & mask);
        let other = (p & !n) | ((n & !p) << 32);
        let ti = self.t[i];
        let x = scale(ti.f[q], ti.s);
        if other == 0 || other == x {
            return;
        }
        let rest = add(x, neg(other));
        let mut f1 = ti.f;
        f1[q] = other;
        let mut f2 = ti.f;
        f2[q] = rest;
        let (Some(t1), Some(t2)) = (mk(f1, 1), mk(f2, 1)) else { return };
        self.replace(i, t1);
        self.push(t2);
    }
}
