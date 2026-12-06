# アルティメット・バックギャモンの最短手数

## 問い

[Bill Davis, The Ultimate Backgammon Contest, Las Vegas Backgammon Magazine, September 1981](https://bkgm.com/articles/Davis/UltimateBackgammonContest/) の問いです。最短手数は何手ですか。

> Determine, from the opening set-up, the fewest number of legal moves necessary for Black to backgammon White in the Ultimate fashion (fifteen checkers on the bar). You must count all of your selected throws and moves for both players. The opening throw may not be doubles.

## 答え

最短は22手番です。

## 方法

黒の必要な着手を高い地点への12回とその他の32回に分けて下界を示し、公表済みの棋譜を再生します。 詳細は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。

```sh
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

出典の定義から独立に書かれた検算器も一致しました。実行記録は [results/](results/) にあります。別々の 2 つの外部の査読が証明の穴を見つけませんでした。そのうち 1 つは先行結果も調べ、同じ結果を見つけませんでした。

## 限界

最初の振りはゾロ目ではなく、白と黒の両方の手番を数えます。 人による査読は受けていません。
