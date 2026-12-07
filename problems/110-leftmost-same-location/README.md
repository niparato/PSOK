# 同じ候補地を許す 2 施設の Leftmost は比 3 以下か

## 問い

Kanellopoulos、Voudouris、Zhang の論文「Truthful two-facility location with candidate locations」は、*Theoretical Computer Science* 1024 (2025), 114913 に掲載されました。[掲載論文の PDF](https://repository.essex.ac.uk/39422/1/1-s2.0-S0304397524005309-main.pdf)、[DOI](https://doi.org/10.1016/j.tcs.2024.114913)、会議版 SAGT 2023、[arXiv:2305.07525v4](https://arxiv.org/abs/2305.07525v4) を参照してください。今回の直接の対象は掲載版の第 5.2 節、20 頁の定理 5.5 です。arXiv:2305.07525v4 にも同じ定理と証明があります。SAGT 2023 は同名論文の前身として参照しますが、公開受理稿には今回の第 5.5 定理はありません。これは論文が未解決として挙げた問いではなく、掲載済み定理の検討です。

各人の直線上の位置が私的情報で、どの施設を利用するかという承認は公開情報です。施設は有限集合の候補地から選んで配置します。個人費用は利用する施設までの距離の合計です。第 2 節は最大費用を「The max cost of a solution w is the maximum individual cost over all agents」と定義し、候補地について「In addition, for any agent i we denote by t(i) and s(i) the closest and the second closest, respectively, candidate location to i」と書いています。第 5 節は「In this last section we explore the simpler model in which the two facilities can be placed at the same candidate location; this can be thought of as the set C of candidate locations being a multiset that includes every distinct element twice」としています。

第 5.2 節で、$N_j$ を施設 $j$ の利用者集合とし、$N_j$ が空でないとき、$l_j$ をその最も左の人とします。Leftmost は施設 $j$ を $t(l_j)$ に置きます。誰も利用しない施設がある場合は、その施設を任意の固定候補地に置くものとします。その位置はどの人の費用にも影響しません。以下で「最近傍の同点がない」とは、異なる座標の候補地の間で最近傍が一意であることを意味します。同じ座標にある候補地の複製は区別しません。定理の直前の記述は次のとおりです。

> For general instances, it is not hard to obtain a tight upper bound of 3. The lower bound follows again by the fact that with singleton preferences the problem is equivalent to two independent single-facility location problems, while the upper bounds follows by the variant of the Leftmost mechanism that places F_j at the leftmost agent l_j in N_j.

定理 5.5 の原文は次のとおりです。

> For general instances, the approximation ratio of Leftmost is at most 3.

証明は「Let i be the agent that determines the max cost of the mechanism. By the triangle inequality and the definition of t(.), we have」として、出力 $w$ と最適配置 $o$ について次を使っています。

$$
MC(w)=\sum_{j:i\in N_j}d(i,w_j)
\le\sum_{j:i\in N_j}(d(i,o_j)+d(l_j,o_j)+d(l_j,w_j))
\le\sum_{j:i\in N_j}(d(i,o_j)+2d(l_j,o_j))\le3MC(o).
$$

一般入力でこの比は本当に 3 以下でしょうか。

## 答え

**いいえ。** 3 人の例で比は $16/5$、別の例で $31/7$ になります。どちらも配置を決める最近傍候補地に同距離の選択肢はありません。例えば候補地を $\{0,6\}$ とし、$5/2$ に施設 1 のみを利用する人と施設 2 のみを利用する人、$31/4$ に両方を利用する人を置きます。Leftmost は $(0,0)$ を選び最大費用は $31/2$ です。最適配置 $(6,6)$ の最大費用は $7/2$ なので比は $31/7$ です。

上の証明の最後の不等式では、$l_1$ と $l_2$ が別人でも両者の距離の和を一人の費用のように扱っています。この和は最適配置の最大費用以下とは限りません。

定理 5.5 の Leftmost に関する主張は誤りですが、この模型に対する論文の表の最良比 3 は別の仕組みで維持できます。Leftmost の正しい上界は **5** です。同距離のない 3 人の入力列で比は 5 に近づきます。同距離なら左を選ぶ規則では比がちょうど 5 の例もあります。2 人の場合は比が 3 を超えません。証明と両方の具体例は [SOLUTION.md](SOLUTION.md) にあります。

## 方法

最適配置の最大費用を $M$ とします。三角不等式と最近傍の定義で、出力の最大費用はその人の最適配置での費用と、各施設の左端利用者から最適施設までの距離の 2 倍の和以下です。各距離はそれぞれ $M$ 以下で、施設は高々 2 個なので上界は $5M$ になります。2 人のときは、最大費用の人が 1 施設だけを利用するか、両施設の左端利用者が同一か、最大費用の人自身が少なくとも一方の左端利用者です。それぞれ $3M$ 以下になります。

候補地 $\{0,4\}$、施設 1 のみを利用する人を $2-\varepsilon$、施設 2 のみを利用する人を $2-2\varepsilon$、両施設の利用者を 5 に置くと、十分小さい正の $\varepsilon$ に対し比は $10/(2+2\varepsilon)$ です。$\varepsilon$ を 0 に近づけると 5 に近づきます。$\varepsilon=0$ では同距離を左に決める場合に 5 です。

## 再現のしかた

このフォルダで次を実行します。どちらも標準ライブラリだけを使い、後者は数分かかります。

```text
py -3.12 verify.py --params params.json --artifacts target
py -3.12 leftmost_check.py
```

前者は付属の証明データと有限範囲を検証し、後者は別の格子上の入力と手計算の 2 例を分数で検算します。[実行結果](results/) と [英文論文](paper/main.pdf) も参照できます。

## 確かめ

独立した検証器が付属の反例データを受理した結果を results/verify.txt に記録しています。この検証器は指定した有限範囲について完全な存在判定を行い、反例を発見した時点で終了します。別実装による全列挙では、2 人の 1/4 格子で最大比 $31/11$、3 人の 1/2 格子で最大比 $13/3$ を得ました。後者では、コードが列挙した入力のうち 1852 件が比 3 を超えました。この件数は同位置の人の交換や反射などによる同型を除去した個数ではありません。本文の 2 例は手計算でも確かめました。格子上の検査と一般の場合の証明は区別しています。

## 限界

論文の下界 3 はそのままです。この反例は施設ごとの左端利用者を使う Leftmost の近似比が 3 以下であるという定理 5.5 を反証します。一方、この模型の最大費用について、決定的・耐戦略的な仕組み全体の最良近似比が 3 であるという結論は、別の仕組みで維持できます。両施設を利用する人がいる場合は、固定した公開順序でその一人を選び、その人の最近傍候補地に両施設を置きます。いない場合は、施設ごとに固定した公開順序で利用者を一人選び、その人の最近傍候補地に置きます。同点の解消規則も固定すれば、この仕組みは耐戦略的で近似比 3 以下です。証明は SOLUTION.md に記載しています。したがって、表 2 の最良近似比 3 という数値までを反証するものではありません。比 5 は Leftmost 自体の正確な最悪近似比です。異なる候補地に施設を置く模型の結果や社会費用の結果については、本稿の反例から結論を出しません。arXiv v4 の Mechanism 6 にある記法の不一致や、Stronger-Majority-Median に関する別の問題も、本稿の反証対象には含めません。2026 年 12 月 7 日に、刊行版、arXiv の版履歴、SAGT 2023 の公開受理稿、著者の後続研究、関連論文および公開の質疑応答を調べた範囲では、この第 5.5 定理への反例、同じ反例、またはこの Leftmost の正確な上限値 5 を示す先行指摘は見つかりませんでした。Lotfi–Voudouris（ORL 2024）と arXiv:2610.18006v1 には関連する別の社会費用の主張の訂正がありますが、今回の同地点模型の Leftmost に関する訂正ではありません。この結果は人による査読を受けていません。
