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
import numpy as np
import json
import pandas as pd
from pathlib import Path
import time

start = time.perf_counter()

ROOT = Path(__file__).resolve().parent.parent

grid_path = ROOT / "experiments" / "Wafer" / "prelim" / "grid_results.json"

with open(grid_path, "r") as f:
    grid_results = json.load(f)

# bandwidths = sorted(set(item["bandwidth"] for item in grid_results))
# sample_multipliers = sorted(set(item["sample_multiplier"] for item in grid_results))

# Semis
# bandwidths = [0.005, 0.009, 0.004, 0.003]
# sample_multipliers = [0.6, 0.65, 0.9, 1]

# Finals

bandwidths = [0.005, 0.003]
sample_multipliers = [0.6, 1]

folder_paths = ROOT / "experiments" /  "Wafer" / "prelim"

raw_results = []
missing = 0

# This is for sweeps

# for bandwidth in bandwidths:
#     for multiplier in sample_multipliers:
#         for trial in range(1, 15):
#             trial_folder = folder_paths / f"trial-{bandwidth}-{multiplier}-{trial}"
#             json_path = trial_folder / "results.json"

#             if not json_path.exists():
#                 print(f"Missing: {json_path}")
#                 missing += 1
#                 continue

#             with open(json_path, "r") as f:
#                 result = json.load(f)

#             result["bandwidth"] = bandwidth
#             result["sample_multiplier"] = multiplier
#             result["trial"] = trial

#             result["mosaic_accuracy"] = result["results"]["mosaic_accuracy"]
#             result["baseline_accuracy"] = result["results"]["baseline_accuracy"]
#             result["improvement"] = result["results"]["difference"]

#             result["train_samples"] = result["dataset"]["train_samples"]
#             result["augmented_train_samples"] = result["dataset"]["augmented_train_samples"]
#             result["synthetic_samples"] = result["augmentation"]["synthetic_samples"]

#             raw_results.append(result)

# This is for elims

for i in range(len(bandwidths)):
    bandwidth = bandwidths[i]
    sample_multiplier = sample_multipliers[i]

    for trial in range(1, 1002):
        trial_folder = folder_paths / f"trial-{bandwidth}-{sample_multiplier}-{trial}"
        json_path = trial_folder / "results.json"

        if not json_path.exists():
            print(f"Missing: {json_path}")
            missing += 1
            continue

        with open(json_path, "r") as f:
            result = json.load(f)

        result["bandwidth"] = bandwidth
        result["sample_multiplier"] = sample_multiplier
        result["trial"] = trial

        result["mosaic_accuracy"] = result["results"]["mosaic_accuracy"]
        result["baseline_accuracy"] = result["results"]["baseline_accuracy"]
        result["improvement"] = result["results"]["difference"]

        result["train_samples"] = result["dataset"]["train_samples"]
        result["augmented_train_samples"] = result["dataset"]["augmented_train_samples"]
        result["synthetic_samples"] = result["augmentation"]["synthetic_samples"]

        raw_results.append(result)


df = pd.DataFrame(raw_results)

metric = "improvement"
group_columns = ["bandwidth", "sample_multiplier"]

summary = (df.groupby(group_columns)[metric].agg(["mean", "std", "min", "max", "median", "count"]).reset_index())

summary["range"] = summary["max"] - summary["min"]

quartiles = (df.groupby(group_columns)[metric].quantile([0.25, 0.50, 0.75]).unstack()) # type: ignore

quartiles.columns = ["Q1", "Q2", "Q3"]
quartiles["IQR"] = quartiles["Q3"] - quartiles["Q1"]

summary = summary.merge(quartiles, on=group_columns)


def calculate_mode(series):
    modes = series.mode()

    if len(modes) <= 1:
        return modes.iloc[0] if len(modes) == 1 else np.nan

    return np.nan


best_trial_indices = df.groupby(group_columns)[metric].idxmax()
best_seeds = (df.loc[best_trial_indices, group_columns + ["seed"]].rename(columns={"seed": "best_trial_seed"}).reset_index(drop=True))

summary = summary.merge(best_seeds, on=group_columns)

rng = np.random.default_rng(42)
summary["random_tiebreaker"] = rng.choice(np.arange(len(summary)), size=len(summary), replace=False)

modes = (df.groupby(group_columns)[metric].apply(calculate_mode).reset_index(name="mode"))

summary = summary.merge(modes, on=group_columns)

summary["stability_score"] = summary["mean"] - summary["std"]

ranking_columns = ["mean", "stability_score", "median", "mode", "IQR", "range", "Q1", "Q3", "std", "best_trial_seed", "random_tiebreaker"]

ascending_order = [
    False,  # mean higher
    False,  # stability higher
    False,  # median higher
    False,  # mode higher
    True,   # IQR lower
    True,   # range lower
    False,  # Q1 higher
    False,  # Q3 higher
    True,   # std lower
    False,  # seed higher
    False,  # random higher
]

summary = summary.sort_values(by=ranking_columns, ascending=ascending_order, na_position="last")

output = ROOT / "analysis" / "Wafers-prelims"

df.to_csv(output / "raw_trials.csv", index=False)
summary.to_csv(output / "summary_statistics.csv", index=False)

print(missing)
print(f"Elapsed: {time.perf_counter() - start:.4f} seconds")