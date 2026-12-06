# 偏りのある待ち時間レースの循環

## 問い

Riis と Paterson、arXiv:2601.16580v2、第VII節、Open Question 44の問いです。[原典](https://arxiv.org/abs/2601.16580)

> **Open Question 44 (Cycles under a common non-fair bias).** For a non-fair binary source, must there always be finite patterns $A, B, C$ forming a non-transitive random-tie cycle on independent streams? If so, how does the least possible value of $\max\{|A|, |B|, |C|\}$ depend on the bias? Our examples and exact short-pattern census answer this only on particular bias intervals.

## 答え

$q=\min(p,1-p)$ とすると、$0<q\le1-(9999/10000)^5$ で最小最大語長は $M(p)\le12221/(9999q)$ です。また $q=1/100$ では $10\le M(p)\le120$ が成り立ちます。公平でないすべての偏りで循環が存在するかは未解決です。

## 方法

端点近くでは偏りに応じて語を構成して待ち時間を比較し、短い語は境界の情報で分類して有理数で全探索します。詳しい条件と証明は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで Python 3.12 を使って実行します。結果は [results/](results/) に保存しています。

```text
py -3.12 check.py
```

## 確かめ

提出された検算コードは正常に終了しました。長さ8以下の全語を待ち時間分布ごとに分類し、循環の有無を検査しています。外部レビューは独立の計算でも主要な勝率が一致したと報告しています。独立検算器のファイルは付属していません。別の独立レビューは付属していません。外部レビューは証明に穴を見つけず、先行研究を調べた範囲でも同じ結果を見つけませんでした。部分結果として評価しています。

## 限界

公平でないすべての偏りで循環が存在するかは未解決です。一般の偏りで最小長も決まっていません。人による査読は受けていません。
