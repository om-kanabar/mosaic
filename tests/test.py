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

from Mosaic import Mosaic
import numpy as np
from pathlib import Path


filepath = Path(__file__).resolve().parent.parent / ".." / "experiments" / "SonyAIBO" / "Data" / "SonyAIBORobotSurface2_TRAIN.ts"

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

X_class_1 = X[y == 1]

A = Mosaic(X_class_1, 1, len(X_class_1), random_seed=2029092806)
B = Mosaic(X_class_1, 1, len(X_class_1), random_seed=2029092806)

print(np.array_equal(A, B))