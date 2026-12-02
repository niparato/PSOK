# 11 文字・4 桁の Clear Mastermind は、いつも 5 回で当てられるか

## 問い

Li・Zhu の論文「Playing Mastermind with Wordle-like Feedback」（arXiv:2209.13147v3、American Mathematical Monthly 131 (2024)）の第 3 節（pp. 10-11）は、次のように述べています。

> However, we do not know whether the speculation \(F(k+n,n) \le F(k,n)+1\) is true.

規則は [067](../067-clear-mastermind-7-3/) と同じです。論文の表 1 は $F(5,4)=F(6,4)=F(7,4)=4$、定理 1 は $k=9,10,11$ で $5\le F(k,4)\le6$ を与えます。$(k,n)=(5,4),(6,4),(7,4)$ での予想は、ちょうど $F(9,4)=F(10,4)=F(11,4)=5$ を意味します。

## 答え

$F(11,4)=5$ です。論文の第 3 節にある $F(k,n)\le F(k+1,n)$ と定理 1 の下界から、$F(9,4)=F(10,4)=5$ も決まります。$(k,n)=(5,4),(6,4),(7,4)$ で予想は成り立ちます。

## 方法

11 文字・4 桁で 5 回以内に当てる戦略の木を作り、$11^4=14{,}641$ 通りのすべての秘密で、5 回以内に推測がすべて緑になることを確かめました。候補を 1 つに絞るだけでは当てたことにしていません。詳しくは [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。Python 3.12 の標準ライブラリを使います。

```text
py -3.12 verifier/verify.py --params params.json --artifacts artifacts
```

実行結果は [results/verify.txt](results/verify.txt) にあります。

## 確かめ

検算は対称性での省略も推測の制限もせず、すべての秘密を戦略の木と対戦させます。別々の 2 つの外部の査読では穴は見つからず、その 1 つは先行結果も探し、同じ結果を見つけませんでした。

## 限界

一般の $k,n$ での予想は決着していません。人による査読は受けていません。
