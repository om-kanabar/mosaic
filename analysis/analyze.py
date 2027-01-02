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

import numpy as np
import seaborn as sns
import pandas as pd
import time
import matplotlib.pyplot as plt
import ptitprince as pt
from experiments.Wafer import testing as wafer_testing
from experiments.SonyAIBO import testing as aibo_testing
from pathlib import Path
from sklearn.metrics import pairwise_distances
import scipy.stats as stats
from statsmodels.tsa.stattools import acf

start = time.perf_counter()

elim_trial = "semis"  # Change this to "finals" or "semis" depending on the trial you want to analyze

ROOT = Path(__file__).resolve().parent.parent

# folder_name = f"SonyAIBO-{elim_trial}"

folder_name = "Wafers-prelims"

stats_path = ROOT / "analysis" / folder_name / "summary_statistics.csv"

summary = pd.read_csv(stats_path)

numeric_columns = ["bandwidth", "sample_multiplier", "mean", "std", "max", "median", "count", "range", "Q1", "Q2", "Q3", "IQR", "stability_score"]

ranked = summary.sort_values(by=["mean", "stability_score", "median", "mode", "IQR", "range", "Q3", "Q2", "Q1", "std", "random_tiebreaker"], ascending=[False, False, False, False, True, True, False, False, False, True, False])

# Load raw trials
raw_path = ROOT / "analysis" / folder_name / "raw_trials.csv"
raw = pd.read_csv(raw_path)

# Select final configuration (change these)
best_bandwidth = 0.003
best_multiplier = 1

selected = raw[
    (raw["bandwidth"] == best_bandwidth) &
    (raw["sample_multiplier"] == best_multiplier)
].copy()


# Format for raincloud
plot_data = pd.DataFrame({
    "Method": ["Mosaic Improvement"] * len(selected),
    "Improvement": selected["improvement"]
})


# Raincloud

plot_data = pd.DataFrame({
    "Method": (
        ["Baseline"] * len(selected) +
        ["Mosaic"] * len(selected)
    ),
    "Accuracy": (
        selected["baseline_accuracy"].tolist() +
        selected["mosaic_accuracy"].tolist()
    )
})


plt.figure(figsize=(7,5))

# plot_points = plot_data.sample(
#     n=100,
#     random_state=42
# )

pt.RainCloud(
    x="Method", # type: ignore
    y="Accuracy", # type: ignore
    data=plot_data,
    width_viol=0.6,
    width_box=0.15,
    orient="v",
    alpha=0.6,
    point_size=3,
    rain_alpha=0.2
)

baseline_median = plot_data.loc[plot_data["Method"] == "Baseline", "Accuracy"].median()

plt.axhline(baseline_median, alpha=0.6, linestyle="-.")

plt.ylabel("Accuracy")
plt.xlabel("")
plt.title("Baseline vs Mosaic Accuracy Distribution")

plt.tight_layout()

plt.savefig(
    ROOT / "analysis" / folder_name / "raincloud_accuracy.png",
    dpi=300,
    bbox_inches="tight"
)

# Improvment rainplot

improvement_data = pd.DataFrame({
    "Method": ["Mosaic Improvement"] * len(selected),
    "Improvement": selected["improvement"]
})

plt.figure(figsize=(7,5))

pt.RainCloud(
    x="Method", # type: ignore
    y="Improvement", # type: ignore
    data=improvement_data,
    width_viol=0.6,
    width_box=0.15,
    orient="v",
    alpha=0.6,
    point_size=3,
    rain_alpha=0.2
)

plt.axhline(0, alpha = 0.6, linestyle="-.")

plt.ylabel("Accuracy Improvement (Mosaic - Baseline)")
plt.xlabel("")
plt.title("Mosaic Improvement Distribution")

plt.tight_layout()

plt.savefig(
    ROOT / "analysis" / folder_name / "raincloud_improvement.png",
    dpi=300,
    bbox_inches="tight"
)

# Wasserstein distance plot

raw_data = ROOT / "experiments" / "Wafer" / "Data" / "Wafer_TRAIN.ts"

X_TRAIN, y_TRAIN = aibo_testing._preprocessing(raw_data)

best_bandwidth = 0.003
best_percentage = 1.0

scores = selected["improvement"]

target = scores.quantile(0.5) # Change this to the desired quantile (e.g., 0.5 for median, 0.75 for 75th percentile)
index = (scores - target).abs().idxmin()
median_seed = (int(selected.loc[index, "seed"]))

best_index = scores.idxmax()
best_seed = (int(selected.loc[best_index, "seed"]))


_, _, synthetic_X, synthetic_y = wafer_testing._augmentation(X_TRAIN, y_TRAIN, median_seed, best_bandwidth, best_percentage)

