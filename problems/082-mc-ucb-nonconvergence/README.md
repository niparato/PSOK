# MC-UCB の最適 Q 関数への非収束例

## 問い

Dong、Wang、Ross の論文「On the Convergence of Monte Carlo UCB for Random-Length Episodic MDPs」（arXiv:2209.02864v2）の第 6 節に、次の予想または問いがあります。

> Earlier in Bertsekas & Tsitsiklis (1996) and Wang et al. (2022), it was shown that for some non-OPFF environments, the MCES algorithm does not converge. We conjecture that this is also the case for MC-UCB. Finding a counterexample remains an open question.

## 答え

固定の初期状態と指定した初期方策・同点処理の下で、非 OPFF 環境の反例があります。正の探索係数がどれでも、無限回更新される組 $(x,b)$ の推定値は常に 0 ですが、最適値は 1 です。

## 方法

上流の状態 $x$ と次の状態 $y$ で行動、訪問回数、収益の記録が同期する MDP を作ります。両方で $b$ を選ぶと収益は 0 です。UCB の探索項により $(x,b)$ は無限回更新されますが、そのとき $y$ で最適な継続行動を選びません。詳細は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

実行結果は [results](results/) にあります。

## 確かめ

検算器は方策の値、最適 Q 値、有限の履歴と UCB の比較を確認します。すべての時刻の同期と無限回の更新は帰納法と解析で示します。論文の定義から独立に作った検算器も一致しました。異なる二つの外部レビューで証明の穴は見つかりませんでした。その一つは先行結果も調べ、確認した範囲で同じ結果を見つけませんでした。

## 限界

最適 Q 表への収束を否定する結果であり、どの値にも収束しないことは示していません。一様ランダムな初期状態、唯一の最適方策、方策性能の非収束も対象外です。人によるレビューはまだ受けていません。
