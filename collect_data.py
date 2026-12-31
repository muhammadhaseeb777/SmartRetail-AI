"""Collect Open Beauty Facts products with a resumable checkpoint."""
import csv
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
FIELDS = ["code", "product_name", "brands", "categories_tags", "quantity",
          "packaging_tags", "labels_tags", "countries_tags", "unique_scans_n"]
CATEGORIES = ["shampoos", "deodorants", "toothpastes", "soaps", "creams",
              "makeup", "perfumes", "lipsticks", "mascaras", "sunscreens",
              "shower-gels", "nail-polishes", "conditioners", "face-masks",
              "body-lotions", "eyeliners", "foundations", "lip-balms",
              "hand-creams", "hair-dyes", "serums", "toothbrushes",
              "cosmetics", "personal-care", "skin-care", "hair-care", "beauty",
              "beauty-and-personal-care", "body-care", "facial-care", "hair-products",
              "face-creams", "facial-cleansers", "hand-soaps", "bar-soaps",
              "mouthwashes", "shaving-products", "hair-styling-products", "scented-products",
              "oral-hygiene", "hair-conditioners", "hair-masks", "hair-serums",
              "moisturizers", "sunscreen", "nail-care", "perfumes-and-fragrances",
              "eau-de-toilette", "eau-de-parfum", "makeup-removers", "cleansers",
              "toners", "face-care", "bath-products", "razor-blades", "shaving-creams",
              "aftershaves", "liquid-soaps", "bath-soaps", "eyeshadows", "blushes",
              "concealers", "nail-varnishes", "hair-colorants", "body-mists",
              "antiperspirants", "lip-care", "hair-sprays", "hygiene", "hair",
              "face", "body", "health-beauty", "showers-and-baths", "suncare",
              "oral-care", "facial-creams", "eyes-makeup", "face-makeup",
              "lip-makeup", "cleansing-waters", "roll-on-deodorants",
              "anti-perspirants", "liquid-soaps", "body-creams", "open-beauty-facts",
              "cosmetic-products", "health-and-beauty", "hair-styling", "hair-colors",
              "body-lotions-and-creams", "face-care-products", "bath-and-body",
              "oral-hygiene-products", "scented-products"]

def save(rows):
    tmp = DATA / "raw_data.tmp"
    with tmp.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows({k: json.dumps(v, ensure_ascii=False) if isinstance(v, list) else v
                          for k, v in row.items()} for row in rows.values())
    tmp.replace(DATA / "raw_data.csv")

def main():
    contact = os.environ.get("OBF_CONTACT_EMAIL", "").strip()
    if "@" not in contact or any(c in contact for c in "\r\n"):
        raise SystemExit("Set OBF_CONTACT_EMAIL to your project contact email before collecting.")
    DATA.mkdir(exist_ok=True)
    checkpoint = DATA / ".collection_checkpoint.json"
    state = json.loads(checkpoint.read_text(encoding="utf-8")) if checkpoint.exists() else {"rows": {}, "index": 0, "page": 1}
    rows = state["rows"]
    while state["index"] < len(CATEGORIES):
        category = CATEGORIES[state["index"]]
        page = state["page"]
        params = urllib.parse.urlencode({"fields": ",".join(FIELDS), "page": page,
                   "page_size": 100, "sort_by": "unique_scans_n", "categories_tags": category})
        req = urllib.request.Request("https://world.openbeautyfacts.org/api/v2/search?" + params,
                                    headers={"User-Agent": f"SmartRetailSemesterProject/1.0 ({contact})"})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=45) as response:
                    products = json.load(response).get("products", [])
                break
            except urllib.error.HTTPError as exc:
                if exc.code < 500 and exc.code != 429:
                    raise
                if attempt == 3:
                    raise
                time.sleep(15 * (attempt + 1))
            except urllib.error.URLError:
                if attempt == 3:
                    raise
                time.sleep(15 * (attempt + 1))
        for product in products:
            code = str(product.get("code", "")).strip()
            if code:
                rows[code] = {key: product.get(key, "") for key in FIELDS}
        scans = lambda p: str(p.get("unique_scans_n", "")).isdigit() and int(p["unique_scans_n"]) > 0
        page_limit = 10
        if not any(scans(p) for p in products) or page >= page_limit:
            state["index"] += 1
            state["page"] = 1
        else:
            state["page"] += 1
        tmp = DATA / ".checkpoint.tmp"
        tmp.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        tmp.replace(checkpoint)
        save(rows)
        labeled = sum(scans(p) for p in rows.values())
        print(category, page, "labeled:", labeled, flush=True)
        usable = sum(scans(p) and not any(t in str(p.get("categories_tags", "")).lower()
                     for t in ["incorrect-product-type", "en:foods", "en:dairies", "en:beverages"])
                     for p in rows.values())
        if usable >= 2550:
            break
        time.sleep(7)
    print("Saved", len(rows), "unique products", flush=True)

if __name__ == "__main__":
    main()
