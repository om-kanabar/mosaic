# Copyright (c) 2026 Om Kanabar

import secrets
from pathlib import Path
import numpy as np
from mosaic import Mosaic
import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader


def select_seed():
    seed = secrets.randbits(63)
    np.random.seed(seed)
    torch.manual_seed(seed)
   
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    
    return seed


def preprocessing(filepath):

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

def augmentation(X, y, seed):
    X_class_1 = X[y == 1]
    X_class_2 = X[y == 2]

    synthetic_1 = Mosaic(X_class_1, 1, 2*len(X_class_1), random_seed=seed)
    synthetic_2 = Mosaic(X_class_2, 1, 2*len(X_class_2), random_seed=seed)

    synthetic_X = np.concatenate((synthetic_1, synthetic_2),axis=0)
    synthetic_y_1 = np.full(len(synthetic_1), 1)
    synthetic_y_2 = np.full(len(synthetic_2), 2)

    synthetic_y = np.concatenate((synthetic_y_1, synthetic_y_2),axis=0)

    X_train_augmented = np.concatenate((X, synthetic_X),axis=0)
    y_train_augmented = np.concatenate((y, synthetic_y),axis=0)

    return X_train_augmented, y_train_augmented

def convert_data(X, y):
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

def train_model(model, dataset, seed):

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
            loss.item()
        )

    return model


def evaluate_model(model, dataset):
    model.eval()

    loader = DataLoader(dataset, batch_size=8)

    predictions = []
    labels = []

    with torch.no_grad():
        for X_batch, y_batch in loader:
            outputs = model(X_batch)

            predictions.extend(
                torch.argmax(outputs, dim=1).numpy()
            )

            labels.extend(
                y_batch.numpy()
            )

    return np.array(predictions), np.array(labels)