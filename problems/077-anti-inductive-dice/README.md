# 任意に遅い逆転を起こすサイコロの面数

## 問い

[Summer Eldridge, Ivo David de Oliveira and Yogev Shpilman, The Paradox of Anti-Inductive Dice, arXiv:2503.16306v1, Section 5](https://arxiv.org/abs/2503.16306) の問いです。任意に遅い逆転に必要な最小の面数は5ですか

> We conjecture that 5-sided dice are the smallest dice to exhibit arbitrarily late inversions in the sense above.

## 答え

平均0のサイコロと定数0の比較では、最小の面数は5です。

## 方法

5面の構成と、4面以下で初めて負ける時刻の一様上界を示します。 詳細は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。

```sh
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

論文の定義から独立に書かれた検算器も一致しました。 実行記録は [results/](results/) にあります。別々の 2 つの外部の査読が証明の穴を見つけませんでした。そのうち 1 つは先行結果も調べ、同じ結果を見つけませんでした。

## 限界

平均0のサイコロと定数0の比較に限ります。 人による査読は受けていません。
