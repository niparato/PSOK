# 二択線形探索法の指数の上下界

## 問い

Amir Azarmehr, Michael A. Bender, William Kuszmaul, Rose Silver, The Power of Two-Choice Linear Probing（arXiv:2610.00688v1）、第1節、定理1.1に続く番号なしの問いの原文です。

> It remains open what the precise value of $c$ is in Theorem 1.1. We conjecture based on preliminary experimental work that $c > 0.5$. This suggests that greedy two-choice linear probing reduces but does not eliminate clustering – it still falls short of the ideal bound envisioned by Peterson [Pet57].

## 答え

原論文の漸近条件で、定理1.1の挿入と問い合わせに共通する許容指数の下限は $1/10$ 以上 $2/3$ 以下です。正確な値と $1/2$ を超えるかは未解決です。

## 方法

空き位置で区切った連続領域の長さについて二つの分数モーメントを追います。131328 個の格子領域を整数演算で覆う証明書を使い、上下の drift 不等式を示します。 詳しい条件と証明は [SOLUTION.md](SOLUTION.md) に記載しました。

## 再現のしかた

このフォルダで次を実行します。

```text
py -3.12 check.py
```

## 確かめ

外部レビューはハッシュの曖昧さと正しい検索の接続に修正可能な穴を指摘し、先行研究も調べました。挿入時から実効ハッシュ順を保つ説明を追加しました。 同梱の検査を再実行すると最後まで通ります。調べるのは 131328 個の格子領域での上下の drift 不等式、$n=2$〜$9$ の表の合併の法則、$n=2$〜$5$ の順序つきの表です。[実行記録](results/check.txt) を参照してください。順序つきの表の検査は選んだハッシュを固定した場合で、実効ハッシュ順の修正は検査していません。

別に作成した独立検算器 [check/](check/) は check.py とコードを共有していません。このフォルダで `py -3.12 check/independent_check.py` を実行すると、次の項目を厳密な計算で確かめます（[実行記録](results/independent_check.txt)）。

- 下側の不等式 (L)：適応的に分けた 2833 個の領域
- 上側の不等式 (1)：適応的に分けた 426 個の領域
- $n=2$〜$8$ の合併の法則：履歴の重みつきの 466 個の表と 247 通りの巡回順序
- $n=2$〜$6$ の実効ハッシュ順の実装：563623 組の表、3363197 個の検索開始位置、2725366 件の存在キー検索
- 数値定数と、$n=8$ で誤った実装がキーを見落とす例
- `--mutate` を付けると、わざと誤らせた 4 種類をすべて検出し、0 以外の終了コードを返す

## 限界

指数の上下界は一致していません。存在キーの問い合わせの下界は主張していません。問い合わせ時だけ曖昧なハッシュを読み替える方法は誤りで、挿入時から実効ハッシュ順を保つ修正が必要です。 人による査読は受けていません。
