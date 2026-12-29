@echo off
title HyperStock Control Tower
echo =====================================================
echo  STARTING HYPERSTOCK QUICK-COMMERCE CONTROL TOWER
echo =====================================================
cd /d "%~dp0"
python -m streamlit run app.py
pause
