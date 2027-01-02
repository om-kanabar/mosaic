# Copyright (c) 2026-2027 Om Kanabar
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at

#     http://www.apache.org/licenses/LICENSE-2.0

# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import matplotlib.pyplot as plt
from .testing import eval_mosaic
import numpy as np
import json
from collections import defaultdict
import time

start = time.perf_counter()

# bandwidths = [None, 0.01, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1, 1.05, 1.1, 1.15, 1.2, 1.25]
# bandwidths = [None, 0.05, 0.1, 0.2, 0.5, 1, 2]
# bandwidths_local = [0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.1, 0.75, 0.76, 0.77, 0.78, 0.79, 0.8, 0.81, 0.82, 0.83, 0.84, 0.85, 1.15, 1.16, 1.17, 1.18, 1.19, 1.2, 1.21, 1.22, 1.23, 1.24, 1.25, 1.26, 1.27, 1.28, 1.29, 1.3]
# samples = [0.1, 0.2, 0.25, 0.5, 1, 1.5, 2]
# samples_local = [0.1, 0.125, 0.15, 0.175, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1, 1.05, 1.1, 1.15]
# bandwidths_elims_quarters = [1.19, 1.3, 1.28, 1.22, 0.8, 0.85]
# bandwidths_elims_quarters = [0.001, 0.002, 0.003, 0.004, 0.005, 0.006, 0.007, 0.008, 0.009, 0.01, 0.011, 0.012, 0.013, 0.014, 0.015, 0.016, 0.017, 0.018, 0.019, 0.691, 0.692, 0.693, 0.694, 0.696, 0.697, 0.698, 0.699, 0.7, 0.701, 0.702, 0.703, 0.704, 0.705, 0.706, 0.707, 0.708, 0.709, 0.791, 0.792, 0.793, 0.794, 0.795, 0.796, 0.797, 0.798, 0.799, 0.8, 0.801, 0.802, 0.803, 0.804, 0.805, 0.806, 0.807, 0.808, 0.809, 0.841, 0.842, 0.843, 0.844, 0.845, 0.846, 0.847, 0.848, 0.849, 0.85, 0.851, 0.852, 0.853, 0.854, 0.856, 0.857, 0.858, 0.859]
# expand_boundry_bandwidth = [1.3, 1.35, 1.4, 1.45, 1.5, 1.55, 1.6, 1.65, 1.7, 1.75, 1.8]

# bandwidths_semis = [0.005, 0.009, 0.004, 0.003]
# samples_semis = [0.6, 0.65, 0.9, 1]

bandwidth_finals = [0.003, 0.005]
samples_finals = [1, 0.6]

results = []

# for i in bandwidths_semis:
    # for j in samples_semis:
        # for k in range(1, 15):
            # result = eval_mosaic(i, j, run=f"{i}-{j}-{k}")
            # results.append({"bandwidth": i, "sample_multiplier": j, "trial": k, **result})

for i in range(2):
    bandwidth = bandwidth_finals[i]
    sample_multiplier = samples_finals[i]
    for k in range(1, 1002):
        result = eval_mosaic(bandwidth, sample_multiplier, run=f"{bandwidth}-{sample_multiplier}-{k}")
        results.append({"bandwidth": bandwidth, "sample_multiplier": sample_multiplier, "trial": k, **result})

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