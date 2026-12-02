# 対称テンソルの境界階数

## 問い

arXiv:2411.05721v2 の§1、Conjecture 1.1で次のように問われています。

> **Conjecture 1.1 (Border Comon’s conjecture for minimal border rank).** Let $F\in(\mathbb C^n)^{\otimes d}$ be a concise symmetric tensor of minimal border tensor rank, i.e., $\underline{\mathrm{rk}}(F)=n$, and let $p_F$ be its corresponding polynomial. Then $\underline{\mathrm{rk}}_S(p_F)=\underline{\mathrm{rk}}(F)$.

## 答え

新たに $d\ge3$、$n\le d+5$ の範囲で予想を示します。一般の場合は未解決です。

## 方法

代数的な縮約と有限の分類を組み合わせます。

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
