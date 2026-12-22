# Copyright (c) 2026 Om Kanabar
# This file is for validation and is called upon by the main mosaic function.

def validate_input(D, d, T = None):
    try:
        len(D)
    except TypeError:
        raise TypeError("D must be an array-like object")
    if len(D) < 2:
        raise ValueError(f"The number of samples must be greater or equal to 2. Got {len(D)}")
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

    

    for sample_idx, sample in enumerate(D):
        if len(sample) != T:
            raise ValueError(f"The length of all samples must be the same. Your first sample's length was {T}, but sample {sample_idx + 1}'s length was {len(sample)}")
        for time_idx, timepoint in enumerate(sample):
            if len(timepoint) != d:
                raise ValueError(f"The dimensionality of every timepoint must be the same. Timepoint {time_idx + 1} in sample {sample_idx + 1} had a dimensionality of {len(timepoint)} but the provided dimensionality for all samples was {d}")