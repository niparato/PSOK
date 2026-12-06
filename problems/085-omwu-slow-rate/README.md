# OMWU の高次元での一様収束率

## 問い

論文 arXiv:2605.13242v1 の第5節の定理5.2の直後は、番号のない課題として次のように述べています。

> While we prove the result only for this low-dimensional regime, we conjecture that the same bound holds in higher dimensions. We expect our techniques will be useful for obtaining such a result, but we leave this for future work.

## 答え

固定されたステップサイズで、内部均衡が一意な $4\times4$ ゲームの族を構成します。時刻 $T$ までの最良反復の双対ギャップが、無限に大きくなる時刻の列で $\Omega(T^{-2/5})$ 以上です。論文の予想した一様な $\widetilde O(T^{-1/2})$ 上界は成立しません。

## 方法

二つのビットからなるゲームで、異なる時間尺度を持つ二つの成分を使います。前半は一方の成分、後半はもう一方の成分がギャップを保つことを示します。詳細は [SOLUTION.md](SOLUTION.md) をご覧ください。

## 再現のしかた

このフォルダで次を実行します。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

原論文の定義から書かれた独立検算器は、有限例について検算結果と一致します。異なる2人の外部レビューでは証明の欠陥は見つからず、そのうち1人は先行結果も調べ、同じ結果を確認できませんでした。検算の範囲と記録は [SOLUTION.md](SOLUTION.md) と [results/](results/) にあります。

## 限界

単一の固定ゲームでの漸近速度や、最良の一様指数は決めていません。 人による査読は受けていません。
