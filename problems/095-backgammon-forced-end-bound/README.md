# バックギャモンの強制終了列の上界

## 問い

Philippe H. A. Charmoy, *Backgammon Ends with Probability One*（2010年10月3日版、[Backgammon Galore](https://bkgm.com/articles/Charmoy/BackgammonEnds.pdf)）の第8節は、第7節の命題7.1に関して次のように述べています。

> Most likely, there is room for improvement for the length of the sequence of (3,6) in Proposition 7.1. Maybe a better bound can be found with a combinatorial argument, or, more brutally, by a direct simulation.

命題7.1の上界は、(3,6) を6008回続けると終局または両者がその目を指せない状態になるというものです。

## 答え

この上界を2640回に改善します。さらに、到達可能な局面ごとに2640回以下の強制終了列があり、局面によらない長さ51697の強制終了列もあります。最短の長さは未解決です。

## 方法

各駒の位置に重みをつけると、(3,6) の一手ごとに全体の重みが1以上減ります。パスを含めても、終局または双方が指せない状態になるまでの回数は重みの初期値で抑えられる仕組みです。双方が指せない状態からは、バーの駒を戻す目と (3,6) を組み合わせます。

## 再現のしかた

このフォルダーで次を実行します。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

結果は `results/` にあります。

## 確かめ

原論文の定義に基づく独立したプログラムでも、重みの計算と小さい場合が一致しました。別のレビュアーによる独立レビューは証明に穴を見つけませんでした。外部レビューも穴を見つけず、先行結果を調べて同じ数値上界は確認できなかったと報告しています。全盤面についての結論は列挙ではなく証明によります。

## 限界

上界が最良かどうかは分かりません。強制終了列には、両者がバーにいて双方の入口がすべて閉じている到達不能な配置を除く条件が必要です。人による査読はまだ受けていません。詳細は `SOLUTION.md` を参照してください。
