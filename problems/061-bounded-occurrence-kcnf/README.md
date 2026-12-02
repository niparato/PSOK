# 出現回数を制限した充足不能 CNF

## 問い

arXiv:2405.16149v3 の§6、番号のない予想で次のように問われています。

> Finally, since we found out that, for all $q ≥ 3$, the size of the smallest unsatisfiable $(3, 1, q)$-formula coincide with that of the smallest unsatisfiable $(3, 1, q)$-formula in MU(1), we conjecture that this is true for all $k ≥ 3$ and $q ≥ f(k) + 1$.

## 答え

幅4では $q=13,12,11,10$ の共通最小値がそれぞれ $77,81,85,89$ です。$q=5,6,7,8,9$ の一般の最小値は未解決です。

## 方法

節の依存関係の重みから下界を導き、構成と有限計算を用います。

## 再現のしかた

このフォルダーで次を実行します。Python 3.12 を使います。

```sh
py -3.12 check.py
py -3.12 indep_check.py
```

結果は `results/` にあります。`python-sat` が必要です。

## 確かめ

論文の定義から別に書いた検算プログラムも一致しました。異なる二つの外部の査読は証明に穴を見つけませんでした。一方は先行結果も調べ、同じ結果を見つけませんでした。有限計算は一般の証明に代わるものではありません。

## 限界

上に示した範囲外の元の問いは解決していません。人によるレビューは受けていません。証明の詳細は [SOLUTION.md](SOLUTION.md)、英語の論文は [paper/](paper/) にあります。
