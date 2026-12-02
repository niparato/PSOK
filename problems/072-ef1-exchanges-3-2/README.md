# 3 人が 2 個ずつ持つ配り方は、何回の交換で EF1 に届くか

## 問い

Yuen・五十嵐・神山・Suksompong の論文「Reforming an Unfair Allocation by Exchanging Goods」（arXiv:2412.19264v2、Algorithmica）の第 6 節は、次のように述べています。

> While our worst-case bounds for general utilities are already exactly tight in certain scenarios and almost tight generally, an open question is to tighten them for more than two agents when the number of goods in each agent's bundle is not divisible by the number of agents.

$n$ 人が $s$ 個ずつ財を持つとき、2 人が 1 個ずつ財を取り替える「交換」を何回か行って、EF1（どの人も、相手の束から 1 個を除けば相手をうらやまない状態）に必ず届く最小の回数を $f(n,s)$ とします。論文の定理 5.1・5.2 は $2\le f(3,2)\le3$ を与えます。

## 答え

$f(3,2)=2$ です。3 人が 2 個ずつ持つどの配り方からも、2 回以内の交換で EF1 の配り方に届きます。論文の下界と合わせて、$(n,s)=(3,2)$ の場合が決まります。

## 方法

2 回以内の交換で届く配り方は 56 通りです。どれも EF1 でないとすると、各配り方でうらやむ人の組を選べます。束が 2 個なので、その条件は「相手の束の 1 個の価値が、自分の 2 個の価値の和より大きい」という形の不等式です。この不等式の集まりに解があるのは、財の間の向きつきの辺に閉路が無いときだけです。そのため、各人の財の並び順（$2^{\text{順位}}$ の効用）だけを調べれば足ります。この調べでも、SAT による別の調べでも、悪い例はありませんでした。詳しい証明は [SOLUTION.md](SOLUTION.md) を見てください。

## 再現のしかた

このフォルダで次を実行します。Python 3.12 を使います。

```text
py -3.12 verify.py --params params.json --artifacts artifacts
py -3.12 order_check.py 3 2 2
py -3.12 control_check.py
```

実行結果は [results/](results/) にあります。

## 確かめ

別々に書いた 2 つのプログラム（検算側の SAT と、並び順の全数の調べ）が同じ答えになりました。`control_check.py` は論文の定理 5.2 の例で定義の読み方を確かめます。外部の査読では答えを崩す穴は見つかりませんでしたが、提出物の形について 3 点の直しを求められました。直した点は [REVIEW_RESPONSE.md](REVIEW_RESPONSE.md) にまとめ、直した後にもう一度査読に通して穴なしとなりました。

## 限界

ほかの多くの $n,s$ は決着していません（$f(4,2)=3$ は [069](../069-ef1-exchanges-4-2/) で決めました）。人による査読は受けていません。
