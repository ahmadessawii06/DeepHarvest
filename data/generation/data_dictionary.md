# DeepHarvest — Data Dictionary

**Status:** V2 schema unchanged; synthetic raw dataset generated and audited.

DeepHarvest is an educational multiclass crop recommendation project for the West Bank, Palestine. All records are synthetic, not collected from real farmers. The model predicts a synthetic crop label; it has not been validated against field outcomes.

## 1. Model input features (X)

The website and the training pipeline must use the same column names and canonical values. Arabic labels are for display only.

| Column | Type | Canonical values | Arabic UI question |
|---|---|---|---|
| `Location` | Categorical | `Hebron`, `Jenin`, `Nablus`, `Ramallah`, `Tulkarm`, `Jericho`, `Bethlehem`, `Qalqilya`, `Tubas`, `Salfit`, `Jerusalem` | وين موجودة أرضك؟ |
| `Season` | Categorical | `Spring`, `Summer`, `Autumn`, `Winter` | شو الموسم اللي بدك تزرع فيه؟ |
| `Soil_Type` | Categorical | `Clay`, `Sandy`, `Loamy`, `Unknown` | شو نوع التربة بأرضك؟ |
| `Land_Type` | Categorical | `Flat`, `Sloping`, `Mountainous` | كيف طبيعة أرضك؟ |
| `Water_Access` | Categorical | `Rainfed`, `Regular`, `Limited` | من وين بتسقي أرضك، وهل المي متوفرة؟ |
| `Sunlight` | Numeric (float) | Estimated daily direct sunlight hours, 0–24; blank if unknown | كم ساعة تقريبًا بتوصل الشمس لأرضك يوميًا؟ |
| `Drainage` | Categorical | `Good`, `Moderate`, `Poor` | لما تسقي الأرض، المي بتضل متجمعة فيها؟ |
| `Previous_Crop` | Categorical | Any of the ten target labels below, plus `Other`, `None`, `Unknown` | شو آخر محصول زرعته بأرضك؟ |
| `Farming_Type` | Categorical | `Open_Field`, `Greenhouse` | وين بدك تزرع؟ |

Notes:
- `Ramallah`, `Jericho`, and `Jerusalem` denote the relevant West Bank governorates, not only the cities.
- `Season` denotes the intended planting season, not necessarily today's season.
- `Rainfed` means no supplemental irrigation; `Regular` and `Limited` refer to access to irrigation water.
- Drainage answer mapping: لا → `Good`; أحيانًا → `Moderate`; نعم → `Poor`. This is an observational proxy, not a soil test.
- `Previous_Crop=None` means never planted before; `Unknown` means the user does not know. The literal `None` is a valid category, not a missing value. CSV loading must preserve it (e.g., `keep_default_na=False, na_values=['']` for blank-cell missingness).
- An explicit `Unknown` category differs from an accidentally missing cell. Missing numerical values are handled by a fitted training pipeline. Actual usable sunlight ranges depend on location and season; 0–24 is only a basic validity bound.
- Land type is a simplified terrain description, not a formal slope measurement.

## 2. Metadata (excluded from model inputs)

| Column | Type | Example / allowed values | Reason for exclusion |
|---|---|---|---|
| `Record_ID` | Integer | `1001` | Record identifier; used for auditing and duplicate handling only. |
| `Farmer_Age` | Integer | `45`; synthetic adult age, proposed 18–90 | Not needed for agronomic suitability. |
| `Education_Level` | Categorical | `No_Formal_Education`, `Basic`, `Secondary`, `University` | Outside the agronomic recommendation scope. |
| `Ownership_Type` | Categorical | `Owned`, `Rented`, `Shared` | Outside the agronomic recommendation scope. |
| `Employment_Type` | Categorical | `Main_Job`, `Side_Job` | Outside the agronomic recommendation scope. |

Metadata is generated independently of the target and excluded from X. It is not requested on the website. Synthetic source and generation rules will be documented separately.

## 3. Target (y)

`Recommended_Crop` — categorical, one label per row, no missing target labels.

| Label | Arabic | V2 raw records |
|---|---|---:|
| `Tomato` | البندورة | 2062 |
| `Cucumber` | الخيار | 1309 |
| `Potato` | البطاطا | 436 |
| `Watermelon` | البطيخ | 1300 |
| `Green_Onion` | البصل الأخضر | 1723 |
| `Sweet_Pepper` | الفلفل الحلو | 1060 |
| `Cabbage` | الملفوف | 2211 |
| `Carrot` | الجزر | 551 |
| `Garlic` | الثوم | 1162 |
| `Melon` | الشمام | 692 |
| **Total** | | **12506** |

These are actual V2 synthetic counts, not agricultural statistics.

## 4. Raw dataset and processing plan

- 12,506 rows (including injected duplicate records), 15 columns: 9 features, 5 metadata columns, 1 target.
- Hebron is intended to have the largest location representation. Actual V2 counts (normalized): Hebron 2552, Jenin 1735, Nablus 1442, Ramallah 1268, Tulkarm 1071, Jericho 983, Bethlehem 902, Qalqilya 725, Tubas 677, Salfit 625, Jerusalem 526. These are synthetic counts.
- Verified V2 anomalies: 437 missing cells, 163 duplicate rows, 87 invalid numerical values, 219 inconsistent category spellings, 143 extra-whitespace values. Defects are injected into separate original rows, excluding the exact duplicate pairs. No deliberately injected cross-field contradictions or problems requiring manual review.
- Duplicate rows are copied with their original `Record_ID` and removed before splitting. Also audit identical nine-feature profiles so the same input profile does not cross the evaluation split (keep groups together or deduplicate with a documented rule; reconcile with the stratified 70/30 requirement). Do not automatically discard distinct plausible labels solely because the feature profile matches.
- Normalize known spelling variants and whitespace with documented mappings; invalid sunlight values can be treated as missing. Invalid metadata values can be reported in EDA and are not model inputs.
- After fixed cleaning and duplicate checks, split approximately 70/30 with stratification and seed 42. Fit imputation, encoding and scaling on training data only, including within cross-validation. Keep the test set untouched for final evaluation. If repeated profiles require grouped splitting, document the method and resulting proportions.
- V2 uses relative suitability rules, a 70% relative eligibility threshold and probabilistic selection among near-best candidates; avoid using metadata or a direct target proxy. Do not tune the generator to achieve a desired model accuracy.
- Report the actual data quality counts after generation. Synthetic test metrics do not demonstrate real-world agronomic validity.

## 5. Proposed CSV column order

```csv
Record_ID,Farmer_Age,Education_Level,Ownership_Type,Employment_Type,Location,Season,Soil_Type,Land_Type,Water_Access,Sunlight,Drainage,Previous_Crop,Farming_Type,Recommended_Crop
```
