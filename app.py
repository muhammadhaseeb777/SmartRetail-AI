"""SmartRetail AI Flask website."""
import csv
import math
from collections import Counter
from pathlib import Path

from flask import Flask, render_template, request
from forest_runtime import Forest

ROOT = Path(__file__).resolve().parent
app = Flask(__name__)
model = Forest(ROOT / "forest.json.gz")
with (ROOT / "data/clean_data.csv").open(encoding="utf-8-sig", newline="") as stream:
    data = list(csv.DictReader(stream))


def options(column, limit=30):
    return [key for key, _ in Counter(row[column] for row in data if row[column]).most_common(limit)]


def page_context():
    return {
        "total": len(data),
        "classes": dict(Counter(row["popularity_class"] for row in data)),
        "categories": options("category"),
        "packages": options("packaging"),
        "units": ["ml", "cl", "l", "g", "kg", "mg", "unknown"],
    }


def make_features(form):
    name = form.get("product_name", "").strip()
    brand = form.get("brand", "").strip()
    category = form.get("category", "").strip()
    packaging = form.get("packaging", "").strip()
    if not all([name, brand, category, packaging]) or any(len(v) > 120 for v in [name, brand, category, packaging]):
        raise ValueError("Please check the text fields.")
    unit = form.get("quantity_unit", "unknown")
    if unit not in page_context()["units"]:
        raise ValueError("Invalid unit.")
    quantity = form.get("quantity_value", "").strip()
    quantity = float(quantity) if quantity else float("nan")
    if form.get("quantity_value", "").strip() and (not math.isfinite(quantity) or quantity <= 0):
        raise ValueError("Invalid quantity.")
    counts = {}
    for field in ["category_count", "label_count", "country_count"]:
        value = int(form.get(field, "0") or "0")
        if not 0 <= value <= 200:
            raise ValueError("Invalid count.")
        counts[field] = value
    brands = [part.strip() for part in brand.split(",") if part.strip()]
    if not brands:
        raise ValueError("Invalid brand.")
    return {
        "category": category, "brand": brands[0].lower(), "packaging": packaging,
        "quantity_unit": unit, "quantity_value": quantity, **counts,
        "brand_count": len(brands), "name_length": len(name),
    }


@app.route("/", methods=["GET", "POST"])
def home():
    result = error = None
    form = request.form
    if request.method == "GET" and request.args.get("demo") == "1":
        form = next(row for row in data if row["quantity_value"] and row["brand_count"] == "1"
                    and row["packaging"] != "unknown")
    if request.method == "POST":
        try:
            scores = model.predict_proba(make_features(request.form))
            best = max(range(len(scores)), key=scores.__getitem__)
            result = {"class": model.classes_[best], "scores": [
                {"name": label, "percent": round(score * 100, 1)}
                for label, score in zip(model.classes_, scores)]}
        except (ValueError, TypeError, IndexError, OverflowError):
            error = "Please check the product details and enter valid numbers."
    return render_template("home.html", result=result, error=error, form=form, **page_context())


@app.route("/analytics")
def analytics():
    counts = Counter(row["popularity_class"] for row in data)
    class_bars = [{"name": label, "count": counts[label], "width": round(100 * counts[label] / len(data), 1)}
                  for label in ["Low", "Medium", "High"]]
    categories = Counter(row["category"] for row in data).most_common(8)
    category_bars = [{"name": label, "count": count, "width": round(100 * count / categories[0][1], 1)}
                     for label, count in categories]
    return render_template("analytics.html", class_bars=class_bars, category_bars=category_bars, **page_context())


@app.route("/about")
def about():
    return render_template("about.html", **page_context())


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
