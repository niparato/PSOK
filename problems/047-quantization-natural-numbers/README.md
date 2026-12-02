# 自然数上の離散分布の量子化

## 問い

Gomez、Martinez、Roychowdhury、Salazar、Vallez（2023）、arXiv:2305.02372v1 の第 1 節、Conjecture 1.5 には次の予想があります。

> Conjecture 1.5. Let $P := \sum_{j=1}^{k-1}p_j\delta_j + \sum_{j=k}^{\infty}2^{-j}\delta_j$ be the probability measure as defined by Definition 1.2. Let $\{a_1,a_2,a_3,\cdots,a_n\}$ be an optimal set of $n$-means with $n\ge k+2$ such that $a_1<a_2<\cdots<a_n$. Then, $a_1=1$, $a_2=2$, $\cdots$, $a_{n-3}=n-3$.

各自然数の重みは、最初の $k-1$ 個が $2^{-1},\ldots,2^{-(k-1)}$ の置換で、$k$ 以降は $2^{-j}$ です。この分布を $n$ 個の代表点で近似し、最近傍の代表点までの距離の二乗の平均を最小にします。

## 答え

予想は成り立ちます。指定された重みのどの置換と $n\ge k+2$ に対しても、最初の $n-3$ 個の最適代表点は $1,2,\ldots,n-3$ です。

## 方法

実数直線上の最近傍領域は連続した整数の区間になります。前半の二点を同じ区間に入れる費用は既知の構成の費用以上で、ほかの点の費用は正です。詳しくは [証明](SOLUTION.md) をご覧ください。

## 再現のしかた

このフォルダで次を実行します。
```text
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

論文の定義から書いた独立検算器でも結果が一致しました。別々の 2 つの外部の査読では穴が見つかりませんでした。その 1 つは先行結果も探し、同じ結果を見つけませんでした。計算の範囲と結果は [実行記録](results/) にあります。

## 限界

重みが論文の指定する置換と幾何尾部を持つ分布に限ります。任意の離散分布への主張ではありません。人によるレビューは受けていません。
