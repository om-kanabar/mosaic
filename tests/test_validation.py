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

# This data is intentionally faulty to check validation

# This has one timepoint with 3 dimensions instead of 2
D_1 = [[[1,1],[2,4,6],[4,6],[2,5]],[[5,3],[6,5],[9,2],[10,-5]]]

# Z_1 = Mosaic(D_1, 2, n_samples=1, random_seed=42)
# print(Z_1)

# This dataset has one sample with one extra timepoint

D_2 = [[[1,1],[2,4],[4,6],[2,5]],[[5,3],[6,5],[9,2],[10,-5],[-5,-20]]]

# print(Z_2)

# This dataset has no errors
D_3 = [[[1,1],[2,4],[4,6],[2,5]],[[5,3],[6,5],[9,2],[10,-5]]]

# Testing to see other errors related to inputs

# Mosaic(D_3, -2, n_samples=1, random_seed=42)

# Mosaic(D_3, "hi", n_samples=1, random_seed=42)

# Mosaic(D_3, 2, n_samples=3.4, random_seed=42)

# Mosaic(D_3, 3.5, n_samples=2, random_seed=42)

# Mosaic(D_3, 2, n_samples="hi", random_seed=42)

# Mosaic(D_3, 2, n_samples=-29, random_seed=42)

# Mosaic(D_3, 2, n_samples=2, random_seed=-3764012375890)

# Mosaic(D_3, 2, n_samples = 1, T=-1, bandwidth = None, random_seed= 42, save_seed=False)

# Mosaic(D_3, 2, n_samples = 1, T="Hi", bandwidth = None, random_seed= 42, save_seed=False)

# Mosaic(D_3, 2, n_samples = 1, T=5, bandwidth = None, random_seed= 42, save_seed=False) ## BUg WITH VALIDATION!!!! NEED TO CHECK T!!!!!! The length of all samples must be the same. Your first sample's length was 5, but sample 1's length was 4

# Mosaic(D_3, 2, n_samples = 1, T=None, bandwidth = -1, random_seed= 42, save_seed=False)

# Mosaic(D_3, 2, n_samples = 1, T=None, bandwidth = "hi", random_seed= 42, save_seed=False)