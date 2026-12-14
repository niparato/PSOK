# 施設配置の補った Gini 指数の近似比

## 問い

T. Walsh, “Equitable Mechanism Design for Facility Location”, IJCAI 2025, pp. 275–283, [doi:10.24963/ijcai.2025/32](https://doi.org/10.24963/ijcai.2025/32), arXiv:2506.10460v1（2025年6月12日）の定理 4、定理 6 と定理 7 を検討します。論文が提示した未解決問題ではなく、掲載済みの主張の検証です。

第2節は効用について “and the utility of agent i is u_i = 1 − d_i.”、2施設について “The problem generalizes to locating two (or more) facilities, in which case we suppose agents are served by the nearest facility.” と定義します。最大化の近似比については “For a maximization (minimization) objective, the approximation ratio is the maximum ratio of O_opt/O_approx (O_approx/O_opt) where O_opt is the optimal value and O_approx is the approximately optimal value returned by the mechanism.” と述べています。

第3節は “We propose instead to consider utilities rather than distances by minimizing the Gini index of utilities:” として G_u = Σ_iΣ_j |u_i−u_j|/(2nΣ_i u_i) を定義し、“the complemented Gini index (that is, 1 − G)” を最大化します。

第2節の MIDORNEAREST の定義は “The MIDORNEAREST mechanism locates the facility at x_n when x_n < 1/2, at 1/2 when x_1 ≤ 1/2 ≤ x_n, and at x_1 when x_1 > 1/2. This is equivalent to the median rule with n − 1 phantoms at 1/2.” です。第5節の ENDPOINT_γ は “For two or fewer agents, this simply applies the ENDPOINT mechanism. For three or more agents, ENDPOINT_γ locates the left facility at min(max(x_1, γ), x_n) and the right facility at max(x_1, min(1 − γ, x_n)).” です。ENDPOINT は両端のエージェントに施設を置きます。

第4節の定理 4 は “The MIDORNEAREST mechanism (n²+n)/(n²+1)-approximates the optimal complemented Gini index of utilities for n agents (n ≥ 1). The worst case is n = 2 or n = 3 when it provides a 6/5-approximation.” と述べます。その証明には “The most inequitable outcome returned then is when u_i = 1/2 for i < n and u_n = 1.” とあります。

第5節の定理 6 は “The ENDPOINT mechanism 35/29-approximates the optimal complemented Gini index of utilities (≈ 1.21).” と述べます。

第5節の定理 7 は “The ENDPOINT_γ mechanism is strategy proof, and α-approximates the optimal complemented Gini index of utilities where α ∈ [15/14, 35/29] and α depends on γ. The ratio is minimized for γ = 1/4 when α = 15/14 (≈1.07), and maximized for γ = 0 when α = 35/29 (≈1.21).” と述べます。その証明には “Then the minimum complemented Gini index of utilities is when n−2 agents have utility 1/2 + γ, one agent has utility 1−γ, and the final agent has utility 1.” と “For γ = 1/4, the complemented Gini index of utilities takes a minimum of 14/15.” とあります。

## 答え

定理 4 の比の上限はすべての n≥4 で成り立ちません。n=4 の配置 (0,0,1/2,1/2) では比が 6/5 となり、主張された 20/17 を超えます。n=5 の (0,0,0,1/2,1/2) では比が 35/29 となり、最悪値が 6/5 という文にも反します。

定理 7 の γ=1/4 における 15/14 も成り立ちません。n=4 の (0,0,1/4,1/4) では比が 14/13 です。

修正した正確な最悪比は、MIDORNEAREST では n≥2 に対して R(n)=max_{1≤k≤n−1} n(2n−k)/{n(2n−k)−k(n−k)}、ENDPOINT_1/4 では n≥3 に対して R_q(n)=max_{1≤k≤n−1} n(4n−k)/{n(4n−k)−k(n−k)} です。最悪比はそれぞれ (1+√2)/2 と (3+2√3)/6 に収束します。1人の場合はどちらも 1、2人の場合の ENDPOINT_1/4 も 1 です。

さらに、$0$ に1人、$1/2$ に7人、$1$ に4人の配置では、ENDPOINT の補った指数は $169/204$、最適値は1なので、比は $204/169>35/29$ です。定理 6 と定理 7 の全体上端も破れます。ENDPOINT の正確な最悪比は $n\ge3$ で $R_E(n)=\max_{1\le k\le n-2} n(2n-k)/\{n(2n-k)-k(n-k)\}$、$n\le2$ では1で、極限は $(1+\sqrt2)/2$ です。初めて $35/29$ を超える人数は12です。超える条件は $4/7<k/n<3/5$ となる $k$ があることで、$n$ が正の整数 $a,b$ で $n=7a+5b$ と書けるときに限り成り立ちます。そのため超える人数は 12、17、19、22、24、26、27、29、31、32、33、34 と36以上のすべてになり、超えない人数の最大は35になります。

## 方法

効用の範囲上で Gini 指数が準凸であることを使い、箱の頂点で最大値を計算します。その値を実現し、かつ最適値が 1 になる配置を構成します。[SOLUTION.md](SOLUTION.md) の証明は連続な配置全体が対象です。

## 再現のしかた

このフォルダーで下のコマンドを実行します。フォルダーの params.json、target/result.json、target/witness.json は次の内容です。この設定での verify.py は、MIDORNEAREST の比が 6/5 を厳密に超える5人の反例を検証します。最初の全探索は時間がかかります。

`params.json`： `{"mechanism":"midornearest","max_agents":5,"bound":"six_fifths"}`

`target/result.json`： `{"exists": true}`

`target/witness.json`： `{"positions": ["0/1", "0/1", "0/1", "1/2", "1/2"], "compare": ["1/4"]}`

```text
py -3.12 equitable_check.py 5
py -3.12 verify.py --params params.json --artifacts target
py -3.12 ratios.py
py -3.12 endpoint_check.py
```

結果は `results/` にあります。`ratios.py` は有限格子上の総当たり結果とも比較します。

## 確かめ

verify.py は入力形式と反例の配置を検査し、指定した有限格子上で反例が存在するかを判定します。反例を見つけると終了するため、このプログラムの PASS は最悪比や違反総数の検証を意味しません。equitable_check.py は有限格子上の最悪比と違反件数を出力し、ratios.py は人数 2〜5 の格子上の最悪比を別の厳密計算で求め、表示した式と照合します。上の反例は手計算でも確かめられます。endpoint_check.py は12人の例と $n=3$〜$16$ の $R_E(n)$ を照合し、$n=3$〜$100$ で $35/29$ を超える人数がちょうど $7a+5b$ の形であることも確かめ、食い違いがあれば例外で止まる作りです。連続配置全体に対する正確な最悪比は SOLUTION.md の証明で示しており、有限格子の検査だけに依存していません。

## 限界

本稿の主結果は定理 4 と定理 7 の γ=1/4 における近似比の反証と修正です。定理 3 の MEDIAN に対する上限、定理 5 の下限、定理 7 の耐戦略性、ナッシュ厚生に関する定理 11–14 は、本稿の反例では否定していません。

定理 6 と定理 7 の全体上端 35/29 は「答え」の12人の例（ENDPOINT、すなわち ENDPOINT_0 で比 204/169）で破れます。

また、定理 9 の証明にも同じ誤った効用の極値主張があります。ただし、その補助主張の誤りだけで定理 9 の結論自体を反証したわけではありません。人数 n ごとの正確な式を主結果として示す対象は、MIDORNEAREST と ENDPOINT_1/4 です。加えて上記の通り ENDPOINT の式も示しました。他の γ の固定人数の式は求めていません。定理 9 は LRM の補った Gini 指数、定理 10 は無作為化された耐戦略的仕組みの下限に関します。定理 7 の証明には比較施設の誤りもあります（詳細は SOLUTION.md）。

この修正は人による査読を受けていません。2026年12月7日に、AIによる独立の数学的確認、検算、公開資料の先行指摘調査を行いました。IJCAI公式ページ、arXivの版履歴、M-PREF 2024版、取得できた後続論文および公開検索の範囲では、同じ訂正や反例は見つかっていません。この調査は未公表の指摘や検索・取得できなかった資料の不存在を保証するものではありません。
