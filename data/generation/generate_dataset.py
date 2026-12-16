"""
DeepHarvest: generate synthetic (not field-collected) crop data.

Run from the project root:
    python data/generation/generate_dataset.py --output data/raw/deepharvest_raw.csv

Requires Python 3 and numpy. All probabilities are design assumptions.
"""

import argparse
import csv
from collections import Counter
from pathlib import Path
import numpy as np

SEED = 43  # Training/test and CV split seed remains 42 in the notebooks.
MIN_RELATIVE_SUITABILITY = 0.70
N_ROWS = 12506
N_DUPLICATES = 163

LOCATIONS = [
    "Hebron",
    "Jenin",
    "Nablus",
    "Ramallah",
    "Tulkarm",
    "Jericho",
    "Bethlehem",
    "Qalqilya",
    "Tubas",
    "Salfit",
    "Jerusalem",
]

LOCATION_WEIGHTS = [2637, 1749, 1386, 1238, 1087, 1021, 864, 745, 698, 583, 498]

CROPS = [
    "Tomato",
    "Cucumber",
    "Potato",
    "Watermelon",
    "Green_Onion",
    "Sweet_Pepper",
    "Cabbage",
    "Carrot",
    "Garlic",
    "Melon",
]

SEASONS = ["Spring", "Summer", "Autumn", "Winter"]
SOILS = ["Clay", "Sandy", "Loamy"]
WATER_TYPES = ["Rainfed", "Regular", "Limited"]
DRAINAGE_TYPES = ["Good", "Moderate", "Poor"]
LAND_TYPES = ["Flat", "Sloping", "Mountainous"]

COLUMNS = [
    "Record_ID",
    "Farmer_Age",
    "Education_Level",
    "Ownership_Type",
    "Employment_Type",
    "Location",
    "Season",
    "Soil_Type",
    "Land_Type",
    "Water_Access",
    "Sunlight",
    "Drainage",
    "Previous_Crop",
    "Farming_Type",
    "Recommended_Crop",
]
FEATURES = COLUMNS[5:-1]

# Relative suitability weights, not measured probabilities.
# Order: season weights, soil weights, water weights, greenhouse multiplier,
# and preferred sunlight hours. The lists follow the orders defined above.
# Sources noted in the original project: Palestinian agricultural engineers
# calendar, FAO Jericho crop mapping, and general vegetable extension guides.
RULES = {
    "Tomato": ([1, 0.90, 0.20, 0.08], [0.72, 0.72, 1], [0.35, 1, 0.48], 1.8, 7.5),
    "Cucumber": ([1, 0.88, 0.22, 0.08], [0.68, 0.84, 1], [0.30, 1, 0.42], 2.0, 7.0),
    "Potato": ([1, 0.15, 0.83, 0.77], [0.55, 0.90, 1], [0.45, 1, 0.63], 0.22, 6.5),
    "Watermelon": ([1, 0.87, 0.08, 0.04], [0.38, 1, 0.88], [0.55, 1, 0.65], 0.28, 8.5),
    "Green_Onion": ([0.77, 0.18, 1, 0.85], [0.72, 0.76, 1], [0.55, 1, 0.72], 0.48, 6.0),
    "Sweet_Pepper": (
        [1, 0.88, 0.13, 0.06],
        [0.68, 0.76, 1],
        [0.20, 1, 0.42],
        1.65,
        7.5,
    ),
    "Cabbage": ([0.62, 0.08, 1, 0.88], [0.90, 0.58, 1], [0.48, 1, 0.69], 0.45, 6.0),
    "Carrot": ([0.78, 0.10, 1, 0.87], [0.35, 1, 0.92], [0.42, 1, 0.66], 0.25, 6.0),
    "Garlic": ([0.55, 0.07, 1, 0.90], [0.58, 0.88, 1], [0.62, 1, 0.81], 0.20, 6.0),
    "Melon": ([1, 0.88, 0.08, 0.04], [0.38, 1, 0.88], [0.38, 1, 0.58], 0.65, 8.5),
}

