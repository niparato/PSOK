# 固定タイブレーク仮想プレイの低ランクの場合

## 問い

Abernethy、Lazarsfeld、Wibisono、arXiv:2610.08768v2、第1.2節、番号なしの問いです。[原典](https://arxiv.org/abs/2610.08768)

> Open questions. Our lower bound construction leaves open two natural questions. First, what is the optimal dependence on dimension of the worst-case convergence rate under fixed tie-breaking? In particular, can a family of $n\times n$ games exhibit the slower rate of $t^{-\Theta(1/n)}$? Such a construction would match, up to constant factors in the exponent, both the lower bound under adversarial tie-breaking of Daskalakis and Pan (2014) and the general upper bound of Robinson (1951).

## 答え

二値ゲームで混合差分ランクが2以下なら、固定優先順位の下で全時刻 $t$ に $t g_t^2\le5$、極限で $t g_t^2\le9/4$ です。どちらの定数も達成されます。 一般次元での下界構成は未解決です。

## 方法

得点の増加を交代形式のランクで評価し、二値行列について可能な遷移を厳密に分類します。詳しい条件と証明は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで Python 3.12 を使って実行します。結果は [results/](results/) に保存しています。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

提出された検算コードは正常に終了しました。二値行列の有限分類と遷移の証明書を検査しています。原典の定義から別に書かれた独立検算器も一致しました。別の独立レビューは、数学的な穴を見つけませんでした。外部レビューは証明に穴を見つけず、先行研究を調べた範囲でも同じ結果を見つけませんでした。部分結果として評価しています。

## 限界

一般次元で指数が $1/n$ のオーダーとなる固定タイブレークの下界構成は未解決です。人による査読は受けていません。
