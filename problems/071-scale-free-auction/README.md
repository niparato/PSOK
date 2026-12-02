# 正則な分布の 2 人の入札者に対して、スケール不変なオークションはどこまで収益を保証できるか

## 問い

論文「Robust Scale-Free Auctions」（arXiv:2608.02479v2）の第 8 節（結び、p. 30）は、次のように述べています。

> The most immediate open problem is to determine the exact unrestricted value for two regular bidders and, if it is attained, characterize an optimal mechanism. Appendix H constructs a candidate saddle point and proves from its distribution component that $\rho^\star_{2,\mathrm{reg}}\leq\rho_\star=0.532136\ldots$. We conjecture that this upper bound is tight and attained by the candidate mechanism.

2 人の入札者の価値が、同じ正則な分布から独立に出るとします。問いは、分布を知らずに、入札の値を共通に何倍しても割り当ては変わらず支払いだけが同じ倍率で変わる（スケール不変な）仕組みで、分布を知っているときの最適な収益の何割を、どの分布に対しても保証できるかです。論文は上界 $0.532136\ldots$ を示し、これが正確な値だと予想しています。論文の下界は $0.524829\ldots$ です。

## 答え

部分的な結果です。第二価格のオークションとランダムに選んだ入札者を優遇するオークションのくじで、どの正則な分布に対しても最適な収益の $0.53045$ 倍以上を保証できます。論文の下界 $0.524829\ldots$ を改良します。

また、付録 H の候補の近くの箱のパラメータでは、予想への反例は独占の分位点が $(0.04,0.26)$ にあり、独占の点から $(1,0)$ まで直線になる曲線だけを調べれば足りることを示しました。正確な値と最適な仕組みは未解決です。

## 方法

収益と最適な収益の比を、分位点で表した収益の曲線の上の積分で書き、凹性を使って区間ごとに下から押さえます。区間を二分しながら、すべての区間で比が $0.53045$ 以上になることを有理数の厳密な計算で確かめます。詳しい証明は [SOLUTION.md](SOLUTION.md) を見てください。

## 再現のしかた

このフォルダで次を実行します。Python 3.12 の標準ライブラリを使います。`check.py` は同じフォルダの `indep_check.py` の曲線のクラスを読み込むので、2 つのファイルを同じフォルダに置いてください。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

実行結果は [results/](results/) にあります。

## 確かめ

論文の定義から別に書いた独立検算器 `indep_check.py` も、同じ下界を有理数の区間の計算で確かめています。外部の査読では数学の穴は見つかりませんでしたが、検算のコードが単体で動く形になっていない点と、候補の箱の扱いをはっきり書く点の直しを求められました。直した点は [REVIEW_RESPONSE.md](REVIEW_RESPONSE.md) にまとめ、直した後にもう一度査読に通して穴なしとなりました。

## 限界

正確な値（予想の $0.532136\ldots$）と最適な仕組みは決着していません。付録 H の候補の正確な根が箱に入ることは、論文から引いたもので、ここでは別に確かめていません。人による査読は受けていません。
