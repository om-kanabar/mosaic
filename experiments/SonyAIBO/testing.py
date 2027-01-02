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

import secrets
from pathlib import Path
import numpy as np
from Mosaic import Mosaic
import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader
import json
import os
import random
# import matplotlib.pyplot as plt

def _select_seed(seed=None):
    if seed is None:
        seed = secrets.randbits(31)

    os.environ["PYTHONHASHSEED"] = str(seed)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

    torch.use_deterministic_algorithms(True)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False

    torch.cuda.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)

    return seed


def _preprocessing(filepath):

    y = []
    X = []

    with open(filepath, "r", encoding="utf-8") as file:
        data_started = False

        for line in file:
            line = line.strip()

            if line == "@data":
                data_started = True
                continue

            if not data_started:
                continue

            series, label = line.split(":")

            values = np.array(series.split(","), dtype=float)

            X.append(values.reshape(-1, 1))
            y.append(int(label))

        X = np.array(X)
        y = np.array(y)

    return X, y

def _augmentation(X, y, seed, bandwidth, percentage):
    X_class_1 = X[y == 1]
    X_class_2 = X[y == 2]

    synthetic_1 = Mosaic(X_class_1, 1, round(percentage*len(X_class_1)), bandwidth=bandwidth, random_seed=seed,)
    synthetic_2 = Mosaic(X_class_2, 1, round(percentage*len(X_class_2)), bandwidth=bandwidth, random_seed=seed)

    synthetic_X = np.concatenate((synthetic_1, synthetic_2),axis=0) # type: ignore
    synthetic_y_1 = np.full(len(synthetic_1), 1)
    synthetic_y_2 = np.full(len(synthetic_2), 2)

    synthetic_y = np.concatenate((synthetic_y_1, synthetic_y_2),axis=0)

    X_train_augmented = np.concatenate((X, synthetic_X),axis=0)
    y_train_augmented = np.concatenate((y, synthetic_y),axis=0)

    return X_train_augmented, y_train_augmented, synthetic_X, synthetic_y

def _convert_data(X, y):
    X_tensor = torch.tensor(X, dtype=torch.float32)
    y_tensor = torch.tensor(y - 1, dtype=torch.long)
    X_tensor = X_tensor.transpose(1, 2)
    dataset = TensorDataset(X_tensor, y_tensor)

    return dataset

class TimeSeriesCNN(nn.Module):
    def __init__(self):
        super().__init__()

        self.network = nn.Sequential(
            nn.Conv1d(
                in_channels=1,
                out_channels=16,
                kernel_size=5
            ),
            nn.ReLU(),
            nn.MaxPool1d(2),

            nn.Conv1d(
                in_channels=16,
                out_channels=32,
                kernel_size=5
            ),
            nn.ReLU(),
            nn.MaxPool1d(2)
        )

        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(32 * 13, 32),
            nn.ReLU(),
            nn.Linear(32, 2)
        )

    def forward(self, x):
        x = self.network(x)
        return self.classifier(x)

def _train_model(model, dataset, seed):

    g = torch.Generator()
    g.manual_seed(seed)

    loader = DataLoader(dataset, batch_size=8,shuffle=True, generator=g)

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(),)

    for epoch in range(50):
        model.train()

        for X_batch, y_batch in loader:
            optimizer.zero_grad()

            predictions = model(X_batch)

            loss = criterion(
                predictions,
                y_batch
            )

            loss.backward()
            optimizer.step()

        print(
            epoch,
            loss.item() # type: ignore
        )

    return model


def _evaluate_model(model, dataset):
    model.eval()

    loader = DataLoader(dataset, batch_size=8, shuffle=False )

    predictions = []
    labels = []

    correct = 0
    total = 0

    with torch.no_grad():
        for X_batch, y_batch in loader:
            outputs = model(X_batch)

            predicted = torch.argmax(
                outputs,
                dim=1
            )

            predictions.extend(predicted.numpy())
            labels.extend(y_batch.numpy())

            correct += (predicted == y_batch).sum().item()
            total += y_batch.size(0)

    accuracy = correct / total

    return accuracy, np.array(predictions), np.array(labels)


def _save_results(path, results):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)


