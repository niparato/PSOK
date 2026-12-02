# 一般の truncated partition matroid でも約 2.179 の比は最適ですか。

## 問い

On the Cost of Non-Adaptivity in Matroid Prophet Inequalities（arXiv:2607.02766v1）第 5 節の問いです。原文は次のとおりです。

> 2. We conjecture that for general truncated partition matroids the ratio of ≈ 2.179 is also tight. Proving this would require a non-trivial extension of the Poisson binomial characterization for truncated R1-partition matroids.

## 答え

最適な最悪比は予想どおり約 2.179 です。全体容量が 3 以上なら 50/23 以下です。

## 方法

選択確率から固定閾値を作り、残余容量の確率を評価します。 詳細は [SOLUTION.md](SOLUTION.md) にあります。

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

他の matroid 一般の最適比は扱っていません。 人による査読は受けていません。
