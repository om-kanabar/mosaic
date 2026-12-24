Copyright (c) 2026 Om Kanabar. See the License file within this folder for more details.

# Mosaic Implementation

## Overview

All files use variable and function names based on the mathematical formulation of the algorithm. See docs/definitions.md for the definitions and notation of each variable.


This directory contains the open-source implementation of the Mosaic time-series data augmentation algorithm.

Mosaic generates synthetic time-series samples by learning statistical patterns from existing data and sampling new sequences while preserving important temporal characteristics. To see the exact mathematical definition look at [mosaic/docs/algorithim.md](../docs/algorithim.md)

## Input Requirements

- All samples must have the same temporal length; i.e., each sample must contain the same number of time steps along the time axis.
- All samples must have the same dimensionality; i.e., each sample must contain the same number of variables/features.
- All samples must be regularly sampled.