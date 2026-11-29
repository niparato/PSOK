# 004 Petersen グラフの 1-degree ゲーム

## 問い

Győrffy の論文「Degree Game for Special Regular Graphs」（[arXiv:2608.11007v1](https://arxiv.org/abs/2608.11007v1)、2026 年 8 月）の定義 2（t = 1）のゲームです。Maker と Breaker がグラフのまだ取られていない辺を交互に取ります（Maker が先手）。Maker はある頂点の辺を全部取れば勝ち、Breaker はどの頂点でも辺を 1 本以上取れば勝ちです。

Observation 10 は六角格子、5 段の Möbius ladder M5、Knox の反例のハイパーグラフから作るグラフで Maker が勝つことを示し、"Furthermore, we conjecture that the same holds for the Petersen graph." と予想しています。

## 答え

予想は正しく、Petersen グラフでは Maker が勝ちます。両者が最善を尽くすと、Maker は自分の 6 本目の辺で 1 つの頂点の辺を取り切ります。

## 確かめたこと

- [degree_game.py](degree_game.py) は、辺 15 本の状態をビットマスクで持ち、結果を覚えて再利用する探索です。論文の既知の場合を再現します。K4、K3,3、Wagner グラフ M4、Q3 は Breaker の勝ち（Observation 9、Lemma 6）、M5 は Maker の勝ち（Observation 10）です。Petersen グラフは Maker の勝ちで、調べた局面は 105,074 個です（[results/run_degree_game.txt](results/run_degree_game.txt)）。
- 別に書いた [check.py](check.py) は盤をタプルで持ち、Maker の手数を返す negamax です。こちらでも Q3 は Breaker の勝ち、M5 は Maker が 5 手、Petersen グラフは Maker が 6 手で勝ちます（[results/run_check.txt](results/run_check.txt)）。

## 再現

```bash
python3 degree_game.py
python3 check.py
```
