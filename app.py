"""DeepHarvest web app. Run from the project root: python app.py.

The app only reads trusted artifacts produced by our own notebooks.
It does not train models or write to the dataset.
"""

import json
import math
from pathlib import Path
from functools import lru_cache

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request, url_for

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
ROOT = Path(__file__).resolve().parent
MODELS = ROOT / "models"
RESULTS = ROOT / "results"
MODEL_NAMES = ["Naive_Bayes", "Decision_Tree", "Random_Forest", "XGBoost", "SVM"]
FEATURES = [
    "Location",
    "Season",
    "Soil_Type",
    "Land_Type",
    "Water_Access",
    "Sunlight",
    "Drainage",
    "Previous_Crop",
    "Farming_Type",
]

# Labels shown to users; the keys match the training data exactly.
CROPS = {
    "Tomato": (
        "Tomato",
        "البندورة",
        "🍅",
        "A warm-season vegetable grown in open fields and greenhouses.",
        "محصول صيفي يزرع في الحقول المكشوفة والبيوت البلاستيكية.",
    ),
    "Cucumber": (
        "Cucumber",
        "الخيار",
        "🥒",
        "A warm-season crop that needs a steady water supply.",
        "محصول محب للدفء ويحتاج إلى مياه منتظمة.",
    ),
    "Potato": (
        "Potato",
        "البطاطا",
        "🥔",
        "A tuber crop that prefers loose, well-drained soil.",
        "محصول درني يفضل التربة المفككة جيدة التصريف.",
    ),
    "Carrot": (
        "Carrot",
        "الجزر",
        "🥕",
        "A root vegetable that grows best in loose soil.",
        "محصول جذري يفضل التربة المفككة.",
    ),
    "Cabbage": (
        "Cabbage",
        "الملفوف",
        "🥬",
        "A cool-season vegetable with a leafy head.",
        "محصول ورقي يفضل الموسم البارد.",
    ),
    "Watermelon": (
        "Watermelon",
        "البطيخ",
        "🍉",
        "A warm-season fruit crop that needs plenty of sunlight.",
        "محصول صيفي يحتاج إلى ضوء شمس جيد.",
    ),
    "Melon": (
        "Melon",
        "الشمام",
        "🍈",
        "A warm-season fruit crop that prefers good drainage.",
        "محصول صيفي يفضل التربة جيدة التصريف.",
    ),
    "Green_Onion": (
        "Green Onion",
        "البصل الأخضر",
        "🧅",
        "An onion crop harvested while the leaves are green.",
        "محصول بصلي يحصد بينما أوراقه خضراء.",
    ),
    "Garlic": (
        "Garlic",
        "الثوم",
        "🧄",
        "A bulb crop commonly planted in cooler conditions.",
        "محصول بصلي يزرع عادة في الظروف الأبرد.",
    ),
    "Sweet_Pepper": (
        "Sweet Pepper",
        "الفلفل الحلو",
        "🫑",
        "A warm-season vegetable suited to open or protected cultivation.",
        "محصول محب للدفء يزرع في الحقول أو البيوت المحمية.",
    ),
}
# Value, English label, Arabic label. Never translate the actual model input.
OPTIONS = {
    "Location": [
        ("Hebron", "Hebron", "الخليل"),
        ("Jenin", "Jenin", "جنين"),
        ("Nablus", "Nablus", "نابلس"),
        ("Ramallah", "Ramallah & Al-Bireh", "رام الله والبيرة"),
        ("Tulkarm", "Tulkarm", "طولكرم"),
        ("Jericho", "Jericho & Al-Aghwar", "أريحا والأغوار"),
        ("Bethlehem", "Bethlehem", "بيت لحم"),
        ("Qalqilya", "Qalqilya", "قلقيلية"),
        ("Tubas", "Tubas", "طوباس"),
        ("Salfit", "Salfit", "سلفيت"),
        ("Jerusalem", "Jerusalem", "القدس"),
    ],
    "Season": [
        ("Spring", "Spring", "الربيع"),
        ("Summer", "Summer", "الصيف"),
        ("Autumn", "Autumn", "الخريف"),
        ("Winter", "Winter", "الشتاء"),
    ],
    "Soil_Type": [
        ("Clay", "Clay", "طينية"),
        ("Sandy", "Sandy", "رملية"),
        ("Loamy", "Loamy", "طميية"),
        ("Unknown", "Not sure", "لا أعرف"),
    ],
    "Land_Type": [
        ("Flat", "Flat", "سهلية"),
        ("Sloping", "Sloping", "منحدرة"),
        ("Mountainous", "Mountainous", "جبلية"),
    ],
    "Water_Access": [
        ("Rainfed", "Rain only", "أمطار فقط"),
        ("Regular", "Regular irrigation", "ري منتظم"),
        ("Limited", "Limited irrigation", "ري محدود"),
    ],
    "Drainage": [
        ("Good", "No", "لا"),
        ("Moderate", "Sometimes", "أحيانًا"),
        ("Poor", "Yes", "نعم"),
    ],
    "Previous_Crop": [(k, v[0], v[1]) for k, v in CROPS.items()]
    + [
        ("Other", "Other crop", "محصول آخر"),
        ("None", "Never planted", "لم أزرع سابقًا"),
        ("Unknown", "Not sure", "لا أعرف"),
    ],
    "Farming_Type": [
        ("Open_Field", "Open field", "أرض مكشوفة"),
        ("Greenhouse", "Greenhouse", "بيت بلاستيكي"),
    ],
}
QUESTIONS = {
    "Location": ("Where is your land?", "وين موجودة أرضك؟"),
    "Season": ("Which season do you want to plant in?", "شو الموسم اللي بدك تزرع فيه؟"),
    "Soil_Type": ("What is your soil type?", "شو نوع التربة بأرضك؟"),
    "Land_Type": ("What is the terrain like?", "كيف طبيعة أرضك؟"),
    "Sunlight": (
        "How many hours of direct sunlight per day?",
        "كم ساعة تقريبًا بتوصل الشمس لأرضك يوميًا؟",
    ),
    "Drainage": (
        "Does water remain on the land after watering?",
        "لما تسقي الأرض، المي بتضل متجمعة فيها؟",
    ),
    "Previous_Crop": ("What was your last crop?", "شو آخر محصول زرعته بأرضك؟"),
    "Water_Access": (
        "How much irrigation water is available?",
        "من وين بتسقي أرضك، وهل المي متوفرة؟",
    ),
    "Farming_Type": ("Where will you grow your crop?", "وين بدك تزرع؟"),
}
STEPS = [
    ("Location & season", "الموقع والموسم", ["Location", "Season"]),
    (
        "Land conditions",
        "خصائص الأرض",
        ["Soil_Type", "Land_Type", "Sunlight", "Drainage"],
    ),
    (
        "Farming conditions",
        "ظروف الزراعة",
        ["Previous_Crop", "Water_Access", "Farming_Type"],
    ),
]


