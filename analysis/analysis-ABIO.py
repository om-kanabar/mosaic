# Copyright (c) 2026 Om Kanabar
# Licensed under the MIT License.

import matplotlib.pyplot as plt
import numpy as np
import json
import csv
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

grid_path = ROOT / "experiments" / "SonyAIBO" / "elims-quarters" / "grid_results.json"

with open(grid_path, "r") as f:
    grid_results = json.load(f)

bandwidths = sorted(set(item["bandwidth"] for item in grid_results))

sample_multipliers = sorted(set(item["sample_multiplier"] for item in grid_results))

folder_paths = ROOT / "experiments" / "SonyAIBO" / "elims-quarters"

paths = []

raw_results = []

missing = 0

for bandwidth in bandwidths:
    for multiplier in sample_multipliers:
        for trial in range(15):

            trial_folder = (
                folder_paths
                / f"{bandwidth}-{multiplier}-{trial}"
            )

            json_path = trial_folder / "results.json"


            if not json_path.exists():
                print(f"Missing: {json_path}")
                missing += 1
                continue


            with open(json_path, "r") as f:
                result = json.load(f)


            result["bandwidth"] = bandwidth
            result["sample_multiplier"] = multiplier
            result["trial"] = trial

            result["mosaic_accuracy"] = result["results"]["mosaic_accuracy"]
            result["baseline_accuracy"] = result["results"]["baseline_accuracy"]
            result["improvement"] = result["results"]["difference"]

            result["seed"] = result["seed"]
            result["train_samples"] = result["dataset"]["train_samples"]
            result["augmented_train_samples"] = result["dataset"]["augmented_train_samples"]
            result["synthetic_samples"] = result["augmentation"]["synthetic_samples"]
            raw_results.append(result)



df = pd.DataFrame(raw_results)

metric = "improvement"

summary = (df.groupby(["bandwidth", "sample_multiplier"])[metric].agg(["mean", "std", "min", "max", "median", "count"]).reset_index())

summary["range"] = (summary["max"] - summary["min"])

iqr = (df.groupby(["bandwidth", "sample_multiplier"])[metric].quantile([0.25, 0.75]).unstack())


iqr["IQR"] = (iqr[0.75] - iqr[0.25])


summary = summary.merge(iqr["IQR"], on=["bandwidth","sample_multiplier"])

summary["stability_score"] = (summary["mean"] - summary["std"])

output = ( ROOT / "analysis" / "SonyAIBO")

df.to_csv(output / "raw_trials.csv",index=False)

summary.to_csv(output / "summary_statistics.csv", index=False )