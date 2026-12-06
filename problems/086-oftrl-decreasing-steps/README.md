# 減少するステップサイズの OFTRL

## 問い

論文 arXiv:2406.10631v2 の第5節の Dynamic Step Sizes の段落は、番号のない課題として次のように述べています。

> Dynamic Step Sizes Our negative results hold for OFTRL with fixed step sizes. We conjecture that the slow last-iterate convergence of OFTRL persists even with dynamic step sizes. In particular, we believe our counterexamples still work for OFTRL with decreasing step sizes. This is because decreasing the step size makes the players move even slower, and they may be trapped in the wrong direction for a longer time due to the lack of forgetfulness. In Appendix E, we include numerical results for OMWU with adaptive stepsize akin to Adagrad [Duchi et al., 2011], which supports our intuition. We observe the same cycling behavior as for fixed step size. While the cycle is smaller than that of fixed step sizes, the dynamics take more steps to finish each cycle. Investigating the effect of dynamic step sizes on last-iterate convergence rates is an interesting future direction.

## 答え

$H_t=\sum_{i=1}^t1/i$ とすると、$\eta_t=H_t/(4t)$ は狭義に減少し、固定次元の全ゲームで最終反復のギャップを一様に 0 に近づけます。時刻 $T$ を事前に固定する別の規則では、ギャップは $53(m+n)T^{-1/8}$ 以下です。

## 方法

正則化されたリーダーと平均反復の距離を評価し、平均のギャップの界を最終反復へ移します。 詳細は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

原論文の定義から書かれた独立検算器は、有限例について検算結果と一致します。異なる2人の外部レビューでは証明の欠陥は見つからず、そのうち1人は先行結果も調べ、同じ結果を確認できませんでした。検算の範囲と記録は [SOLUTION.md](SOLUTION.md) と [results/](results/) にあります。

## 限界

論文の特定の適応的な規則を解析したものではなく、前者の時刻を事前に固定しない規則に多項式の速度を主張しません。 人による査読は受けていません。
