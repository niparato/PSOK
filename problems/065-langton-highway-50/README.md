# ラングトンの蟻に、周期 50 の有限台の周期ハイウェイはあるか

## 問い

Jillhewar の論文「Finite-Support Periodic Highways of Langton's Ant」（2026 年 8 月 17 日の稿、Research Square doi:10.21203/rs.3.rs-10516269/v1、arXiv にはありません）の定理 10.1（p. 23）は、次のように述べています。

> No finite-support periodic highway of nonzero drift has period at most 48. Consequently any nonstandard finite-support periodic highway has even period at least 50 (the standard highway has period 104; periods 50, 52, ..., 102 are not addressed here).

ラングトンの蟻は、白いマスで右、黒いマスで左に曲がり、マスの色を変えて 1 歩進みます。有限個の黒いマスから始めて、曲がり方の列がある長さで繰り返し、蟻が一定の向きへ進み続ける軌道を周期ハイウェイと呼びます。よく知られた標準のハイウェイの周期は 104 です。論文は周期 48 以下には無いことを示し、50 から 102 の偶数は扱っていません（問題 11.2）。

## 答え

周期 50 の有限台の周期ハイウェイ（ずれが 0 でないもの）はありません。標準以外のハイウェイがあれば、周期は 52 以上の偶数です。

## 方法

論文の定理 3.1 は、長さ $N$ の曲がり方の列が周期ハイウェイになるかを、有限の検査で判定します。長さ 50 のすべての列を 1 文字ずつ作りながらこの検査をかけ、途中で矛盾した列を捨てる全数探索を、別々に書いた 2 つのプログラムで行いました。どちらも 1 つも見つけませんでした。詳しくは [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。Python 3.12 と、C++ の探索の組み立てに clang++ を使います。

```text
py -3.12 verifier/build.py
py -3.12 verifier/verify.py --params params.json --artifacts artifacts
py -3.12 ant_check.py
py -3.12 ant_more.py
```

実行結果は [results/](results/) にあります。周期 50 の全数探索は 1 分ほどで終わります。

## 確かめ

検算側の探索は、論文の表 1 と同じく周期 42〜48 に解が無いことを再現し、標準の周期 104 の列の前半 50 文字を与えると標準の列を見つけます。そのため、枝刈りで本物のハイウェイを落としていないことも確かめています。別々の 2 つの外部の査読では穴は見つからず、その 1 つは先行結果も探し、同じ結果を見つけませんでした。

## 限界

周期 52 から 102 の偶数は決着していません。人による査読は受けていません。
