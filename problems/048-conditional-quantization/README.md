# 0 を固定した条件つき量子化

## 問い

Gonzalez、Roychowdhury、Salinas、Veeramachaneni（2025）、Mathematics 13(11), 1717、doi:10.3390/math13111717 の第 5 節末、Remark and Conjecture には次の問いがあります。

> We conjecture that the sets $\alpha_n(P)$ do not form the conditional optimal sets of $n$-points for $P$ for all $n\in\mathbb N$ with $n\ge4$. If the conjecture is true, then the following questions arise: (i) What is the least upper bound of $n\in\mathbb N$ for which the sets $\alpha_n(P)$ form the conditional optimal sets of $n$-points for $P$ with conditional quantization errors $V_n(P)$? (ii) If $k$ is the least upper bound of $n\in\mathbb N$ for which $\alpha_n(P)$ form the conditional optimal sets of $n$-points for $P$, then what are the forms of $\alpha_n(P)$ for all $n\in\mathbb N$ with $n>k$?

各正整数 $j$ に対して点 $1/j$ が重み $2^{-j}$ を持ちます。0 を含む $n$ 個の代表点でこの分布を近似するとき、目標は最近傍までの距離の二乗の平均を最小にすることです。論文はある代表点の集合を提案し、いつまで最適か、それ以降の最適集合は何かを尋ねています。

## 答え

提案された集合が最適なのは $4\le n\le7$ に限り、求める上限は 7 です。$n\ge8$ の唯一の最適集合は、最初の $n-3$ 個の原子を単独とし、続く $[n-2,n-1]$ と $[n,2n+1]$ の重み付き平均、および 0 を用います。

## 方法

最近傍領域を連続した添字の区間に分けます。区間の平均と分散を比較し、先頭の区間と最後の二つの自由区間を順に決めます。詳しくは [証明](SOLUTION.md) をご覧ください。

## 再現のしかた

このフォルダで次を実行します。
```text
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

論文の定義から書いた独立検算器でも結果が一致しました。別々の 2 つの外部の査読では穴が見つかりませんでした。その 1 つは先行結果も探し、同じ結果を見つけませんでした。計算の範囲と結果は [実行記録](results/) にあります。

## 限界

固定点 0 と原子 $1/j$、重み $2^{-j}$ の分布に限ります。別の分布や固定点の分類は扱いません。人によるレビューは受けていません。
