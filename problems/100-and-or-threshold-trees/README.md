# 閾値木での深さ優先探索と方向性探索

## 問い

Ito と Suzuki、arXiv:2405.20138v3、第1.4節、番号なしの問いです。[原典](https://arxiv.org/abs/2405.20138)

> It would be an interesting direction of future research to extend our proof to computational models other than AND-OR trees, in particular trees composed of threshold functions or majority functions [CP22].

## 答え

奇数入力の多数決ゲートだけからなる読み取り1回の木では、深さ優先と方向性の計算量が一致します。一般の閾値ゲートでは4葉の例で $7/2<18/5$ と分離します。 一般の閾値木の計算量は未解決です。

## 方法

各部分木の困難な入力分布と探索戦略を帰納的に組み立て、4葉の反例では方策の費用を比較します。詳しい条件と証明は [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで Python 3.12 を使って実行します。結果は [results/](results/) に保存しています。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

提出された検算コードは正常に終了しました。4葉の反例では全16入力と合法な葉の順序を検査しています。原典の定義から別に書かれた独立検算器も一致しました。別の独立レビューは、数学的な穴を見つけませんでした。定義の引用漏れは補いました。外部レビューは証明に穴を見つけず、先行研究を調べた範囲でも同じ結果を見つけませんでした。部分結果として評価しています。

## 限界

一般の閾値木の計算量や、論文の他のすべての定理の拡張は未解決です。人による査読は受けていません。
