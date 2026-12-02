# 実現不可能な表は予想 4.1 の障害集合を必ず持ちますか。

## 問い

Realizable Standard Young Tableaux（arXiv:2302.09194v2）第 4 節の問いです。原文は次のとおりです。

> **Conjecture 4.1.** An $m\times n$ tableau $M=[M_x]_{x\in[m]\times[n]}$ is not realizable if and only if there exist two disjoint sets of equal size $A=\{a_1,\ldots,a_\ell\}, B=\{b_1,\ldots,b_\ell\}\subseteq[m]\times[n]$ such that
>
> (i) $M_{a_k}<M_{b_k}$ for each $k\in\{1,\ldots,\ell\}$,
>
> (ii) $|A\cap(\{i\}\times[n])|=|B\cap(\{i\}\times[n])|$ for each $i\in[m]$, and
>
> (iii) $|A\cap([m]\times\{j\})|=|B\cap([m]\times\{j\})|$ for each $j\in[n]$.

## 答え

8 行 10 列の反例があり、予想は成り立ちません。

## 方法

補助スコアで候補を 10 組に絞り、行と列の出現回数を調べます。 詳細は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。

```sh
py -3.12 check.py
py -3.12 indep_check.py
```

実行記録は [results/](results/) にあります。

## 確かめ

論文の定義から別に書いた独立検算器 `indep_check.py` でも、同じ結論になりました（出力は `results/indep_check.txt`）。別々の 2 つの外部の査読では証明の穴は見つからず、その一方は先行結果も探し、同じ結果を見つけませんでした。

## 限界

最小の反例の大きさは決めていません。 人による査読は受けていません。
