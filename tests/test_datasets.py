"""
tests/test_datasets.py - CW2: checks for the data set classes and the login wall.

No internet is needed. FakeReply stands in for the real website (this is called mocking).

Run them from the CST1510_CW2 folder:  python -m pytest
"""

import requests
from streamlit.testing.v1 import AppTest

from app_model import datasets
from app_model.datasets import PROJECT_FOLDER, EarthquakeData, StormData

STORM_CSV = """name,year,month,day,hour,wind,pressure,category
Amy,1975,6,27,0,25,1013,NA
Amy,1975,6,28,0,60,990,NA
Zed,1980,9,1,0,70,980,1
Zed,1980,9,3,0,100,950,3
Zed,1986,8,1,0,40,1000,NA
"""


class FakeReply:
    """Pretends to be the reply that requests.get gives us."""

    def __init__(self, json_data=None, text=""):
        self.json_data = json_data
        self.text = text

    def raise_for_status(self):
        pass

    def json(self):
        return self.json_data


def one_earthquake(mag):
    """One earthquake, in the same shape that the USGS website sends."""
    return {
        "properties": {"mag": mag, "place": "Testville", "time": 0, "magType": "ml", "sig": 100, "tsunami": 0},
        "geometry": {"coordinates": [10.0, 20.0, 5.5]},
    }


# ---- cleaning --------------------------------------------------------------------

def test_storm_rows_become_one_row_per_storm():
    df = StormData().clean(FakeReply(text=STORM_CSV))
    assert len(df) == 3                                    # Amy 1975, Zed 1980 and Zed 1986
    zed = df[(df["name"] == "Zed") & (df["year"] == 1980)].iloc[0]
    assert zed["wind_knots"] == 100                        # the highest wind
    assert zed["pressure_mb"] == 950                       # the lowest pressure
    assert zed["category"] == "Category 3"
    assert zed["days"] == 2.0


def test_weak_storm_is_labelled_not_a_hurricane():
    df = StormData().clean(FakeReply(text=STORM_CSV))
    assert df[df["name"] == "Amy"].iloc[0]["category"] == "Not a hurricane"


def test_earthquake_without_a_magnitude_is_removed():
    reply = FakeReply({"features": [one_earthquake(4.5), one_earthquake(None)]})
    df = EarthquakeData().clean(reply)
    assert len(df) == 1
    assert df.iloc[0]["depth_km"] == 5.5
    assert df.iloc[0]["time"] == "1970-01-01 00:00:00"     # 0 milliseconds is the start of 1970


# ---- when the download goes wrong ----------------------------------------------------

def test_no_internet_keeps_the_old_file(tmp_path, monkeypatch):
    def broken_get(*args, **kwargs):
        raise requests.ConnectionError("no internet")

    monkeypatch.setattr(datasets.requests, "get", broken_get)
    earthquakes = EarthquakeData()
    earthquakes.csv_path = tmp_path / "old.csv"
    earthquakes.csv_path.write_text("old data")
    assert earthquakes.refresh() == 0
    assert earthquakes.csv_path.read_text() == "old data"


def test_unexpected_format_does_not_crash(tmp_path, monkeypatch):
    monkeypatch.setattr(datasets.requests, "get", lambda *args, **kwargs: FakeReply({"message": "sorry"}))
    earthquakes = EarthquakeData()
    earthquakes.csv_path = tmp_path / "new.csv"
    assert earthquakes.refresh() == 0
    assert not earthquakes.csv_path.exists()


# ---- checking what the user typed ------------------------------------------------------

def test_values_outside_the_limits_are_refused():
    earthquakes = EarthquakeData()
    assert earthquakes.check_values({"mag": 10}) == ""             # 10 is the highest allowed
    assert "between" in earthquakes.check_values({"mag": 10.1})    # just above it


def test_empty_text_is_refused():
    assert "empty" in StormData().check_values({"name": "   "})


# ---- the login wall ----------------------------------------------------------------------

def test_logged_out_user_is_stopped():
    page = AppTest.from_file(str(PROJECT_FOLDER / "pages" / "1_Data.py"), default_timeout=30).run()
    assert "Please log in first" in page.warning[0].value
    assert len(page.dataframe) == 0                        # no data was shown