# Qualitative drainage preferences: Good, Moderate, Poor.
DRAINAGE_RULES = {
    "Tomato": [1, 0.78, 0.30],
    "Cucumber": [1, 0.70, 0.20],
    "Potato": [1, 0.65, 0.12],
    "Watermelon": [1, 0.62, 0.15],
    "Green_Onion": [1, 0.80, 0.30],
    "Sweet_Pepper": [1, 0.72, 0.23],
    "Cabbage": [1, 0.86, 0.40],
    "Carrot": [1, 0.60, 0.12],
    "Garlic": [1, 0.65, 0.15],
    "Melon": [1, 0.55, 0.10],
}

FAMILIES = {
    "Tomato": 0,
    "Potato": 0,
    "Sweet_Pepper": 0,
    "Cucumber": 1,
    "Watermelon": 1,
    "Melon": 1,
    "Garlic": 2,
    "Green_Onion": 2,
    "Cabbage": 3,
    "Carrot": 4,
}
WARM = {"Tomato", "Cucumber", "Watermelon", "Sweet_Pepper", "Melon"}

CATEGORY_COLUMNS = [
    "Location",
    "Season",
    "Soil_Type",
    "Land_Type",
    "Water_Access",
    "Drainage",
    "Previous_Crop",
    "Farming_Type",
    "Education_Level",
    "Ownership_Type",
    "Employment_Type",
]


def choose(rng, values, weights):
    # Convert relative weights into probabilities that sum to 1.
    weights = np.asarray(weights, dtype=float)
    total = weights.sum()
    probabilities = weights / total
    selected = rng.choice(values, p=probabilities)
    return str(selected)


def farm_conditions(rng):
    location = choose(rng, LOCATIONS, LOCATION_WEIGHTS)
    valley = location in ("Jericho", "Tubas")

    if valley:
        season_weights = [25, 12, 36, 27]
        land_weights = [78, 17, 5]
        soil_weights = [18, 50, 32]
    else:
        season_weights = [34, 22, 29, 15]
        land_weights = [43, 38, 19]
        soil_weights = [32, 19, 49]

    season = choose(rng, SEASONS, season_weights)
    land = choose(rng, LAND_TYPES, land_weights)
    soil = choose(rng, SOILS, soil_weights)

    if location in ("Jericho", "Tulkarm", "Qalqilya", "Jenin"):
        greenhouse_probability = 0.28
    else:
        greenhouse_probability = 0.16

    farming = "Open_Field"

    # Do not draw a random number for mountainous land.
    if land != "Mountainous":
        random_number = rng.random()
        if random_number < greenhouse_probability:
            farming = "Greenhouse"

    if farming == "Greenhouse":
        water_weights = [0, 84, 16]
    elif valley:
        water_weights = [3, 70, 27]
    elif season == "Summer":
        water_weights = [8, 61, 31]
    else:
        water_weights = [29, 48, 23]

    water = choose(rng, WATER_TYPES, water_weights)

    sunlight_means = {"Spring": 8.0, "Summer": 9.6, "Autumn": 7.0, "Winter": 5.5}
    sun_mean = sunlight_means[season]
    if land == "Mountainous":
        sun_mean = sun_mean - 0.5

    sunlight = rng.normal(sun_mean, 1.25)
    sunlight = np.clip(sunlight, 2.0, 12.5)
    sunlight = float(sunlight)
    sunlight = round(sunlight, 1)

    drainage_options = {
        "Clay": [40, 43, 17],
        "Sandy": [82, 16, 2],
        "Loamy": [65, 29, 6],
    }
    drainage_weights = drainage_options[soil]
    drainage = choose(rng, DRAINAGE_TYPES, drainage_weights)

    previous_options = CROPS + ["Other", "None"]
    previous_weights = [8, 7, 7, 5, 6, 5, 6, 4, 4, 4, 30, 14]
    previous = choose(rng, previous_options, previous_weights)

    return [location, season, soil, land, water, sunlight, drainage, previous, farming]


