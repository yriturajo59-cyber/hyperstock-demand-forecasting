"""
HyperStock: Dynamic Inventory Optimizer & Safety Stock Engine
Calculates statistical Safety Stock (99.5% SLA), Reorder Points (ROP), and 4-Quadrant Risk Classification.
"""

import os
import numpy as np
import pandas as pd

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))

def optimize_inventory():
    """Computes dynamic safety stock, ROP, stockout hours remaining, and 4-quadrant risk status."""
    inv_df = pd.read_parquet(os.path.join(DATA_DIR, "current_inventory.parquet"))
    forecast_df = pd.read_parquet(os.path.join(DATA_DIR, "forecast_results.parquet"))

    # Sum next 24h forecasted demand per SKU
    f24 = forecast_df.groupby("sku_id")["predicted_demand"].sum().reset_index()
    f24.rename(columns={"predicted_demand": "forecast_demand_24h"}, inplace=True)

    merged = pd.merge(inv_df, f24, on="sku_id")

    # 1. Dynamic Safety Stock Formula: SS = Z * sqrt(L * sigma_D^2 + D^2 * sigma_L^2)
    # Z = 2.58 for 99.5% Service Level SLA
    Z = 2.58
    sigma_L = 1.0 # 1 hour variance in supplier transit

    merged["safety_stock"] = merged.apply(
        lambda r: int(np.ceil(
            Z * np.sqrt(r["lead_time_hrs"] * (r["std_hourly_demand"] ** 2) + (r["mean_hourly_demand"] ** 2) * (sigma_L ** 2))
        )),
        axis=1
    )

    # 2. Dynamic Reorder Point (ROP) = (D_hourly * LeadTime_hrs) + SafetyStock
    merged["reorder_point"] = merged.apply(
        lambda r: int(np.ceil((r["mean_hourly_demand"] * r["lead_time_hrs"]) + r["safety_stock"])),
        axis=1
    )

    # 3. Hours of Inventory Remaining
    merged["hours_remaining"] = merged.apply(
        lambda r: round(r["current_stock"] / max(0.5, r["mean_hourly_demand"]), 1),
        axis=1
    )

    # 4. Recommended Order Quantity (ROQ) = max(0, ROP * 2 - current_stock)
    merged["recommended_reorder_qty"] = merged.apply(
        lambda r: max(0, int(r["reorder_point"] * 1.8 - r["current_stock"])),
        axis=1
    )

    # 5. 4-Quadrant Risk Matrix Classification
    def classify_risk(r):
        if r["hours_remaining"] <= 2.5:
            return "CRITICAL_STOCKOUT_RISK"
        elif r["current_stock"] <= r["reorder_point"]:
            return "REORDER_TRIGGERED"
        elif r["shelf_life_days"] <= 4 and r["days_to_expire"] <= 1.5 and r["current_stock"] > r["mean_hourly_demand"] * 12:
            return "SPOILAGE_RISK"
        else:
            return "OPTIMAL_STOCK"

    merged["risk_quadrant"] = merged.apply(classify_risk, axis=1)

    # Financial Exposure at Risk
    merged["gmv_at_risk"] = merged.apply(
        lambda r: round(r["forecast_demand_24h"] * r["unit_price"], 2) if r["risk_quadrant"] == "CRITICAL_STOCKOUT_RISK" else 0.0,
        axis=1
    )

    # Save to Parquet
    opt_path = os.path.join(DATA_DIR, "optimized_inventory.parquet")
    merged.to_parquet(opt_path, index=False)
    return merged
