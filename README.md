<div align="center">
  <img src="static/images/favicon.png" width="76" alt="DeepHarvest mark" />
  <h1>DeepHarvest</h1>
  <strong>Plant smarter. Harvest better.</strong>
  <p>A bilingual, machine learning–powered crop recommendation system for the West Bank, Palestine.</p>
  <p>
    <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python 3.12" />
    <img src="https://img.shields.io/badge/Flask-3.1-267443?logo=flask&logoColor=white" alt="Flask 3.1" />
    <img src="https://img.shields.io/badge/scikit--learn-1.6.1-F7931E?logo=scikitlearn&logoColor=white" alt="scikit-learn 1.6.1" />
    <img src="https://img.shields.io/badge/XGBoost-2.1.4-267443" alt="XGBoost 2.1.4" />
    <img src="https://img.shields.io/badge/Data-Synthetic%20V2-267443" alt="Synthetic Dataset V2" />
  </p>
  <p><a href="#explore-the-application">Application</a> · <a href="#data-and-features">Dataset</a> · <a href="#experimental-results">Results</a> · <a href="#quick-start">Quick start</a> · <a href="#project-map">Project map</a></p>
</div>

![DeepHarvest home page](docs/images/home.png)

| Synthetic records | Crop classes | Input features | Trained models | Governorates |
| :---: | :---: | :---: | :---: | :---: |
| **12,506** | **10** | **9** | **5** | **11** |

## The idea

Planting decisions depend on more than the season alone. Soil, terrain, irrigation, sunlight, drainage and farming practices all influence which crops may be suitable for a piece of land. DeepHarvest brings these factors together in a guided, approachable interface.

Rather than returning only one predicted crop, the application ranks **three candidate crops** from ten supported classes. Users can select any of five trained classifiers or use the default SVM. A separate dashboard makes the experimental results visible instead of hiding the model behind a prediction button.

> [!IMPORTANT]
> DeepHarvest is an educational classification project built on simulated agricultural records. The scores are measured against synthetic labels, not actual harvest outcomes or field-validated agronomic recommendations.

## Explore the application

| Page | Experience |
| --- | --- |
| **Home** | Introduction, supported crops and the recommendation workflow. |
| **Crop Recommendation** | A three-step questionnaire, optional model selection and three ranked crop suggestions. |
| **Model Dashboard** | Held-out test metrics, baseline versus tuned CV scores, Top-3 comparison, confusion matrices, ROC curves and permutation importance. |
| **About** | Project motivation, team, technology and limitations. |

<table>
  <tr><th width="50%">01 · Location and season</th><th width="50%">02 · Land characteristics</th></tr>
  <tr><td><img src="docs/images/crop-finder.png" alt="First step of the crop questionnaire" width="100%" /></td><td><img src="docs/images/land-conditions.png" alt="Second step of the crop questionnaire" width="100%" /></td></tr>
  <tr><th>03 · Model dashboard</th><th>04 · About DeepHarvest</th></tr>
  <tr><td><img src="docs/images/dashboard.png" alt="Dashboard displaying actual saved experiment metrics" width="100%" /></td><td><img src="docs/images/about.png" alt="About page showing the project and team" width="100%" /></td></tr>
</table>

<details>
<summary><strong>Arabic interface on mobile</strong></summary>
<br />
<div align="center"><img src="docs/images/mobile-ar.png" width="320" alt="Responsive Arabic home page on a mobile viewport" /></div>
</details>

The interface supports English and Arabic (including right-to-left layout), responsive screens, and account-free access. The previews above were captured from the original templates, scripts, styles and saved evaluation data rendered locally in Chromium; they are interface previews rather than a live deployment or prediction test.

## Data and features

Dataset V2 is a reproducible synthetic dataset designed around simplified regional crop-suitability assumptions. The target is sampled from relatively suitable crop candidates rather than treating every set of conditions as having a uniquely correct agricultural answer.

| Dataset characteristic | Value |
| --- | --- |
| Raw shape | 12,506 rows × 15 columns |
| Cleaned shape | 12,343 rows × 15 columns |
| Model inputs | 8 categorical features + 1 numerical feature |
| Target | `Recommended_Crop` (10 classes) |
| Metadata | 5 columns, excluded from model inputs |
| Raw data defects | 163 duplicate rows, 437 missing cells, 87 invalid numerical values, and category-format / whitespace inconsistencies |
| Train / test | 8,640 / 3,703 rows |
| Generation / split seed | 43 / 42 |

<details>
<summary><strong>View the nine input features</strong></summary>

| Feature | Description |
| --- | --- |
| `Location` | West Bank governorate |
| `Season` | Intended planting season |
| `Soil_Type` | Soil category |
| `Land_Type` | Terrain characteristics |
| `Water_Access` | Irrigation availability |
| `Sunlight` | Estimated daily sunlight hours |
| `Drainage` | Water drainage conditions |
| `Previous_Crop` | Most recent crop, if known |
| `Farming_Type` | Open field or greenhouse |

