"""
HyperStock: High-Performance Quick-Commerce Data Synthesis Engine
Simulates 60 days of hourly transactions across 50 realistic Indian SKUs.
"""

import os
import json
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
os.makedirs(DATA_DIR, exist_ok=True)

SKU_CATALOG = [
    # 1. Fresh & Dairy (High Velocity, Short Shelf-Life)
    {"sku_id": "SKU-001", "name": "Amul Taaza Toned Milk (1L)", "category": "Dairy & Fresh", "supplier": "Amul Dairy Federation", "unit_price": 56, "unit_cost": 48, "shelf_life_days": 3, "lead_time_hrs": 4, "base_hourly_demand": 32, "perishable": True},
    {"sku_id": "SKU-002", "name": "Amul Gold Full Cream Milk (500ml)", "category": "Dairy & Fresh", "supplier": "Amul Dairy Federation", "unit_price": 34, "unit_cost": 29, "shelf_life_days": 3, "lead_time_hrs": 4, "base_hourly_demand": 26, "perishable": True},
    {"sku_id": "SKU-003", "name": "Country Delight Fresh Malai Paneer (200g)", "category": "Dairy & Fresh", "supplier": "Country Delight", "unit_price": 125, "unit_cost": 102, "shelf_life_days": 4, "lead_time_hrs": 6, "base_hourly_demand": 16, "perishable": True},
    {"sku_id": "SKU-004", "name": "Mother Dairy Classic Dahi (400g)", "category": "Dairy & Fresh", "supplier": "Mother Dairy", "unit_price": 45, "unit_cost": 37, "shelf_life_days": 5, "lead_time_hrs": 4, "base_hourly_demand": 20, "perishable": True},
    {"sku_id": "SKU-005", "name": "Farm Fresh White Eggs (Pack of 6)", "category": "Dairy & Fresh", "supplier": "Kegg Farms", "unit_price": 60, "unit_cost": 48, "shelf_life_days": 10, "lead_time_hrs": 8, "base_hourly_demand": 24, "perishable": True},
    {"sku_id": "SKU-006", "name": "Amul Pasteurised Butter (100g)", "category": "Dairy & Fresh", "supplier": "Amul Dairy Federation", "unit_price": 58, "unit_cost": 50, "shelf_life_days": 90, "lead_time_hrs": 12, "base_hourly_demand": 18, "perishable": False},
    {"sku_id": "SKU-007", "name": "Epigamia Greek Yogurt Strawberry (120g)", "category": "Dairy & Fresh", "supplier": "Drums Food International", "unit_price": 70, "unit_cost": 55, "shelf_life_days": 14, "lead_time_hrs": 12, "base_hourly_demand": 10, "perishable": True},
    {"sku_id": "SKU-008", "name": "Yakult Probiotic Health Drink (5x65ml)", "category": "Dairy & Fresh", "supplier": "Yakult Danone", "unit_price": 90, "unit_cost": 74, "shelf_life_days": 30, "lead_time_hrs": 12, "base_hourly_demand": 9, "perishable": False},
    {"sku_id": "SKU-009", "name": "Milky Mist Cheese Slices (200g)", "category": "Dairy & Fresh", "supplier": "Milky Mist", "unit_price": 145, "unit_cost": 118, "shelf_life_days": 180, "lead_time_hrs": 24, "base_hourly_demand": 8, "perishable": False},
    {"sku_id": "SKU-010", "name": "Amul Masti Spiced Buttermilk (200ml)", "category": "Dairy & Fresh", "supplier": "Amul Dairy Federation", "unit_price": 15, "unit_cost": 12, "shelf_life_days": 60, "lead_time_hrs": 6, "base_hourly_demand": 22, "perishable": False},

    # 2. Beverages & Cold (Surge Velocity, Evening & Midnight Peaks)
    {"sku_id": "SKU-011", "name": "Thums Up Charged Cola (750ml)", "category": "Beverages & Cold", "supplier": "Coca-Cola Beverages", "unit_price": 40, "unit_cost": 32, "shelf_life_days": 180, "lead_time_hrs": 12, "base_hourly_demand": 22, "perishable": False},
    {"sku_id": "SKU-012", "name": "Coca-Cola Zero Sugar (300ml Can)", "category": "Beverages & Cold", "supplier": "Coca-Cola Beverages", "unit_price": 40, "unit_cost": 31, "shelf_life_days": 180, "lead_time_hrs": 12, "base_hourly_demand": 17, "perishable": False},
    {"sku_id": "SKU-013", "name": "Red Bull Energy Drink (250ml)", "category": "Beverages & Cold", "supplier": "Red Bull India", "unit_price": 125, "unit_cost": 98, "shelf_life_days": 365, "lead_time_hrs": 24, "base_hourly_demand": 14, "perishable": False},
    {"sku_id": "SKU-014", "name": "Sleepy Owl Hazelnut Cold Brew (200ml)", "category": "Beverages & Cold", "supplier": "Sleepy Owl Coffee", "unit_price": 130, "unit_cost": 95, "shelf_life_days": 180, "lead_time_hrs": 24, "base_hourly_demand": 9, "perishable": False},
    {"sku_id": "SKU-015", "name": "Baskin Robbins Mississippi Mud (450ml)", "category": "Beverages & Cold", "supplier": "Graviss Foods", "unit_price": 350, "unit_cost": 260, "shelf_life_days": 180, "lead_time_hrs": 12, "base_hourly_demand": 13, "perishable": False},
    {"sku_id": "SKU-016", "name": "Kwality Walls Cornetto Double Choc", "category": "Beverages & Cold", "supplier": "Hindustan Unilever", "unit_price": 45, "unit_cost": 35, "shelf_life_days": 180, "lead_time_hrs": 12, "base_hourly_demand": 19, "perishable": False},
    {"sku_id": "SKU-017", "name": "Paper Boat Alphonso Aamras (250ml)", "category": "Beverages & Cold", "supplier": "Hector Beverages", "unit_price": 35, "unit_cost": 27, "shelf_life_days": 180, "lead_time_hrs": 12, "base_hourly_demand": 15, "perishable": False},
    {"sku_id": "SKU-018", "name": "Bisleri Packaged Mineral Water (1L)", "category": "Beverages & Cold", "supplier": "Bisleri International", "unit_price": 20, "unit_cost": 14, "shelf_life_days": 365, "lead_time_hrs": 6, "base_hourly_demand": 40, "perishable": False},
    {"sku_id": "SKU-019", "name": "Monster Energy Ultra White (350ml)", "category": "Beverages & Cold", "supplier": "Monster Energy", "unit_price": 120, "unit_cost": 92, "shelf_life_days": 365, "lead_time_hrs": 24, "base_hourly_demand": 10, "perishable": False},
    {"sku_id": "SKU-020", "name": "Raw Pressery Tender Coconut Water (200ml)", "category": "Beverages & Cold", "supplier": "Raw Pressery", "unit_price": 60, "unit_cost": 46, "shelf_life_days": 90, "lead_time_hrs": 12, "base_hourly_demand": 16, "perishable": False},

    # 3. Munchies, Snacks & Instant Foods
    {"sku_id": "SKU-021", "name": "Maggi 2-Minute Masala Noodles (Pack of 4)", "category": "Munchies & Snacks", "supplier": "Nestle India", "unit_price": 56, "unit_cost": 46, "shelf_life_days": 270, "lead_time_hrs": 12, "base_hourly_demand": 36, "perishable": False},
    {"sku_id": "SKU-022", "name": "Lay's India's Magic Masala Chips (50g)", "category": "Munchies & Snacks", "supplier": "PepsiCo India", "unit_price": 20, "unit_cost": 16, "shelf_life_days": 120, "lead_time_hrs": 8, "base_hourly_demand": 28, "perishable": False},
    {"sku_id": "SKU-023", "name": "Doritos Cheese Supreme Nachos (60g)", "category": "Munchies & Snacks", "supplier": "PepsiCo India", "unit_price": 30, "unit_cost": 23, "shelf_life_days": 180, "lead_time_hrs": 12, "base_hourly_demand": 20, "perishable": False},
    {"sku_id": "SKU-024", "name": "Cadbury Dairy Milk Silk (150g)", "category": "Munchies & Snacks", "supplier": "Mondelez India", "unit_price": 180, "unit_cost": 148, "shelf_life_days": 240, "lead_time_hrs": 16, "base_hourly_demand": 16, "perishable": False},
    {"sku_id": "SKU-025", "name": "Haldiram's Nagpur Aloo Bhujia (200g)", "category": "Munchies & Snacks", "supplier": "Haldiram Foods", "unit_price": 55, "unit_cost": 44, "shelf_life_days": 180, "lead_time_hrs": 12, "base_hourly_demand": 18, "perishable": False},
    {"sku_id": "SKU-026", "name": "Kurkure Masala Munch (90g)", "category": "Munchies & Snacks", "supplier": "PepsiCo India", "unit_price": 20, "unit_cost": 16, "shelf_life_days": 120, "lead_time_hrs": 8, "base_hourly_demand": 23, "perishable": False},
    {"sku_id": "SKU-027", "name": "Pringles Sour Cream & Onion (107g)", "category": "Munchies & Snacks", "supplier": "Kellogg India", "unit_price": 115, "unit_cost": 88, "shelf_life_days": 365, "lead_time_hrs": 24, "base_hourly_demand": 11, "perishable": False},
    {"sku_id": "SKU-028", "name": "Nestle KitKat 4-Finger (38g)", "category": "Munchies & Snacks", "supplier": "Nestle India", "unit_price": 30, "unit_cost": 24, "shelf_life_days": 240, "lead_time_hrs": 12, "base_hourly_demand": 21, "perishable": False},
    {"sku_id": "SKU-029", "name": "Act II Butter Lovers Popcorn (85g)", "category": "Munchies & Snacks", "supplier": "Agro Tech Foods", "unit_price": 40, "unit_cost": 31, "shelf_life_days": 240, "lead_time_hrs": 12, "base_hourly_demand": 14, "perishable": False},
    {"sku_id": "SKU-030", "name": "Knorr Sweet Corn Veg Soup (44g)", "category": "Munchies & Snacks", "supplier": "Hindustan Unilever", "unit_price": 40, "unit_cost": 32, "shelf_life_days": 365, "lead_time_hrs": 16, "base_hourly_demand": 10, "perishable": False},

    # 4. Bakery & Daily Staples
    {"sku_id": "SKU-031", "name": "English Oven Whole Wheat Bread (400g)", "category": "Bakery & Staples", "supplier": "English Oven", "unit_price": 50, "unit_cost": 41, "shelf_life_days": 3, "lead_time_hrs": 6, "base_hourly_demand": 24, "perishable": True},
    {"sku_id": "SKU-032", "name": "Britannia Daily Fresh White Bread (400g)", "category": "Bakery & Staples", "supplier": "Britannia Industries", "unit_price": 45, "unit_cost": 36, "shelf_life_days": 3, "lead_time_hrs": 6, "base_hourly_demand": 20, "perishable": True},
    {"sku_id": "SKU-033", "name": "The Baker's Dozen Artisanal Sourdough", "category": "Bakery & Staples", "supplier": "The Baker's Dozen", "unit_price": 140, "unit_cost": 108, "shelf_life_days": 4, "lead_time_hrs": 12, "base_hourly_demand": 7, "perishable": True},
    {"sku_id": "SKU-034", "name": "Aashirvaad Superior Sharbati Atta (5kg)", "category": "Bakery & Staples", "supplier": "ITC Limited", "unit_price": 325, "unit_cost": 275, "shelf_life_days": 180, "lead_time_hrs": 24, "base_hourly_demand": 9, "perishable": False},
    {"sku_id": "SKU-035", "name": "Fortune Sunlite Sunflower Oil (1L)", "category": "Bakery & Staples", "supplier": "Adani Wilmar", "unit_price": 145, "unit_cost": 122, "shelf_life_days": 270, "lead_time_hrs": 24, "base_hourly_demand": 12, "perishable": False},
    {"sku_id": "SKU-036", "name": "Tata Salt Vacuum Evaporated (1kg)", "category": "Bakery & Staples", "supplier": "Tata Consumer Products", "unit_price": 28, "unit_cost": 22, "shelf_life_days": 720, "lead_time_hrs": 24, "base_hourly_demand": 16, "perishable": False},
    {"sku_id": "SKU-037", "name": "India Gate Super Basmati Rice (1kg)", "category": "Bakery & Staples", "supplier": "KRBL Limited", "unit_price": 185, "unit_cost": 152, "shelf_life_days": 720, "lead_time_hrs": 24, "base_hourly_demand": 8, "perishable": False},
    {"sku_id": "SKU-038", "name": "Tata Tea Gold Leaf Tea (500g)", "category": "Bakery & Staples", "supplier": "Tata Consumer Products", "unit_price": 310, "unit_cost": 260, "shelf_life_days": 365, "lead_time_hrs": 24, "base_hourly_demand": 10, "perishable": False},
    {"sku_id": "SKU-039", "name": "Nescafe Classic Instant Coffee (100g)", "category": "Bakery & Staples", "supplier": "Nestle India", "unit_price": 340, "unit_cost": 280, "shelf_life_days": 540, "lead_time_hrs": 24, "base_hourly_demand": 9, "perishable": False},
    {"sku_id": "SKU-040", "name": "Sugar Free Gold Sweetener (100 Pellets)", "category": "Bakery & Staples", "supplier": "Zydus Wellness", "unit_price": 85, "unit_cost": 68, "shelf_life_days": 720, "lead_time_hrs": 24, "base_hourly_demand": 6, "perishable": False},

    # 5. Personal Care, Home & Hygiene
    {"sku_id": "SKU-041", "name": "Surf Excel Matic Front Load Liquid (1L)", "category": "Home & Hygiene", "supplier": "Hindustan Unilever", "unit_price": 240, "unit_cost": 195, "shelf_life_days": 720, "lead_time_hrs": 36, "base_hourly_demand": 7, "perishable": False},
    {"sku_id": "SKU-042", "name": "Dettol Liquid Handwash Refill (1500ml)", "category": "Home & Hygiene", "supplier": "Reckitt Benckiser", "unit_price": 199, "unit_cost": 155, "shelf_life_days": 720, "lead_time_hrs": 36, "base_hourly_demand": 8, "perishable": False},
    {"sku_id": "SKU-043", "name": "Pampers All-Round Diaper Pants M (30 count)", "category": "Home & Hygiene", "supplier": "Procter & Gamble", "unit_price": 499, "unit_cost": 395, "shelf_life_days": 1080, "lead_time_hrs": 48, "base_hourly_demand": 5, "perishable": False},
    {"sku_id": "SKU-044", "name": "Colgate Total Advanced Toothpaste (150g)", "category": "Home & Hygiene", "supplier": "Colgate-Palmolive", "unit_price": 135, "unit_cost": 105, "shelf_life_days": 720, "lead_time_hrs": 24, "base_hourly_demand": 9, "perishable": False},
    {"sku_id": "SKU-045", "name": "Origami 3-Ply Paper Towels (2 Rolls)", "category": "Home & Hygiene", "supplier": "Origami Papers", "unit_price": 120, "unit_cost": 90, "shelf_life_days": 1080, "lead_time_hrs": 24, "base_hourly_demand": 8, "perishable": False},
    {"sku_id": "SKU-046", "name": "Harpic Power Plus Toilet Cleaner (1L)", "category": "Home & Hygiene", "supplier": "Reckitt Benckiser", "unit_price": 190, "unit_cost": 150, "shelf_life_days": 720, "lead_time_hrs": 24, "base_hourly_demand": 7, "perishable": False},
    {"sku_id": "SKU-047", "name": "Whisper Ultra Clean XL+ (30 count)", "category": "Home & Hygiene", "supplier": "Procter & Gamble", "unit_price": 380, "unit_cost": 295, "shelf_life_days": 1080, "lead_time_hrs": 36, "base_hourly_demand": 9, "perishable": False},
    {"sku_id": "SKU-048", "name": "Vim Dishwash Gel Lemon (750ml)", "category": "Home & Hygiene", "supplier": "Hindustan Unilever", "unit_price": 155, "unit_cost": 122, "shelf_life_days": 720, "lead_time_hrs": 24, "base_hourly_demand": 9, "perishable": False},
    {"sku_id": "SKU-049", "name": "Goodknight Gold Flash Mosquito Refill", "category": "Home & Hygiene", "supplier": "Godrej Consumer Products", "unit_price": 85, "unit_cost": 65, "shelf_life_days": 720, "lead_time_hrs": 24, "base_hourly_demand": 10, "perishable": False},
    {"sku_id": "SKU-050", "name": "Godrej Aer Pocket Fragrance Gel", "category": "Home & Hygiene", "supplier": "Godrej Consumer Products", "unit_price": 60, "unit_cost": 45, "shelf_life_days": 720, "lead_time_hrs": 24, "base_hourly_demand": 8, "perishable": False}
]

