# 一般化バックギャモンの必勝判定の計算量

## 問い

R. Teal Witter, *Backgammon is Hard*, arXiv:2106.16172v2（2021年）、第6節の番号のない問いです。

> Interestingly, it is not clear that the problems we consider are in EXPTIME because backgammon games can theoretically continue indefinitely. One natural follow up question to our work is what complexity class contains these backgammon problems.

## 答え

部分結果です。盤面を明示した符号化で、相手の戦略と出目が未知の必勝判定 USUR は EXPTIME に属します。多項式ビットの有限制御器を使う既知戦略・既知出目の KSKR は PSPACE 完全です。一方、既知データを計算可能な手続きで与える場合は、固定盤面でも停止問題の困難さが現れます。原論文は入力表現を一意に定めておらず、すべての表現に共通する分類は未解決です。

## 方法

有限状態の盤面を列挙し、各出目と各合法手に対する強制到達集合を反復して求めます。既知データを持つ場合は制御器の状態も盤面に含める方法です。別の表現では出目列に停止判定を符号化します。

## 再現のしかた

```text
py -3.12 check.py
```

`py -3.12 check.py` は数秒ですべての検査に通りました（記録は `results/check.txt` にあります）。一般の計算量上界は有限例の列挙ではなく証明によります。

## 確かめ

外部レビューは指定された符号化と必勝の定義のもとで、結論を崩す穴を見つけませんでした。先行結果を調べ、同じ入力表現別の分類は確認できなかったと報告しています。原論文の困難性が今回の必勝言語にそのまま引き継がれるとは認定していません。

## 限界

原論文の未指定の符号化すべてに対する分類や、確率1での勝利は扱っていません。人による査読はまだ受けていません。証明は `SOLUTION.md` にあります。
