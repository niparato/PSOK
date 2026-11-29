# 008 スヌーカー支配ゲームの予想 24 と問題 29

## 問い

Fiscus、Hurlbert、Myzelev、Pence の論文「A New Dominating Set Game on Graphs」（[arXiv:2504.03448v2](https://arxiv.org/abs/2504.03448v2)、2025 年 10 月）のゲームです。2 人が交互に、まだ選ばれていない頂点を 1 つ選びます（すでに支配された頂点も選べます）。選んだ頂点の集合を支配集合にした人が勝ちです。先手が勝つグラフを N、後手が勝つグラフを P と書きます。第 5 節の次の問いを扱います。

- 予想 24: k, m > 1 で km が偶数なら、D(P_k □ P_m) ∈ P である（論文は "The first several cases of the following conjecture are easy to verify by hand." と添えています）。
- 問題 25: 3 ≤ n_1 ≤ … ≤ n_d で、偶数の n_i がすべて 4 のとき、D(C_n1 □ … □ C_nd) の勝者を決めよ。
- 問題 29: m ≥ 6 で、Kneser グラフ K(m, 2) の勝者を決めよ。

## 答え

### 予想 24 は偽です

2×7 のはしご P2 □ P7（14 頂点）は N で、先手が勝ちます。先手の勝ち手はどちらかの端から 2 本目の横棒の 2 頂点（両端で合わせて 4 頂点）だけです。km が偶数のほかのグリッドで計算したものは、すべて P でした。P2 □ P_m（m = 2〜6 と 8〜15）、P3 □ P4、P6、P8、P10、P4 □ P4〜P7、P5 □ P6 です（30 頂点まで）。査読で指摘された 2026 年 11 月 26 日付の公開記録にも同じ反例と勝ち初手があり、初出は主張しません。

### 問題 29: m ≥ 6 ならいつも先手の勝ちです

先手は {1, 2} を取ります。

- 後手が {1, 2} と交わらない組、たとえば {3, 4} を取ったら、先手は {5, 6} を取ります。互いに交わらない 3 つの組は K(m, 2) を支配します。どの組も 3 つのうち少なくとも 1 つと交わらないためです。
- 後手が {1, 2} と交わる組、たとえば {1, 3} を取ったら、先手は {2, 3} を取ります。この 3 組は台集合上の三角形の辺で、盤上では独立集合です。選択済みの組は自分自身に支配され、それ以外の組は 1、2、3 の要素を高々 1 個しか含まないので少なくとも 1 組と交わりません。

2 手目の直後には、順に {1,3}、{2,3} が未支配です。よって先手が 3 手目で勝ちます。これは Brešar・Dorbec・Klavžar・Košmrlj「How long can one bluff in the domination game?」(2017) Theorem 4.3 の戦略の適用です。m = 5 では最初の場合に 3 つ目の組が取れず、論文の Theorem 22（Petersen グラフは P）と合います。解き手でも m = 6〜11 で N になりました（[results/run_kneser.txt](results/run_kneser.txt)）。

### 問題 25 の小さい場合

C3□C4、C4□C4、C4□C5、C4□C7 は P で、C3□C3、C3□C5、C3□C7、C5□C5、C3□C9、C3□C3□C3 は N でした。計算したどの場合も、因子に C4 があるときだけ P です。これは 10 例の観察で、問題 25 の一般解ではありません（[results/run_open.txt](results/run_open.txt)）。

## 確かめたこと

- [src/main.rs](src/main.rs) は選んだ頂点の集合の上の全探索で、集合ごとに 2 ビットで結果を覚えます（30 頂点まで）。Kneser グラフでは結果をハッシュ表に覚える探索（`sparse` を付けて実行）を使います。
- controls.sh の出力を既知の定理に対する 33 入力例で照合しました（スクリプト自身は期待値と比較しません）。P_n（n = 2〜16、Theorem 9）、C_n（n = 3〜12、Theorem 8）、3×3、3×5、5×5、3×7 のグリッド（Theorem 20）、Petersen グラフ（Theorem 22）、C6□C3、C6□C4、C8□C3（Theorem 21）です（[results/run_controls.txt](results/run_controls.txt)）。
- コードを共有しない [check.py](check.py)（frozenset の上の結果を覚える探索）でも、P2□P5、P2□P6、P2□P8、P3□P4 は P で、P2□P7 は N です。初期局面の判定は両実装で一致します。全 14 初手を個別に調べて勝ち初手を 4 頂点と特定したのは check.py です（[results/run_check.txt](results/run_check.txt)）。

定義、証明と探索の範囲は [SOLUTION.md](SOLUTION.md) にまとめています。

## 再現

```bash
cargo build --release
sh controls.sh
sh open_cases.sh
target/release/snooker sparse kneser:6:2 kneser:7:2 kneser:8:2 kneser:9:2 kneser:10:2 kneser:11:2
target/release/snooker grid:2:14 grid:2:15 grid:3:10
python3 check.py
```

open_cases.sh の 5×6 のグリッドと、最後から 2 行目の 3×10 のグリッドは、それぞれ 1 分ほどかかります。30 頂点の盤では 256 MB ほどのメモリを使います。
