# Copyright (c) 2026 Om Kanabar

import matplotlib.pyplot as plt
from .testing import eval_mosaic
import numpy as np
import json
from collections import defaultdict
import time

start = time.perf_counter()

# bandwidths = [None, 0.01, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1, 1.05, 1.1, 1.15, 1.2, 1.25]
# bandwidths = [None, 0.05, 0.1, 0.2, 0.5, 1, 2]
bandwidths_local = [0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.1, 0.75, 0.76, 0.77, 0.78, 0.79, 0.8, 0.81, 0.82, 0.83, 0.84, 0.85, 1.15, 1.16, 1.17, 1.18, 1.19, 1.2, 1.21, 1.22, 1.23, 1.24, 1.25, 1.26, 1.27, 1.28, 1.29, 1.3]
# samples = [0.1, 0.2, 0.25, 0.5, 1, 1.5, 2]
samples_local = [0.1, 0.15, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1, 1.05, 1.1, 1.15]

results = []

for i in bandwidths_local:
    for j in samples_local:
        for k in range(1, 16):
            result = eval_mosaic(i, j, run=f"{i}-{j}-{k}")
            results.append({"bandwidth": i, "sample_multiplier": j, "trial": k, **result})

groups = defaultdict(list)

for r in results:
    key = (r["bandwidth"], r["sample_multiplier"])

    groups[key].append(
        r["results"]["difference"]
    )

summary = []

for key, diffs in groups.items():
    summary.append({
        "bandwidth": key[0],
        "sample_multiplier": key[1],
        "mean": np.mean(diffs),
        "std": np.std(diffs, ddof=1),
        "min": np.min(diffs),
        "max": np.max(diffs)
    })

summary.sort(
    key=lambda x: x["mean"],
    reverse=True
)

for row in summary:
    print(
        f"{str(row['bandwidth']):>5} "
        f"{row['sample_multiplier']:>4} "
        f"{row['mean']:.4f} ± {row['std']:.4f}"
    )

best = max(summary, key=lambda x: x["mean"])

print(best)

with open("grid_results.json", "w") as f:
    json.dump(summary, f, indent=4)

end = time.perf_counter()
print(f"Elapsed time: {end - start:.4f} seconds")