# 未知分散の最良腕識別における難易度比

## 問い

Jourdan、Degenne、Kaufmann の論文「Dealing with Unknown Variances in Best-Arm Identification」（arXiv:2210.00974v2）の第 2.2 節、Lemma 4 の直後に、次の予想または問いがあります。

> Still, there exist instances with an arbitrarily large complexity ratio $T^\star(\mu,\sigma^2)/T^\star_{\sigma^2}(\mu)$ (Lemma 12). We conjecture that they always correspond to easy problems, for which both $T^\star_{\sigma^2}(\mu)$ and $T^\star(\mu,\sigma^2)$ are small.

## 答え

腕の数 $K$ を固定すれば、未知分散と既知分散の特性時間の比が無限大に発散する列では、両方の特性時間が 0 に収束します。一方、腕の数も増やせば、両方の時間と比が同時に発散する列があります。

## 方法

既知分散と未知分散の特性時間の逆数をそれぞれ $I,J$ とします。一様配分を使うと $J\ge\log(1+2I)/(2K)$ です。これが固定 $K$ の結論を与えます。腕数を増やす反例は、平均が 0 の腕一つと平均が $-n$ の腕 $n^3$ 本からなる例です。詳細は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

実行結果は [results](results/) にあります。

## 確かめ

検算器は有限格子の配分と代替分布、増大する腕数の例の有理数計算を確認します。連続最適化と極限の結論は証明で扱います。論文の定義から独立に作った検算器も一致しました。異なる二つの外部レビューで証明の穴は見つかりませんでした。その一つは先行結果も調べ、確認した範囲で同じ結果を見つけませんでした。

## 限界

原文の「small」には数値上の定義がないため、上記の列に関する意味で答えています。人によるレビューはまだ受けていません。
