# 010　6×6 の Hex で先手が勝つのに要る最少の手数 δ(6)

## 問いと答え

交換なしの Hex で、黒が先手で上下を、白が左右をつなぎます。Campbell の δ(n) は、白がどう守っても黒が自分の k 手以内に勝てる最小の k です。勝ち筋に乗らない石も初手も数えます。

**δ(6) = 10 です。** 9 手以内の勝ちはどの初手でも保証できません。10 手以内の勝ちを保証できる初手は (2,3) と、その 180° 回転先 (3,2) です（0 から数えた行・列です）。両者を合わせた最善の対局の長さは 19 手です。これは、以下の固定したソースからの再計算による結論です。

## 何を計算したか

今回の[検算プログラム](check_hex.cpp)は、旧探索の出力や戦略を入力にしません。黒石が k 個以下でつながれば、その中に長さ k 以下の極小な上下の道が必ずあります。そのような道をすべて列挙し、白がそのいずれの完成も期限まで阻めるかを調べました。初手の 36 マスは回転で 18 代表になります。

| 判定 | 再計算の結果 | 結論 |
|---|---|---|
| [k = 9、道 848 本](results/path_check_9.txt) | 全 18 代表で白が防御できます。 | δ(6) ≥ 10 です。 |
| [k = 10、道 1,301 本](results/path_check_10.txt) | (2,3) から黒が勝ちます。この初手を固定し、白の全 35 応手からも個別に判定しました。 | δ(6) ≤ 10 です。 |
| 同じ k = 10 の探索 | 残る 17 代表では白が防御できます。 | 回転を除けば上記の初手だけです。 |

各応手より先も、黒には勝ちを保証する一手があるか、白にはそれを阻む一手があるかを再帰的に判定します。一行の勝敗から戦略を読み取ったわけではありません。枝を省ける理由と探索が尽くす場合は [SOLUTION.md](SOLUTION.md) で説明します。

Campbell「On optimal play in the game of Hex」（Integers 4 (2004) G2）の予想 20 は δ(6) = 9 です。Casco、Pacifico、Sanhueza（[arXiv:2607.28138](https://arxiv.org/abs/2607.28138)）は n ≥ 3 で δ(n) = 2n − 3 と予想しています。反例には上の**下界だけ**で足ります。接続に使う道の長さ λ(6)（Campbell の予想 19）はこの計算では決まりません。Nowakowski の問題 B8(2) には 5×5 での Peng らの値 7 が載っています。KataHex の作者も 2024 年に 19 手と上記の二初手を予測していましたが、完全探索による証明ではありません（[MathOverflow 302821](https://mathoverflow.net/questions/302821)への回答）。

## 旧ログとの関係

[旧探索](../../hex/solver/src/main.rs)の [9 手](results/run_n6_k9_noab.txt)と [10 手](results/run_n6_k10.txt)の各 18 代表の勝敗は新しい結果と一致します。ただし、当時の実行ファイルは特定できず、9 手の `noab` 指定もログからは確認できません。白の[前半 27 応手](results/run_n6_k10_23_nomust.txt)と[後半 8 応手](results/run_n6_k10_23_nomust_part2.txt)の和集合は重複なく全 35 マスを覆いますが、`nomust=true noab=false` の表示は後半だけです。旧ログは戦略証明書ではありません。報告された証明書も同梱されておらず、今回はその再検査ではなく別実装で勝敗を求め直しました。

## 再現

リポジトリのルートから、旧ログのバイナリではなく**新しい検算に使ったソース**を指定してビルドします。記録には各実行の引数、設定、ソースの識別子、実行ファイルの SHA-256、座標別の出力があります。コンパイラが違えば実行ファイルのハッシュや所要時間は異なります。比較するのは道の本数と各局面の勝敗です。

```bash
set -eu -o pipefail
blob=01c24645eaaa86951964b3d3fa15285319cb742d
mkdir hex-replay
tr -d '\r' < problems/010-hex-delta-6/check_hex.cpp > hex-replay/check_delta.cpp
cd hex-replay
test "$(git hash-object --no-filters check_delta.cpp)" = "$blob"
c++ -std=c++20 -O3 check_delta.cpp -o check_delta
for k in 9 10; do
  { echo "source=$blob command=check_delta $k"; sha256sum check_delta; ./check_delta "$k"; } | tee "k-$k.log"
done
```
