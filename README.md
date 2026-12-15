![DeepHarvest](docs/images/hero-banner.jpg)

# 🌱 DeepHarvest — Intelligent Crop Recommendation

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Scikit-learn](https://img.shields.io/badge/Scikit--learn-1.6-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
![XGBoost](https://img.shields.io/badge/XGBoost-2.1-228B22?style=for-the-badge)
![Languages](https://img.shields.io/badge/Language-EN%20%7C%20AR-2E8B57?style=for-the-badge)

> **Plant smarter. Harvest better.** 🌿

**DeepHarvest** is an intelligent crop recommendation system designed around Palestinian farming conditions. Powered by machine learning, it analyzes land characteristics and recommends the three highest-ranked crops through a bilingual web application.

[![Live Demo](https://img.shields.io/badge/Live_Demo-Explore_DeepHarvest-2E8B57?style=for-the-badge&logo=render&logoColor=white)](https://deepharvest-2c98.onrender.com/)

🌐 **[Try DeepHarvest](https://deepharvest-2c98.onrender.com/)**

| 🗂️&nbsp;Records | 🌾&nbsp;Crops | 🧩&nbsp;Features | 🧠&nbsp;Models | 📍&nbsp;Regions | 📓&nbsp;Notebooks | 🎯&nbsp;Top-3 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **12,506** | **10** | **9** | **5** | **11** | **5** | **91.82%** |

---

## 📊 Dataset

A custom rule-based synthetic agricultural dataset designed to simulate diverse farming conditions across the West Bank, Palestine. 🇵🇸

| Attribute | Details |
| --- | --- |
| 📦 Dataset | DeepHarvest Dataset — V2 |
| 🗂️ Records | 12,506 raw · 12,343 cleaned |
| 📋 Columns | 15 — 9 features, 5 metadata, 1 target |
| 📍 Coverage | 11 West Bank governorates |
| 🧩 Features | Location, season, soil type, land type, water access, sunlight, drainage, previous crop, and farming type |
| 🎯 Target | `Recommended_Crop` — 10 crop classes |
| 🔬 Source | Custom synthetic data generation |
| 🧠 Task | Multiclass classification |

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

### 🧠 Model Development

**📊 Dataset → 🔍 EDA → 🧹 Cleaning → 🧩 Preprocessing**

**🧠 Training & Tuning → 📈 Evaluation → 💾 Saved Models**

### 🌱 Crop Recommendation

**👨‍🌾 Farmer Inputs → ⚙️ Flask API → 🧠 Saved Pipeline → 🥕 Top-3 Crops**

Flask loads pre-trained pipelines to generate recommendations without retraining.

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

📈 [Full Evaluation Results](results/) · 🧪 [Jupyter Notebooks](notebooks/)

---

## 🚀 Getting Started

**Requirements:** Windows · Python 3.12 · Git

### 1️⃣ Clone the repository

```powershell
git clone https://github.com/ahmadessawii06/DeepHarvest.git
cd DeepHarvest
```

### 2️⃣ Set up the environment

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1
```

### 3️⃣ Run the application

```powershell
.\.venv\Scripts\python.exe app.py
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

**Machine Learning & Data Science**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-228B22?style=for-the-badge)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=for-the-badge&logo=jupyter&logoColor=white)

**Web Development & Deployment**

![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Render](https://img.shields.io/badge/Render-000000?style=for-the-badge&logo=render&logoColor=white)

## ⚠️ Limitations

DeepHarvest is an educational machine learning project based on synthetic agricultural data. Evaluation scores do not represent real-world crop success rates. Agricultural expert validation is required before practical use.

---

## 👥 Meet the Team

| Developer | GitHub |
| --- | --- |
| 👨‍💻 **Ahmad** | [@ahmadessawii06](https://github.com/ahmadessawii06) |
| 👨‍💻 **Islam** | [@islamali8112006](https://github.com/islamali8112006) |
| 👨‍💻 **Badri** | [@badrikh](https://github.com/badrikh) |

---

## 🌱 Help DeepHarvest Grow!

Every great harvest begins with a small seed. If you enjoyed this project, plant a little seed of support by giving DeepHarvest a **⭐ Star** on GitHub!

[![Star DeepHarvest](https://img.shields.io/badge/Star-DeepHarvest-2E8B57?style=for-the-badge&logo=github&logoColor=white)](https://github.com/ahmadessawii06/DeepHarvest)
![GitHub Stars](https://img.shields.io/github/stars/ahmadessawii06/DeepHarvest?style=for-the-badge&color=2E8B57&logo=github)

🌱 **Plant an idea. Grow intelligence. Harvest the future.**

