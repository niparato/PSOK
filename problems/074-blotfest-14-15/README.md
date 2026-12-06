# 14枚または15枚のブロットの強制

## 問い

[Timothy Chow, Blotfest puzzle, BGOnline Forums, 2009](https://bkgm.com/rgb/rgb.cgi?view+1493) の問いです。14枚または15枚のブロットを強制できますか

> Alice was playing backgammon. She was not on the bar. She rolled the dice and discovered that, no matter how she played the roll, she would end up with 13 blots. What was the position and the roll?

## 答え

どちらも強制できません。

## 方法

最後の一手の直前にあり得る局面を列挙し、合法手を逆向きにたどって調べます。 詳細は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。

```sh
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

出典の定義から独立に書かれた検算器も一致しました。 実行記録は [results/](results/) にあります。別々の 2 つの外部の査読が証明の穴を見つけませんでした。そのうち 1 つは先行結果も調べ、同じ結果を見つけませんでした。

## 限界

開始局面の到達可能性を仮定しない、より広い範囲での否定です。 人による査読は受けていません。
