# 3人ゲームのダブル回数と決定領域

## 問い

Ju ら、*Optimal Doubling Thresholds in Backgammon-like Stochastic Games*, arXiv:2410.19178v1（2024年）の第5節は次のように述べています。

> In the three-player variant based on random walk in a triangle, we were only able to determine the decision regions for one double only. The difficulty, as pointed out in Remark 4.5, was determining the probability of a 2-dimensional random walk hitting one region before another. If further progress can be made toward this sub-problem, it would be feasible to determine the decision regions for more complex doubling rules. It would be interesting to see if the decision regions have a limiting shape in the case of infinitely many doubles.

## 答え

部分結果です。離散三角格子で提案の優先順を固定し、1人の受諾でダブルが成立する規則では、メッシュ6の位置 (4,1,1) で実際の受諾と拒否が上限回数の偶奇に応じて交替する均衡列があります。値は収束しますが、この均衡列の応答領域は収束しません。すべての均衡選択や任意のメッシュでの収束は未解決です。

## 方法

有限の格子で到達確率を連立一次方程式から求め、各点の提案と応答を比較します。有限個の有理数の不等式と不変領域を使い、検算した範囲を超えるすべての有限上限へ帰納します。

## 再現のしかた

```text
py -3.12 check.py
```

`py -3.12 check.py` は数秒ですべての検査に通りました（記録は `results/check.txt` にあります）。

## 確かめ

外部レビューは指定された規則と範囲の証明に穴を見つけず、偶奇交替などを別途検算しました。先行結果を調べ、閲覧できた公開資料に同じ結果は確認できなかったと報告しています。ただし正式刊行版の本文は取得できていません。

## 限界

任意メッシュの決定領域、すべての均衡における非収束、ブラウン運動への置換は解決していません。人による査読はまだ受けていません。規則と証明は `SOLUTION.md` を参照してください。
