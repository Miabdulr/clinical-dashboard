import os
from datetime import datetime

import pandas as pd
import plotly.express as px
from flask import Flask, render_template, request, redirect, url_for, flash

ALLOWED_EXTENSIONS = {"csv"}

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_DIR
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10MB


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def try_parse_datetime(df: pd.DataFrame) -> tuple[pd.DataFrame, str | None]:
    """
    Attempt to find and parse a likely datetime column.
    Returns updated df and the chosen datetime column name (or None).
    """
    candidates = [c for c in df.columns if "date" in c.lower() or "time" in c.lower() or "timestamp" in c.lower()]
    for col in candidates:
        try:
            parsed = pd.to_datetime(df[col], errors="coerce", utc=False)
            if parsed.notna().mean() > 0.7:  # at least 70% parse success
                df[col] = parsed
                return df, col
        except Exception:
            continue

    # fallback: try first column
    first = df.columns[0]
    try:
        parsed = pd.to_datetime(df[first], errors="coerce", utc=False)
        if parsed.notna().mean() > 0.7:
            df[first] = parsed
            return df, first
    except Exception:
        pass

    return df, None


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        flash("No file part found.")
        return redirect(url_for("index"))

    file = request.files["file"]
    if file.filename == "":
        flash("No file selected.")
        return redirect(url_for("index"))

    if not allowed_file(file.filename):
        flash("Only .csv files are supported.")
        return redirect(url_for("index"))

    # Save with timestamp to avoid collisions
    safe_name = file.filename.replace(" ", "_")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    saved_name = f"{stamp}_{safe_name}"
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], saved_name)
    file.save(filepath)

    return redirect(url_for("dashboard", filename=saved_name))


@app.route("/dashboard/<filename>", methods=["GET"])
def dashboard(filename):
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    if not os.path.exists(filepath):
        flash("Uploaded file not found.")
        return redirect(url_for("index"))

    try:
        df = pd.read_csv(filepath)
    except Exception as e:
        flash(f"Could not read CSV: {e}")
        return redirect(url_for("index"))

    if df.empty:
        flash("CSV is empty.")
        return redirect(url_for("index"))

    df.columns = [c.strip() for c in df.columns]

    # datetime detection
    df, dt_col = try_parse_datetime(df)

    # numeric columns for plotting
    numeric_cols = df.select_dtypes(include="number").columns.tolist()

    # pick a default y column
    default_y = numeric_cols[0] if numeric_cols else None

    # build plots
    plots = {}

    if numeric_cols:
        if dt_col:
            # Time series for default_y
            ts = px.line(df.sort_values(dt_col), x=dt_col, y=default_y, title=f"Trend: {default_y}")
            plots["timeseries"] = ts.to_html(full_html=False, include_plotlyjs="cdn")
        # Histogram for default_y
        hist = px.histogram(df, x=default_y, nbins=30, title=f"Distribution: {default_y}")
        plots["histogram"] = hist.to_html(full_html=False, include_plotlyjs=False)

        # Correlation scatter (if >= 2 numeric)
        if len(numeric_cols) >= 2:
            xcol, ycol = numeric_cols[0], numeric_cols[1]
            sc = px.scatter(df, x=xcol, y=ycol, title=f"{ycol} vs {xcol}")
            plots["scatter"] = sc.to_html(full_html=False, include_plotlyjs=False)

    # basic stats
    missing = (df.isna().mean() * 100).round(1).sort_values(ascending=False)
    missing_table = missing.head(12).reset_index()
    missing_table.columns = ["column", "missing_%"]

    summary = df.describe(include="all").transpose().reset_index().rename(columns={"index": "column"})
    summary_preview = summary.head(12).to_dict(orient="records")

    return render_template(
        "dashboard.html",
        filename=filename,
        n_rows=len(df),
        n_cols=len(df.columns),
        columns=df.columns.tolist(),
        numeric_cols=numeric_cols,
        dt_col=dt_col,
        plots=plots,
        missing_table=missing_table.to_dict(orient="records"),
        summary_preview=summary_preview,
    )


if __name__ == "__main__":
    app.run(debug=True)
