from flask import Flask, jsonify, request
from flask_cors import CORS
import pandas as pd
import os

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "../data/sample_data.csv")
df   = pd.read_csv(DATA)
df.rename(columns={"state_ut": "state", "total_ipc_crimes": "total_ipc"}, inplace=True)

# ── Route 1: All states for a year ───────────────────────────────────────────
@app.route("/api/states")
def get_states():
    year     = request.args.get("year", 2012, type=int)
    filtered = df[df["year"] == year]
    return jsonify(filtered.to_dict(orient="records"))

# ── Route 2: Top N states by crime type ──────────────────────────────────────
@app.route("/api/top")
def get_top():
    year  = request.args.get("year",  2012,        type=int)
    crime = request.args.get("crime", "total_ipc")
    n     = request.args.get("n",     8,           type=int)
    if crime not in df.columns:
        crime = "total_ipc"
    filtered = df[df["year"] == year].nlargest(n, crime)
    return jsonify(filtered[["state", crime]].to_dict(orient="records"))

# ── Route 3: Year-wise trend ──────────────────────────────────────────────────
@app.route("/api/trend")
def get_trend():
    trend = df.groupby("year").agg(
        total_ipc            = ("total_ipc",            "sum"),
        murder               = ("murder",               "sum"),
        rape                 = ("rape",                 "sum"),
        robbery              = ("robbery",              "sum"),
        crimes_against_women = ("crimes_against_women", "sum"),
        property_crimes      = ("property_crimes",      "sum"),
    ).reset_index()
    return jsonify(trend.to_dict(orient="records"))

# ── Route 4: Summary stats ────────────────────────────────────────────────────
@app.route("/api/summary")
def get_summary():
    year     = request.args.get("year", 2012, type=int)
    filtered = df[df["year"] == year]
    summary  = {
        "total_cases"            : int(filtered["total_ipc"].sum()),
        "total_murder"           : int(filtered["murder"].sum()),
        "total_rape"             : int(filtered["rape"].sum()),
        "crimes_against_women"   : int(filtered["crimes_against_women"].sum()),
        "property_crimes"        : int(filtered["property_crimes"].sum()),
        "highest_crime_state"    : filtered.loc[filtered["total_ipc"].idxmax(), "state"],
        "lowest_crime_state"     : filtered.loc[filtered["total_ipc"].idxmin(), "state"],
        "total_states"           : int(filtered["state"].nunique()),
        "avg_ipc"                : int(filtered["total_ipc"].mean()),
    }
    return jsonify(summary)

# ── Route 5: Crime category breakdown (donut) ─────────────────────────────────
@app.route("/api/breakdown")
def get_breakdown():
    year     = request.args.get("year", 2012, type=int)
    filtered = df[df["year"] == year]
    breakdown = {
        "Murder"              : int(filtered["murder"].sum()),
        "Rape"                : int(filtered["rape"].sum()),
        "Robbery"             : int(filtered["robbery"].sum()),
        "Dacoity"             : int(filtered["dacoity"].sum()),
        "Burglary"            : int(filtered["burglary"].sum()),
        "Theft"               : int(filtered["theft"].sum()),
        "Dowry Deaths"        : int(filtered["dowry_deaths"].sum()),
        "Crimes Against Women": int(filtered["crimes_against_women"].sum()),
    }
    return jsonify(breakdown)

if __name__ == "__main__":
    print("Server starting at http://localhost:5000")
    app.run(debug=True, port=5000)