# 小さい強連結成分での固定優先順位政策反復

## 問い

Bruno Loff, Mateusz Skomra, Smoothed Analysis of Policy Iteration and Value Iteration for Deterministic Discounted and Mean-Payoff Games Played on Any Graph（arXiv:2610.22149v1）、第9節、今後の課題1の原文です。

> 1. As in [LS24], our policy-iteration rule is not one of the standard rules (Howard, lexicographic, RandomFacet, etc). Therefore, we can raise the same questions about policy iteration: do these standard rules also have polynomial smoothed complexity on deterministic two-player games? How about other “combinatorial” algorithms? For value iteration, one can ask if the different versions of value iteration discussed in [CCO25] have smoothed polynomial complexity.

## 答え

これは部分結果です。行き止まりのない $n$ 頂点 $m$ 辺の決定論的な二人零和割引ゲームで、報酬を独立に $r_e\sim N(\bar r_e,\rho^2)$（$|\bar r_e|\le1$、$\rho>0$）とします。摂動前に辺の全順序と初期 Max 方策を固定し、毎回全状態で厳密な Min 最適応答を計算して、最初の厳密改善辺を一つ切り替えます。$d_i$ を頂点 $i$ の全出次数とすると、$P=\max_C\prod_{i\in C}d_i$ は、出口も含めた各強連結成分の局所方策対数の最大値です。$H=nP$、$B=2H+8nH(1/\rho+m)$ とすると、外側切替数は $\mathbb ET\le nP+mP^2B$ を満たします。局所列挙による厳密評価を許せば、$P$ が多項式で抑えられる場合の期待算術計算量も $n,m,1/\rho$ の多項式です。これは $0\le\gamma<1$ に一様な実数算術の保証で、ビット計算量の保証ではありません。

## 方法

成分外への出口の値に対する各辺の改善符号が変わる回数を数えます。符号表が変わらない間は同じ局所方策を再訪せず、Gaussian 密度で符号変化の期待数を抑えます。 詳しい条件と証明は [SOLUTION.md](SOLUTION.md) に記載しました。

## 再現のしかた

このフォルダで次を実行します。

```text
py -3.12 check.py
```

## 確かめ

同梱の検査を再実行し、3,120 本の外側反復列、2,406 回の切替、2,054 件の符号表変化、34,272 件の条件付き交差テスト、2,812 件の例外ステップ、204 件の内側評価の検査が完了しました。[実行記録](results/check.txt) を参照してください。1・2頂点の行き止まりのない全単純有向グラフ、全 $\{-1,1\}$ 報酬・所有者割当、全初期 Max 方策を二つの走査順で調べ、指定した5頂点例も調べます。全優先順位の列挙や Gaussian 期待値の実験推定ではありません。交差積分は一様テスト変数で厳密に計算し、Gaussian への適用は証明の密度・一次モーメント評価によります。

別に作成した独立検算器 [check/](check/) は `check.py` とコードを共有していません。自己ループを許す行き止まりのない3頂点単純有向グラフ全343個に二つの有理数報酬配置を与え、全所有者割当・全初期 Max 方策、3種類の割引率（0を含みます）、辺数4以下では全優先順位、それ以外では固定シードの3順序を検査します。固定シードの4〜6頂点グラフ36例も含め、355,851 本の反復列、359,762 回の切替、242,168 件の成分ブロック検査、22,564 個の局所方策対表、55,408 件の条件付きテストを検査しました。厳密な有理数演算で全状態の最小化応答、単調性・停止・最終最適性、下流への射影と報酬変更に対する境界列の不変性、中心・区間・しきい値変動の決定論的上界を調べます。Gaussian 期待値の実験推定は行いません。問題フォルダで `py -3.12 check/independent_check.py` を実行してください。[results/independent_check.txt](results/independent_check.txt) に実行記録があります。

## 関連研究との比較

原論文の定理7.12は直接 Howard 反復、定理7.13は直接 Dantzig 反復の固定割引率での上界で、いずれも $1/(1-\gamma)$ に依存します。定理7.14は増加割引率法の条件数による評価で、定理8.13の方策反復部分はその Gaussian 高確率評価です。後二者を直接反復の保証とは解釈しません。

Qiao–Yao（arXiv:2611.22977v1、定理6.4）は、厳密な全状態最適応答を使う任意の単一 Max 状態の厳密改善列に最悪時上界を与えます。成分内の Max 局所方策数と成分 DAG の高さなどに依存し、高さに対して指数的になりえます。本結果は両プレイヤーの局所方策対数を使う Gaussian 期待値上界で、高さには依存しません。

Asadi–Chatterjee–Luo（arXiv:2610.14150v1、定理16）は、一般グラフ上の restarting policy iteration（RePI）に期待平滑化多項式時間を与えます。割引率のしきい値列、再開始、最適性判定、fallback を使う方式であり、固定目標割引率で直接走らせる Bland の反復列とは別です。期待時間保証そのものが初めてとは主張しません。Disser–Mosis の *A unified worst case for classical simplex and policy iteration pivot rules* と Disser らの *Lower bounds for ranking-based pivot rules* は最悪時下界を扱い、本結果の仮定の下での Gaussian 期待値上界を与えるものではありません。詳細な比較は [SOLUTION.md](SOLUTION.md) にあります。

## 限界

これは Bland 型の固定優先順位規則です。原論文が挙げた Blackwell 最適性に関する Laurent 展開型の辞書式規則とは別です。一般グラフでは $P$ が指数的になりえます。その規則、Howard、RandomFacet、平均報酬、value iteration の諸変種については解決していません。内側も固定優先順位で毎回同じ所定方策から開始する実装には合計切替数の高確率多項式上界を示しますが、その実装の期待計算量上界は主張しません。このグラフ族自体は摂動なしでも下流からの局所列挙で解けます。本結果の対象は指定された大域的直接反復の長さです。人による査読は受けていません。
