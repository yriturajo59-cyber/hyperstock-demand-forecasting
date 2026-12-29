# HyperStock - Quick-Commerce Demand Forecasting & Safety Stock

Hourly SKU demand forecasting and reorder-planning project built for a quick-commerce dark-store setup (like Blinkit, Zepto, or Instamart).

Live demo: https://hyperstock-login-sayyes.vercel.app

## Why I Built This

Dark stores have tight shelf space and sell a lot of short shelf-life items (milk, bread, paneer, cold drinks). Daily averages miss morning and evening demand spikes, so managers end up either running out during peak hours or writing off expired stock. This project forecasts hourly demand per SKU and turns those forecasts into concrete safety-stock and reorder quantities.

## How It Works

1. **Synthetic demand data (`src/data_engine.py`):** Simulates 60 days of hourly sales across 50 Indian FMCG/dairy/beverage SKUs (~72,000 rows) with hourly peaks, weekend effects, and rain multipliers.
2. **Feature engineering (`src/feature_engineering.py`):** Adds cyclical `sin`/`cos` time features, grouped lags (`1h`, `2h`, `24h`, `168h`), and rolling 24-hour / 7-day mean and volatility features.
3. **Forecasting (`src/forecaster.py`):** Trains an `XGBRegressor` (`n_estimators=180`, `max_depth=6`, `learning_rate=0.045`) using a time-based split (last 7 days held out as test). Outputs 24-hour forecasts with 95% confidence bounds and tracks WAPE, RMSE, and MAE.
4. **Inventory optimization (`src/optimizer.py`):** Computes dynamic safety stock and reorder points using a 99.5% service level (`Z = 2.58`), classifies SKUs into four risk quadrants (`CRITICAL_STOCKOUT_RISK`, `REORDER_TRIGGERED`, `SPOILAGE_RISK`, `OPTIMAL_STOCK`), and estimates GMV at risk.
5. **Utilities:** `src/po_generator.py` builds PDF purchase orders via ReportLab; `src/alert_bot.py` optionally sends Telegram alerts when `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` are set in the environment.

### Safety Stock & Reorder Point Formula

```
Safety Stock = Z * sqrt(L * sigma_D^2 + D^2 * sigma_L^2)
Reorder Point = (D * L) + Safety Stock
```

where `Z = 2.58` (99.5% service level), `L` is supplier lead time in hours, `D` is mean hourly demand, `sigma_D` is hourly demand volatility, and `sigma_L = 1.0` hour transit variance buffer.

## Structure

```
app.py                      # Streamlit + Plotly dashboard
run_dashboard.bat           # Windows shortcut to launch Streamlit
src/
  data_engine.py            # Synthetic dark-store demand generator
  feature_engineering.py    # Lags, rolling stats, cyclical encodings
  forecaster.py             # XGBoost training + 24h forecasting
  optimizer.py              # Safety stock, ROP, risk quadrant tagging
  po_generator.py           # ReportLab B2B purchase order PDF builder
  alert_bot.py              # Optional Telegram alert helper (env-var based)
data/                       # SKU catalog & generated parquet tables
.env.example                # Env vars needed if enabling Telegram alerts
```

## How to Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

If you want Telegram alerts, copy `.env.example` to `.env` and fill in your own bot token and chat ID before running.

## Notes

The dataset is simulated rather than live store POS data, so treat the dashboard as a working prototype and methodology demo. Future improvements would include promotional discount flags, holiday calendars, and per-category asymmetric penalties for perishable vs. non-perishable SKUs.
