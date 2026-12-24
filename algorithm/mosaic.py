# Copyright (c) 2026 Om Kanabar

# This file uses variable and function names based on the mathematical formulation of the algorithm. See docs/definitions.md for the definitions and notation of each variable.

from .validation import validate_input
import numpy as np

def Mosaic(D, dimensions, n_samples = 100, T = None, bandwidth = None, random_seed = None, save_seed = False):
    T = validate_input(D, dimensions, n_samples, T, bandwidth)
    if random_seed is None: 
        random_seed = np.random.SeedSequence().entropy

    # This is for reproducibility 
    rng = np.random.default_rng(random_seed)

    D = np.asarray(D, dtype=float)
    if D.ndim != 3:
        raise ValueError("D must have shape (n, T, d)")

    X = np.transpose(D, (1, 0, 2))

    synthetic_data = []
    
    for _ in range(n_samples):
        z = []
        index = rng.integers(0, len(X[0]))
        z_1 = X[0][index]
        z.append(z_1)

        for p in range(1, T):

            d_m = []

            for i in X[p-1]:
                d_m.append(np.linalg.norm(z[p-1]-i))

            if bandwidth is not None:
                current_bandwidth = bandwidth
            else:
                current_bandwidth = np.std(d_m)

            if current_bandwidth == 0:
                z_p = X[p][0]
                z.append(z_p)
                continue
            
            w_m = []

            for distance in d_m:
                w_m.append(np.exp(-(distance**2) / (2 * bandwidth**2)))
 
            w_m = np.array(w_m)
            w_m = w_m/np.sum(w_m)

            m = rng.choice(len(w_m), p=w_m)

            z_p = rng.normal(loc=X[p][m], scale=current_bandwidth, size=dimensions)

            z.append(z_p)

        synthetic_data.append(z)

    if save_seed:
        return random_seed, np.asarray(synthetic_data)

    return np.asarray(synthetic_data)