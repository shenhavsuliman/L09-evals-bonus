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
     0.95   0   5     5

recommended threshold: 0.95 (lowest cost; ties -> the lower threshold)
```