def generate_quick_commerce_dataset(days=60):
    np.random.seed(42)
    start_date = datetime.now() - timedelta(days=days)
    hourly_records = []

    hourly_curve = {
        0: 0.8, 1: 0.4, 2: 0.1, 3: 0.05, 4: 0.05, 5: 0.15,
        6: 0.6, 7: 1.8, 8: 2.6, 9: 2.4, 10: 1.6, 11: 1.1,
        12: 1.0, 13: 0.9, 14: 0.8, 15: 0.9, 16: 1.2, 17: 1.9,
        18: 2.2, 19: 2.5, 20: 2.3, 21: 2.0, 22: 1.9, 23: 1.4
    }

    cat_modifiers = {
        "Dairy & Fresh": {7: 1.6, 8: 1.8, 9: 1.5, 18: 1.2},
        "Beverages & Cold": {14: 1.3, 21: 1.5, 22: 1.7, 23: 1.8, 0: 1.6},
        "Munchies & Snacks": {17: 1.4, 21: 1.6, 22: 1.8, 23: 1.9, 0: 1.6},
        "Bakery & Staples": {8: 1.5, 9: 1.4, 19: 1.3},
        "Home & Hygiene": {11: 1.2, 12: 1.2, 16: 1.2}
    }

    current_time = start_date
    end_time = datetime.now()
    rain_days = set(np.random.choice(days, size=6, replace=False))

    timestamps = []
    while current_time < end_time:
        timestamps.append(current_time)
        current_time += timedelta(hours=1)

    for ts in timestamps:
        hour = ts.hour
        dow = ts.weekday()
        day_idx = (ts - start_date).days
        is_rain = day_idx in rain_days

        base_mult = hourly_curve.get(hour, 1.0)
        weekend_mult = 1.35 if dow in [5, 6] else 1.0

        for sku in SKU_CATALOG:
            cat = sku["category"]
            cat_hour_mult = cat_modifiers.get(cat, {}).get(hour, 1.0)
            
            rain_mult = 1.0
            if is_rain:
                if cat == "Munchies & Snacks": rain_mult = 1.65
                elif cat == "Beverages & Cold" and "Ice Cream" in sku["name"]: rain_mult = 0.55

            lambda_demand = sku["base_hourly_demand"] * base_mult * cat_hour_mult * weekend_mult * rain_mult
            actual_demand = max(0, int(np.random.poisson(lambda_demand)))

            hourly_records.append({
                "timestamp": ts,
                "date": ts.strftime("%Y-%m-%d"),
                "hour": hour,
                "day_of_week": dow,
                "is_weekend": int(dow in [5, 6]),
                "is_rain": int(is_rain),
                "sku_id": sku["sku_id"],
                "sku_name": sku["name"],
                "category": cat,
                "supplier": sku["supplier"],
                "unit_price": sku["unit_price"],
                "unit_cost": sku["unit_cost"],
                "perishable": int(sku["perishable"]),
                "shelf_life_days": sku["shelf_life_days"],
                "lead_time_hrs": sku["lead_time_hrs"],
                "demand": actual_demand,
                "gmv": actual_demand * sku["unit_price"]
            })

    df = pd.DataFrame(hourly_records)
    parquet_path = os.path.join(DATA_DIR, "hourly_demand.parquet")
    df.to_parquet(parquet_path, index=False)

    # Current Inventory Snapshot
    current_inventory = []
    for sku in SKU_CATALOG:
        sku_recent = df[df["sku_id"] == sku["sku_id"]].tail(168)
        mean_hourly = sku_recent["demand"].mean()
        std_hourly = sku_recent["demand"].std()

        # Near-stockout hero SKUs for demo
        if sku["sku_id"] in ["SKU-001", "SKU-003", "SKU-011", "SKU-021"]:
            current_stock = int(mean_hourly * 1.2)
        else:
            current_stock = int(np.random.uniform(0.9, 1.4) * mean_hourly * np.random.choice([4, 8, 14, 20]))

        days_to_expire = int(np.random.uniform(1, sku["shelf_life_days"]))

        current_inventory.append({
            "sku_id": sku["sku_id"],
            "sku_name": sku["name"],
            "category": sku["category"],
            "supplier": sku["supplier"],
            "unit_price": sku["unit_price"],
            "unit_cost": sku["unit_cost"],
            "lead_time_hrs": sku["lead_time_hrs"],
            "shelf_life_days": sku["shelf_life_days"],
            "days_to_expire": days_to_expire,
            "current_stock": current_stock,
            "mean_hourly_demand": round(mean_hourly, 2),
            "std_hourly_demand": round(std_hourly, 2)
        })

    inv_df = pd.DataFrame(current_inventory)
    inv_parquet_path = os.path.join(DATA_DIR, "current_inventory.parquet")
    inv_df.to_parquet(inv_parquet_path, index=False)

    catalog_json_path = os.path.join(DATA_DIR, "sku_catalog.json")
    with open(catalog_json_path, "w", encoding="utf-8") as f:
        json.dump(SKU_CATALOG, f, indent=2)

    return df, inv_df

if __name__ == "__main__":
    generate_quick_commerce_dataset()