classes = np.unique(y_TRAIN)

for cls in classes:

    real_class = X_TRAIN[y_TRAIN == cls].flatten()
    synthetic_class = synthetic_X[synthetic_y == cls].flatten()

    distance = stats.wasserstein_distance(real_class, synthetic_class)

    plt.figure(figsize=(8,5))

    sns.kdeplot(real_class, fill=True, label="Real")

    sns.kdeplot(synthetic_class, fill=True, label="Mosaic Synthetic")

    plt.title(f"Class {cls} Distribution Comparison\n" f"Wasserstein Distance = {distance:.4f}")

    plt.xlim(-2, 2)

    plt.xlabel("Feature Value")
    plt.ylabel("Density")

    plt.legend()
    plt.tight_layout()

    plt.savefig(
            ROOT / "analysis" / folder_name / f"class_{cls}_seed_{median_seed}_wasserstein.png",
        dpi=300,
        bbox_inches="tight"
    )

# Nearest-Neighbor Distance Histogram

seed_names = ["Median Accuracy", "Best Accuracy"]

for index, seed in enumerate([median_seed, best_seed]):
    _, _, synthetic_X, synthetic_y = wafer_testing._augmentation(X_TRAIN, y_TRAIN, seed, best_bandwidth, best_percentage)
    real_flat = X_TRAIN.reshape(len(X_TRAIN), -1)
    synthetic_flat = synthetic_X.reshape(len(synthetic_X), -1)

    distances = pairwise_distances(synthetic_flat, real_flat, metric="euclidean")

    nearest_distances = distances.min(axis=1)

    plt.figure(figsize=(8,5))

    sns.histplot( nearest_distances, bins=30, kde=True)

    plt.xlabel(f"Distance to Nearest Real Sample")
    plt.ylabel("Count")

    plt.title(f"Synthetic Sample Nearest Neighbor Distance\n" f"{seed_names[index]}")

    plt.savefig(
        ROOT / "analysis" / folder_name / f"nearest-neighbor-distance-{seed_names[index]}.png",
        dpi=300,
        bbox_inches="tight"
    )



# Remove feature dimension if univariate

_, _, synthetic_X, synthetic_y = wafer_testing._augmentation(X_TRAIN, y_TRAIN, median_seed, best_bandwidth, best_percentage)
real_series = X_TRAIN[:, :, 0]
synthetic_series = synthetic_X[:, :, 0]

time_axis = np.arange(real_series.shape[1])

plt.figure(figsize=(10,5))

# Real spaghetti
for series in real_series:
    plt.plot(
        time_axis,
        series,
        color="blue",
        alpha=0.15
    )

# Synthetic spaghetti
for series in synthetic_series:
    plt.plot(
        time_axis,
        series,
        color="orange",
        alpha=0.15
    )

# Quantile envelopes

real_q25 = np.percentile(real_series, 25, axis=0)
real_q75 = np.percentile(real_series, 75, axis=0)

synthetic_q25 = np.percentile(synthetic_series, 25, axis=0)
synthetic_q75 = np.percentile(synthetic_series, 75, axis=0)


plt.fill_between(time_axis, real_q25, real_q75, alpha=0.3, label="Real IQR")

plt.fill_between(time_axis, synthetic_q25, synthetic_q75, alpha=0.3, label="Mosaic IQR")


plt.xlabel("Time Step")
plt.ylabel("Value")
plt.title("Real vs Mosaic Time-Series Distribution")

plt.legend()
plt.tight_layout()

plt.savefig(
    ROOT / "analysis" / folder_name / "spaghetti-plot-median-seed.png",
    dpi=300,
    bbox_inches="tight"
)

# Autocorrelation Function (ACF) Comparison

real_acfs = []
synthetic_acfs = []

for series in real_series:
    real_acfs.append(acf(series, nlags=20))

for series in synthetic_series:
    synthetic_acfs.append(acf(series, nlags=20))


real_acfs = np.array(real_acfs)
synthetic_acfs = np.array(synthetic_acfs)


lags = np.arange(real_acfs.shape[1])


plt.figure(figsize=(8,5))


plt.plot(
    lags,
    real_acfs.mean(axis=0),
    label="Real"
)

plt.plot(
    lags,
    synthetic_acfs.mean(axis=0),
    label="Mosaic Synthetic"
)


plt.xlabel("Lag")
plt.ylabel("Autocorrelation")
plt.title("Temporal Dependency Preservation of Median Accuracy Mosaic Samples")

plt.legend()
plt.tight_layout()

plt.savefig(
    ROOT / "analysis" /  folder_name / "autocorrelation-median-seed.png",
    dpi=300,
    bbox_inches="tight"
)

print(f"Elapsed: {time.perf_counter() - start:.4f} seconds")

plt.show()