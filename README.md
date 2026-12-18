\# Earthquake Data App



A Streamlit web app where users register, log in, then explore, chart and edit recent earthquake data. It also has an AI page that answers questions about the data.



\*\*Data:\*\* USGS Earthquake API, https://earthquake.usgs.gov/fdsnws/event/1/



\## Run it



```

python -m pip install -r requirements.txt

python fetch\_data.py        # get the data from the API

python load\_data.py         # put it in the database

streamlit run main.py       # start the app

```



To use the Ask AI page, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and put your key in it (never upload that file).



\## What is in it



| File | Job |

|---|---|

| `fetch\_data.py` | gets the data from the API |

| `load\_data.py` | copies it into the database |

| `main.py`, `pages/` | the Streamlit app |

| `app\_model/` | the code: database, users, data, login state, AI |

