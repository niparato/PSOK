# RandomizedLST の使用色数に関する予想 7.3 は成り立ちますか。

## 問い

Online Graph Coloring for k-Colorable Graphs（arXiv:2511.16100v2）第 7 節の問いです。原文は次のとおりです。

> Conjecture 7.3. RandomizedLST uses at most $1.027\log_2 n+O(1)$ colors for any bipartite graph $G$.

## 答え

固定された入力と到着順序に対し、期待色数は 1.027 log₂ n + 21 以下です。

## 方法

二分木上の確率を一変数の上界で評価し、有限の証明書で全分割を検査します。 詳細は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。

```sh
py -3.12 check.py
py -3.12 indep_check.py
```

実行記録は [results/](results/) にあります。

## 確かめ

論文の定義から独立に書かれた検算器も一致しました。有限検査だけでは一般の場合の証明にはなりません。 別々の 2 つの外部の査読では証明の穴は見つからず、その一方は先行結果も探し、同じ結果を見つけませんでした。

## 限界

係数の最適性と予想 7.4 は未解決です。 人による査読は受けていません。
