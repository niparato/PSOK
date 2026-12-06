# 2点のベアオフソリティアの期待手数

## 問い

[Shalosh B. Ekhad and Doron Zeilberger, How to Play Backgammon (if you must) and how to Research it (if you have time), The Personal Journal of Shalosh B. Ekhad and Doron Zeilberger, 2005](https://sites.math.rutgers.edu/~zeilberg/mamarim/mamarimPDF/sheshbesh.pdf) の問いです。2面ダイスのベアオフの期待手数はいくつですか

> Another problem is the expected life in, say, one 2-faced die Bearoﬀ with m and n checkers located at the 1 and 2 points location respectively

## 答え

最小期待手数は下の有限和です。

$C=m+n$, $P=m+2n$ とすると、$E(m,n)=C+\sum_{t=C}^{P-1}2^{-t}\sum_{j=0}^{P-t-1}\binom{t}{j}$ です。

## 方法

貪欲に取り除く手順が各出目列について最短であることを示し、終了時刻の裾確率を足します。 詳細は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。

```sh
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

論文の定義から独立に書かれた検算器も一致しました。 実行記録は [results/](results/) にあります。別々の 2 つの外部の査読が証明の穴を見つけませんでした。そのうち 1 つは先行結果も調べ、同じ結果を見つけませんでした。

## 限界

公平な2面ダイスで、1点と2点にある駒の単独ゲームを扱います。 人による査読は受けていません。
