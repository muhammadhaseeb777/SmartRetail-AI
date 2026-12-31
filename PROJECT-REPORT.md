# SmartRetail AI

## Retail Product Demand Classification and Analytics System

### Problem and users

Retail teams need a simple way to explore product popularity. This prototype classifies beauty-product scan popularity and presents the results alongside dataset analytics. Its outputs are intended for learning and exploratory analysis.

### Data collection

The Python collector retrieves category-filtered product metadata from the [Open Beauty Facts API](https://world.openbeautyfacts.org/api/v2/search). The [source website](https://world.openbeautyfacts.org/) and [API documentation](https://openfoodfacts.github.io/openfoodfacts-server/api/) describe the service. Data is credited to Open Beauty Facts contributors under the ODbL. The collection includes 6,511 unique raw product records.

### Preparation

The cleaning notebook removes unsuitable product types and records without positive observed scan counts. It parses quantities and creates counts from category, label, country and brand fields. The resulting labeled dataset contains 2,600 records and 10 model inputs.

Low corresponds to 1–2 scans, Medium to 3–9, and High to 10 or more. These thresholds are illustrative. The scan count and barcode are excluded from model inputs.

### Exploration

The EDA notebook examines class balance, common categories and package-size outliers. Matplotlib, Seaborn and Plotly provide visualizations. The IQR rule flags unusual sizes. Valid large packages are retained.

### Modelling

Decision Tree, KNN and Random Forest were compared using three-fold stratified cross-validation on the training set. Median and most-frequent imputation were compared. Encoding, scaling and feature selection are performed inside the training pipeline.

Random Forest achieved the highest cross-validation macro F1 of 0.5142. Grid search selected its original settings. On the held-out test set, accuracy was 0.6269 and macro F1 was 0.5438. Tuning produced no improvement. Detailed results are in the training notebook and comparison CSV files.

### Application

The Flask backend loads the saved model and validates form inputs. HTML templates and CSS provide the prediction form, results, analytics and methodology pages. The app handles missing or invalid form values with a message. The included Render configuration supports a public web service deployment.

### Limitations

Scans measure activity in the Open Beauty Facts ecosystem. They do not establish actual sales demand. The selected categories and exclusion of missing counts introduce sampling bias. Regional app usage also affects the labels. Real sales data and external validation would be needed before using the model for inventory decisions.

### Reproduction

Follow the setup instructions in README.md. Run the notebooks in numbered order and then start the Flask app. A local demonstration can show a prediction, the analytics charts and the source information.
