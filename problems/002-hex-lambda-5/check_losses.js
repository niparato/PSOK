// D1: can Black finish any crossing of at most six cells by the deadline?
// Test the negative openings; verify.py supplies the positive strategy.
'use strict';
const full = (1 << 25) - 1;
const paths = new Set();
function walk(r, c, mask, length) {
    const bit = 1 << (5*r+c);
    if (bit & mask) return;
    mask |= bit;
    if (r === 4) { paths.add(mask); return; }
    if (length === 6) return;
    for (const [dr,dc] of [[0,1],[0,-1],[1,0],[-1,0],[1,-1],[-1,1]]) {
        const i = r+dr, j = c+dc;
        if (0 <= i && i < 5 && 0 <= j && j < 5) walk(i,j,mask,length+1);
    }
}
for (let c=0; c<5; c++) walk(0,c,0,1);
const lines = [...paths].filter(p => ![...paths].some(q => q !== p && (p&q) === q));
function size(mask) {
    let n=0;
    for (; mask; mask &= mask-1) n++;
    return n;
}
function win(b,w,r,black) {
    const score = new Int32Array(25);
    let total=0;
    for (const p of lines) {
        if (w&p) continue;
        const need = p & ~b, n = size(need);
        if (n === 0 || (black && n === 1 && r > 0)) return true;
        if (n > r) continue;
        const weight = 64 >> n;
        total += weight;
        for (let m=need; m; m &= m-1) score[31-Math.clz32(m & -m)] += weight;
    }
    // At a White turn a total below 64 can be kept below 64 forever.
    // A Black move can at most double the total.
    if (total < (black ? 32 : 64)) return false;
    const moves=[];
    for (let m=full & ~(b|w); m; m &= m-1) moves.push(31-Math.clz32(m & -m));
    moves.sort((i,j) => score[j]-score[i]);
    for (const i of moves) {
        const x=1<<i;
        if (black ? win(b|x,w,r-1,false) : !win(b,w|x,r,true)) return black;
    }
    return !black;
}
console.log('minimal crossings:', lines.filter(p=>size(p)===5).length, 'of size 5,', lines.filter(p=>size(p)===6).length, 'of size 6');
for (let i=0; i<25; i++) {
    const k = i===12 ? 7 : 13;
    if (win(1<<i,0,k-1,false)) throw Error(`unexpected winning opening ${i} at ${k}`);
    console.log(`opening ${i}, deadline ${k}: White holds`);
}
