# KL正則化バンディットの後悔

## 問い

arXiv:2603.02155v2 の§5、Remark 5.4 の後で次のように問われています。

> Remarkably, a $\log T$ gap remains between the upper bound in Theorem 4.2 and the lower bound in Theorem 5.3. We conjecture that this gap primarily arises from the high-probability nature of Theorem 4.2: the analysis requires a union bound over all $T$ rounds, which introduces an additional $\log T$ factor. Closing this gap, potentially through an expected-regret analysis of minimax-optimal bandit algorithms such as MOSS (Audibert and Bubeck, 2009) in the KL-regularized setting, remains an interesting direction for future work.

## 答え

期待後悔は $0<\eta\le\sqrt{T/K}$ で $\eta K(19+26\log_2 T)$ 以下です。期待上界の余分な対数を除きます。一般のパラメータでの厳密なミニマックス値は未解決です。

## 方法

高い試行回数でボーナスを切り、停止したノイズ和の二次モーメントを評価します。

## 再現のしかた

このフォルダーで次を実行します。Python 3.12 を使います。

```sh
py -3.12 check.py
py -3.12 indep_check.py
```

結果は `results/` にあります。

## 確かめ

論文の定義から別に書いた検算プログラムも一致しました。異なる二つの外部の査読は証明に穴を見つけませんでした。一方は先行結果も調べ、同じ結果を見つけませんでした。有限計算は一般の証明に代わるものではありません。

## 限界

上に示した範囲外の元の問いは解決していません。人によるレビューは受けていません。証明の詳細は [SOLUTION.md](SOLUTION.md)、英語の論文は [paper/](paper/) にあります。
