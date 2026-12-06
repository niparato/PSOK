# 一般の状態空間での停止ゲームの均衡

## 問い

Zhang と Zhou の論文「Stackelberg stopping games」（arXiv:2507.19746v4）の第 1 節と第 3.4.1 節に、次の予想または問いがあります。

> In the finite-state setting, we establish the existence of feedback equilibria (Proposition 3.29), but it remains an open question for the general Polish space.

## 答え

一般には存在しません。有界な報酬と一様に有界な遷移密度を持つ Polish 空間上の割引ゲームで、Definition 3.4 の確率化フィードバック均衡が存在しない例を示します。

## 方法

区間と一点集合を状態空間として、報酬と遷移を指定します。均衡があると仮定した場合の補助状態での最適応答を求めます。主区間の利得差の零点が有限の場合も、利得差が恒等的に零の場合も矛盾です。詳細は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

実行結果は [results](results/) にあります。

## 確かめ

検算器は遷移確率、密度の上界、有限個の局所行動の組合せ、積分と定数を確認します。解析関数と無限個のモーメントを使う結論は証明で扱います。論文の定義から独立に作った検算器も一致しました。異なる二つの外部レビューで証明の穴は見つかりませんでした。その一つは先行結果も調べ、確認した範囲で同じ結果を見つけませんでした。

## 限界

論文の逸脱時の応答の扱いに従った結論です。追加の条件を課したゲームでの存在は決めていません。人によるレビューはまだ受けていません。