def _create_results(trial, seed, augment_accuracy, reg_accuracy, train_samples, test_samples, augmented_samples, name = "SonyAIBORobotSurface2", batch_size = 8):
    return {
        "trial": trial,
        "seed": seed,

        "dataset": {
            "name": name,
            "train_samples": int(train_samples),
            "test_samples": int(test_samples),
            "augmented_train_samples": int(augmented_samples)
        },

        "training": {
            "epochs": 50,
            "batch_size": batch_size,
            "optimizer": "Adam",
            "model": "TimeSeriesCNN"
        },

        "augmentation": {
            "method": "Mosaic",
            "synthetic_samples": int(
                augmented_samples - train_samples
            )
        },

        "results": {
            "mosaic_accuracy": float(augment_accuracy),
            "baseline_accuracy": float(reg_accuracy),
            "difference": float(augment_accuracy - reg_accuracy)
        }
    }

# def _plot_series(X, y, title, samples_per_class=5):

#     plt.figure(figsize=(12, 6))

#     for label in np.unique(y):
#         count = 0

#         for i in range(len(X)):
#             if y[i] == label and count < samples_per_class:
#                 plt.plot(
#                     X[i, :, 0],
#                     label=f"Class {label}"
#                 )
#                 count += 1

#     plt.title(title)
#     plt.xlabel("Time")
#     plt.ylabel("Value")
#     plt.legend()

# def _compare_series(original, synthetic):

#     plt.figure(figsize=(12, 5))

#     plt.plot(
#         original[:, 0],
#         label="Original"
#     )

#     plt.plot(
#         synthetic[:, 0],
#         label="Mosaic"
#     )

#     plt.title("Original vs Mosaic Sample")
#     plt.xlabel("Time")
#     plt.ylabel("Value")
#     plt.legend()

def eval_mosaic(bandwidth, percentage, run = None, seed = None):

    if run is None:
        run = input("Trial number ")

    if seed is None:
        seed = _select_seed()
    else:
        seed = _select_seed(seed)
        
    cwd = Path(__file__).parent

    training_path = cwd / "Data" / "SonyAIBORobotSurface2_TRAIN.ts"
    testing_path = cwd / "Data" / "SonyAIBORobotSurface2_TEST.ts"

    X_TRAIN, y_TRAIN = _preprocessing(training_path)
    X_TEST, y_TEST = _preprocessing(testing_path)

    # _plot_series(X_TRAIN, y_TRAIN, "Original SonyAIBO Training Data")

    X_TRAIN_augmented, y_TRAIN_augmented, synthetic_X, synthetic_y = _augmentation(X_TRAIN, y_TRAIN, seed, bandwidth, percentage)

    # _plot_series(synthetic_X, synthetic_y, "Mosaic Synthetic Data")

    # _compare_series(X_TRAIN[0], synthetic_X[0])

    TRAIN_augmented_data = _convert_data(X_TRAIN_augmented, y_TRAIN_augmented)
    TRAIN_reg_data = _convert_data(X_TRAIN, y_TRAIN)
    TEST_data = _convert_data(X_TEST, y_TEST)

    torch.manual_seed(seed)
    base_model = TimeSeriesCNN()

    augment_model = TimeSeriesCNN()
    augment_model.load_state_dict(base_model.state_dict())

    reg_model = TimeSeriesCNN()
    reg_model.load_state_dict(base_model.state_dict())
    
    augment_model = _train_model(augment_model, TRAIN_augmented_data, seed)
    reg_model = _train_model(reg_model, TRAIN_reg_data, seed)

    trial_dir = cwd / "experiments" / f"trial-{run}"
    weight_dir = trial_dir / "weights"

    weight_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    augment_accuracy, augment_predictions, augment_labels = _evaluate_model(augment_model, TEST_data)

    reg_accuracy, reg_predictions, reg_labels = _evaluate_model(reg_model, TEST_data)

    torch.save(augment_model.state_dict(), weight_dir / "mosaic.pth")

    torch.save(reg_model.state_dict(), weight_dir / "baseline.pth")

    results = _create_results(run, seed, augment_accuracy, reg_accuracy, len(X_TRAIN), len(X_TEST), len(X_TRAIN_augmented))
    
    _save_results( trial_dir / "results.json", results)

    return results

    # plt.show()

# eval_mosaic()