def crop_scores(farm):
    location, season, soil, land, water, sun, drainage, previous, farming = farm
    scores = []

    season_index = SEASONS.index(season)
    soil_index = SOILS.index(soil)
    water_index = WATER_TYPES.index(water)
    drainage_index = DRAINAGE_TYPES.index(drainage)

    for crop in CROPS:
        rule = RULES[crop]
        season_weights, soil_weights, water_weights, greenhouse, sun_preference = rule
        season_score = season_weights[season_index]

        # Greenhouses and the warmer Jordan Valley can shift growing seasons.
        if farming == "Greenhouse":
            if season in ("Autumn", "Winter"):
                if crop in ("Tomato", "Cucumber", "Sweet_Pepper"):
                    if location == "Jericho":
                        minimum_score = 0.65
                    else:
                        minimum_score = 0.43
                    season_score = max(season_score, minimum_score)

            if crop in ("Watermelon", "Melon") and location == "Jericho":
                if season == "Winter":
                    season_score = max(season_score, 0.65)

        if crop in WARM and location == "Jericho" and season == "Summer":
            season_score = season_score * 0.65

        water_score = water_weights[water_index]
        if water == "Rainfed" and season == "Summer":
            water_score = water_score**2

        soil_score = soil_weights[soil_index]
        drainage_weights = DRAINAGE_RULES[crop]
        drainage_score = drainage_weights[drainage_index]

        land_score = 1
        if land == "Mountainous" and crop in (
            "Watermelon",
            "Melon",
            "Carrot",
            "Potato",
        ):
            land_score = 0.65

        previous_family = FAMILIES.get(previous)
        crop_family = FAMILIES[crop]
        rotation_score = 1
        if previous_family == crop_family:
            rotation_score = 0.62

        # Sunlight score is higher when sunlight is close to the preference.
        sun_difference = sun - sun_preference
        sun_difference = sun_difference / 2.5
        sun_difference = sun_difference**2
        exponent = -0.5 * sun_difference
        sunlight_score = np.exp(exponent)

        environment_score = 1
        if farming == "Greenhouse":
            environment_score = greenhouse

        score = season_score**2
        score = score * water_score
        score = score * soil_score
        score = score * drainage_score
        score = score * land_score
        score = score * rotation_score
        score = score * sunlight_score
        score = score * environment_score
        scores.append(score)

    return np.asarray(scores)


def crop_label(rng, farm):
    # Keep crops scoring at least 70% of the best score (relative suitability).
    scores = crop_scores(farm)
    best_score = scores.max()
    minimum_score = MIN_RELATIVE_SUITABILITY * best_score

    for i in range(len(scores)):
        if scores[i] < minimum_score:
            scores[i] = 0

    weights = scores**2
    return choose(rng, CROPS, weights)


def metadata(rng, record_id):
    age = rng.normal(46, 13)
    age = round(age)
    age = np.clip(age, 18, 90)
    age = int(age)

    education_options = ["No_Formal_Education", "Basic", "Secondary", "University"]
    education = choose(rng, education_options, [8, 31, 43, 18])

    ownership_options = ["Owned", "Rented", "Shared"]
    ownership = choose(rng, ownership_options, [66, 22, 12])

    employment_options = ["Main_Job", "Side_Job"]
    employment = choose(rng, employment_options, [59, 41])

    return [record_id, age, education, ownership, employment]


def change_category_format(rng, value):
    # Preserve the original random draw order, including conditional draws.
    if "_" in value:
        random_number = rng.random()
        if random_number < 0.55:
            return value.replace("_", " ")

    random_number = rng.random()
    if random_number < 0.5:
        return value.upper()

    return value.lower()


