"""
HyperStock: Feature Engineering Pipeline
Computes multi-horizon lag features, rolling statistics, and cyclical time encodings.
"""

import numpy as np
import pandas as pd

def build_forecasting_features(df: pd.DataFrame) -> pd.DataFrame:
    """Creates lag features, rolling statistics, and cyclical encodings for each SKU."""
    df = df.copy()
    df = df.sort_values(by=["sku_id", "timestamp"]).reset_index(drop=True)

    # 1. Cyclical Time Encodings (Hour & Day of Week)
    df["sin_hour"] = np.sin(2 * np.pi * df["hour"] / 24.0)
    df["cos_hour"] = np.cos(2 * np.pi * df["hour"] / 24.0)
    df["sin_dow"] = np.sin(2 * np.pi * df["day_of_week"] / 7.0)
    df["cos_dow"] = np.cos(2 * np.pi * df["day_of_week"] / 7.0)

    # 2. Grouped Lag Features (per SKU)
    grouped = df.groupby("sku_id")["demand"]
    df["lag_1h"] = grouped.shift(1)
    df["lag_2h"] = grouped.shift(2)
    df["lag_24h"] = grouped.shift(24)   # Yesterday same hour
    df["lag_168h"] = grouped.shift(168) # Last week same hour

    # 3. Rolling Statistics
    df["rolling_mean_24h"] = grouped.shift(1).rolling(window=24, min_periods=1).mean().reset_index(0, drop=True)
    df["rolling_mean_7d"] = grouped.shift(1).rolling(window=168, min_periods=1).mean().reset_index(0, drop=True)
    df["rolling_std_7d"] = grouped.shift(1).rolling(window=168, min_periods=1).std().reset_index(0, drop=True)

    # Fill initial warmup NaNs with forward/back-fill
    df = df.bfill().ffill()
    return df
