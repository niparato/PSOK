# 八元数の乗算テンソルの実部分階数は3か

## 問い

Real Subrank of Order-Three Tensors（arXiv:2503.17273v3）の Section 4.4, Conjecture 4.15 は、次のように述べています。

> The real subrank of the 8 × 8 × 8 multiplication tensor of the octonions equals 3.

八元数の乗算を実数上の3階テンソルで表します。実部分階数は、各成分への実線形写像によって取り出せる独立な積の最大数です。

## 答え

実部分階数はちょうど3です。

## 方法

3個の積への制限を構成し、4個の場合を正規形に帰着して排除します。 詳しい証明は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。Python 3.12 の標準ライブラリを使います。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

論文の定義から独立に書いた検算器の結果は一致しました。別々の 2 つの外部の査読では証明の穴は見つからず、そのうち 1 つが先行結果も調べて見つかりませんでした。 実行結果は [check.txt](results/check.txt) と [indep_check.txt](results/indep_check.txt) です。有限の検査だけで一般の場合の証明に代えるものではありません。

## 限界

複素数体など別の体での問題を新たに解いたものではありません。 人による査読は受けていません。
