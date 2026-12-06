# 希少事象の重点サンプリングの一致性

## 問い

論文 arXiv:2611.10094v1 の第3.2節、補題8の直後は、番号のない課題として次のように述べています。

> This result therefore shows that, as far as consistency is concerned, $g_A$ considerably improves the situation compared to the standard Monte Carlo estimator where the consistency condition is $n\gg1/p$. Whether such an improvement holds for general sets $A$ represents in our view an interesting open question.

## 答え

一般の集合では改善しません。平面上の標準正規分布と4つの扇形の族では、KL 最適な正規提案分布が元の分布と一致し、一致性が成り立つ条件は通常のモンテカルロ法と同じ $n\gg1/p$ です。

## 方法

回転対称性から条件付き平均と共分散を計算します。標本が事象に一度も入らない確率を使い、標本数の条件が必要であることも示します。詳細は [SOLUTION.md](SOLUTION.md) をご覧ください。

## 再現のしかた

このフォルダで次を実行します。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

原論文の定義から書かれた独立検算器は、有限例について検算結果と一致します。異なる2人の外部レビューでは証明の欠陥は見つからず、そのうち1人は先行結果も調べ、同じ結果を確認できませんでした。検算の範囲と記録は [SOLUTION.md](SOLUTION.md) と [results/](results/) にあります。

## 限界

個別の集合での改善を否定するものではありません。 人による査読は受けていません。
