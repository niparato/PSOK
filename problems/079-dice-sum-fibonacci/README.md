# サイコロの累積和がフィボナッチ数に当たるまで

## 問い

Koutschan、Krityakierne、Thanatipanonda の論文「When Does the Dice Sum Become Prime?」（arXiv:2605.13666v1）の第 5 節に、次の予想または問いがあります。

> The situation changes when we use a die with fewer sides, e.g., a four-sided die: then we get the ratio $\frac35\varphi\approx0.9708<1$ and therefore conjecture that the expectation $E[\tau]$ is finite in this case.

## 答え

公平な 4 面サイコロでは期待回数が有限です。公平な 6 面サイコロでは期待回数が無限です。

## 方法

一つの整数に到達する確率を漸化式で評価します。次のフィボナッチ数を外す条件付き確率の一様な評価と、残る距離の増加を組み合わせます。4 面では比 $507/512<1$ の級数による上界、6 面では比 $56/55>1$ による下界です。詳細は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

実行結果は [results](results/) にあります。

## 確かめ

二つの検算器は到達確率の初期値、初期の出目列、定数を確かめます。有限の計算だけでは無限時間の結論を導かず、一般の場合は証明で扱います。論文の定義から独立に作った検算器も一致しました。異なる二つの外部レビューで証明の穴は見つかりませんでした。その一つは先行結果も調べ、確認した範囲で同じ結果を見つけませんでした。

## 限界

一般の目標集合や他の面数については決めていません。人によるレビューはまだ受けていません。
