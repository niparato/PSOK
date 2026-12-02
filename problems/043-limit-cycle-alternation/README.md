# 2人ゲームの安定なサイクルは交互に切り替わるか

## 問い

Computing stable limit cycles of learning in games（arXiv:2602.11315v1）の Section 5, Structural properties of stable cycles は、次のように述べています。

> We conjecture the following: in a two-player game, every stable cycle alternates players. This seems plausible, yet we do not know of the tools to prove it.

2人の各プレイヤーが行動を切り替え、行動の組が周期的に戻る場合を考えます。予想は、安定な周期では切り替えるプレイヤーが毎回交互になるというものです。

## 答え

反例があります。4行3列のゲームに、行プレイヤーが2回続けて切り替わる安定な7サイクルがあります。

## 方法

利得行列と周期を与え、復帰写像の固有値と不等式から安定性を示します。 詳しい証明は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。Python 3.12 の標準ライブラリを使います。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

論文の定義から独立に書いた検算器の結果は一致しました。別々の 2 つの外部の査読では証明の穴は見つからず、そのうち 1 つが先行結果も調べて見つかりませんでした。 実行結果は [check.txt](results/check.txt) と [indep_check.txt](results/indep_check.txt) です。有限の検査だけで一般の場合の証明に代えるものではありません。

## 限界

安定なサイクル全体の分類は示していません。 人による査読は受けていません。
