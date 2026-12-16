# Extended InnerGap の容量制約違反

## 問い

これは論文の未解決問題ではなく、掲載された規則の主張の検証です。Auricchio、Wang、Zhang の IJCAI 2024 論文「Facility Location Problems with Capacity Constraints: Two Facilities and Beyond」（[arXiv:2404.13566v1](https://arxiv.org/abs/2404.13566)、[DOI](https://doi.org/10.24963/ijcai.2024/293)）第 2 節では、各施設の割当人数が容量以下であることを求めています。第 4 節の規則は次のとおりです。

> Mechanism 3 (Extended InnerGap Mechanism). Let c̄ := max{c1, c2} and let x⃗ ∈ Rⁿ be the vector containing the agents’ report ordered from left to right. Let us fix y1 = x_{n−c̄}, y2 = x_{c̄+1}, and z = (y1+y2)/2, let n1 be the number of agents in [y1, z] ∩ {xi}_{i∈[n]} and n2 be the number of agents in (z, y2] ∩ {xi}_{i∈[n]}. Finally, the output of the EIG over x⃗ is (i) to place the facility with the largest capacity at y1 and the other at y2 if n1 ≥ n2; or (ii) to place the facility with the lowest capacity at y1 and the other at y2 if n2 > n1. In both cases, every agent is assigned to the facility closer to its report.

表 2 には “The EIG (Exended InnerGap) Mechanism is the only mechanism capable of working under no further restriction.”、第 4.1 節には “for every x in R^n, the output of EIG and IC are the same” とあります。後者は InnerChoice の条件下での主張です。ジャーナル版「On the design of truthful mechanisms for the capacitated facility location problem with two and more facilities」（*Artificial Intelligence* 348 (2025), 104390、[DOI](https://doi.org/10.1016/j.artint.2025.104390)）も同じ枠組みと規則を載せています。2026 年 12 月 7 日に ScienceDirect で公開の本文を読んで確かめました。

## 答え

**印刷された規則は、容量を超える割当を返す場合があります。** 人数 5、容量 3 と 2、報告 (0,0,1,1,2) では、施設位置は (0,1)、中点は 1/2、人数 n1=n2=2 です。容量 3 は 0、容量 2 は 1 に置かれます。しかし 1,1,2 の 3 人は全員 1 に厳密に近いため、容量 2 を超えます。異なる位置の個数として数えても n1=n2=1 で同じ違反です。InnerChoice は容量 3 を 1 に置くため、出力も一致しません。

人数 8、容量 (5,4)、報告 (0,0,0,1,1,1,2,2) でも超過します。人数 7、容量 (4,3)、報告 (0,0,0,1,1,2,2) では n1=3>2=n2 でも超過するため、同数の分岐だけを直しても足りません。異なる位置の個数という読み方では、人数 3、容量 (1,2)、報告 (0,1,1) でも違反します。

人数を重複込みで数え、中点ちょうどにいる人を左の施設に割り当てるなら、実数のどんな報告でも 4 人以下では容量を超えません。大きい容量を c̄、小さい容量を c とすると、超えるには ⌊n/2⌋ ≤ c < c̄ ≤ n−2 が必要で、4 人以下ではこれを満たす容量の組がないためです。人数 5 の例は中点に人がいないので、中点の割り当て方によらず超えます。よって最小の人数は 5 です。中点の人を右へ送ってよいなら、人数 3、容量 (2,1)、報告 (0,1,2) でも超えます。この読み方と異なる位置の個数で数える読み方では、2 人だと容量が (1,1) に限られてどちらの割り当てでも収まるので、最小の人数は 3 になります。証明は [SOLUTION.md](SOLUTION.md) にあります。

## 方法

中央部分の添字を使って人数を数えるように変更すると、大きい容量を実際に人数の多い側へ置けます。各側の人数の上限と小さい側の人数を調べると容量内に収まります。施設が同じ位置なら容量内で任意に割り当てられ、費用は変わりません。奇数人数の InnerChoice の条件では、中点にいる人と施設が同じ位置のときの割り当て方を両方でそろえれば、この修正規則の出力は、2024 年の論文の第 4.1 節が書き直した InnerChoice（δ1 ≤ δ2 なら大きい容量を左に置く）の出力と一致します。Walsh の元の定義（IJCAI 2022）は δ1 < δ2 で判定し、人を左から容量まで割り当てるので、δ1 = δ2 のときは大きい容量を逆の側に置きます。[証明全文](SOLUTION.md)

直した規則は、元論文の定理 8 に頼らずに、実数のどんな報告でも耐戦略的だと証明できます。1 人で嘘をついても得をしません。ほかの人の報告を固定すると、各施設の位置は本人の報告をある区間に射影した値になり、正直に報告したときに両方の施設が本人に一番近くなるからです。連合を組んで、誰も損をせずに誰かが得をする嘘もつけません（論文の意味の強い群の耐戦略性）。どちらかの施設が動くと、その原因になる嘘をついた人が必ず損をするので、誰も損をしない嘘では施設が動かず、費用も変わらないからです。ただし、連合の中の誰かが損をしてよいなら、費用の合計を下げる嘘はあります。[証明全文](SOLUTION.md)

## 再現のしかた

このフォルダで Python 3.12 を使います。

```text
py -3.12 indep_check.py
py -3.12 selftest.py
py -3.12 enumerate.py
py -3.12 verify_eig_strategyproofness.py
```

## 確かめ

検算では 0 から 4 の整数位置、人数 2 から 9、論文の条件を満たすすべての容量の組を調べました。人数を重複込みで数える場合、この範囲で最小の違反は人数 5 です。[実行記録](results/enumeration.txt) 論文の定義から別に書いた検算器も 3 例の容量違反を確認しました。[独立検算](results/indep_check.txt) 例と最適費用は別の検査でも確かめました。[記録](results/selftest.txt) 外部の検討では反例と修正を調べ、先行する指摘も探しましたが、見つかりませんでした。

耐戦略性は、0 から 3 の整数位置、人数 2 から 5、論文の条件を満たすすべての容量の組で調べました。中点の割り当て方ごとに、正直な位置と報告のすべての組（316,320 組）と、報告を変えた人を含むすべての連合を調べ、1 人の嘘でも連合の嘘でも違反は 0 でした。この検算器は eig.py を使わずに別に書いたものです。[記録](results/eig_strategyproofness_results.json)

## 限界

反例が否定するのは容量を守るという主張と EIG と InnerChoice の出力の一致です。定理 8、9、11、12 の費用に関する主張を反証するものではありません。実数全体での最小性は、中点ちょうどにいる人を左の施設に割り当てる場合について証明しています。直した規則の耐戦略性は元論文に頼らずに証明しましたが、社会費用と最大費用の近似比は元論文の証明に依存します。この結果は人による査読を受けていません。
