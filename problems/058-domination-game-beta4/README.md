# 支配ゲームの最小頂点数

## 問い

arXiv:2606.04824v1 の§1、式 (1) の前で次のように問われています。

> The question that we seek to answer in this paper is the following; what is the size (in terms of the number of vertices) of the smallest graph with minimum degree \(d\) such that the Staller wins going first. Let \(\beta(d)\) denote the answer to this question, that is,
> \[
> \beta(d):=\min\{n\in\mathbb N:\exists G=(V,E),|V|=n,\delta(G)=d,\ o(G)=\mathcal S\}.
> \]

## 答え

新たに $36\le\beta(4)\le40$、$67\le\beta(5)\le74$ を示します。両方の正確な値は未解決です。

## 方法

ポテンシャル法とマッチング条件で候補を絞り、残る有限の場合を調べます。

## 再現のしかた

このフォルダーで次を実行します。Python 3.12 を使います。

```sh
py -3.12 check.py
py -3.12 indep_check.py
```

結果は `results/` にあります。

## 確かめ

論文の定義から別に書いた検算プログラムも一致しました。異なる二つの外部の査読は証明に穴を見つけませんでした。一方は先行結果も調べ、同じ結果を見つけませんでした。有限計算は一般の証明に代わるものではありません。

## 限界

上に示した範囲外の元の問いは解決していません。人によるレビューは受けていません。証明の詳細は [SOLUTION.md](SOLUTION.md)、英語の論文は [paper/](paper/) にあります。
