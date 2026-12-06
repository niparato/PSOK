# 2駒のベアオフソリティア

## 問い

Ekhad と Zeilberger、2005年11月15日、The Personal Journal of Shalosh B. Ekhad and Doron Zeilberger、2頁（節番号なし）の問いです。[著者公式掲載ページ](https://sites.math.rutgers.edu/~zeilberg/mamarim/mamarimhtml/sheshbesh.html)と[原典PDF](https://sites.math.rutgers.edu/~zeilberg/mamarim/mamarimPDF/sheshbesh.pdf)を参照してください。

> It should be possible to guess a closed form expression (in some sense, using an appropriate ansatz )
> for quantities like f (r;m,n ) := the expected life of a Bearoﬀ Solitaire with one fair r-faced die,
> where one checker is m points and the other is n points away from the end, and then a posteriori
> prove the conjecture by plugging-in into the obvious recurrence. Of course, asymptotically it is easy:
> 2(m +n)/(r +1) (why?), but we want the exact answer. The recurrence, even for f (2;m,n ), is not
> so easy to handle since it involves max in addition to the usual four arithmetical operations. This
> is not a problem for number crunching but is a big pain for symbol crunching .

## 答え

公平な二面ダイスと2駒について、早期取り上げを認める規則と全駒の帰陣を要する規則のそれぞれで期待終了手数の厳密な式を得ました。早期取り上げでは $s=m+n$ に対し、基本項は $G(s)=2s/3+2(1-(-1/2)^s)/9$ で、両方の距離が奇数のときだけ $2^{-s/2}$ を加えます。全駒帰陣の場合の例外は証明に記します。原典の一般の面数に対する問い全体の解決ではなく、明示された $r=2$ の場合の解決です。

## 方法

駒の距離を一つにまとめたゲームを下界に使い、同じ乱数列で比較すると、下界を達成する方策が得られます。全駒帰陣の規則では例外の状態を漸化式で扱い、詳しい条件と証明は [SOLUTION.md](SOLUTION.md) に記しました。

## 再現のしかた

このフォルダで Python 3.12 を使って実行します。結果は [results/](results/) に保存しています。

```text
py -3.12 check.py
py -3.12 indep_check.py
```

## 確かめ

二つの検算コードは正常に終了しました。帰陣制限の有無と二つの超過取り上げ規則を組み合わせた4設定で、距離0から40までの全組を調べています。独立検算では対称性で縮約した各設定861状態、計3,444状態と6,880個の状態・出目の組を確認し、総距離10以下の10,923件の開始状態・出目列と43,692回の方策実行も確認しました。有限検算は一般証明の代用ではありません。

第2回レビューで指摘された出典対応は、公開の [Sulam](https://sites.math.rutgers.edu/~zeilberg/tokhniot/Sulam) の `Moves`・`EL`・`BestMove` を参照して確定しました。正の距離だけを昇順に並べた状態では、早期取り上げ・通常の超過取り上げの合法手集合、終端値、最小化の再帰が一致します。総距離に関する帰納法により、全状態で本稿の値は `EL` と同じです。原典本文の `max` とは異なり、付属ソースが最小化するのは期待手数です。例えば $(1,2)$ では、最小値の $9/4$ と最大値の $5/2$ が分かれます。著者が訂正を公表したとは主張していません。

レビューが比較した2013年の [Experimental Mathematics: Games! の講義資料](https://sites.math.rutgers.edu/~zeilberg/math640_13.html)では、2月21日の変数は各ポイントの駒数で、2月25日の資料は一般配置の動的計画法です。また、Ross–Benjamin–Munson の *Estimating Winning Probabilities in Backgammon Races* は通常のレースと勝率計算などを扱います。これらに同じ閉形式は確認されなかったという調査範囲内の報告であり、先行結果が存在しないことの証明ではありません。詳しい比較と参照先は [SOLUTION.md](SOLUTION.md) に記しています。

## 限界

一般の面数の公式は本稿では求めていません。全駒帰陣版は追加の定理です。付属の `BearoffOneDie` は各ポイントの駒数のベクトルを入力し、その長さを面数とするため、本稿の任意距離・二面ダイスの全駒帰陣版と同一とはしていません。人による査読は受けていません。
