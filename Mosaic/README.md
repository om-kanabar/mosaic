<!-- Copyright (c) 2026-2027 Om Kanabar
Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License. -->


# Mosaic Implementation

## Overview

All files use variable and function names based on the mathematical formulation of the algorithm. See docs/definitions.md for the definitions and notation of each variable.


This directory contains the open-source implementation of the Mosaic time-series data augmentation algorithm.

Mosaic generates synthetic time-series samples by learning statistical patterns from existing data and sampling new sequences while preserving important temporal characteristics. To see the exact mathematical definition look at [mosaic/docs/algorithim.md](../docs/algorithim.md)

## Input Requirements

- All samples must have the same temporal length; i.e., each sample must contain the same number of time steps along the time axis.
- All samples must have the same dimensionality; i.e., each sample must contain the same number of variables/features.
- All samples must be regularly sampled.