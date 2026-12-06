# TD 学習の誤差上界の混合時間依存

## 問い

Li、Schmidt、Babanezhad、Vaswani の論文「Towards Parameter-Free Temporal Difference Learning」（arXiv:2603.02577v1）の第 4.2 節、Theorem 4.12 の直後に、次の予想または問いがあります。

> Compared to previous works, one limitation of Theorem 4.12 is the extra term $\exp\left(\frac{m}{\log(1/\rho)}\right)\approx\exp\left(\frac{m}{1-\rho}\right)\approx\exp(m\tau)$, which induces an exponential dependence on the mixing time. This dependence is therefore weaker than the linear dependence in prior works. We conjecture that this worse dependence is an artifact of our analysis, and improving this is an important direction for future work.

## 答え

同じ正則化とステップ幅について、最終反復点の二乗誤差の雑音項を $\max(1,\tau_{1/4})\log^2(T)/T$ に比例する形で抑えます。混合時間への指数依存は不要で、十分な時間範囲も混合時間の多項式で取れます。

## 方法

現在の誤差における中心化した更新を、初期値からの増分に分けます。各増分を過去の状態で条件付けて使うのが、混合による減衰です。二乗誤差の期待値を帰納的に抑え、得られる漸化式を展開します。詳細は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

実行結果は [results](results/) にあります。

## 確かめ

検算器は定数の計算と小さな状態空間の軌道を確かめます。混合評価、全時刻の帰納法、任意の次元に対する上界は証明で扱います。論文の定義から独立に作った検算器も一致しました。異なる二つの外部レビューで証明の穴は見つかりませんでした。その一つは先行結果も調べ、確認した範囲で同じ結果を見つけませんでした。

## 限界

論文の仮定と [SOLUTION.md](SOLUTION.md) の解析条件の下での上界です。最適な定数や最小の十分時間は決めていません。人によるレビューはまだ受けていません。
