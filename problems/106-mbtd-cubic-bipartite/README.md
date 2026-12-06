# 3 正則二部グラフの Maker–Breaker 全支配ゲーム

## 問い

Forcan と Mikalački の論文「Maker-Breaker total domination game on cubic graphs」（DMTCS 24:1 (2022) #20、[arXiv:2010.03448v4](https://arxiv.org/abs/2010.03448)、第 1 節）は次の定理を述べています。これは未解決問題ではなく、刊行された定理です。

> Finally, we are interested in MBTD games on cubic bipartite graphs and the union of bipartite graphs and prove the following.
>
> Theorem 1.6 A cubic bipartite graph is D.

ゲームでは Dominator と Staller が未取得の頂点を交互に一つ取ります。Dominator が全頂点の開近傍と交わる集合を取れば Dominator の勝ちです。Staller がある頂点の開近傍をすべて取れば Staller の勝ちです。Dominator 先手を D-game、Staller 先手を S-game と呼びます。両方で Dominator が勝つグラフを D、両方で Staller が勝つものを S、先手が勝つものを N と呼びます。

第 2 節（刊行版・v4 の p.23）にある定理 1.6 の証明は、各 $u_i$ が $v_i,v_{i+1},v_{i+2}$ と隣接する巡回型のグラフだけを扱っています。刊行版では $v_{i+i}$ と印字されていますが、後続の議論に従って $v_{i+1}$ の誤植と読んでいます。添字は二部集合の大きさを法とします。一般の 3 正則二部グラフをこの族に限定できる根拠は示されていません。

## 答え

