"""
datasets.py - CW2: the classes that know about each data set.

Dataset          the parent class: everything both data sets have in common
EarthquakeData   a child class: cleans the USGS earthquake data with the Week 8 functions
StormData        a child class: knows how to clean the NOAA storm data

The parent does the shared work once. Each child only writes its own clean() method,
because that is the only part that is different.
"""

from io import StringIO
from pathlib import Path

import pandas as pd
import requests

import fetch_data          # the Week 8 earthquake code, not changed

PROJECT_FOLDER = Path(__file__).parent.parent
DATA_FOLDER = PROJECT_FOLDER / "DATA"
IMAGE_FOLDER = PROJECT_FOLDER / "images"


class Dataset:
    """One data set: where it comes from, where it is stored and what its values may be."""

    def __init__(self, name, table, csv_name, url, params, group_by, measure, limits, about, image_name):
        self.name = name                              # the name shown on the screen
        self.table = table                            # the name of its table in the database
        self.csv_path = DATA_FOLDER / csv_name        # the file it is saved in
        self.url = url
        self.params = params
        self.group_by = group_by                      # the first text column shown on the Dashboard
        self.measure = measure                        # the most important number column
        self.limits = limits                          # {column: (lowest, highest)} allowed
        self.about = about                            # one sentence for the home page
        self.image_path = IMAGE_FOLDER / image_name   # the picture for the home page

    def download(self):
        """Ask the internet for the data. Returns the reply, or None if something went wrong."""
        try:
            response = requests.get(self.url, params=self.params, timeout=30)
            response.raise_for_status()               # turns 404, 500 ... into an error
            return response
        except requests.RequestException as error:
            print(f"Could not get the {self.name} data:", error)
            return None

    def clean(self, response):
        """Turn the reply into a tidy table. Each child class writes its own version."""
        raise NotImplementedError("Each data set needs its own clean() method.")

    def refresh(self):
        """Download, clean and save. Returns the number of rows (0 = failed, the old file is kept)."""
        response = self.download()
        if response is None:
            return 0
        try:
            df = self.clean(response)
        except (KeyError, ValueError, TypeError) as error:
            print(f"The {self.name} data was not in the expected format:", repr(error))
            return 0
        self.csv_path.parent.mkdir(exist_ok=True)
        df.to_csv(self.csv_path, index=False)
        return len(df)

    def check_values(self, values):
        """Check what a user typed. Returns an error message, or "" if everything is fine."""
        for column, value in values.items():
            if isinstance(value, str) and value.strip() == "":
                return f"{column} cannot be empty."
            if column in self.limits:
                lowest, highest = self.limits[column]
                if not lowest <= value <= highest:
                    return f"{column} must be between {lowest} and {highest}."
        return ""


class EarthquakeData(Dataset):
    """The 500 most recent earthquakes of magnitude 2.5 or more (USGS)."""

    def __init__(self):
        super().__init__(
            name="Earthquakes",
            table="earthquakes",
            csv_name="raw.csv",
            url=fetch_data.URL,
            params=fetch_data.PARAMS,
            group_by="mag_type",
            measure="mag",
            limits={"mag": (-2, 10), "depth_km": (-10, 800), "significance": (0, 3000), "tsunami": (0, 1)},
            about="500 recent earthquakes of magnitude 2.5 or more. Source: USGS Earthquake API.",
            image_name="earthquake.jpg",
        )

    def clean(self, response):
        """The reply is JSON. The Week 8 functions already know how to tidy it, so we use them again."""
        table = fetch_data.make_table(response.json(), fetch_data.RECORDS_KEY)
        return fetch_data.tidy_data(table)


class StormData(Dataset):
    """Atlantic storms from 1975 to 2024 (NOAA's HURDAT2 records, shared by the dplyr project)."""

    def __init__(self):
        super().__init__(
            name="Storms",
            table="storms",
            csv_name="storms.csv",
            url="https://raw.githubusercontent.com/tidyverse/dplyr/v1.2.1/data-raw/storms.csv",
            params=None,
            group_by="category",
            measure="wind_knots",
            limits={"year": (1850, 2100), "days": (0, 60), "wind_knots": (0, 220), "pressure_mb": (850, 1050)},
            about="Atlantic storms from 1975 to 2024, one row for each storm. Source: NOAA HURDAT2, shared by the dplyr project.",
            image_name="storm.jpg",
        )

    def clean(self, response):
        """The reply is a CSV with many rows for each storm (one every 6 hours). We want one row per storm."""
        df = pd.read_csv(StringIO(response.text))
        df = df.dropna(subset=["name", "wind", "pressure"])
        df["date"] = pd.to_datetime(df[["year", "month", "day", "hour"]])

        # storm names are used again in later years, so a storm is a name AND a year
        storms = df.groupby(["name", "year"], as_index=False).agg(
            first_seen=("date", "min"),
            last_seen=("date", "max"),
            category=("category", "max"),
            wind_knots=("wind", "max"),               # the strongest wind it reached
            pressure_mb=("pressure", "min"),          # the lowest pressure (lower = stronger storm)
        )
        storms = storms.sort_values("first_seen", ascending=False)

        length = storms["last_seen"] - storms["first_seen"]
        storms["days"] = (length.dt.total_seconds() / 86400).round(1)
        storms["month"] = storms["first_seen"].dt.strftime("%m %b")      # "09 Sep" sorts correctly
        storms["start_date"] = storms["first_seen"].dt.strftime("%Y-%m-%d")
        storms["category"] = storms["category"].apply(
            lambda number: "Not a hurricane" if pd.isna(number) else f"Category {int(number)}"
        )
        return storms[["name", "year", "month", "start_date", "days", "category", "wind_knots", "pressure_mb"]]


# One object of each class. The rest of the app uses this list,
# so adding a third data set means one new class and one new item here.
DATASETS = [EarthquakeData(), StormData()]


def get_dataset(name):
    """Find a data set object by the name shown on the screen."""
    for dataset in DATASETS:
        if dataset.name == name:
            return dataset
    raise ValueError(f"Unknown data set: {name}")
