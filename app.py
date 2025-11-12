# app.py
from fastapi import FastAPI, Query, Response
from fastapi.responses import StreamingResponse
from services.gdp import get_latest_gdp, get_gdp_series, get_gdp_last_n_years

from io import BytesIO
import matplotlib
matplotlib.use("Agg")  # headless backend for servers
import matplotlib.pyplot as plt
from datetime import datetime
app = FastAPI(title="Econ API", version="0.1.0")

@app.get("/")
def root():
    return {"ok": True, "docs": "/docs"}

@app.get("/gdp/latest")
def gdp_latest():
    return get_latest_gdp()

@app.get("/gdp")
def gdp_series(
    start_date: str | None = Query(None, description="YYYY-MM-DD"),
    end_date: str | None = Query(None, description="YYYY-MM-DD"),
):
    return get_gdp_series(start_date, end_date)

@app.get("/gdp/plot", response_class=StreamingResponse)
def gdp_plot(years: int = Query(10, ge=1, le=100)):
    """
    Return a PNG line chart of GDP for the last `years` years.
    Use like: /gdp/plot?years=10
    """
    data = get_gdp_last_n_years(years)
    # filter out None values and parse dates
    dates = []
    values = []
    for row in data:
        if row["value"] is not None:
            # FRED dates are like '2024-10-01'
            dates.append(datetime.strptime(row["date"], "%Y-%m-%d"))
            values.append(row["value"])

    # make the plot
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(dates, values)
    ax.set_title(f"GDP (last {years} years)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Billions of dollars (quarterly SAAR)")
    ax.grid(True)

    # render to PNG bytes
    buf = BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    buf.seek(0)
    return StreamingResponse(buf, media_type="image/png")
