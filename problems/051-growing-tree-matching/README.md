# 重み付き growing tree で競争比 1/2 を超えられますか。

## 問い

Edge Arrival Online Matching: The Power of Free Disposal on Acyclic Graphs（arXiv:2410.21727v1）第 6.2 節の問いです。原文は次のとおりです。

> Algorithm 5 is very simple, and we conjecture that better algorithms exist when making full use of the values of edge weights. Nevertheless, we are able to show that it is optimal among ordinal algorithms.

## 答え

乱択オンラインアルゴリズムが 9917/19800 を達成します。

## 方法

重みの比による局所規則を使い、端点への credit と例外頂点の総量を評価します。 詳細は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。

```sh
py -3.12 check.py
py -3.12 indep_check.py
py -3.12 search_small.py
```

実行記録は [results/](results/) にあります。

## 確かめ

論文の定義から独立に書かれた検算器も一致しました。有限検査だけでは一般の場合の証明にはなりません。 別々の 2 つの外部の査読では証明の穴は見つからず、その一方は先行結果も探し、同じ結果を見つけませんでした。

## 限界

最適な競争比は未解決です。 人による査読は受けていません。
