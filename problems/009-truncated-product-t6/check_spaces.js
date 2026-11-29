// Exact slice-space test over F2. A 4 by 4 matrix is a 16-bit vector.
'use strict';
const assert = require('node:assert/strict');
function reduce(x, basis) {
    for (let i = 15; i >= 0; --i)
        if ((x >> i) & 1) x ^= basis[i];
    return x;
}
function insert(x, basis) {
    x = reduce(x, basis);
    if (x) basis[31 - Math.clz32(x)] = x;
    return x !== 0;
}
function slices(u, v) { // polynomial masks, constant coefficient in bit 0
    const h = Array(6).fill(0);
    for (let i = 0; i < 4; ++i) for (let j = 0; j < 4; ++j) {
        const bit = 1 << (4*i+j);
        if (i+j < 5) h[i+j] |= bit;
        const f = (u << i) & 31, g = (v << j) & 31;
        for (let p = 1; p <= 4; ++p)
            if (((f >> p) & (g >> (5-p)) & 1) !== 0) h[5] ^= bit;
    }
    return h;
}
function fits(s) { // contained in a rank-one-generated space of dimension s.length + 3?
    const basis = new Uint16Array(16);
    for (const x of s) assert(insert(x, basis));
    const groups = new Map();
    for (let a = 1; a < 16; ++a) for (let b = 1; b < 16; ++b) {
        let x = 0;
        for (let i = 0; i < 4; ++i) if (a & (1 << i)) x |= b << (4*i);
        const q = reduce(x, basis);
        if (!groups.has(q)) groups.set(q, []);
        groups.get(q).push(x);
    }
    const qs = [...groups.keys()].filter(q => q !== 0);
    const counts = new Uint16Array(65536);
    for (const [q, xs] of groups) counts[q] = xs.length;
    const r = s.length + 3;
    for (let i = 0; i < qs.length; ++i) for (let j = 0; j < i; ++j) {
        const a = qs[i], b = qs[j], ab = a ^ b;
        for (let k = 0; k < j; ++k) {
            const c = qs[k];
            if (c === ab) continue;
            if (counts[0]+counts[a]+counts[b]+counts[c]+counts[ab]+counts[a^c]+counts[b^c]+counts[ab^c] < r) continue;
            const span = new Uint16Array(16);
            let dim = 0;
            for (const q of [0,a,b,c,ab,a^c,b^c,ab^c])
                for (const x of groups.get(q) || []) if (insert(x, span)) ++dim;
            if (dim === r) return true;
        }
    }
    return false;
}
const lower = slices(1,1);
assert(!fits(lower.slice(0,4)));
assert(!fits(lower.slice(0,5)));
console.log("R(T4) > 7; R(T5') > 8");
let passed = 0;
for (let u = 1; u < 32; u += 2) for (let v = u; v < 32; v += 2) {
    const ok = fits(slices(u,v));
    assert.equal(ok, u === v || (u ^ v) === 2, `units ${u}, ${v}`);
    if (ok) ++passed;
}
console.log(`136 parents: ${136-passed} excluded, ${passed} pass (equal units or difference x)`);
