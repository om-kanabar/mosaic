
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

from pathlib import Path
import time

import torch
import torch.nn as nn
from torch.utils.data import TensorDataset
import numpy as np

from Mosaic import Mosaic
import experiments.SonyAIBO.testing as testing

def _augmentation(X, y, seed, bandwidth, percentage):
    X_class_1 = X[y == -1]
    X_class_2 = X[y == 1]

    synthetic_1 = Mosaic(X_class_1, 1, round(percentage*len(X_class_1)), bandwidth=bandwidth, random_seed=seed,)
    synthetic_2 = Mosaic(X_class_2, 1, round(percentage*len(X_class_2)), bandwidth=bandwidth, random_seed=seed)

    synthetic_X = np.concatenate((synthetic_1, synthetic_2),axis=0) # type: ignore
    synthetic_y_1 = np.full(len(synthetic_1), -1)
    synthetic_y_2 = np.full(len(synthetic_2), 1)

    synthetic_y = np.concatenate((synthetic_y_1, synthetic_y_2),axis=0)

    X_train_augmented = np.concatenate((X, synthetic_X),axis=0)
    y_train_augmented = np.concatenate((y, synthetic_y),axis=0)

    return X_train_augmented, y_train_augmented, synthetic_X, synthetic_y

def _convert_data(X, y):
    X_tensor = torch.tensor(X, dtype=torch.float32)
    X_tensor = X_tensor.transpose(1, 2)

    y_tensor = torch.tensor(
        (y == 1).astype(np.int64),
        dtype=torch.long,
    )

    return TensorDataset(X_tensor, y_tensor)


class TimeSeriesCNN(nn.Module):
    def __init__(self, input_length):
        super().__init__()

        self.network = nn.Sequential(
            nn.Conv1d(1, 16, kernel_size=5),
            nn.ReLU(),
            nn.MaxPool1d(2),

            nn.Conv1d(16, 32, kernel_size=5),
            nn.ReLU(),
            nn.MaxPool1d(2),
        )

        with torch.no_grad():
            dummy = torch.zeros(1, 1, input_length)
            n_features = self.network(dummy).flatten(1).shape[1]

        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(n_features, 32),
            nn.ReLU(),
            nn.Linear(32, 2),
        )

    def forward(self, x):
        x = self.network(x)
        return self.classifier(x)

def eval_mosaic(bandwidth, percentage, run=None, seed=None):

    overall_start = time.perf_counter()

    print("=" * 60)
    print("Starting Mosaic Evaluation")
    print("=" * 60)

    if run is None:
        run = input("Trial number ")

    if seed is None:
        seed = testing._select_seed()
    else:
        seed = testing._select_seed(seed)

    print(f"Run: {run}")
    print(f"Seed: {seed}")
    print(f"Bandwidth: {bandwidth}")
    print(f"Augmentation Percentage: {percentage}")

    cwd = Path(__file__).parent

    training_path = cwd / "Data" / "Wafer_TRAIN.ts"
    testing_path = cwd / "Data" / "Wafer_TEST.ts"

    print("\nLoading datasets...")

    X_TRAIN, y_TRAIN = testing._preprocessing(training_path)
    X_TEST, y_TEST = testing._preprocessing(testing_path)

    print(f"Training shape: {X_TRAIN.shape}")
    print(f"Testing shape:  {X_TEST.shape}")

    print("\nGenerating Mosaic samples...")

    mosaic_start = time.perf_counter()

    X_TRAIN_augmented, y_TRAIN_augmented, synthetic_X, synthetic_y = _augmentation(X_TRAIN, y_TRAIN, seed, bandwidth, percentage)

    mosaic_time = time.perf_counter() - mosaic_start
    print(f"Mosaic completed in {mosaic_time:.2f} seconds")

    print(f"Synthetic samples: {len(synthetic_X)}")
    print(f"Original training samples: {len(X_TRAIN)}")
    print(f"Augmented training samples: {len(X_TRAIN_augmented)}")

    print("\nConverting to PyTorch datasets...")

    TRAIN_augmented_data = _convert_data(X_TRAIN_augmented, y_TRAIN_augmented)
    TRAIN_reg_data = _convert_data(X_TRAIN, y_TRAIN)
    TEST_data = _convert_data(X_TEST, y_TEST)

    print("Initializing models...")

    torch.manual_seed(seed)
    base_model = TimeSeriesCNN(152)

    augment_model = TimeSeriesCNN(152)
    augment_model.load_state_dict(base_model.state_dict())

    reg_model = TimeSeriesCNN(152)
    reg_model.load_state_dict(base_model.state_dict())

    print("\nTraining Mosaic model...")
    augment_model = testing._train_model(augment_model, TRAIN_augmented_data, seed)

    print("Training baseline model...")
    reg_model = testing._train_model(reg_model, TRAIN_reg_data, seed)

    print("\nEvaluating models...")

    augment_accuracy, augment_predictions, augment_labels = testing._evaluate_model(augment_model, TEST_data)

    reg_accuracy, reg_predictions, reg_labels = testing._evaluate_model(reg_model, TEST_data)

    print(f"Mosaic Accuracy:   {augment_accuracy:.4f}")
    print(f"Baseline Accuracy: {reg_accuracy:.4f}")
    print(f"Difference:        {augment_accuracy - reg_accuracy:+.4f}")

    trial_dir = cwd / "experiments" / f"trial-{run}"
    weight_dir = trial_dir / "weights"

    weight_dir.mkdir(parents=True, exist_ok=True)

    print("\nSaving models and results...")

    torch.save(augment_model.state_dict(), weight_dir / "mosaic.pth")
    torch.save(reg_model.state_dict(), weight_dir / "baseline.pth")

    results = testing._create_results(run, seed, augment_accuracy, reg_accuracy, len(X_TRAIN), len(X_TEST), len(X_TRAIN_augmented), name = "Wafer")

    testing._save_results(trial_dir / "results.json", results)

    print("Done.")
    print("=" * 60)

    print(f"Overall Runtime: {overall_start:.2f} s")

    return results
