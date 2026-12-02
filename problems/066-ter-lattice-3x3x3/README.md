# 3×3×3 の格子の上の除去ゲーム TER のニム値は 1 か

## 問い

Benesh らの論文「Impartial geodetic removing games on grid graphs」（arXiv:2505.08655v2）の第 6 節、命題 6.3 の直後（p. 12）は、次のように述べています。

> It seems reasonable to expect that nim(TER(Γ)) = 1 for pty(n1 · · · nd) = 1. Unfortunately, even the analysis for Γ = P3□P3□P3 seems quite complex.

TER では、2 人が交互に格子の頂点を 1 つずつ選びます。選ばれていない頂点の凸包が格子全体でなくなった時点（箱のどれかの面に、選ばれていない頂点が残らなくなった時点）で終わり、手が無くなった人の負けです。頂点数が奇数の格子ではニム値が 1 だろうという予想で、論文は $P_3\square P_3\square P_3$ でさえ解析が難しいと書いています。

## 答え

$\mathrm{nim}(\mathrm{TER}(P_3\square P_3\square P_3))=1$ です。著者の予想どおりです。

## 方法

選ばれていない頂点の集合を 27 ビットで表し、$2^{27}$ 通りのすべての集合について、mex の漸化式を小さい順に計算しました（対称性での省略はしていません）。これとは別に、立方体の 48 通りの対称性でまとめて初期局面から届く局面だけをたどるプログラムでも、値は 1 になりました。初手（角・辺・面・中心のどの頂点を取っても）の後の局面の値はどれも 0 です。詳しくは [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。Python 3.12 と、C++ の組み立てに clang++ を使います。

```text
py -3.12 verifier/build.py
py -3.12 verifier/verify.py --params params.json --artifacts artifacts
py -3.12 small_check.py
clang++ -O3 -std=c++17 -o ter_sym ter_sym.cpp
./ter_sym
```

実行結果は [results/](results/) にあります。

## 確かめ

2 つの計算は書き方も探索の仕方も別々で、同じ値になりました。`small_check.py` は小さい格子で論文の偶奇の結果（命題 5.10・6.2・6.3）を再現します。別々の 2 つの外部の査読では穴は見つからず、その 1 つは先行結果も探し、同じ結果を見つけませんでした。

## 限界

頂点数が奇数の格子一般でニム値が 1 かという予想は決着していません。人による査読は受けていません。
