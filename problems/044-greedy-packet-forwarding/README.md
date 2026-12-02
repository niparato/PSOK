# 長さに制限のないパケットにGreedyは定数競争比を持つか

## 問い

Forwarding Packets Greedily on the Line（arXiv:2603.06039v2）の Section 5, Open Problem は、次のように述べています。

> We conjecture that Greedy has a constant competitive ratio, possibly 2, for online packet routing even when packet lengths are unbounded.

直線上の各ルータは1時刻に右隣へ高々1個のパケットを送れます。Greedy の最大フロー時間を、入力全体を知る最適な方法と比較します。フロー時間は発生から到着までの時間です。

## 答え

持ちません。$n(n+1)/2$ 台の転送ルータを持つ経路で、漸近競争比は少なくとも $(n+1)/2$ です。

## 方法

パケットの族を構成し、オフラインの実行とGreedyの遅延を比較します。 詳しい証明は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。Python 3.12 の標準ライブラリを使います。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

論文の定義から独立に書いた検算器の結果は一致しました。別々の 2 つの外部の査読では証明の穴は見つからず、そのうち 1 つが先行結果も調べて見つかりませんでした。 実行結果は [check.txt](results/check.txt) と [indep_check.txt](results/indep_check.txt) です。有限の検査だけで一般の場合の証明に代えるものではありません。

## 限界

他のオンラインアルゴリズムに定数競争比が存在するかは決着していません。 人による査読は受けていません。
