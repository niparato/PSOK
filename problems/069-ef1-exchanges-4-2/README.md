# 4 人が 2 個ずつ持つ配り方は、何回の交換で EF1 に届くか

## 問い

Yuen・五十嵐・神山・Suksompong の論文「Reforming an Unfair Allocation by Exchanging Goods」（arXiv:2412.19264v2、Algorithmica）の第 6 節は、次のように述べています。

> While our worst-case bounds for general utilities are already exactly tight in certain scenarios and almost tight generally, an open question is to tighten them for more than two agents when the number of goods in each agent's bundle is not divisible by the number of agents.

$n$ 人が $s$ 個ずつ財を持つとき、2 人が 1 個ずつ財を取り替える「交換」を何回か行って、EF1（どの人も、相手の束から 1 個を除けば相手をうらやまない状態）に必ず届く最小の回数を $f(n,s)$ とします。効用は加法的で、0 以上の実数です。論文の定理 5.1・5.2 は $2\le f(4,2)\le5$ を与えます。

## 答え

$f(4,2)=3$ です。$(n,s)=(4,2)$ の場合を決め、論文の下界 2 を 3 に上げます。

## 方法

下界は具体例です。`instance-4-2-2.json` の効用と初めの配り方では、2 回以内の交換で届く 239 通りの配り方のどれも EF1 ではありません。

上界は全数の議論です。3 回以内で届くすべての配り方が EF1 でないとすると、各配り方でうらやむ人の組を 1 つずつ選べ、それぞれが効用についての厳密な一次不等式になります。この選び方のすべてを SAT で調べ、各候補の不等式系を有理数の厳密な線形計画で判定すると、どれも解を持ちません。したがって、どの例でも 3 回以内に EF1 に届きます。詳しくは [SOLUTION.md](SOLUTION.md) にあります。

## 再現のしかた

このフォルダで次を実行します。Python 3.12 と、C++ の組み立てに clang++ を使います。

```text
py -3.12 verifier/build.py
py -3.12 verifier/verify.py --params params.json --artifacts artifacts
py -3.12 witness_check.py
```

実行結果は [results/](results/) にあります。

## 確かめ

線形計画の答えは、解なら返った有理数のベクトルをすべての不等式に代入して、解なしならその証拠で、Python からもう一度確かめます。下界の例は `witness_check.py` が整数で別に確かめます。別々の 2 つの外部の査読では穴は見つからず、その 1 つは先行結果も探し、同じ結果を見つけませんでした。

## 限界

ほかの $n,s$（たとえば $f(3,4)$・$f(5,2)$）は決着していません。人による査読は受けていません。
