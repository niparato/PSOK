# 3人ギャンブラー破産ゲームのトリガー均衡

## 問い

Kehagias ほか、arXiv:2406.07878v1、第4.4節、番号なしの問いです。[原典](https://arxiv.org/abs/2406.07878)

> Under the circumstances, it is conceivable that, for example, $P_1$ and $P_2$ form an alliance against $P_3$, with the goal of bankrupting him first. For example, $P_1$ and $P_2$ might continuously play against $P_3$, forming in effect a “superplayer” with a higher probability of defeating $P_3$. However, what is required is a mechanism to enforce the alliance. This can be provided by using a “trigger” strategy: $P_1$ selects $P_3$ as long as $P_2$ does the same; if at some round $P_2$ selects $P_1$, then $P_1$ selects $P_2$ in all subsequent rounds. It appears likely that, under appropriate conditions on $\gamma$, this strategy will be a (nonstationary) NE. A “tit-for-tat” strategy might work in similar manner.

## 答え

総資金 $K=4$、勝率 $(1/2,2/3,1/3)$ で、破産時の罰則があるゲームでは $0<\gamma<7/216$ の範囲に非定常トリガー均衡があります。勝者のみの利得を用いる割引なしのゲームでも同じ戦略は均衡です。 任意の勝率や総資金での分類は未解決です。

## 方法

公開履歴から逸脱を検出する方策を定め、有限状態の最適反応と、無限期間の逸脱を比較します。詳しい条件と証明は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで Python 3.12 を使って実行します。結果は [results/](results/) に保存しています。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

提出された検算コードは正常に終了しました。有限状態での逸脱とベルマン不等式を有理数で検査しています。原典の定義から別に書かれた独立検算器も一致しました。別の独立レビューは、数学的な穴を見つけませんでした。外部レビューは証明に穴を見つけず、先行研究を調べた範囲でも同じ結果を見つけませんでした。部分結果として評価しています。

## 限界

任意の勝率や総資金の分類、部分ゲーム完全性、割引率の全範囲は未解決です。刊行版では対象の罰則ゲームが削除されています。人による査読は受けていません。
