# Copyright (c) 2026 Om Kanabar

from mosaic import Mosaic

D_3 = [[[1,1],[2,4],[4,6],[2,5]],[[5,3],[6,5],[9,2],[10,-5]]]

Z_3 = Mosaic(D_3, 2, n_samples=1, random_seed=43)
print(Z_3)