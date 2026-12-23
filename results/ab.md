# ab.md – שני מבחני ה-A/B

בשניהם: מבחן תמורות מזווג, 10,000 היפוכי סימן, זרע 0, חד-צדדי. גודל אפקט = ממוצע ההפרשים חלקי סטיית התקן שלהם.

## מבחן 1 – הנחיות המתרגמים: גרסה B מול גרסה A
From the class exercise (L09-evals-translation-loop), 19 pairs:
```
H0: version B is not better than version A
pairs: 19 (same texts, noise levels and seed)
judge_score  A 2.21 B 1.95 diff -0.26 p = 0.916 effect size -0.27
cosine_sim   A 0.70 B 0.65 diff -0.06 p = 0.739 effect size -0.16
Conclusion: on judge_score we cannot reject H0 - no improvement was proven (this is not proof that B is worse); on cosine_sim we cannot reject H0 - no improvement was proven (this is not proof that B is worse).
```

הנתונים והסקריפט: במאגר [תרגיל הכיתה](https://github.com/shenhavsuliman/L09-evals-translation-loop).

## מבחן 2 – שינוי אחד בלבד, מודל השופט: sonnet מול haiku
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

הסקריפט: `ab_judge.py`. הדיון במסקנות: סעיף 5 ב-[evals.md](../evals.md).
