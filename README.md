<div align="center">
  <img src="docs/images/hero-banner.jpg" alt="DeepHarvest — Plant smarter. Harvest better." width="100%" />
  <br/><br/>
  <img src="https://img.shields.io/badge/Python-3.12-3572A5?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Flask-3.1-173B2B?style=flat-square&logo=flask&logoColor=white" alt="Flask" />
  <img src="https://img.shields.io/badge/scikit--learn-1.6.1-F7931E?style=flat-square&logo=scikitlearn&logoColor=white" alt="scikit-learn" />
  <img src="https://img.shields.io/badge/XGBoost-2.1.4-328247?style=flat-square" alt="XGBoost" />
  <img src="https://img.shields.io/badge/Language-EN%20%7C%20AR-328247?style=flat-square" alt="English and Arabic" />
  <h1>🌱 DeepHarvest</h1>
  <strong>Your land. Your next crop.</strong>
  <p>DeepHarvest turns nine land and farming characteristics into three ranked crop suggestions using five trained machine learning models.</p>
  <p><a href="#-the-crop-atlas">Crops</a> · <a href="#-inside-the-app">App</a> · <a href="#-model-performance">Results</a> · <a href="#-get-started">Run locally</a></p>
</div>

| 🗃️ Records | 🌾 Crops | 🧠 Models | 📍 Governorates | 🏅 SVM Top-3 |
| :---: | :---: | :---: | :---: | :---: |
| **12,506** | **10** | **5** | **11** | **91.82%** |

> [!NOTE]
> An educational project for the West Bank, Palestine. All performance metrics are based on synthetic data, not field-validated harvest outcomes.

## 🥕 The crop atlas

<img src="docs/images/crop-gallery.jpg" alt="Tomato, cucumber, potato, carrot, cabbage, watermelon, melon, green onion, garlic and sweet pepper" width="100%" />

## 🖥️ Inside the app

**01 — Home** · Discover the system and supported crops.

<img src="docs/images/home.png" alt="DeepHarvest home page" width="100%" />

**02 — Crop Recommendation** · Three guided steps, nine inputs, five selectable models and three ranked suggestions.

<table>
<tr><th width="50%">📍 Location &amp; season</th><th width="50%">🌿 Land characteristics</th></tr>
<tr><td><img src="docs/images/crop-finder.png" alt="Step one of crop recommendation" width="100%" /></td><td><img src="docs/images/land-conditions.png" alt="Step two of crop recommendation" width="100%" /></td></tr>
</table>

**03 — Model Dashboard** · Compare models, tuning, ROC curves and feature importance.

<img src="docs/images/dashboard.png" alt="Model dashboard with saved evaluation metrics" width="100%" />

<table>
<tr><th width="72%">👥 04 — About the project</th><th width="28%">📱 Arabic mobile</th></tr>
<tr><td valign="top"><img src="docs/images/about.png" alt="About page and team" width="100%" /></td><td valign="top"><img src="docs/images/mobile-ar.png" alt="Arabic mobile view" width="100%" /></td></tr>
</table>

<sub>Interface previews rendered from the original project templates and saved evaluation data. They are not a live deployment or a tested prediction session.</sub>

## 🧪 From data to recommendations

```mermaid
flowchart LR
  A[Data V2] --> B[Clean & prepare] --> C[Train & tune 5 models] --> D[Evaluate & save] --> E[Flask API] --> F[Top 3 crops]
```

| Dataset V2 | Experiment design |
| --- | --- |
| 12,506 raw / 12,343 cleaned rows | 70/30 train/test, seed 42 |
| 9 features, 5 metadata columns, 1 target | 5-fold stratified group CV |
| 10 classes; synthetic agricultural records | GridSearchCV · macro F1 selection |
| 437 missing cells, 163 duplicates, 87 invalid values in raw data | Imputation, one-hot encoding, scaling inside pipelines |

**Inputs:** Location · Season · Soil type · Land type · Water access · Sunlight · Drainage · Previous crop · Farming type.

[Dataset](data/raw/deepharvest_raw.csv) · [Generation methodology](data/generation/README.md) · [Data dictionary](data/generation/data_dictionary.md)

