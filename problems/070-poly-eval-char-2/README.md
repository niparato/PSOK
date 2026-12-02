# 標数 2 で、前処理つきの多項式の評価は ⌊n/2⌋+1 回の掛け算でできるか

## 問い

Ahle・Knudsen の論文「Fast Evaluation of Polynomials with Rational Preprocessing」（arXiv:2609.06022v1）の第 6 節「Constructions for characteristic 2」は、次のように述べています。

> Our main construction relies on the identity $(a+b)^2 = a^2 + 2ab + b^2$, which fails in characteristic 2 since $2ab = 0$. Does one fixed circuit topology with rational preprocessing achieve $\lfloor n/2\rfloor + 1$ multiplications in characteristic 2?

係数を前もって有理式で変換しておけば、最高次の係数が 1 の $n$ 次多項式を $\lfloor n/2\rfloor+1$ 回の掛け算で評価できることを、論文は標数 0 と標数 $p>n$ で示しました。標数 2 では、奇数次について 25 次以下の手順を与え（第 6 節の本文では 21 次以下）、すべての次数でできると予想しています。

## 答え

できます（論文の第 2 節の有理的な前処理の意味で）。標数 2 で、すべての次数 $n\ge1$ について、1 つの決まった回路が $\lfloor n/2\rfloor+1$ 回以内の掛け算で多項式を評価し、その前処理は有理式です。偶数次では、前処理はすべての多項式で定義された多項式です。奇数次では、前処理はある超曲面を除いた稠密な開集合の上で定義され、そこに入る多項式を評価します。すべての多項式で定義された奇数次の構成までは主張しません。

## 方法

偶数次は、2・4・8 次の基本の回路と、2 次の変数変換、3 次の頭の部分を組み合わせた 3 通りの手順で作ります。奇数次は、偶数次の構成から余りを取って定数項を復元します。詳しい証明は [SOLUTION.md](SOLUTION.md) を見てください。

## 再現のしかた

このフォルダで次を実行します。Python 3.12 の標準ライブラリを使います。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

`check.py` は 20 分ほどかかります。実行結果は [results/](results/) にあります。

## 確かめ

論文の定義から別に書いた独立検算器 `indep_check.py` は、34 次までの回路の記号計算と、小さい有限体の上の全数の検査をすべて通しました。外部の査読は 2 回とも構成に欠陥を見つけませんでしたが、先行結果との比べ方と主張の範囲の書き方の直しを求めました。24 次と 26 次は著者の 23 次と 25 次の構成から、12 次は著者の別の 11 次の構成から既に出ます。これらは著者の付属のリポジトリ（github.com/thomasahle/fast-polynomials）にあり、出典として引いています。直した点は [REVIEW_RESPONSE.md](REVIEW_RESPONSE.md) にまとめ、3 回目の査読で穴なしとなりました。

## 限界

$\lfloor n/2\rfloor+1$ 回より少なくできないか（最適性）は示していません。人による査読は受けていません。
