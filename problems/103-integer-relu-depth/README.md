# 整数重み ReLU 網の条件付き一様反証

## 問い

Dimitrios Myrisiotis, A Witnessing Duality for ReLU Network Depth（arXiv:2610.38281v2）、第1.5節、Open Problem 1の原文です。

> **Open Problem 1 (Uniform refutation at logarithmic integer depth).** Is there one polynomial-time refuter that, for every $n\ge 3$, returns a polynomial-length rational disagreement for every rational network with integer-valued nonbias weights, arbitrary rational biases, and at most $\lfloor\log_2(n-1)\rfloor$ hidden layers?

## 答え

バイアスをすべてゼロにした関数が、各座標最大錐でそれぞれ凸または凹なら、一つの多項式時間算法が高々 $2n+2$ 回の評価で不一致点を返します。一般の網については未解決です。

## 方法

全1ベクトルとその逆、および各単位ベクトルとその逆を拡大して調べます。錐上の凸性または凹性と整数重みの深さ下界から、少なくとも一つが不一致になると示します。 詳しい条件と証明は [SOLUTION.md](SOLUTION.md) に記載しました。

## 再現のしかた

このフォルダで次を実行します。

```text
py -3.12 check.py
```

## 確かめ

外部レビューは証明に穴を見つけず、先行研究も調べました。 同梱の検査を再実行すると最後まで通ります。調べるのは格子上の錐の恒等式、格子の偶奇の例、450 個の小さな候補の全数、偏りあり・なしの深さ 1〜5 のトーナメント、約束の外での探りの限界です。[実行記録](results/check.txt) を参照してください。別に作成した検算器 [check/](check/) は check.py とコードを共有していません。約束を満たす 675 個の網の反証、3,666 件の層ごとのバイアス差の上界、10,880 件の有理格子点での最大値回路と錐の恒等式、2 次元の 22,791 組と 4 次元の 35 組の格子多面体の偶奇則、限界を示す網 G の 13 個の値を厳密に検査します。`py -3.12 check/independent_check.py` で実行でき、`--mutate` では意図的に誤らせた 3 種類の反証器を検出して非ゼロで終了します。[results/independent_check.txt](results/independent_check.txt) を参照してください。

## 限界

凸か凹かの条件を外した一般の問題は解決していません。この有限個の方向だけでは不十分な5変数の例があります。 人による査読は受けていません。
