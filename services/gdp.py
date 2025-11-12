import os
import requests
from dotenv import load_dotenv
from fastapi import HTTPException
from datetime import datetime, timedelta

#the api for this : #https://api.stlouisfed.org/fred/series/observations?series_id=GDP&api_key=YOUR_FRED_KEY&file_type=json

# use our epi key and the base url for to get FRED data
load_dotenv()
FRED_API_KEY = os.getenv("FRED_API_KEY")
FRED_OBS_URL = "https://api.stlouisfed.org/fred/series/observations"

#Method that is used to call the fred api and get our data
def _fred_get(params: dict) -> dict:
    if not FRED_API_KEY:
        raise HTTPException(status_code=500, detail="FRED_API_KEY missing. Set it in .env")
    p = {"api_key": FRED_API_KEY, "file_type": "json", **params}
    r = requests.get(FRED_OBS_URL, params=p, timeout=30) # this is where we make the request
    if r.status_code != 200: # status code 200 is good ! everythign else is bad
        raise HTTPException(status_code=502, detail=f"FRED error {r.status_code}: {r.text[:200]}")
    return r.json() #returns the data in json format

# get the latest GDP from the returns data - this is under observations in the json data
def get_latest_gdp() -> dict:
    data = _fred_get({"series_id": "GDP"}) # used to get the data from fred - put the json in a pythong data structure call data 
    obs = data.get("observations", []) # if no obversations return empty list
    valid = []
    # llp through the obeservation, partse what we want 
    for o in reversed(obs):
        v = o.get("value")
        if v not in (None, ".", ""):
            try:
                valid.append({"date": o["date"], "value": float(v)})
            except ValueError:
                continue
            if len(valid) == 2:
                break
    if not valid:
        raise HTTPException(status_code=404, detail="No GDP data found")

    latest = valid[0]
    result = {
        "series_id": "GDP",
        "date": latest["date"],
        "value": latest["value"],
        "units": "Billions of dollars (quarterly SAAR)",
        "source": "FRED"
    }
    #get the q uarterly percent change if we have the previous value
    if len(valid) == 2:
        prev = valid[1]
        pct = ((latest["value"] - prev["value"]) / prev["value"]) * 100.0
        result.update({
            "previous_date": prev["date"],
            "previous_value": prev["value"],
            "quarterly_percent_change": round(pct, 2)
        })
    return result

#uses a start and end date to get a series of gdp data
{
  "series_id": "GDP",
  "units": "Billions of dollars (quarterly SAAR)",
  "observations": [
    {
      "date": "2024-10-01",
      "value": 27375.5,
      "qoq": 1.25,
      "yoy": 3.52
    },
    {
      "date": "2025-01-01",
      "value": 27920.8,
      "qoq": 1.99,
      "yoy": 3.91
    }
  ]
}

