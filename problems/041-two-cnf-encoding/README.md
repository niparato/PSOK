# 任意の2-CNF式を指定された大きさで符号化できるか

## 問い

Automated Reencoding Meets Graph Theory（arXiv:2603.27774v3）の Section 4.3, Conjecture 1 は、次のように述べています。

> Every 2-CNF formula $\varphi$ on $n$ variables has a 2-CNF encoding $\varphi'$ such that $|\varphi'|\le (\frac14+o(1))\frac{n^2}{\lg n}$.

2-CNF式は、2個のリテラルの論理和を節とし、その節を論理積で結んだ式です。補助変数を許し、元の変数への射影が元の式の解集合と一致する式を符号化とします。

## 答え

任意の2-CNF式について、補助変数を使い、係数 $1/4$ の上界を満たす符号化が存在します。

## 方法

含意を閉じた表を正則な領域に分け、領域ごとに記号を圧縮して節数を評価します。 詳しい証明は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。Python 3.12 の標準ライブラリを使います。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

論文の定義から独立に書いた検算器の結果は一致しました。別々の 2 つの外部の査読では証明の穴は見つからず、そのうち 1 つが先行結果も調べて見つかりませんでした。 実行結果は [check.txt](results/check.txt) と [indep_check.txt](results/indep_check.txt) です。有限の検査だけで一般の場合の証明に代えるものではありません。

## 限界

特定の符号化アルゴリズムがこの上界を達成するとは示していません。 人による査読は受けていません。
