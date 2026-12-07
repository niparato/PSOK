# α-Left-Right の耐戦略性の反例

## 問い

Kanellopoulos・Voudouris・Zhang の論文「On Discrete Truthful Heterogeneous Two-Facility Location」は、直線上の異なる 2 施設への承認を各エージェントが申告する問題を扱います。費用は実際に承認する施設までの距離の和です。位置は公開されており、各人が偽れるのは承認する施設の申告だけです。雑誌版では、各人が少なくとも一つの施設を承認し、異なる人は異なる節点を占めます。機構は最左と最右の人の間の節点区間を使い、二つの施設を異なる節点に置きます。

[SIAM Journal on Discrete Mathematics 37(2) (2023), 779–799](https://doi.org/10.1137/22M149908X) の [著者最終原稿](https://repository.essex.ac.uk/34339/1/Two_facility_location_on_a_line_path%20%283%29.pdf) 第 5.1 節、Algorithm 5.1 と Theorem 5.1 を調べます。同じ機構と主張は [IJCAI 2022, 342–348 頁](https://doi.org/10.24963/ijcai.2022/49) の Mechanism 3・Theorem 6 と [arXiv:2109.04234v1](https://arxiv.org/abs/2109.04234) の Mechanism 3・Theorem 5.1 にもあります。これは論文の未解決問題ではなく、掲載済みの定理の検討です。

Algorithm 5.1 の全文を数式表記を整えて引用します。$N_j$ は施設 $j$ を承認する人の集合です。

> **Algorithm 5.1 α-Left-Right (α-LR)**  
> Input: Instance $I$ with $n$ agents  
> Output: Feasible solution $z=(z_1,z_2)$  
> $L\leftarrow$ left part of line from node 1 to node $\alpha$  
> $N(L)\leftarrow$ agents that occupy nodes in $L$  
> $R\leftarrow$ right part of line from node $\alpha+1$ to node $m$  
> $N(R)\leftarrow$ agents that occupy nodes in $R$
>
> (Case 1): Each part includes agents that approve only one, different facility  
> if $\exists X,Y\in\{L,R\}: N_1=N(X)$ and $N_2=N(Y)$ then  
> $\quad z_1\leftarrow$ median of line defined by $N(X)$ (ties in favor of nodes farther from $\alpha$)  
> $\quad z_2\leftarrow$ median of line defined by $N(Y)$ (ties in favor of nodes farther from $\alpha$)
>
> (Case 2): One part includes agents that approve only one facility  
> else if $\exists \ell\in\{1,2\}, X\in\{L,R\}: N_\ell\subseteq N(X)$ then  
> $\quad$ if $N_\ell$ is empty then  
> $\qquad X\leftarrow L$  
> $\quad$ end if  
> $\quad z_\ell\leftarrow$ median of line defined by $N(X)$ (ties in favor of nodes farther from $\alpha$)  
> $\quad z_{3-\ell}\leftarrow\beta\in\{\alpha,\alpha+1\}\setminus X$
>
> (Case 3): Both parts include agents from $N_1$ and $N_2$  
> else  
> $\quad z_1\leftarrow\alpha$ (rightmost node of $L$)  
> $\quad z_2\leftarrow\alpha+1$ (leftmost node of $R$)  
> end if

Theorem 5.1 の主張は次の一文です。

> For any $\alpha\in\{1,\ldots,m-1\}$, mechanism $\alpha$-LR is strategyproof.

## 答え

**いいえ。** 3 節点に 1 人ずつ置き、承認する施設を順に $(1,0),(1,1),(1,0)$、$\alpha=1$ とします。正直な申告では出力 $(1,3)$、中央の人の費用は 2 です。中央の人が $(1,0)$ と申告すると出力は $(2,1)$、本来の承認に基づく費用は 1 になります。実際の型も申告も非ゼロなので、雑誌版と会議版の両方で有効です。2 節点には反例がありません。また、2 人の場合はどの節点数でも反例がないことを SOLUTION.md で証明しているので、節点の数でも人数でも 3 が最小です。

証明は Case 2 のうち $N_1\subseteq N(L)$ で $N_2$ が両側にまたがる配置を扱い、他の場合を対称として済ませています。しかし、空集合のときに $X\leftarrow L$ とする規則は、左右の反転で保存されません。この反例では、右側にいる施設 2 の唯一の承認者がその承認を隠すと、Case 2 のまま選択される側が $R$ から $L$ に変わり、本人の真の費用が減ります。掲載された証明では、この空集合化による Case 2 内の出力変更が検討されていません。

## 方法

両方の申告で集合と Case 2 の出力を手計算します。費用計算と網羅範囲は[証明](SOLUTION.md)にあります。その側の最左と最右の人が張る節点区間の中央を取る実装を読み方 A とします。これは原典の文言と最大費用の近似比の証明に整合します。比較のため、人の位置の中央値を取る代替実装も読み方 B として調べます。3 節点の反例は両者で一致しますが、読み方 B に固有の結果は代替実装についての補足です。

## 再現のしかた

このフォルダーで次を実行します。`balanced_b.py` は同じフォルダーの `alr_check.py` を読みます。

```text
py -3.12 verify.py --params params.json --artifacts target
py -3.12 alr_check.py 7
py -3.12 balanced_b.py 7
py -3.12 alr_criterion.py 7
py -3.12 lr_check.py 3
```

出力は [results/](results/) にあります。

## 確かめ

印刷された定義を読み方 A で実装した独立の検証器が反例の証拠を受理しました。検証器は証拠の検査に加えて独立に探索しますが、反例を一つ見つけた時点で探索を止めます。そのため、この受理だけで指定範囲の全走査完了を意味するわけではありません。証拠を作成した実行の記録では、検証器は事前の確かめ 21 件にすべて合格し、そのうち 13 件は誤答の拒否です。別の二つの実装と上の手計算でも主反例を確認しています。全数集計を行う `alr_check.py` は、両端が占められた 2 節点以上 7 節点以下の区間について、内部の配置、非零の型、すべての $\alpha$、一人による別の非零型への申告変更を列挙し、各読み方で 774144 通りを調べています。

## 限界

この反例は Theorem 5.1 の「すべての $\alpha$ で耐戦略的」という主張を否定します。最大費用の近似比の上界を述べる Theorems 5.3・5.4、下界 2 を述べる Theorem 5.5、または最良の近似比が 2 だという結論そのものへの反例ではありません。

均衡した $\alpha$ とは、偶数 $m$ では $m/2$、奇数 $m$ では $(m+1)/2$ を指します。原典と整合する読み方 A では、この均衡版は任意の節点数で耐戦略的です。証明の補足で、原論文の対称性の議論が扱っていない空集合化の遷移からも利益が生じないことを示します。7 節点以下の全数検算でも、均衡版の反例はありませんでした。

一方、人の位置の中央値を取る代替実装である読み方 B では、均衡した $\alpha$ にも反例があります。6 節点、$\alpha=3$、位置 $(1,2,3,4,6)$、型 $(1,0),(1,0),(1,0),(1,1),(1,0)$ で、位置 4 の人が $(1,0)$ と申告すると、出力は $(3,6)$ から $(4,2)$、真の費用は 3 から 2 に変わります。読み方 A の出力は $(3,5)$ から $(4,2)$ で、真の費用は変更前後とも 2 です。この B の反例を、原典の均衡版への反例とは扱いません。

この結果について、人による査読はまだ受けていません。2026 年 12 月 7 日時点で、SIAM の論文ページ、arXiv の版履歴、著者の研究業績一覧、Zhang の博士論文、関連する後続論文を確認し、公開 Q&A も検索した範囲では、同じ反例や $\alpha$-LR の耐戦略性に対する訂正は見つかりませんでした。調査した主要資料は SOLUTION.md に記載しています。これは、未確認・未索引の資料を含めた不存在の保証ではありません。
