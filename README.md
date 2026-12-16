![DeepHarvest](docs/images/hero-banner.jpg)

# 🌱 DeepHarvest — Intelligent Crop Recommendation

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Scikit-learn](https://img.shields.io/badge/Scikit--learn-1.6-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
![XGBoost](https://img.shields.io/badge/XGBoost-2.1-228B22?style=for-the-badge)
![Languages](https://img.shields.io/badge/Language-EN%20%7C%20AR-2E8B57?style=for-the-badge)

> **Plant smarter. Harvest better.** 🌿

**DeepHarvest** is an intelligent crop recommendation system designed around Palestinian farming conditions. Powered by machine learning, it analyzes land characteristics and recommends the three highest-ranked crops through a bilingual web application.

> ⚠️ An educational project trained on **synthetic (rule-based) data**, not field measurements.

[![Live Demo](https://img.shields.io/badge/Live_Demo-Explore_DeepHarvest-2E8B57?style=for-the-badge&logo=render&logoColor=white)](https://deepharvest-2c98.onrender.com/)

| 🗂️&nbsp;Records | 🌾&nbsp;Crops | 🧩&nbsp;Features | 🧠&nbsp;Models | 📍&nbsp;Regions | ✅&nbsp;Accuracy | 🎯&nbsp;Top-3&nbsp;Accuracy |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **12,506** | **10** | **9** | **5** | **11** | **47.80%** | **91.82%** |
---

## 📊 Dataset

A custom rule-based synthetic agricultural dataset designed to simulate diverse farming conditions across the West Bank, Palestine. 🍉

| Attribute | Details |
| --- | --- |
| 📦&nbsp;Dataset | DeepHarvest Dataset — V2 |
| 🗂️&nbsp;Records | 12,506 raw · 12,343 cleaned |
| 📋&nbsp;Columns | 15 — 9 features, 5 metadata, 1 target |
| 📍&nbsp;Coverage | 11 West Bank governorates |
| 🧩&nbsp;Features | Location, season, soil type, land type, water access, sunlight, drainage, previous crop, and farming type |
| 🎯&nbsp;Target | `Recommended_Crop` — 10 crop classes |
| 🔬&nbsp;Source | Custom synthetic data generation |
| 🧠&nbsp;Task | Multiclass classification |

📥 [Raw Dataset](data/raw/) · 🧹 [Processed Dataset](data/processed/) · 📖 [Data Dictionary](data/generation/data_dictionary.md) · ⚙️ [Dataset Generator](data/generation/)

## 🥕 Supported Crops

![Supported Crops](docs/images/crop-gallery.jpg)

## ✨ Key Features

- 🌱 Top-3 crop recommendations.
- 🧠 Five selectable machine learning models.
- 📊 Interactive model evaluation dashboard.
- 🇵🇸 Designed around West Bank farming conditions.
- 🌐 Arabic and English support.
- 📱 Responsive web interface.
- ⚡ Predictions using saved trained models.

## 🖥️ Inside DeepHarvest

![Home Page](docs/images/home.png)

| Page | Description |
| --- | --- |
| 🏠 **Home** | Explore the platform and supported crops. |
| 🌱 **Crop Finder** | Enter land conditions and discover recommended crops. |
| 📊 **ML Dashboard** | Explore model performance and evaluation metrics. |
| 👥 **About Us** | Discover the project and its team. |

---


## ⚙️ How It Works

### Model Development

The dataset is explored, cleaned, and preprocessed. Five models are then trained, tuned, and evaluated, and the final pipelines are saved.

### Crop Recommendation

The user enters the land conditions, the Flask API passes them to the selected saved pipeline, and the app returns the top three crops. No retraining is needed.

### 🔬 Training Strategy

| Technique | Configuration |
| --- | --- |
| Train / Test Split | 70% / 30% |
| Training / Testing Samples | 8,640 / 3,703 |
| Cross-Validation | 5-fold (training data only) |
| Hyperparameter Tuning | GridSearchCV |
| Selection Metric | Macro F1 |
| Random State | 42 |

## 🏆 Machine Learning Results

Five classification algorithms were trained, tuned, and evaluated on the held-out test dataset.

| Model | Accuracy | Precision | Recall | Macro F1 | ROC AUC | Top-3 Accuracy |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| Naive Bayes | 41.56% | 43.37% | **46.92%** | 40.45% | 89.46% | 86.58% |
| Decision Tree | 42.61% | 40.34% | 37.95% | 37.77% | 88.68% | 87.69% |
| Random Forest | 46.77% | 42.93% | 39.94% | 40.00% | 91.09% | 90.58% |
| XGBoost | 47.50% | 44.11% | 42.58% | 42.17% | **91.90%** | 91.68% |
| **🏆 SVM** | **47.80%** | **44.80%** | 42.94% | **43.17%** | 91.32% | **91.82%** |

*Precision, Recall, F1 and one-vs-rest ROC AUC are macro-averaged. Bold values indicate the highest score in each metric.*

![Model Performance](docs/images/model-performance.png)

> 🏆 **SVM** was selected as the default model based on its highest cross-validation Macro F1 score.

Its **91.82% Top-3 Accuracy** measures how often the target crop appears among the three highest-ranked recommendations on the synthetic test dataset.

### 🤔 Why Is Top-1 Accuracy Around 48%?

Several crops can suit the same land conditions. The data generator picks the target label probabilistically among the near-best candidates rather than forcing a single answer, so similar inputs can have different labels. This is why DeepHarvest recommends three crops, and why both accuracy figures are reported.

📈 [Full Evaluation Results](results/) · 🧪 [Jupyter Notebooks](notebooks/)

---

## 🚀 Getting Started

**Requirements:** Python 3.12 · Git

### 1️⃣ Clone the repository

```powershell
git clone https://github.com/ahmadessawii06/DeepHarvest.git
cd DeepHarvest
```

### 2️⃣ Set up the environment

**Windows**

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1
```

**Linux / macOS**

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
# macOS only, if XGBoost fails to load: brew install libomp
```

### 3️⃣ Run the application

**Windows**

```powershell
.\.venv\Scripts\python.exe app.py
```

**Linux / macOS**

```bash
.venv/bin/python app.py
```

🌐 Open **[localhost:5000](http://127.0.0.1:5000)**

> ⚡ The trained models are included in the repository. No retraining is required to run the application.

## 📁 Project Structure

```text
DeepHarvest/
├── data/             # Dataset & generation
├── notebooks/        # Machine learning workflow
├── models/           # Trained model pipelines
├── results/          # Evaluation metrics & plots
├── templates/        # HTML pages
├── static/           # CSS, JavaScript & images
├── docs/             # Documentation assets
├── app.py            # Flask application
├── setup.ps1         # Environment setup
├── requirements.txt  # Python dependencies
└── README.md         # Project documentation
```

## 🛠️ Technology Stack

- **Machine Learning & Data Science:** Python, Pandas, NumPy, Scikit-learn, XGBoost, Jupyter
- **Web & Deployment:** Flask, HTML5, CSS3, JavaScript, Render

## ⚠️ Limitations

DeepHarvest is an educational machine learning project based on synthetic agricultural data. Evaluation scores do not represent real-world crop success rates. Agricultural expert validation is required before practical use.

---

## 👥 Meet the Developers

![DeepHarvest Developers](docs/images/deepharvest-team.png)

---


## 🌱 Help DeepHarvest Grow

Found DeepHarvest useful? A ⭐ helps others discover it and tells us to keep building.

- ⭐ [Star the repo](https://github.com/ahmadessawii06/DeepHarvest)
- 🐛 [Report a bug or suggest a feature](https://github.com/ahmadessawii06/DeepHarvest/issues)
- 🔧 [Open a pull request](https://github.com/ahmadessawii06/DeepHarvest/pulls)

**Plant an idea. Grow intelligence. Harvest the future.**
