# SmartRetail AI

Retail Product Demand Classification and Analytics System

This coursework project classifies beauty-product scan popularity using a Python model and displays predictions in an HTML/CSS website. Scan popularity is an approximate demand indicator and does not measure sales.

## Start the website

Install Python 3.12. Open PowerShell in this project folder and run

```powershell
python -m venv .venv
./.venv/Scripts/Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser. Select **Fill an example product**, then **Predict popularity**. The Analytics and About pages explain the data and results.

## Project contents

- `app.py` runs the Flask backend.
- `templates/` contains HTML pages and `static/style.css` contains their styling.
- `collect_data.py` collects public product metadata through the Open Beauty Facts API.
- `project_utils.py` prepares features and labels.
- `data/raw_data.csv` contains 6,511 collected records.
- `data/clean_data.csv` contains 2,600 labeled records.
- `notebooks/01_cleaning.ipynb` explains cleaning.
- `notebooks/02_eda.ipynb` contains charts and outlier checks.
- `notebooks/03_training_tuning.ipynb` compares three models and tunes the selected model.
- `model.joblib` is the saved model pipeline.
- `PROJECT-REPORT.md` contains the project report.
- `GUIDE-ROMAN-URDU.md` explains the full project in simple Roman Urdu.

## Data source

[Open Beauty Facts](https://world.openbeautyfacts.org/) supplies the product metadata through its [search API](https://world.openbeautyfacts.org/api/v2/search). The [API documentation](https://openfoodfacts.github.io/openfoodfacts-server/api/) and [terms](https://world.openbeautyfacts.org/terms-of-use) describe the service. Open Beauty Facts contributors are credited under the Open Database License.

The included raw data came from API collection. Products with missing scan counts or unsuitable product types are excluded from the labeled dataset. Low means 1–2 scans, Medium means 3–9, and High means 10 or more. These thresholds are illustrative.

## Reproduce the analysis

Run `python -m notebook` and open the notebooks in numerical order. The included notebooks have saved outputs. To collect a new snapshot, use `python collect_data.py` in a fresh project folder. API data and availability can change.

Random Forest achieved a held-out accuracy of 62.69% and macro F1 of 54.38%. Grid search selected the original settings. The sample is biased by app usage and product selection.

## Test

```powershell
python -m unittest test_app.py -v
```

## Deployment

The included `render.yaml` provides a Render web service configuration. Connect a GitHub repository to Render and deploy using `pip install -r requirements.txt` and `gunicorn app:app`. Check current hosting plan availability before deploying. See the [Render Flask guide](https://render.com/docs/deploy-flask).

The public URL and group GitHub repository still need to be created through the group's accounts. Each member should commit their own contributions regularly.