def add_data_defects(rng, rows):
    # Separate groups prevent multiple injected defects in the same original row.
    order = rng.permutation(len(rows))
    order = order.tolist()

    duplicate_end = N_DUPLICATES
    missing_end = duplicate_end + 437
    outlier_end = missing_end + 87
    format_end = outlier_end + 219
    whitespace_end = format_end + 143

    duplicate_indices = order[:duplicate_end]
    missing_indices = order[duplicate_end:missing_end]
    outlier_indices = order[missing_end:outlier_end]
    format_indices = order[outlier_end:format_end]
    whitespace_indices = order[format_end:whitespace_end]

    missing_columns = [
        "Soil_Type",
        "Sunlight",
        "Drainage",
        "Previous_Crop",
        "Water_Access",
        "Farmer_Age",
        "Education_Level",
        "Ownership_Type",
        "Employment_Type",
    ]
    missing_weights = [25, 23, 15, 12, 6, 8, 5, 4, 2]

    for i in missing_indices:
        column = choose(rng, missing_columns, missing_weights)
        rows[i][column] = ""

    for i in outlier_indices:
        column = choose(rng, ["Sunlight", "Farmer_Age"], [67, 33])
        if column == "Sunlight":
            invalid_values = [-3, -1, 25, 27, 31]
        else:
            invalid_values = [-4, 8, 111, 149, 183]

        value = rng.choice(invalid_values)
        value = int(value)
        rows[i][column] = value

    format_weights = [20, 15, 14, 6, 8, 6, 6, 10, 7, 4, 4]
    for i in format_indices:
        column = choose(rng, CATEGORY_COLUMNS, format_weights)
        value = rows[i][column]
        value = change_category_format(rng, value)
        rows[i][column] = value

    whitespace_weights = [18, 14, 12, 6, 8, 6, 6, 12, 8, 5, 5]
    for i in whitespace_indices:
        column = choose(rng, CATEGORY_COLUMNS, whitespace_weights)
        value = rows[i][column]
        random_number = rng.random()
        if random_number < 0.5:
            value = " " + value + " "
        else:
            value = value + "  "
        rows[i][column] = value

    for i in duplicate_indices:
        duplicate = rows[i].copy()
        rows.append(duplicate)


def generate():
    rng = np.random.default_rng(SEED)
    rows = []
    seen = set()
    original_count = N_ROWS - N_DUPLICATES

    while len(rows) < original_count:
        farm = farm_conditions(rng)
        key = tuple(farm)

        # Avoid repeated farm profiles before adding unknown values.
        if key in seen:
            continue
        seen.add(key)

        # The recommendation is based on farm conditions, not metadata.
        crop = crop_label(rng, farm)

        random_number = rng.random()
        if random_number < 0.065:
            farm[2] = "Unknown"

        random_number = rng.random()
        if random_number < 0.045:
            farm[7] = "Unknown"

        record_id = 1001 + len(rows)
        farmer = metadata(rng, record_id)
        values = farmer + farm
        values.append(crop)

        row = {}
        for i in range(len(COLUMNS)):
            column = COLUMNS[i]
            row[column] = values[i]

        rows.append(row)

    add_data_defects(rng, rows)
    rng.shuffle(rows)

    # Verify the number of rows, columns and exact duplicates.
    unique_rows = set()
    for row in rows:
        row_values = []
        for column in COLUMNS:
            row_values.append(row[column])
        key = tuple(row_values)
        unique_rows.add(key)

    duplicate_count = len(rows) - len(unique_rows)
    assert len(rows) == N_ROWS
    assert len(COLUMNS) == 15
    assert duplicate_count == N_DUPLICATES

    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("deepharvest_raw_v2.csv"))
    args = parser.parse_args()

    rows = generate()
    args.output.parent.mkdir(parents=True, exist_ok=True)

    with args.output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(
        f"Saved {len(rows):,} synthetic records, {len(COLUMNS)} columns to {args.output}"
    )

    target_distribution = Counter()
    for row in rows:
        crop = row["Recommended_Crop"]
        target_distribution[crop] += 1

    target_distribution = dict(target_distribution)
    print("Target distribution:", target_distribution)


if __name__ == "__main__":
    main()