## 📊 Model performance

<img src="docs/images/model-performance.png" alt="Five-model held-out test accuracy and Top-3 accuracy comparison" width="100%" />

| Classifier | Accuracy | Precision | Recall | Macro F1 | ROC AUC | Top-3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Naive Bayes | 41.56% | 43.37% | **46.92%** | 40.45% | 89.46% | 86.58% |
| Decision Tree | 42.61% | 40.34% | 37.95% | 37.77% | 88.68% | 87.69% |
| Random Forest | 46.77% | 42.93% | 39.94% | 40.00% | 91.09% | 90.58% |
| XGBoost | 47.50% | 44.11% | 42.58% | 42.17% | **91.90%** | 91.68% |
| **SVM ⭐** | **47.80%** | **44.80%** | 42.94% | **43.17%** | 91.32% | **91.82%** |

**Why SVM?** It achieved the highest tuned training-CV macro F1 (43.35%). Top-3 means the synthetic target appears among the three highest-scored crops. Precision, recall, F1 and one-vs-rest AUC are macro-averaged.

<details>
<summary><b>📈 Before vs. after tuning — training CV</b></summary>
<br/>
<img src="docs/images/top3-comparison.png" alt="Top-3 accuracy before and after tuning" width="100%" />
<br/>
Top-3 is a secondary comparison of existing baseline and tuned settings; macro F1 remains the model-selection metric.
</details>

<table>
<tr><th width="50%">🧩 SVM confusion matrix</th><th width="50%">🔍 Feature importance</th></tr>
<tr><td><img src="results/confusion_SVM.png" alt="SVM confusion matrix" width="100%" /></td><td><img src="results/feature_importance.png" alt="Permutation importance of the nine inputs" width="100%" /></td></tr>
</table>

<details>
<summary><b>📉 ROC curves and full experiment files</b></summary>
<br/>
<img src="results/roc_comparison.png" alt="ROC curve comparison for the five classifiers" width="100%" />
</details>

[Final metrics](results/test_metrics.csv) · [Tuning results](results/tuned_cv.csv) · [Top-3 CV](results/top3_cv.csv) · [Classification report](results/classification_report_default.csv)

## 🚀 Get started

Requires 64-bit **Python 3.12** and Git. In Windows PowerShell:

```powershell
git clone https://github.com/ahmadessawii06/DeepHarvest.git
cd DeepHarvest
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1
.\.venv\Scripts\python.exe app.py
```

Open **[localhost:5000](http://127.0.0.1:5000/)**. The site loads saved Joblib pipelines; no retraining is needed to use it.

<details>
<summary><b>📁 Project structure &amp; reproduction</b></summary>

```text
DeepHarvest/
├── data/          # Generator, raw and cleaned data, split artifacts
├── notebooks/     # EDA → cleaning → preprocessing → training → evaluation
├── models/        # Five fitted pipelines, label encoder, config
├── results/       # Evaluation CSVs and figures
├── templates/     # Four pages and shared templates
├── static/        # CSS, JavaScript, fonts, crop and field imagery
├── docs/images/   # README visuals
├── app.py         # Flask application and prediction API
├── requirements.txt
├── setup.ps1
└── README.md
```

Run notebooks 01–05 in order to reproduce the workflow with the included Dataset V2. To recompute training-only Top-3 CV after training:

```powershell
.\.venv\Scripts\python.exe notebooks/top3_cv.py
```

Use the pinned dependencies and only load trusted model artifacts from the same experiment.
</details>

## 🌍 Scope & limitations

Synthetic crop labels reflect simplified assumptions. DeepHarvest does not use live weather, measured soil chemistry or farm economics, and overlapping crop conditions limit first-choice accuracy. Real farm data and agricultural expert validation are needed before practical use.

## 👥 The team

<div align="center">

| [Ahmad](https://github.com/ahmadessawii06) | Islam | Badri |
| :---: | :---: | :---: |
| Team lead | Team member | Team member |

**Machine Learning Project · Palestine · 2026**

🌱 *Plant smarter. Harvest better.*

</div>