</details>

**Supported crops:** Tomato, Cucumber, Potato, Carrot, Cabbage, Watermelon, Melon, Green Onion, Garlic and Sweet Pepper.

**Data resources:** [Raw CSV](data/raw/deepharvest_raw.csv) · [Generator](data/generation/generate_dataset.py) · [Generation methodology and references](data/generation/README.md) · [Data dictionary](data/generation/data_dictionary.md)

## From data to recommendations

```mermaid
flowchart TD
    A[Dataset V2] --> B[EDA and cleaning]
    B --> C[Group-aware stratified 70/30 split]
    C --> D[Training: 8640 records]
    C --> E[Held-out test: 3703 records]
    D --> F[Shared 5-fold CV and preprocessing pipelines]
    F --> G[Baseline and GridSearchCV across five classifiers]
    G --> H[Select default by CV macro F1]
    G --> I[Save fitted pipelines]
    E --> J[Final evaluation]
    I --> J
    I --> K[Flask prediction API]
    J --> L[Saved metrics and model dashboard]
    K --> M[Three ranked crop suggestions]
```

Each notebook has a distinct role:

| Stage | Notebook | Main responsibility |
| --- | --- | --- |
| 01 | [Exploratory data analysis](notebooks/01_eda.ipynb) | Inspect data quality, distributions and crop relationships. |
| 02 | [Data cleaning](notebooks/02_data_cleaning.ipynb) | Remove exact duplicates, standardize categories and convert invalid values to missing values. |
| 03 | [Preprocessing](notebooks/03_preprocessing.ipynb) | Define features, preserve split and CV groups, and prepare transformation templates. |
| 04 | [Training and tuning](notebooks/04_model_training.ipynb) | Compare baseline models and tune hyperparameters with training-only CV. |
| 05 | [Evaluation](notebooks/05_model_evaluation.ipynb) | Evaluate saved models on the held-out test set and export diagnostic results. |

**Preprocessing:** numerical values use median imputation and standard scaling; categorical values use most-frequent imputation and one-hot encoding. These steps are included in fitted pipelines so preprocessing is learned within the training folds and reused during inference. Matching input profiles are kept together to reduce leakage across partitions.

**Model selection:** each classifier is tuned using the same five training folds. Macro F1 is the selection metric because it weights each crop class equally, even when the class frequencies differ. Test results are reported separately.

## Experimental results

### Held-out test performance

Results below come from [`results/test_metrics.csv`](results/test_metrics.csv). Precision, recall and F1 use macro averaging; AUC uses macro one-vs-rest averaging.

| Classifier | Accuracy | Precision | Recall | Macro F1 | ROC AUC | Top-3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Naive Bayes | 41.56% | 43.37% | **46.92%** | 40.45% | 89.46% | 86.58% |
| Decision Tree | 42.61% | 40.34% | 37.95% | 37.77% | 88.68% | 87.69% |
| Random Forest | 46.77% | 42.93% | 39.94% | 40.00% | 91.09% | 90.58% |
| XGBoost | 47.50% | 44.11% | 42.58% | 42.17% | **91.90%** | 91.68% |
| **SVM (default)** | **47.80%** | **44.80%** | 42.94% | **43.17%** | 91.32% | **91.82%** |

SVM was selected by its highest tuned training-CV macro F1 (**43.35%**), not by looking at the test results. It subsequently achieved **47.80% Top-1 accuracy**, **43.17% test macro F1** and **91.82% Top-3 accuracy**. XGBoost achieved the highest test ROC AUC (91.90%).

Top-3 accuracy counts a test record as a hit if its synthetic target appears anywhere among the three highest-scored crops. It is not the probability of a successful harvest, and it does not mean that all three suggestions are correct.

### Impact of hyperparameter tuning

Five-fold training cross-validation; changes are measured in percentage points (pp). Top-3 was evaluated using the existing baseline and tuned settings, not used to select new hyperparameters.

| Classifier | Baseline macro F1 | Tuned macro F1 | Baseline Top-3 | Tuned Top-3 | Top-3 change |
| --- | ---: | ---: | ---: | ---: | ---: |
| SVM | 42.00% | 43.35% | 91.17% | 91.53% | +0.36 pp |
| XGBoost | 42.40% | 43.05% | 91.31% | 91.48% | +0.17 pp |
| Random Forest | 40.48% | 40.84% | 88.93% | 90.45% | +1.52 pp |
| Decision Tree | 37.61% | 38.46% | 51.89% | 87.71% | +35.82 pp |
| Naive Bayes | 26.38% | 40.93% | 68.61% | 84.29% | +15.68 pp |

![Top-3 cross-validation comparison in the dashboard](docs/images/top3-comparison.png)

### Understanding the predictions

