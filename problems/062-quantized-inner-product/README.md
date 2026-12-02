# 量子化内積の適応読出し

## 問い

arXiv:2610.24890v1 の§7、Conjecture 7.1で次のように問われています。

> **Conjecture 7.1 (Sharp Unrestricted Converse).** For every sequence \(0<R_n<W_n\) with \(W_n/R_n\to\infty\) and \(R_n\log(W_n/R_n)\to0\),
> \[
> \liminf_{d\to\infty}dD_d^{\rm ad}(\lfloor W_nd\rfloor,\lfloor R_nd\rfloor)\ge\frac{\pi-o(1)}{4R_n\log(W_n/R_n)}.
> \]
> Here, \(o(1)\to0\) as \(n\to\infty\), with the dimension limit taken first at each fixed rate pair \((W_n,R_n)\).

## 答え

制限された読出し方式で予想の係数 $\pi/4$ を示します。無制限の場合の係数は未解決です。

## 方法

読出しの上位集合とガウス情報量を評価します。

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
