"""
fetch_storms.py - CW2: download the storm data and save it as DATA/storms.csv.

The earthquake data has its own file, fetch_data.py (Week 8).

Run it:  python fetch_storms.py
"""

from app_model.datasets import StormData

if __name__ == "__main__":
    storms = StormData()
    rows = storms.refresh()
    if rows:
        print(f"Saved {rows} rows to {storms.csv_path.name}")
    else:
        print("Not updated, the old file is still there")
