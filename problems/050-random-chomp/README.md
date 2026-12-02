# ランダム Chomp の先手勝率

## 問い

Devlin と Trifonova の論文 arXiv:2401.16670v1、第1節は、2 行以上かつ 2 列以上の盤面について次を予想しています。

> Conjecture 1. Suppose Chomp is to be randomly played with a starting configuration of more than one row and more than one column. The player going first will win with probability strictly less than 0.5.

## 答え

予想は成り立ちます。マス数を $n$、先手の勝率を $P$ とすると、$1/[n(n-1)]\le 1/2-P\le 1/(2n)$ です。左の等号を達成する盤面もあります。論文の Conjecture 2 も成り立ちます。

## 方法

最初に調べる 2 マスの組で場合分けします。比較可能な組の寄与は相殺し、比較できない組の寄与は残った盤面の値です。帰納法から不等式が従います。詳細は [証明](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

論文の定義から書いた独立検算器でも一致しました。別々の 2 つの外部の査読では穴が見つかりませんでした。その 1 つは先行結果も探し、同じ結果を見つけませんでした。実行結果は [results](results/) にあります。

## 限界

一般の盤面の勝率そのものを閉じた式で求めたわけではありません。人によるレビューは受けていません。