Heawood グラフが D でないことは、先行研究の Gledel・Henning・Iršič・Klavžar（[arXiv:1902.00204v1](https://arxiv.org/abs/1902.00204v1)、定理 3.1）からすでに従います。tdom を、頂点集合を全支配集合に分けられる最大の個数とします。同論文の定理 3.1 は tdom が 1 なら S-game で Staller が勝つと述べ、Heawood グラフの tdom が 1 であることも述べています。今回の他の反例はすべて tdom が 2 以上なので、この先行定理の対象外です。

**定理 1.6 は誤りです。** 連結な 3 正則二部グラフの頂点数ごとの D、N、S の個数は次のとおりです。同型なものは一つに数えます。

| 頂点数 | D | N | S | D でない数 |
|---:|---:|---:|---:|---:|
| 6 | 1 | 0 | 0 | 0 |
| 8 | 1 | 0 | 0 | 0 |
| 10 | 2 | 0 | 0 | 0 |
| 12 | 5 | 0 | 0 | 0 |
| 14 | 5 | 1 | 7 | 8 / 13 |
| 16 | 21 | 3 | 14 | 17 / 38 |
| 18 | 29 | 16 | 104 | 120 / 149 |
| 20 | 108 | 110 | 485 | 595 / 703 |

Heawood グラフは S で、Staller が先手でも後手でも勝ちます。また、この範囲で tdom が 1 のグラフは Heawood グラフだけです。証明が扱った巡回型は、二部集合の大きさが 3 から 10 のすべてで D でした。今回の反例はこの族の外にあり、一般の 3 正則二部グラフについて述べた定理 1.6 への反例です。

### 別の結果：定理 1.7

同じ論文の定理 1.7 は、連結な 3 正則グラフが $k\ge3$ 個の爪（$K_{1,3}$）からなる claw-factor を持つとき S だと述べています。これも記述どおりには誤りです。16 頂点の連結な 3 正則二部グラフ 38 個のうち 23 個が claw-factor を持ち、その内訳は D が 13、N が 2、S が 8 です。この 23 個について、定理 1.6 は D、定理 1.7 は S と述べることになり、2 つの定理は両立しません。ただし、定理 1.7 の反例は 15 個（D が 13、N が 2）、定理 1.6 の反例は 10 個（N が 2、S が 8）で、両方の反例になるのは N の 2 個です。ここでの S は Staller が先手でも後手でも勝つクラスで、S-game だけの勝ちではありません。定理 1.7 の証明は第 2 節（pp.24–25）にあります。$k\ge4$ の証明は、続いて並ぶ 3 個の爪の対応する葉 x、y、z が辺で結ばれていると仮定していますが、これは claw-factor 一般の性質ではありません。

claw-factor は全頂点を覆う $k$ 個の頂点素な爪からなる部分グラフで、頂点数は $4k$ です。3 正則グラフが claw-factor を持つことは、いくつかの頂点の閉近傍が頂点集合を分割すること（完全符号）と同値で、分割した各部分では中心から出る 3 辺を爪とします。一般の 3 正則グラフでは葉どうしが隣り合うことがあり、閉近傍の誘導部分グラフは爪とは限りません。二部グラフでは葉どうしの辺はありません。また、両側の中心の数を $a,b$ とすると、両側の頂点数は $a+3b,3a+b$ です。3 正則の二部グラフでは両側の頂点数が等しいので $a=b$、$k=2a$ で、頂点数は $8a$ です。したがって、6〜20 頂点で $k\ge3$ が可能なのは 16 頂点だけです。[中心の一覧](results/claw_factor_check.txt) を参照してください。

### 八角柱の既知の性質との比較

一覧の `O????B_sDOI_I_DO@W?M?` は八角柱 $C_8\square K_2$ です。Gledel ほかの [arXiv:1902.00204v1](https://arxiv.org/abs/1902.00204v1)、定理 4.3 は $P_{2a}\square C_m$ が $a\ge1,m\ge3$ で D と述べています。$a=1,m=8$ がこの例です。これは Heawood の定理とは別の先行結果です。2019 年 9 月 4 日の改訂稿でも定理 4.3 ですが、刊行版の番号は未確認です。対象論文自身も、角柱 $GP(n,1)$（$C_n\square K_2$ と同型）が D であることを Gledel ほかの結果として紹介し、Claim 2.8 で短い証明を与えています。この八角柱は claw-factor を持つので、定理 1.7 は同じ論文の Claim 2.8 とも両立しません。

効率的支配集合（閉近傍分割、完全符号）の先行研究として、M. Knor・P. Potočnik, *Efficient domination in cubic vertex-transitive graphs*, European Journal of Combinatorics 33 (2012), 1755–1764, [doi:10.1016/j.ejc.2012.04.007](https://doi.org/10.1016/j.ejc.2012.04.007), Lemma 2.1 も挙げます。この補題の全文は確かめていないので、必要な性質はここで直接示します。角柱 $C_m\square K_2$ の 2 つの段の頂点を $u_i,v_i$（添字は $m$ を法とする）とすると、$m=4r$ のとき中心 $u_{4j},v_{4j+2}$（$0\le j<r$）の閉近傍が頂点集合を分割します。$u$ の段では $u_{4j}$ が $u_{4j-1},u_{4j},u_{4j+1}$ を、$v_{4j+2}$ が真向かいの $u_{4j+2}$ を覆い、$v$ の段も同じように重なりなく覆われるためです。したがって $C_{4r}\square K_2$（$r\ge2$）は $k=2r\ge4$ の claw-factor を持ち、Gledel ほかの定理 4.3 から D です。この無限個の反例は既知の角柱の結果から従うので、今回の新しい結果には数えません。

一覧の八角柱では中心は $\{0,7,11,12\}$ です。閉近傍の分割と、4-cycle の対頂点を組にした Dominator の応答の戦略を [SOLUTION.md](SOLUTION.md) に示しています。これで、探索に頼らずに定理 1.7 の反例を手で確かめられます。

定理の誤りを名指しした訂正も、この 912 個の有限分類も、今回の検索では先に公表されたものが見つかっていません。一方、八角柱が D で claw-factor を持つことは既知です。残る定理 1.7 の反例 14 個（D が 12、N が 2）と、Heawood 以外の定理 1.6 の反例は、ここでの計算で確かめました。ただし、これらのグラフの性質がすべて新しいとは主張しません。

## 方法

nauty による連結 3 正則二部グラフの列挙を別の生成法と標準形で照合しました。各グラフでは双方の手番から合法手を再帰的に調べます。Dominator の手番で、Staller があと 1 頂点で取り切れる近傍があれば、Dominator はその頂点を取るしかありません。この枝刈りと全探索が正しい理由は [SOLUTION.md](SOLUTION.md) にあります。

頂点集合を 2 つの全支配集合に分けられるかも、すべての分け方を調べて判定します。出力 D1・D2・N1・N2・S1・S2 の数字は $\min(\mathrm{tdom},2)$ です。2 は tdom が 2 以上という意味で、ちょうど 2 という意味ではありません。例えば $K_{3,3}$ の tdom は 3 ですが、出力は D2 です。

Galliot・Gravier・Sivignon（[arXiv:2209.12819v4](https://arxiv.org/abs/2209.12819v4)）は、このゲームに使える一般的な多項式時間判定法を先に示しています。ここでは新しい一般判定法ではなく、具体的な反証と有限範囲の分類を示します。

## 再現のしかた

このフォルダで実行します。C++17 コンパイラと Python 3.12 が必要です。

```text
py -3.12 verifier/build.py
py -3.12 verifier/verify.py --params harness_out/params.json --artifacts harness_out/artifacts/claim
py -3.12 tools/params_identity.py
py -3.12 tools/claw_factor_check.py
```

最後のコマンドには NetworkX が必要です。Linux では Python 3.12、NetworkX、nauty の `geng`, `genbg`, `labelg` を用意し、次も実行できます。

```text
python3 tools/list_check.py tools/geng_6_20.json
python3 tools/circulant_check.py tools/geng_6_20.json harness_out/artifacts/claim/result.json
python3 tools/mbtd_classify.py 6 8 10 12 14 16 > results/mbtd_classify.txt
python3 tools/mbtd_split_check.py < results/mbtd_classify.txt
```

## 確かめ

論文の定義から独立に書いた検算器で、912 個すべての勝敗と tdom の判定を確かめました。[検算記録](results/verify.txt)・[列挙の照合](results/list_check.txt)・[入力と勝敗文字列の一致](results/params_identity.txt) を参照してください。最後の検査では、実行記録の `target.claim.value` と検算済みの artifact の `value` が同じ文字列であることも確かめます。claw-factor と巡回族の検査はその artifact を直接読んでいます。

2 回目の外部レビューでは、23 個の claw-factor の例と、別に作った 14 頂点の例が独立に計算し直されました。912 個全体のハッシュや 18・20 頂点の全勝敗は計算し直されていません。全分類の評価は検算器と生成・実行の記録に基づいています。このレビューが挙げた先行研究との関係、検証記録の接続、原典の場所、凡例などの修正点を反映しました。先行公表の検索はすべての書評や学位論文を網羅したものではありません。

3 回目の外部レビューは穴を見つけませんでした。このレビューは 23 個の claw-factor の例の勝敗（D が 13、N が 2、S が 8）を枝刈りのない別のミニマックスで計算し直し、Heawood グラフが S で tdom が 1 であることと、$r\le100$ の $C_{4r}\square K_2$ の閉近傍分割も確かめました。912 個全体の列挙と勝敗、ハッシュ、検算器のコードは、このレビューでは確かめていません。先行研究を調べた範囲でも、訂正やこの分類の先行公表は見つかりませんでした。

## 限界

20 頂点を超える場合や一般的な分類はここでは解決していません。人による査読は受けていません。[英語の論文](paper/main.pdf)・[詳しい証明](SOLUTION.md)
