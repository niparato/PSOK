# 007 Stotting で Maker が勝てない自然なゲーム

## 問い

Carmesin と Mogge の論文「Stotting in positional games」（[arXiv:2605.29851v1](https://arxiv.org/abs/2605.29851v1)、2026 年 5 月）の第 3 節の問いです。

> Natural next questions are how the usual threshold biases compare with the corresponding stotting thresholds, and whether there are natural Maker-winning games, beyond artificial counterexamples, in which Maker cannot win with stotting.

ふつうの Maker–Breaker ゲームでは、2 手で 1 回の各回で Breaker が先に打ちます。Stotting では、Breaker が各回の前に、その回にどちらが先に打つかを決めます。Stotting の Maker が勝てば、Breaker が毎回先手を選ぶ場合にも勝てるので、ふつうの Maker も勝ちます。Proposition 1.1 によれば、通常の Waiter–Client の Waiter も勝ちます。Stotting の Waiter は互いに素な全域集合を 2 つ持つ任意のマトロイドで、Lehman の連結ゲームに勝ちます（Proposition 2.2）。

## 答え

自然な分離例はあります。threshold bias の比較はここでは扱いません。Lehman の連結ゲーム（Maker は全域木を取れば勝ち）を、辺集合が 2 本の辺素な全域木に分割できる 4 頂点以上のグラフで遊ぶと、ふつうのゲームでは Maker が勝ちますが、Stotting では Breaker が必ず勝ちます。このようなグラフを、ここでは tight なグラフと呼びます（n 頂点で辺がちょうど 2(n − 1) 本、互いに辺を共有しない 2 本の全域木の和）。

Proposition 2.2 の Stotting の Waiter の勝ちに対して、Stotting の Maker では同じことが成り立ちません。

### 定理

n ≥ 4 の tight なグラフ（多重辺があってもかまいません）の連結ゲームは、Stotting では Breaker の勝ちです。ふつうのゲームでは Maker の勝ちです（Lehman）。

### 証明

辺は全部で 2(n − 1) 本で、各回に 1 本ずつ取るので、Maker は最後に n − 1 本の辺を持ちます。Maker が勝つには、その n − 1 本が全域木でなければなりません。

まだ取られていない辺のうち、両端が Maker の森の同じ成分にあるものを罠と呼びます。最終回の先後を決める前に未取得の罠があれば Breaker の勝ちです。Breaker はその罠を取らずに残し、最後の回だけ自分が先に打って、残ったもう 1 本の辺を取ります。Maker は最後の 1 本として罠を取るしかなく、Maker の辺は閉路を含むので全域木になりません（Maker が途中で自分から罠を取っても同じです）。

Breaker は第 1 回から第 n − 3 回まで毎回 Maker を先に打たせ、罠があれば特定の 1 本を温存します。罠がなければ終盤までは任意の辺を取ります。Maker が閉路を作った場合はすでに Breaker の勝ちが決まっています。第 n − 3 回の Maker の手の直後、Maker の森の成分は 3 つで、まだ取られていない辺は 5 本です。罠がなければ、5 本の辺は 3 つの成分の間をつなぎ、3 組の間の本数の分かれ方は次の 5 通りのどれかです。

| 分かれ方 | Breaker の勝ち方 |
|---|---|
| (5, 0, 0) | 辺のない成分があり、Maker はそれを残りとつなげません |
| (4, 1, 0) | Breaker はその回の手で、1 本しかない組の辺を取り、その成分を孤立させます |
| (3, 2, 0) | Breaker は 3 本の組の 1 本を取り、(2, 2, 0) にします |
| (2, 2, 1) | Breaker は 1 本だけの組の辺を取り、(2, 2, 0) にします |
| (3, 1, 1) | 3 本の組の向かいの成分 C は辺を 2 本だけ持ちます。Breaker はその回の手で C の辺を 1 本取り、次の回は自分が先に打って C のもう 1 本を取ります |

(2, 2, 0) では、次の回は Maker を先に打たせます。Maker が取る辺はどれも 2 本の組の片方なので、もう片方が罠になり、Breaker が勝ちます。(5, 0, 0)、(4, 1, 0)、(3, 1, 1) では成分が 1 つ孤立し、Maker は全域木を作れません。よって Breaker が勝ちます。

### K4 の手順

Breaker は第 1 回と第 2 回で Maker を先に打たせ、第 3 回は自分が先に打ちます。Maker が ab を取ると、Breaker は cd を取ります。Maker の 2 本目は ab と cd の両方に 1 つずつ端を持つ辺で、どれも同じ形なので ac の場合で十分です。Breaker は ad を取り、第 3 回は先に bd を取ります。Maker は最後の辺 bc を取るしかなく、Maker の辺 ab、ac、bc は三角形になり、d に届きません。

## 計算で確かめたこと

全探索の結果です（ふつう = 各回で Breaker が先）。

| ゲーム | ふつう | Stotting |
|---|---|---|
| Lehman の連結ゲーム、K4 | Maker | Breaker |
| 連結ゲーム、車輪 W4、W5、W6 | Maker | Breaker |
| 連結ゲーム、K5 から互いに離れた 2 辺を除いたもの、K5 から長さ 2 の道を除いたもの、K3,4 | Maker | Breaker |
| 連結ゲーム、ランダムな tight なグラフの 48 標本（5〜8 頂点） | Maker | 48 標本すべて Breaker |
| 連結ゲーム、ランダムな tight なグラフに 1 辺足したもの、6〜8 頂点の 36 個 | Maker | 34 個で Breaker、2 個で Maker |
| 連結ゲーム、K5 − e、K5、K6、正八面体 | Maker | Maker |
| 三角形ゲーム、K5 | Maker | Breaker |
| 三角形ゲーム、K6、K7 | Maker | Maker |
| 3×4 の盤の 3 目並べ | Maker | Breaker |
| C4 ゲーム（K6、K7）、完全マッチングのゲーム（K6）、4×4 の盤の 3 目並べ | Maker | Maker |
| ハミルトン閉路のゲーム（K5〜K7）、C4 ゲーム（K5）、完全マッチングのゲーム（K4）、3×3 の 3 目並べ、4×4 の 4 目並べ | Breaker | Breaker |

上の名前付きの tight な単純グラフとランダムな 48 標本では、Breaker は「毎回 Maker に先に打たせ、最後の回だけ自分が先に打つ」という決まった順番でも勝てました（[標本の検算](results/check_lastswitch.txt)）。標本には重複があります。この固定順序は一般の多重グラフでは勝利を保証しません（[証明と反例](SOLUTION.md)）。

- [src/main.rs](src/main.rs) は (Maker の辺, Breaker の辺, 回の中の位置) の上の結果を覚える minimax です。順番の決め方として classic、stotting、makerfirst、lastswitch（上の決まった順番）を選べます。
- 別に書いた [check.py](check.py)（素朴な Python の minimax）でも、K4 の連結ゲームと K5 の三角形ゲームはふつうでは Maker、Stotting では Breaker の勝ちで、K5 の連結ゲームと K6 の三角形ゲームはどちらでも Maker の勝ちです（[results/run_check.txt](results/run_check.txt)）。
- [random_tight.py](random_tight.py) は、互いに辺を共有しない 2 つのランダムな全域木（Prüfer 列から作ります）の和として tight なグラフを作ります（[results/run_random_tight.txt](results/run_random_tight.txt)）。

## 再現

```bash
cargo build --release
sh natural.sh
sh connectivity.sh
python3 random_tight.py target/release/stott 5 8 12 1
python3 check.py
```

natural.sh の K7 のハミルトン閉路のゲーム（makerfirst）は 3 分ほどかかります。
