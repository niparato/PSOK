# 逆数上の分布の最適量子化点は指定された形か

## 問い

Optimal Sets and Quantization Errors under Geometric Constraints for Discrete Distributions（arXiv:2507.07923v2）の Section 5.2, Open 5.2.14 は、次のように述べています。

> It is still not known whether the sets $\{Av[n+1,\infty], Av[n-1,n], \frac{1}{n-2}, \cdots, \frac{1}{3}, \frac{1}{2}, 1\}$ give the unconstrained optimal sets of $n$-means for all positive integers $n\ge 2001$. If not, then the least upper bound of $n\in\mathbb N$ for which such sets give the unconstrained optimal sets of $n$-means for the probability measure $\mu$ is not known yet. Consequently, constrained optimal sets of $n$-points for all positive integers $n\ge 2001$ are not known yet.

確率 $2^{-k}$ で点 $1/k$ を取る分布を、$n$ 個の代表点で近似します。各点から最も近い代表点までの距離の二乗の期待値を最小にする集合が最適量子化点です。問いは、指定した組と末尾の平均を使う形がすべての $n\ge2001$ で最適かというものです。

## 答え

すべての $n\ge2001$ で指定の集合が唯一の制約なし最適集合です。三角形の辺への射影で制約付き最適集合も求まります。

## 方法

連続する原子の分割に帰着し、有理数の有限検査と解析的な比較で他の分割を除きます。 詳しい証明は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。Python 3.12 の標準ライブラリを使います。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

論文の定義から独立に書いた検算器の結果は一致しました。別々の 2 つの外部の査読では証明の穴は見つからず、そのうち 1 つが先行結果も調べて見つかりませんでした。 実行結果は [check.txt](results/check.txt) と [indep_check.txt](results/indep_check.txt) です。有限の検査だけで一般の場合の証明に代えるものではありません。

## 限界

ほかの分布について一般的な結論は得ていません。 人による査読は受けていません。
