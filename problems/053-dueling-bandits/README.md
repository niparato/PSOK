# 既知の期間で gap-weighted strong regret の予想された界を達成できますか。

## 問い

Tree-Guided Identify-Then-Exploit: A Unified Framework of Best Arm Identification and Regret Minimization for Dueling Bandits（arXiv:2606.01799v2）第 7 節の問いです。原文は次のとおりです。

> (i) For a known horizon $H$, we conjecture that relaxing the BAI objective in TREEASCENT to a coarse capture pass followed by direct incumbent-versus-challenger verification attains gap-weighted strong regret $O(N\Delta^{-2}\log(1/\Delta))+O(\sum_{i\ne a^\star}\log H/\Delta_i^\star)$. Proving this requires controlling the cost incurred while the incumbent is incorrect.

## 答え

coarse capture と直接検証により、予想の期待 regret の界を達成します。

## 方法

候補を絞り、片側の検定と直接検証を行って誤った候補の費用を抑えます。 詳細は [SOLUTION.md](SOLUTION.md) にあります。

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

未知の期間の問題は扱っていません。 人による査読は受けていません。
