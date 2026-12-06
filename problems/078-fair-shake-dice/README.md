# 複数の重み付きサイコロの最適分布

## 問い

[Shamil Asgarli, Michael Hartglass, Daniel Ostrov and Byron Walden, A Fair Shake: How close can the sum of n-sided dice be to a uniform distribution?, arXiv:2304.08501v2, Section 5](https://arxiv.org/abs/2304.08501) の問いです。複数の重み付きサイコロの最適分布は対称ですか

> First open question: For two dice, Gasarch and Kruskal suggested that the $n$-sided dice that minimized $D$ had to be symmetric, meaning for the first die that $p_1=p_n$, $p_2=p_{n-1}$, $p_3=p_{n-2}$, etc., and, similarly, for the second die that $q_1=q_n$, $q_2=q_{n-1}$, $q_3=q_{n-2}$, etc. This paper proves that conjecture to be true when $m=2$ dice, but it is an open question as to whether or not this holds for $m>2$ dice. Our numerical experiments always produce symmetric dice results for minimizing $D$, but that is not a proof, of course!

## 答え

面数 $n\ge2$、サイコロの個数 $m>2$ では、各サイコロが対称であることが最適性に必要です。論文の提案した分布が最適で、サイコロの順序を除き一意です。

## 方法

各分布の対称化と畳み込みの不等式により、最小値と等号条件を示します。 詳細は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。

```sh
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

論文の定義から独立に書かれた検算器も一致しました。 実行記録は [results/](results/) にあります。別々の 2 つの外部の査読が証明の穴を見つけませんでした。そのうち 1 つは先行結果も調べ、同じ結果を見つけませんでした。

## 限界

独立なサイコロの和と二乗距離を扱います。 人による査読は受けていません。