def language():
    return "ar" if request.args.get("lang") == "ar" else "en"


@app.context_processor
def common():
    lang = language()
    return dict(
        lang=lang,
        t=lambda en, ar: ar if lang == "ar" else en,
        link=lambda endpoint: url_for(endpoint, lang=lang),
        crops=CROPS,
        model_names=MODEL_NAMES,
    )


def read_config():
    path = MODELS / "model_config.json"
    if not path.is_file():
        return None
    config = json.loads(path.read_text(encoding="utf-8"))
    if config.get("features") != FEATURES or set(config.get("classes", [])) != set(
        CROPS
    ):
        raise ValueError("Model configuration does not match the DeepHarvest schema.")
    if config.get("default_model") not in MODEL_NAMES:
        raise ValueError("Unknown default model.")
    return config


def available_models():
    if not (MODELS / "label_encoder.joblib").is_file():
        return []
    return [name for name in MODEL_NAMES if (MODELS / f"{name}.joblib").is_file()]


@lru_cache(maxsize=12)
def load_artifact(path, modified_ns):
    # The cache refreshes after the notebooks overwrite an artifact.
    return joblib.load(path)


def artifact(path):
    return load_artifact(path, path.stat().st_mtime_ns)


def validate_inputs(payload):
    row = {}
    for feature, options in OPTIONS.items():
        value = payload.get(feature)
        if value not in [option[0] for option in options]:
            raise ValueError(feature)
        row[feature] = value
    sunlight = payload.get("Sunlight")
    if sunlight in (None, ""):
        row["Sunlight"] = float("nan")
    else:
        try:
            sunlight = float(sunlight)
        except (TypeError, ValueError):
            raise ValueError("Sunlight") from None
        if not math.isfinite(sunlight) or not 0 <= sunlight <= 24:
            raise ValueError("Sunlight")
        row["Sunlight"] = sunlight
    return pd.DataFrame([row], columns=FEATURES)


@app.get("/")
def home():
    return render_template("index.html", page="home")


