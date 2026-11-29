# Hex の解き手

[002](../problems/002-hex-lambda-5/) と [003](../problems/003-hex-strip-height-5/) で使う 2 つのプログラムです。どちらも先手（黒、上下をつなぐ側）が自分の k 手目までに勝ちを強制できるかを調べます。

| フォルダ | プログラム | 中身 |
|---|---|---|
| [solver](solver/) | hexmin | 速い解き手です。盤をビットボードで持ち、0-1 BFS の距離で打ち切り、枝刈り A・B、mustplay、180° の対称性、転置表を使います。mustplay と枝刈りは `nomust`、`noab` で切れます |
| [check](check/) | hexcheck | 検算用の別の実装で、hexmin とコードを共有しません。隣のマスは座標から計算し、距離は両端キューの 0-1 BFS で求めます。打ち切りは「残りの手数より多くの空きマスが要る」の 1 つだけで、mustplay、対称性、枝刈り A・B は使いません |

## ビルド

```bash
(cd solver && cargo build --release)
(cd check && cargo build --release)
```

## 使い方

```bash
solver/target/release/hexmin <行> rect <列> <k> <スレッド> <表の大きさの log2> [nomust] [noab]
solver/target/release/hexmin <行> lamk <列> <L> <k> <スレッド> <表の大きさの log2> [nomust] [noab]
check/target/release/hexcheck <行> <列> <k> <スレッド> <表の大きさの log2> [L [初手の行 初手の列]]
```

rect は k 手以内に勝てる初手を、lamk は L マス以下の道で勝てるかを調べます。lamk に環境変数 `LAM_STRICT=1` を付けると、最初につないだ時点で黒の極小な道がどれも L マス以下であることを求めます。hexcheck に L を付けたときの規則は Campbell の Hex(n, L) で、L マス以下の道を含んだら黒の勝ち、長い道でつながってもゲームは続きます。マスは r × 列 + c と番号を付け、(r, c) は (r−1, c)、(r−1, c+1)、(r, c−1)、(r, c+1)、(r+1, c−1)、(r+1, c) と隣り合います。
