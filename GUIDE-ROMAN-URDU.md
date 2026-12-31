# SmartRetail AI ko zero se samjhein

## 1. Project ka maqsad

SmartRetail AI beauty products ki details se scan-based popularity ki class predict karta hai. User form mein product ki details deta hai. Python model Low, Medium ya High class aur class scores return karta hai. Ye scores model ke andazay hain.

Actual sales quantity available nahi thi. Is liye is project mein Open Beauty Facts ke scans ko demand ka approximate indicator liya gaya hai. Viva mein ye limitation zaroor batayein.

## 2. Data kahan se aya?

- Website [Open Beauty Facts](https://world.openbeautyfacts.org/)
- API [Product search](https://world.openbeautyfacts.org/api/v2/search)
- [API documentation](https://openfoodfacts.github.io/openfoodfacts-server/api/)
- [Terms](https://world.openbeautyfacts.org/terms-of-use)

`collect_data.py` Python se API ko category aur page number bhejta hai. API JSON mein products deti hai. Script barcode se duplicates rokta hai aur CSV save karta hai. Requests ke darmiyan pause hai. HTML pages scrape karne ki zaroorat is approach mein nahi padi. Madam ki file API collection allow karti hai.

Raw file `data/raw_data.csv` mein 6,511 unique records hain. Ye file humari API collection se bani hai. Open Beauty Facts database ko ODbL conditions ke saath credit diya gaya hai.

## 3. Cleaning notebook

`notebooks/01_cleaning.ipynb` raw CSV read karta hai. `project_utils.py` mein cleaning functions hain.

1. Barcode se duplicate records remove hote hain.
2. Incorrect product type aur food tags wale records exclude hote hain.
3. Missing scan count ko zero nahi banate. Aise records label banane ke liye exclude hote hain.
4. Quantity ko number aur unit mein split karte hain.
5. Categories, labels aur countries ke tags count karte hain.
6. Clean CSV mein 2,600 labeled products save hote hain.

Labels ki simple definition 1–2 scans Low, 3–9 Medium aur 10 ya zyada High hai. Ye project ki chosen limits hain.

## 4. Features kya hain?

Model ko 10 inputs milte hain.

| Feature | Matlab |
|---|---|
| category | Product ki category |
| brand | Product ka brand |
| packaging | Packaging material |
| quantity_value | Package ka number, jaise 250 |
| quantity_unit | ml, g ya doosri unit |
| category_count | Category tags ki tadaad |
| label_count | Labels ki tadaad |
| country_count | Listed countries ki tadaad |
| brand_count | Brands ki tadaad |
| name_length | Product name ke characters |

Scan count se answer banta hai, is liye scan count aur barcode prediction inputs mein nahi hain.

## 5. EDA

`notebooks/02_eda.ipynb` clean data ke charts banata hai. Class chart se Low, Medium aur High ki tadaad samajh aati hai. Category chart common products dikhata hai. IQR boxplot unusual package sizes check karta hai. Large sizes valid ho sakte hain, is liye unhein automatically delete nahi kiya.

Plotly ka interactive chart `data/popularity_chart.html` mein bhi hai. Browser mein file khol kar hover karein.

## 6. Model training

`notebooks/03_training_tuning.ipynb` teen models compare karta hai.

- Decision Tree conditions ki madad se class choose karta hai.
- KNN milte-julte examples dekhta hai.
- Random Forest kai trees ke results combine karta hai.

80% data training aur 20% testing ke liye rakha gaya. Training data par 3-fold cross-validation hoti hai. Missing numeric values ke liye median aur most-frequent approaches compare ki gayi hain. Categories one-hot encoding se numbers mein badalti hain. Numeric scaling aur constant-feature removal pipeline mein hote hain.

Accuracy sahi predictions ka hissa hai. Macro F1 har class ko barabar weight deta hai. Random Forest ka test accuracy 62.69% aur macro F1 54.38% tha. Grid search mein original settings best rahi, is liye tuning se score improve nahi hua.

## 7. Website ka flow

1. `templates/home.html` form dikhata hai.
2. `static/style.css` colors, spacing aur mobile layout control karta hai.
3. Form submit hone par `app.py` values read aur validate karta hai.
4. Python model ke liye 10 features banata hai.
5. `model.joblib` class aur scores calculate karta hai.
6. Flask result ko HTML template mein bhejta hai.
7. `/analytics` clean CSV se charts banata hai aur `/about` source aur limitations batata hai.

## 8. Apne computer par chalana

Python 3.12 install karein. Project folder mein PowerShell kholein. Neeche commands ek ek karke chalayein.

```powershell
python -m venv .venv
./.venv/Scripts/Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Browser mein http://127.0.0.1:5000 kholein. Fill an example product par click karein, phir Predict popularity dabayein. Analytics aur About bhi kholein. Server band karne ke liye terminal mein Ctrl+C dabayein.

Notebook dekhne ke liye usi folder mein `python -m notebook` chalayein. Notebooks ko 01, 02, 03 ke order mein kholein. Included data aur outputs pehle se maujood hain.

## 9. Public link aur GitHub

Group ka GitHub repository banayein aur sab members ko collaborator add karein. Har member apne account se apna code commit kare. Project files upload karte waqt `.venv` folder include na karein.

Render par New Web Service mein GitHub repo connect karein. Build command `pip install -r requirements.txt` aur start command `gunicorn app:app` hai. Python version file included hai. Available hosting plan aur uski terms check karein. Deploy complete hone par Render ka public URL milta hai.

[Render Flask guide](https://render.com/docs/deploy-flask) par current steps hain. Public deployment abhi nahi ki gayi.

## 10. Madam ko demo

Pehle source link aur raw CSV dikhayein. Phir cleaning aur EDA notebook kholein. Training notebook mein model comparison aur tuning results dikhayein. Website par example prediction aur Analytics dikhayein. Report mein limitations par bhi baat karein. Har member ko data aur model ka flow samajhna chahiye.
