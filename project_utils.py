"""Shared, beginner-friendly data preparation functions."""
import json
import re
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent

def tags(value):
    if not isinstance(value, str) or not value:
        return []
    try:
        parsed = json.loads(value)
        if isinstance(parsed, list):
            return [str(v).replace("en:", "") for v in parsed]
    except ValueError:
        pass
    return []

def prepare(raw):
    df = raw.copy()
    df = df.drop_duplicates("code").copy()
    # Source records marked as a different product type are unsuitable.
    df = df[~df["categories_tags"].fillna("").str.lower().str.contains(
        "incorrect-product-type|en:foods|en:dairies|en:beverages", regex=True)].copy()
    df["scan_count"] = pd.to_numeric(df["unique_scans_n"], errors="coerce")
    # Missing scans are unknown, and cannot be treated as zero.
    df = df[df["scan_count"] > 0].copy()
    df["category"] = df["categories_tags"].map(lambda x: (tags(x) or ["unknown"])[-1])
    df["brand"] = df["brands"].fillna("unknown").str.split(",").str[0].str.strip().str.lower()
    df["packaging"] = df["packaging_tags"].map(lambda x: (tags(x) or ["unknown"])[0])
    df["category_count"] = df["categories_tags"].map(lambda x: len(tags(x)))
    df["label_count"] = df["labels_tags"].map(lambda x: len(tags(x)))
    df["country_count"] = df["countries_tags"].map(lambda x: len(tags(x)))
    df["brand_count"] = df["brands"].fillna("").map(lambda x: len([v for v in x.split(",") if v.strip()]))
    df["name_length"] = df["product_name"].fillna("").str.len()
    def quantity_parts(value):
        match = re.search(r"(\d+(?:[.,]\d+)?)\s*(ml|cl|l|kg|mg|g)\b", str(value).lower())
        return (float(match.group(1).replace(",", ".")), match.group(2)) if match else (float("nan"), "unknown")
    parts = df["quantity"].map(quantity_parts)
    df["quantity_value"] = parts.map(lambda x: x[0])
    df["quantity_unit"] = parts.map(lambda x: x[1])
    df["popularity_class"] = pd.cut(df["scan_count"], bins=[0, 2, 9, float("inf")],
                                    labels=["Low", "Medium", "High"]).astype(str)
    columns = ["code", "product_name", "category", "brand", "packaging", "quantity_value",
               "quantity_unit", "category_count", "label_count", "country_count",
               "brand_count", "name_length", "scan_count", "popularity_class"]
    return df[columns].reset_index(drop=True)

CAT = ["category", "brand", "packaging", "quantity_unit"]
NUM = ["quantity_value", "category_count", "label_count", "country_count", "brand_count", "name_length"]
FEATURES = CAT + NUM
