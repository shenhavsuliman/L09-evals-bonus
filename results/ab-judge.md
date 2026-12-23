```
H0: the sonnet judge is not more accurate than the haiku judge
human-labelled rows: 40
accuracy vs human   sonnet 1.00   haiku 0.93
diff +0.075   p = 0.126   effect size 0.28
the two judges agree on meaning_preserved in 89% of 182 loops
judge cost on 182 loops: sonnet $1.74, haiku $0.12
power: only 3 rows differ between the judges, so the smallest possible one-sided p is 1/2^3 = 0.125 - this test could not reach p < 0.05 at all
Conclusion: we cannot reject H0 - no accuracy advantage for sonnet was proven.

confusion vs human (positive = meaning kept):  TP FP FN TN  prec  rec
  sonnet                                       9  0  0 31  1.00  1.00
  haiku                                        9  3  0 28  0.75  1.00
```
