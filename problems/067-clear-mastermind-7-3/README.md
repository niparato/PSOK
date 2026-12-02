# 7 文字・3 桁の Clear Mastermind は、いつも 4 回で当てられるか

## 問い

Li・Zhu の論文「Playing Mastermind with Wordle-like Feedback」（arXiv:2209.13147v3、American Mathematical Monthly 131 (2024)）の第 3 節（pp. 10-11）は、次のように述べています。

> However, we do not know whether the speculation \(F(k+n,n) \le F(k,n)+1\) is true.

Clear Mastermind では、$k$ 文字・$n$ 桁の秘密の単語を当てます。推測のたびに、位置も文字も合う桁は緑、文字だけ合う桁は黄（左から順に数える規則）、残りは黒で返されます。$F(k,n)$ は、どの秘密でも当てられる最小の推測回数です。論文の表 1 は $F(4,3)=3$、定理 1 は $4\le F(7,3)\le5$ を与えるので、$(k,n)=(4,3)$ での予想はちょうど $F(7,3)=4$ を意味します。

## 答え

$F(7,3)=4$ です。4 回でいつも当てられ、3 回では当てられない秘密が必ず残ります。$(k,n)=(4,3)$ で予想は成り立ちます。

## 方法

4 回で当てる戦略の木（385 節点）を作り、$7^3=343$ 通りのすべての秘密で 4 回以内に当たることを確かめました。3 回の戦略が無いことは、「残った秘密の集合を、あと $r$ 回で当てられるか」の漸化式を、すべての推測について調べる全数探索で示しました。詳しくは [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。Python 3.12 の標準ライブラリを使います。

```text
py -3.12 verifier/verify.py --params params.json --artifacts artifacts
py -3.12 search_depth3.py
py -3.12 cm_check.py 7 3 3 7 3 4
```

実行結果は [results/](results/) にあります。

## 確かめ

3 回では当てられないことを、別々に書いた 2 つの全数探索（`verifier/search.py` と `cm_check.py`）で確かめました。`cm_check.py` は論文の表 1 の小さい場合の値もすべて再現します。別々の 2 つの外部の査読では穴は見つからず、その 1 つは先行結果も探し、同じ結果を見つけませんでした。

## 限界

一般の $k,n$ での予想 $F(k+n,n)\le F(k,n)+1$ は決着していません。人による査読は受けていません。
