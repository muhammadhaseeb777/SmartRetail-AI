"""SmartRetail AI Flask website. Run with: python app.py"""
from pathlib import Path
import math

import joblib
import pandas as pd
from flask import Flask, render_template, request
from project_utils import FEATURES

ROOT = Path(__file__).resolve().parent
app = Flask(__name__)
model = joblib.load(ROOT / "model.joblib")
data = pd.read_csv(ROOT / "data/clean_data.csv", dtype={"code": str})

def options(column, limit=30):
    return data[column].dropna().value_counts().head(limit).index.tolist()

def page_context():
    return {
        "total": len(data),
        "classes": data["popularity_class"].value_counts().to_dict(),
        "categories": options("category"),
        "packages": options("packaging"),
        "units": ["ml", "cl", "l", "g", "kg", "mg", "unknown"],
    }

def make_features(form):
    name = form.get("product_name", "").strip()
    brand = form.get("brand", "").strip()
    category = form.get("category", "").strip()
    packaging = form.get("packaging", "").strip()
    if not name or not category or not brand or not packaging:
        raise ValueError("Please enter the product name, brand, category and packaging.")
    if any(len(v) > 120 for v in [name, brand, category, packaging]):
        raise ValueError("Please keep each text field under 120 characters.")
    unit = form.get("quantity_unit", "unknown")
    if unit not in page_context()["units"]:
        raise ValueError("Please select a valid quantity unit.")
    quantity = form.get("quantity_value", "").strip()
    quantity = float(quantity) if quantity else float("nan")
    if form.get("quantity_value", "").strip() and (not math.isfinite(quantity) or quantity <= 0):
        raise ValueError("Quantity must be a positive number or left blank.")
    counts = {}
    for field in ["category_count", "label_count", "country_count"]:
        value = int(form.get(field, "0") or "0")
        if value < 0 or value > 200:
            raise ValueError("Counts must be between 0 and 200.")
        counts[field] = value
    brands = [part.strip() for part in brand.split(",") if part.strip()]
    return {
        "category": category, "brand": brands[0].lower(), "packaging": packaging,
        "quantity_unit": unit, "quantity_value": quantity, **counts,
        "brand_count": len(brands), "name_length": len(name),
    }

@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    error = None
    form = request.form
    if request.method == "GET" and request.args.get("demo") == "1":
        sample = data[(data["quantity_value"].notna()) & (data["brand_count"] == 1)
                      & (data["packaging"] != "unknown")].iloc[0]
        form = {"product_name": sample["product_name"], "brand": sample["brand"],
                "category": sample["category"], "packaging": sample["packaging"],
                "quantity_value": sample["quantity_value"], "quantity_unit": sample["quantity_unit"],
                "category_count": sample["category_count"], "label_count": sample["label_count"],
                "country_count": sample["country_count"]}
    if request.method == "POST":
        try:
            features = make_features(request.form)
            frame = pd.DataFrame([features], columns=FEATURES)
            prediction = model.predict(frame)[0]
            probabilities = model.predict_proba(frame)[0]
            result = {"class": prediction, "scores": [
                {"name": str(label), "percent": round(float(score) * 100, 1)}
                for label, score in zip(model.classes_, probabilities)
            ]}
        except (ValueError, TypeError, IndexError):
            error = "Please check the product details and enter valid numbers."
    return render_template("home.html", result=result, error=error,
                           form=form, **page_context())

@app.route("/analytics")
def analytics():
    counts = data["popularity_class"].value_counts()
    class_bars = [{"name": label, "count": int(counts.get(label, 0)),
                   "width": round(100 * counts.get(label, 0) / len(data), 1)}
                  for label in ["Low", "Medium", "High"]]
    categories = data["category"].value_counts().head(8)
    category_bars = [{"name": label, "count": int(count),
                      "width": round(100 * count / categories.max(), 1)}
                     for label, count in categories.items()]
    return render_template("analytics.html", class_bars=class_bars,
                           category_bars=category_bars, **page_context())

@app.route("/about")
def about():
    return render_template("about.html", **page_context())

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
