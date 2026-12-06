# Chutes and Ladders の出目を偏らせたときの極限

## 問い

[Vincent Ciarcia and Erik Insko, Limit Cases and Strategy in Chutes and Ladders, arXiv:2603.06695v1, Section 3.5](https://arxiv.org/abs/2603.06695) の問いです。未知の平均時間を使わず係数を求められますか

> This begs the question, is it possible to approximate the value of $c$ better than we did in section 3.3 and 3.4 such that $\sigma$ is not involved in the approximation?

## 答え

極限に正確な係数は $c_4=13819/26815$、$c_5=77/16$ です。

## 方法

決定的な出目による巡回と例外的な出目の遷移を列挙し、極限の連立方程式を解きます。 詳細は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。

```sh
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

論文の定義から独立に書かれた検算器も一致しました。実行記録は [results/](results/) にあります。別々の 2 つの外部の査読が証明の穴を見つけませんでした。そのうち 1 つは先行結果も調べ、同じ結果を見つけませんでした。

## 限界

有限の偏りに対して近似式が厳密になるとは主張しません。 人による査読は受けていません。
