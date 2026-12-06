# 非可逆な摂動を持つオフポリシー TD

## 問い

論文 arXiv:2510.25514v1 の第5節 Conclusion and Discussionは、番号のない課題として次のように述べています。

> In Remark 1, we have already shown that our results also hold if the original Markov chain is not reversible, but still satisfies $p_{ij}>0\iff p_{ji}>0$ for any $i,j\in\mathcal S$, i.e., the reverse transition always exists. It is worth investigating to extend our result to the case where the perturbed chain is also not reversible, and instead satisfies the assumption that the reverse transition exists. This extension requires changing our analysis and it seems to lead to a more complex result as we can no longer use the definition of reversibility to rewrite the terms in the sum mentioned above. As a result, we would have to add correction terms to account for this, which may in turn change the bound on $\gamma$.

## 答え

元の割引率条件は3状態の反例ですでに成立しません。一方、遷移確率の両方向の比について、元の鎖と摂動後の鎖との差を $c$ で抑えます。摂動後の遷移比の向き付き単純閉路積と1の最大値を $D$ とすると、$\gamma<2\sqrt{cD}/(1+cD)$ は概収束の十分条件です。

## 方法

定常分布の比を閉路積で評価し、論文の収束判定に代入します。別に3状態の循環行列と特徴量で反例を構成します。詳細は [SOLUTION.md](SOLUTION.md) をご覧ください。

## 再現のしかた

このフォルダで次を実行します。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

原論文の定義から書かれた独立検算器は、有限例について検算結果と一致します。異なる2人の外部レビューでは証明の欠陥は見つからず、そのうち1人は先行結果も調べ、同じ結果を確認できませんでした。検算の範囲と記録は [SOLUTION.md](SOLUTION.md) と [results/](results/) にあります。

## 限界

新しい十分条件が最良とは限らず、条件を満たさない個々の特徴量に対する収束は決めていません。 人による査読は受けていません。
