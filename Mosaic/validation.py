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


# This file is for validation and is called upon by the main mosaic function.

import numbers
import numpy as np

def validate_input(D, d, n_samples, T, bandwidth, random_state):
    try:
        len(D)
    except TypeError:
        raise TypeError("D must be an array-like object")
    if len(D) < 2:
        raise ValueError(f"The number of samples must be greater or equal to 2. Got {len(D)}")
    try:
        len(D[0])
    except TypeError:
        raise TypeError("Each sample in D must be array-like")
    if T is None:
        T = len(D[0])
    if not isinstance(T, int) or isinstance(T, bool):
        raise TypeError(f"T must be a positive integer above 1. Got {type(T).__name__}")
    elif T <= 1:
        raise ValueError(f"T must be a positive integer above 1. Got {T}")

    if not isinstance(d, int) or isinstance(d, bool):
        raise TypeError(f"d must be a positive integer that is greater or equal to 1. Got {type(d).__name__}")
    elif d < 1:
        raise ValueError(f"d must be a positive integer that is greater or equal to 1. Got {d}")

    if not isinstance(n_samples, int) or isinstance(n_samples, bool):
        raise TypeError(f"The number of samples to generate must be a positive integer greater or equal to 1. Got {type(n_samples).__name__}")
    elif n_samples < 1:
        raise ValueError(f"The number of samples to generate must be a positive integer greater or equal to 1. Got {n_samples}")

    if bandwidth is not None:
        if not isinstance(bandwidth, numbers.Real) or isinstance(bandwidth, bool):
            raise TypeError(f"The bandwidth must be a positive real number. Got {type(bandwidth).__name__}")
        elif bandwidth <= 0:
            raise ValueError(f"The bandwidth must be a positive real number. Got {bandwidth}")

    if random_state is not None:
        if not isinstance(random_state, int) or isinstance(random_state, bool):
            raise TypeError(
                f"random_state must be a non-negative integer or None. Got {type(random_state).__name__}"
            )
        elif random_state < 0:
            raise ValueError(
                f"random_state must be a non-negative integer or None. Got {random_state}"
            )
    
    for sample_idx, sample in enumerate(D):
        if len(sample) != T:
            raise ValueError(f"The length of all samples must be the same. Your first sample's length was {T}, but sample {sample_idx + 1}'s length was {len(sample)}")
        for time_idx, timepoint in enumerate(sample):
            if len(timepoint) != d:
                raise ValueError(f"The dimensionality of every timepoint must be the same. Timepoint {time_idx + 1} in sample {sample_idx + 1} had a dimensionality of {len(timepoint)} but the provided dimensionality for all samples was {d}")

    return T