# DeepHarvest

A machine learning crop recommendation system for farmers in the West Bank, Palestine.

## Run locally

From the project folder in PowerShell, run the setup script once if you need to create or update `.venv`.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1
```

Setup uses the pinned versions in `requirements.txt` and checks for 64-bit Python 3.12 and the VS Code Python and Jupyter extensions. It uses WinGet and the internet to install missing software on Windows. Pass `-Check` to inspect the existing environment. In VS Code, select `.venv` as the interpreter and notebook kernel.

```powershell
.\.venv\Scripts\python.exe app.py
```

Open [http://127.0.0.1:5000/](http://127.0.0.1:5000/). Press Ctrl+C to stop Flask.

## Project structure

| Path | Purpose |
| --- | --- |
| `app.py` | Flask pages, prediction API, and evaluation data loading |
| `templates/`, `static/` | Page templates, styles, scripts, images, and fonts |
| `data/` | Raw and processed datasets, [generator](data/generation/README.md), and [data dictionary](data/generation/data_dictionary.md) |
| `notebooks/` | EDA, cleaning, preprocessing, training, evaluation, and the Top-3 CV script |
| `models/` | Fitted pipelines, label encoder, and default model configuration |
| `results/` | Evaluation CSVs used by the dashboard and plots exported by the notebooks |
| `team/` | [Team plan and progress](team/README.md) |

## Reproduce model and dashboard outputs

If the fitted models or evaluation files are missing, run notebooks 02–05 in order using the Dataset V2 files. Notebook 04 includes the optional training-only Top-3 comparison. You can also run it from the project root after training.

```powershell
.\.venv\Scripts\python.exe notebooks/top3_cv.py
```

Flask loads the saved models and metrics at runtime. It ranks crops by model score using the fitted probabilities, with the default model set in `models/model_config.json`. Keep model and evaluation artifacts from the same run and only load Joblib files you trust. The dataset is synthetic, so recommendations and test scores are intended for educational use.
