# Earthquake and Storm Data App

A Streamlit web app about two kinds of natural disaster. Users register and log in, then search, chart and edit real earthquake and storm data. An optional AI page answers questions about the data.

**Live app:** https://earthquake-and-storm-data.streamlit.app/

<img src="images/earthquake.jpg" alt="Road broken by the 2018 Anchorage earthquake" width="49%">
<img src="images/storm.jpg" alt="Hurricane Michael seen from space" width="49%">

## Features

- Register and log in (passwords are hashed with bcrypt, never stored as plain text)
- Switch between two data sets in the sidebar: **Earthquakes** and **Storms**
- **Data** page: search, filter and sort
- **Dashboard** page: headline numbers, bar charts and the answer to a question about the data
- **Manage** page: add, edit and delete rows, with checks on what is typed
- **Ask AI** page (optional, needs an API key)

## Install

You need Python 3.11 or newer.

```
git clone https://github.com/yasir97j/CST1510_CW2.git
cd CST1510_CW2
python -m pip install -r requirements.txt
```

On a Mac, type `python3` instead of `python`.

## Run

```
python -m streamlit run main.py
```

The app opens in your browser. Register an account, then log in. The database is created and filled the first time the app runs.

To download newer data (optional; this replaces any rows you added or edited):

```
python fetch_data.py
python fetch_storms.py
python load_data.py
```

To use the Ask AI page, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and put your own key in it. That file is listed in `.gitignore` and must never be uploaded.

## Test

```
python -m pytest
```

There are 23 tests. They need no internet and no API key.

## Structure

| File | Job |
|---|---|
| `main.py` | home page: pictures, register and log in |
| `pages/` | the Data, Dashboard, Manage and Ask AI pages |
| `app_model/datasets.py` | the classes `Dataset`, `EarthquakeData` and `StormData`: download, clean and check the data |
| `app_model/records.py` | the class `RecordTable`: create, read, update and delete rows |
| `app_model/users.py` | register, log in and password hashing |
| `app_model/db.py`, `schema.py` | connect to the database and create the tables |
| `app_model/session.py` | who is logged in and which data set is chosen |
| `app_model/ai.py` | sends a question and a summary of the data to the AI |
| `fetch_data.py` | downloads new earthquake data into `DATA/raw.csv` |
| `fetch_storms.py` | downloads new storm data into `DATA/storms.csv` |
| `load_data.py` | copies the CSV files into the database |
| `tests/` | the automatic tests |
| `auth.py` | the Week 9 version of login (text file). Kept to show progress, not used by the app |

## Data sources

- **Earthquakes:** USGS Earthquake Catalog API, https://earthquake.usgs.gov/fdsnws/event/1/
- **Storms:** NOAA National Hurricane Center, HURDAT2, https://www.nhc.noaa.gov/data/#hurdat, downloaded as a CSV from the dplyr project, https://github.com/tidyverse/dplyr

## Pictures

Both pictures come from US government agencies and are free to use.

- **Earthquake:** Vine Road near Wasilla, Alaska, after the 2018 Anchorage earthquake. Photo by Rob Witter, U.S. Geological Survey. https://www.usgs.gov/media/images/2018-anchorage-earthquake-overflight-photo-1-120318
- **Storm:** Hurricane Michael approaching the Gulf Coast, 10 October 2018. GOES-East satellite image by NOAA NESDIS STAR. https://www.nesdis.noaa.gov/news/hurricane-insights-noaa-satellites

## Known limits

- On Streamlit Community Cloud the database is not permanent. New accounts and edits can be lost when the app restarts.
- The storm data covers the Atlantic only and stops at 2024.

## Use of GenAI

Claude was used to help write the data set and table classes, the storm data set, the extra tests and edit the heading and grammar of this README.
