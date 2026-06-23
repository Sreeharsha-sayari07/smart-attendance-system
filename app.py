# app.py
# Day 3 — Flask Dashboard
# Shows live attendance data from CSV
# Run separately from main.py: python app.py

from flask import Flask, render_template, jsonify
import csv
import os

app = Flask(__name__)

CSV_PATH = os.path.join("logs", "attendance.csv")

def read_attendance():
    """Read attendance CSV and return as list of dicts."""
    records = []

    if not os.path.exists(CSV_PATH):
        return records

    with open(CSV_PATH, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append(row)

    # Most recent first
    return list(reversed(records))

@app.route("/")
def dashboard():
    records = read_attendance()
    total = len(records)
    unique_people = len(set(r["Name"] for r in records))
    return render_template("dashboard.html",
                           records=records,
                           total=total,
                           unique_people=unique_people)

@app.route("/api/attendance")
def api_attendance():
    """JSON endpoint for live polling."""
    return jsonify(read_attendance())

if __name__ == "__main__":
    app.run(debug=True, port=5000)