# 固定割引の Howard 政策反復と整数重み

## 問い

Ali Asadi, Krishnendu Chatterjee, Jakob de Raaij, Lower Bound on Howard Policy Iteration for Deterministic Markov Decision Processes（arXiv:2506.12254v1）、第5節「Extensions」の Discounted-sum Objectivesの原文です。

> It is an open question whether our techniques can be extended to obtain a similar lower bound for a discounted-sum objective with a constant discount factor. In this setting, a lower bound of Ω(n²) on the number of iterations would be tight up to a factor of log n to the upper bound due to Hansen et al. [2013], which applies not only to DMDPs, but also stochastic MDPs and in the 2-player setting.

## 答え

固定した実数割引率 $0<g<1$ と多項式で抑えられた整数重みの下では、反復回数は $O_g(n\log^2(2n))$ 以下です。この重みの条件では二次下界は得られません。

## 方法

最適値からの誤差が各更新で割引率倍以下になることを使います。辺の slack を整数係数多項式で表し、その値を少数の区間にまとめて反復回数を数えます。 詳しい条件と証明は [SOLUTION.md](SOLUTION.md) に記載しました。

## 再現のしかた

このフォルダで次を実行します。

```text
py -3.12 check.py
```

## 確かめ

外部レビューは証明に穴を見つけず、先行研究も調べました。 同梱の検査を再実行すると最後まで通ります。調べるのは根の近くの多項式、小さな決定的 MDP の 456 組（1,158 の初期方策）の全数、論文の $P_1$〜$P_3$（$g=1/2$）の全初期方策です。[実行記録](results/check.txt) を参照してください。独立検算器は提供されていません。

## 限界

重みに大きさの制限がない場合は対象外です。固定割引で重みを制限しない二次下界は Hansen の2012年の学位論文にあります。Scherrer の一般上界 $O_g(m)$ は疎なグラフでより強くなります。原論文の一般の問いは解決していません。 人による査読は受けていません。
