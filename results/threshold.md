```
human labels: 40 (9 kept / 31 broken)
cost = 2 x FP + FN

threshold  FP  FN  cost
     0.60  22   0    44
     0.65  20   0    40
     0.70  20   0    40
     0.75  15   1    31
     0.80  12   3    27
     0.85  10   3    23
     0.90   4   4    12
     0.94   0   5     5  <- lowest
     0.95   0   5     5  <- lowest

lowest cost 5 for thresholds 0.94..0.95
highest cosine of a broken output: 0.937; next kept output: 0.951
recommended threshold: 0.944 (halfway between them = widest margin, FP = 0)

sensitivity (FP weight -> lowest-cost range):
  weight 1: cost 5 at 0.94..0.95
  weight 2: cost 5 at 0.94..0.95
  weight 3: cost 5 at 0.94..0.95

cosine of the outputs the human kept: 0.747, 0.784, 0.797, 0.872, 0.908, 0.951, 0.962, 0.974, 0.980
```
