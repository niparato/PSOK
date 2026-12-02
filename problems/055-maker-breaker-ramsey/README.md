# Ramsey の矢印は Maker の勝利を常に含意しますか。

## 問い

Ramsey-type results for Maker-Breaker games（arXiv:2609.02588v2）第 6 節の問いです。原文は次のとおりです。

> **Conjecture 6.1.** If $b\in\mathbb N$ and $G,H$ are graphs such that $G\to_{b+1}H$ holds, then $G\xrightarrow{\rm MB}_b H$.

## 答え

b=2、G=4K₁,₄、H=2P₃ が反例です。

## 方法

色の鳩の巣原理と Breaker の応手を用います。 詳細は [SOLUTION.md](SOLUTION.md) にあります。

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

連結な標的に制限した場合は決めていません。 人による査読は受けていません。
