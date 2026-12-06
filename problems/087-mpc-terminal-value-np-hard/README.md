# MPC の終端価値の計算量

## 問い

論文 arXiv:2601.10418v2 の第5節 Conclusions and Future Workは、番号のない課題として次のように述べています。

> Alternatively, after showing the failure of backwards-induced MPC schemes, it would be interesting to study whether there are tractable global approaches for computing better values. We conjecture that calculating the optimal values is NP-hard, since they may depend delicately on the entire structure of the environment.

## 答え

固定した初期状態からの期待報酬を最大にする終端価値表の厳密な計算は NP 困難です。先読み 2、期間 3、2 行動、明示された有限の有理確率の場合にも成立します。

## 方法

有向グラフのフィードバック辺集合問題から、終端価値の大小関係が頂点順序を表すように帰着します。 詳細は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

原論文の定義から書かれた独立検算器は、有限例について検算結果と一致します。異なる2人の外部レビューでは証明の欠陥は見つからず、そのうち1人は先行結果も調べ、同じ結果を確認できませんでした。検算の範囲と記録は [SOLUTION.md](SOLUTION.md) と [results/](results/) にあります。

## 限界

近似計算の困難性や、すべての制限された環境の計算量は示していません。 人による査読は受けていません。