Permutation importance for the default model identifies **Season**, **Soil Type** and **Sunlight** as its three most influential inputs on the synthetic test data. The classification report also shows a weakness: sweet pepper recall is approximately **19.75%**, highlighting that a strong ranking score does not imply consistently strong first-choice classification for every crop.

<table>
  <tr><th width="50%">SVM confusion matrix</th><th width="50%">Permutation feature importance</th></tr>
  <tr><td><img src="results/confusion_SVM.png" width="100%" alt="SVM confusion matrix" /></td><td><img src="results/feature_importance.png" width="100%" alt="Permutation importance for SVM" /></td></tr>
</table>

[All evaluation outputs](results/) · [CV and test comparison](results/cv_test_comparison.csv) · [Tuned CV with standard deviations and parameters](results/tuned_cv.csv) · [Top-3 CV](results/top3_cv.csv) · [Per-class classification report](results/classification_report_default.csv)

## Application architecture

```mermaid
flowchart LR
    A[Browser: nine inputs] --> B[Flask POST /api/predict]
    B --> C[Input validation]
    C --> D[Saved fitted pipeline]
    D --> E[predict_proba + label decoder]
    E --> F[JSON: ranked top three]
    F --> A
    G[Saved evaluation CSVs] --> H[Model dashboard]
```

Flask serves the four pages and validates inputs before invoking a saved model. The fitted preprocessing pipeline handles the same transformations used during training. The model's class scores are decoded, ranked and returned as JSON. **No model retraining is performed during prediction or site startup.**

| Layer | Tools |
| --- | --- |
| Data analysis | Python, NumPy, pandas |
| Machine learning | scikit-learn, XGBoost, Joblib |
| Visualization | Matplotlib, Seaborn, browser-based charts |
| Web application | Flask, Jinja, HTML, CSS, JavaScript |
| Development | Jupyter Notebooks, VS Code, Git, GitHub |

## Quick start

**Requirements:** 64-bit Python 3.12, Git, and Windows PowerShell for the automated setup script. The repository already contains the trained model artifacts and evaluation files.

```powershell
git clone https://github.com/ahmadessawii06/DeepHarvest.git
cd DeepHarvest
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1
.\.venv\Scripts\python.exe app.py
```

Open **[http://127.0.0.1:5000](http://127.0.0.1:5000)** in your browser. Stop the development server with `Ctrl+C`.

To inspect an existing environment without reinstalling:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1 -Check
```

<details>
<summary><strong>Reproduce the experiments</strong></summary>

Use the pinned dependencies from `requirements.txt` and select `.venv` as the Jupyter kernel. To reproduce the full workflow using the included V2 raw CSV, run notebooks **01 → 05** in order. If only model and evaluation artifacts need rebuilding, notebooks **02 → 05** are sufficient.

The additional training-only Top-3 comparison can be computed from the project root after training:

```powershell
.\.venv\Scripts\python.exe notebooks/top3_cv.py
```

Keep the dataset, fitted models, preprocessing artifacts and evaluation outputs from the same experiment. Load only trusted Joblib artifacts. See the [dataset generation notes](data/generation/README.md) before regenerating data.

</details>

## Project map

```text
DeepHarvest/
├── app.py                         # Flask routes and prediction API
├── data/
│   ├── generation/                # Dataset generator and documentation
│   ├── raw/                       # Original synthetic dataset V2
│   └── processed/                 # Clean data and split / CV artifacts
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_preprocessing.ipynb
│   ├── 04_model_training.ipynb
│   ├── 05_model_evaluation.ipynb
│   └── top3_cv.py                 # Baseline vs tuned Top-3 comparison
├── models/                        # Five fitted pipelines, encoder, config
├── results/                       # Experiment CSVs and figures
├── templates/                     # Shared layout and four application pages
├── static/                        # Styles, scripts, images and fonts
├── docs/images/                   # Interface previews for this README
├── requirements.txt               # Pinned Python dependencies
├── setup.ps1                      # Windows environment setup
└── README.md
```

## Scope and limitations

- Synthetic data represents simplified assumptions rather than observations collected from farms. V2 changed target-generation rules during development, so improvements over V1 are not evidence of improved real-world recommendations.
- The system covers ten crops and eleven West Bank governorates. It does not use live weather, measured soil chemistry, farm economics or disease information.
- Class imbalance and overlapping crop conditions limit first-choice predictions. Model scores are not calibrated estimates of actual planting or harvest success.
- Real farm data, agricultural expert validation and independent field testing are needed before practical agricultural use.

## Team

| Member | Role |
| --- | --- |
| [Ahmad](https://github.com/ahmadessawii06) | Team lead |
| Islam | Team member |
| Badri | Team member |

An educational machine learning project · West Bank, Palestine · 2026

<div align="center">
  <sub>DeepHarvest — from land conditions to transparent crop recommendations.</sub>
</div>
