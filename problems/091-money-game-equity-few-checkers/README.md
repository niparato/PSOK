# 駒の少ないマネーゲームの期待値

## 問い

Timothy Y. Chow, [*Does Every Money-Game Position Have an Equity?*](https://timothychow.net/cg/equities02.pdf)（著者サイト公開版、日付未確認）の冒頭は、キューブに上限がない場合について次のように尋ねています。

> Under that theoretical assumption, could there be backgammon positions with undefined equity (or as mathematicians prefer to say, undefined expected value)?

## 答え

部分結果です。各側のエースポイント上の空でない駒の山を一つと数えたとき、残りが双方合計4個以下の局面には有限の均衡期待値があります。山の追加の駒も実際に指し、得点に数えます。一般の局面や Paradox Position の期待値が定義できるかは未解決です。

## 方法

合法手とキューブ操作を有限ホライズンの作用素にまとめます。少数駒の基底ケースでは、整数計算で残存賭け金の収縮を確認する方法です。エースポイントの駒が減るたびに、より小さい層の保証戦略に移ることで結論を拡張します。

## 再現のしかた

```text
py -3.12 check.py
```

`py -3.12 check.py` は約 14 分ですべての検査に通りました（記録は `results/check.txt` にあります）。

## 確かめ

外部レビューは、実際の残り駒が合計4枚以下という範囲の証明に穴を見つけませんでした。先行研究も調べ、少数駒の数値計算は既知ですが、可積分性と保証戦略まで含む同じ強さの定理は確認できないと報告しています。エースポイントの山を一つと数える拡張は、このレビューが明示した範囲より広いものです。

## 限界

一般の未定義局面の有無と Paradox Position 自体は解決していません。人による査読はまだ受けていません。詳しくは `SOLUTION.md` を参照してください。