@app.get("/crop-finder")
def crop_finder():
    try:
        config = read_config()
        available = available_models() if config else []
        default = config["default_model"] if config else None
    except (ValueError, OSError, TypeError):
        available, default = [], None
    return render_template(
        "crop_finder.html",
        page="finder",
        steps=STEPS,
        questions=QUESTIONS,
        options=OPTIONS,
        available=available,
        default=default,
    )


@app.post("/api/predict")
def predict():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error="invalid_request"), 400
    try:
        inputs = validate_inputs(payload)
    except ValueError as error:
        return jsonify(error="invalid_input", field=str(error)), 400
    try:
        config = read_config()
        if not config:
            return jsonify(error="models_unavailable"), 503
        name = payload.get("model") or config["default_model"]
        if name not in MODEL_NAMES:
            return jsonify(error="invalid_model"), 400
        if name not in available_models():
            return jsonify(error="models_unavailable"), 503
        pipeline = artifact(MODELS / f"{name}.joblib")
        encoder = artifact(MODELS / "label_encoder.joblib")
        if list(encoder.classes_) != config["classes"]:
            raise ValueError("Encoder and model config disagree.")
        scores = pipeline.predict_proba(inputs)[0]
        labels = encoder.inverse_transform(pipeline.classes_.astype(int))
        if (
            len(scores) != len(labels)
            or set(labels) != set(CROPS)
            or not all(math.isfinite(float(v)) and 0 <= v <= 1 for v in scores)
        ):
            raise ValueError("Unexpected model output.")
        # Rank model probabilities, keeping the encoder mapping correct.
        ranked = sorted(zip(labels, scores), key=lambda pair: pair[1], reverse=True)[:3]
        index = 1 if language() == "ar" else 0
        items = []
        for crop, score in ranked:
            details = CROPS[crop]
            items.append(
                dict(
                    crop=str(crop),
                    name=details[index],
                    icon=details[2],
                    description=details[3 + index],
                    score=round(float(score) * 100, 1),
                )
            )
        return jsonify(model=name, recommendations=items)
    except Exception:
        app.logger.exception(
            "Prediction failed; verify trusted notebook artifacts and versions."
        )
        return jsonify(error="prediction_failed"), 503


def read_table(filename):
    path = RESULTS / filename
    if not path.is_file():
        return []
    try:
        # JSON conversion also turns any NaN values into null.
        return json.loads(pd.read_csv(path).to_json(orient="records"))
    except (ValueError, OSError):
        app.logger.exception("Could not read %s", filename)
        return []


@app.get("/dashboard")
def dashboard():
    try:
        config = read_config()
    except (ValueError, OSError, TypeError):
        config = None
    metrics = read_table("test_metrics.csv")
    baseline = read_table("baseline_cv.csv")
    tuned = read_table("tuned_cv.csv")
    importance = read_table("feature_importance.csv")
    top3_cv = read_table("top3_cv.csv")
    default = (
        config["default_model"] if config else (tuned[0]["model"] if tuned else None)
    )
    selected = next((row for row in metrics if row.get("model") == default), None)
    best_cv = next((row for row in tuned if row.get("model") == default), None)
    matrices = {}
    for name in MODEL_NAMES:
        path = RESULTS / f"confusion_{name}.csv"
        if path.is_file():
            try:
                matrix = pd.read_csv(path, index_col=0)
                matrices[name] = dict(
                    labels=matrix.columns.tolist(),
                    rows=matrix.index.tolist(),
                    values=matrix.values.tolist(),
                )
            except (ValueError, OSError):
                app.logger.exception("Could not read confusion matrix")
    # Reduce only displayed ROC points; metrics are read unchanged from CSV.
    curves = []
    path = RESULTS / "roc_curves.csv"
    if path.is_file():
        try:
            roc = pd.read_csv(path)
            for (name, curve), data in roc.groupby(["model", "curve"], sort=False):
                stride = max(1, math.ceil(len(data) / 600))
                points = data[["fpr", "tpr"]].iloc[::stride].values.tolist()
                end = data[["fpr", "tpr"]].iloc[-1].tolist()
                if points[-1] != end:
                    points.append(end)
                curves.append(dict(model=name, curve=curve, points=points))
        except (ValueError, OSError, KeyError):
            app.logger.exception("Could not read ROC data")
    return render_template(
        "dashboard.html",
        page="dashboard",
        metrics=metrics,
        baseline=baseline,
        tuned=tuned,
        importance=importance,
        top3_cv=top3_cv,
        default=default,
        selected=selected,
        best_cv=best_cv,
        matrices=matrices,
        curves=curves,
        report=read_table("classification_report_default.csv"),
    )


@app.get("/about")
def about():
    return render_template("about.html", page="about")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
