# DeepHarvest — Synthetic dataset generation (V2)

This is simulated educational data, not collected from farms. V2 replaces the V1 label-generation assumptions following the initial model review. Do not present a score increase between versions as evidence of better real-world crop recommendations.

## Reproduce

From the project root (with the project Python environment active):

```powershell
python data/generation/generate_dataset.py --output data/raw/deepharvest_raw.csv
```

Generation seed: **43** (V1 used 42). Train/test and CV seed: **42**, unchanged. Use the same NumPy version for exact reproducibility. The CSV in this package has SHA-256 `7e7864f0376c955182f63f883546d924416d1c4005849892949902438d3a294c`. The generator does not train models.

## What changed and why?

- V1 allowed crops with scores as low as 20% of the best score and sampled broadly. V2 defines the synthetic target as a crop among the relatively most suitable candidates: at least 70% of the highest score. This cutoff is an educational assumption, not an agronomic standard.
- Sample among the remaining candidates using squared suitability weights. This keeps uncertainty when several crops fit; it does not force one unique answer.
- Remove crop popularity weights from the suitability score. The target is intended to represent relative suitability, not crop popularity. The resulting class counts are not quotas.
- Use crop-specific drainage preferences and strengthen crop-specific water limitations for rainfed summer conditions. A common multiplier on every crop would cancel when scores are normalized. The exact weights are design assumptions, not measured local probabilities.
- Keep the nine inputs, five metadata columns, ten crops, 11 locations, non-uniform farm-condition distributions, and injected defects. Use a new generation seed for a fresh dataset.

## Verified raw data

- 12,506 rows and 15 columns; 12,343 unique record IDs.
- 437 blank cells, 163 extra exact duplicate rows, 87 invalid numbers (52 sunlight, 35 farmer age), 219 category-format variants and 143 whitespace values. No missing target labels. No deliberate cross-field contradictions.
- Hebron has the most records (2,552 after spelling normalization).
- Cleaning leaves 12,343 rows, 524 missing cells and no exact duplicate rows. There are 18 rows with matching input profiles after cleaning. Keep matching profiles together in the train/test split and CV folds.
- The checked 70/30 split has 8,640 train and 3,703 test rows, all ten classes, and five shared stratified group CV folds.

### Crop distribution (raw)

| Crop | Rows |
| --- | ---: |
| Cabbage | 2,211 |
| Tomato | 2,062 |
| Green_Onion | 1,723 |
| Cucumber | 1,309 |
| Watermelon | 1,300 |
| Garlic | 1,162 |
| Sweet_Pepper | 1,060 |
| Melon | 692 |
| Carrot | 551 |
| Potato | 436 |

### Location distribution (raw; normalized spelling)

| Location | Rows |
| --- | ---: |
| Hebron | 2,552 |
| Jenin | 1,735 |
| Nablus | 1,442 |
| Ramallah | 1,268 |
| Tulkarm | 1,071 |
| Jericho | 983 |
| Bethlehem | 902 |
| Qalqilya | 725 |
| Tubas | 677 |
| Salfit | 625 |
| Jerusalem | 526 |

## Evaluation rules

V1 scores are historical development results. Freeze the V2 generator before training. Rerun all five notebooks in order. Select the default model using training-only macro F1 CV, then evaluate on the new untouched V2 test split. Do not adjust the generator or hyperparameters after seeing those test scores just to improve them. Keep all results, including low-performing crops. V2 has more class imbalance than V1, so inspect per-class recall and macro F1.

## Sources and limitations

- Palestinian Agricultural Engineers Association, agricultural calendar: https://agrieng.ps/details/13 — regional planting windows, protected cultivation and Jordan Valley context.
- Palestinian News & Information Agency, vegetable cultivation in Palestine: https://info.wafa.ps/Pages/Details/32243 — broad warm/cool-season planting windows.
- UMass Extension, cucumber, muskmelon and watermelon: https://www.umass.edu/agriculture-food-environment/vegetable/fact-sheets/cucumber-muskmelon-watermelon — drainage and irrigation context.
- Utah State University Extension, water recommendations: https://extension.usu.edu/yardandgarden/research/water-recommendations-for-vegetables — differences by crop and growing stage.
- NC State Extension, vegetable gardening: https://content.ces.ncsu.edu/extension-gardener-handbook/16-vegetable-gardening — general vegetable growing conditions.

These sources inform qualitative rules only. Exact scores, cutoffs and probabilities are assumptions. All ten crops may be unsuitable under some conditions; the single-label classifier still assigns a relative best candidate. No actual farm outcome, local expert validation, or probability of harvest success is available. The nine inputs cannot represent every agronomic factor.
