# サイコロ競走の到達確率のS字型

## 問い

Henk C. Tijms と Jan T. van der Wal, [*A Real-World Stochastic Two-Person Game*](https://doi.org/10.1017/S0269964806060372), *Probability in the Engineering and Informational Sciences* 20（2006年）、第3.2節の番号のない予想です。

> It can be noted from Table 3 that for fixed values of $i$ the maximal probability $p^{(l)}(i)$ as function of $l$ has an S-shaped form; that is, for each $i$, there is an $l(i)$ such that $p^{(l)}(i)$ is convex for $l < l(i)$ and concave for $l > l(i)$. Computations of $p^{(l)}(i)$ for larger values of $i$ and $l$ affirmed this behavior. It is our conjecture that, indeed, $p^{(l)}(i)$ is always S-shaped.

## 答え

部分結果です。1回に選べるサイコロ数の上限が10なら目標5120まで、上限が2なら目標512まで、すべての投擲回数でS字型です。上限1では任意の目標について成立します。さらに各上限に対する極限の形を示します。一般の目標での元の予想は未解決です。

## 方法

目標到達に失敗する確率の最適化を整数の漸化式にします。有限範囲で曲率の符号を調べ、最後に得た不等式を単調性で先の全投擲回数へ伝える方法です。極限の形には確率分布の近似を使います。

## 再現のしかた

```text
py -3.12 check.py
```

`py -3.12 check.py` は約 11 分ですべての検査に通りました（記録は `results/check.txt` にあります）。

## 確かめ

外部レビューは部分結果の証明に穴を見つけず、先行結果を調べて同じ保証範囲を含む結果は確認できなかったと報告しています。レビューが明示した有限計算の範囲は上限10で目標4096までであり、5120までの拡張はその範囲を超えます。

## 限界

上記の有限範囲を超える目標の元の予想は解決していません。原論文も大きな目標の数値計算を述べており、有限計算そのものの優先性は未確認です。人による査読はまだ受けていません。詳細は `SOLUTION.md` にあります。
