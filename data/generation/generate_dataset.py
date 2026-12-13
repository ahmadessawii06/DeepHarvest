"""DeepHarvest: generate synthetic (not field-collected) crop data.
Run from the project root: python data/generation/generate_dataset.py --output data/raw/deepharvest_raw.csv
Requires Python 3 and numpy. All probabilities below are design assumptions.
"""
import argparse
import csv
from collections import Counter
from pathlib import Path
import numpy as np

SEED = 43
# The training/test and CV split seed remains 42 in the notebooks.
MIN_RELATIVE_SUITABILITY = 0.70
N_ROWS = 12506
N_DUPLICATES = 163
LOCATIONS = ['Hebron','Jenin','Nablus','Ramallah','Tulkarm','Jericho','Bethlehem','Qalqilya','Tubas','Salfit','Jerusalem']
LOCATION_WEIGHTS = [2637,1749,1386,1238,1087,1021,864,745,698,583,498]
CROPS = ['Tomato','Cucumber','Potato','Watermelon','Green_Onion','Sweet_Pepper','Cabbage','Carrot','Garlic','Melon']
SEASONS = ['Spring','Summer','Autumn','Winter']
SOILS = ['Clay','Sandy','Loamy']
COLUMNS = ['Record_ID','Farmer_Age','Education_Level','Ownership_Type','Employment_Type','Location','Season','Soil_Type','Land_Type','Water_Access','Sunlight','Drainage','Previous_Crop','Farming_Type','Recommended_Crop']
FEATURES = COLUMNS[5:-1]
# Relative suitability weights, not measured probabilities. Seasons in SEASONS order,
# soils in SOILS order, irrigation (Rainfed, Regular, Limited), greenhouse multiplier,
# approximate sunlight preference. Sources: Palestinian agricultural engineers calendar,
# FAO Jericho crop mapping, and general vegetable extension guides (see notes).
RULES = {
 'Tomato':       ([1,.90,.20,.08], [.72,.72,1], [.35,1,.48], 1.8, 7.5),
 'Cucumber':     ([1,.88,.22,.08], [.68,.84,1], [.30,1,.42], 2.0, 7.0),
 'Potato':       ([1,.15,.83,.77], [.55,.90,1], [.45,1,.63], .22, 6.5),
 'Watermelon':   ([1,.87,.08,.04], [.38,1,.88], [.55,1,.65], .28, 8.5),
 'Green_Onion':  ([.77,.18,1,.85], [.72,.76,1], [.55,1,.72], .48, 6.0),
 'Sweet_Pepper': ([1,.88,.13,.06], [.68,.76,1], [.20,1,.42], 1.65, 7.5),
 'Cabbage':      ([.62,.08,1,.88], [.90,.58,1], [.48,1,.69], .45, 6.0),
 'Carrot':       ([.78,.10,1,.87], [.35,1,.92], [.42,1,.66], .25, 6.0),
 'Garlic':       ([.55,.07,1,.90], [.58,.88,1], [.62,1,.81], .20, 6.0),
 'Melon':        ([1,.88,.08,.04], [.38,1,.88], [.38,1,.58], .65, 8.5),
}
# Relative drainage preferences: Good, Moderate, Poor.
# These are qualitative design assumptions, not measured local probabilities.
DRAINAGE_RULES = {
    'Tomato':       [1, .78, .30],
    'Cucumber':     [1, .70, .20],
    'Potato':       [1, .65, .12],
    'Watermelon':   [1, .62, .15],
    'Green_Onion':  [1, .80, .30],
    'Sweet_Pepper': [1, .72, .23],
    'Cabbage':      [1, .86, .40],
    'Carrot':       [1, .60, .12],
    'Garlic':       [1, .65, .15],
    'Melon':        [1, .55, .10],
}
FAMILIES = {'Tomato':0,'Potato':0,'Sweet_Pepper':0,'Cucumber':1,'Watermelon':1,'Melon':1,'Garlic':2,'Green_Onion':2,'Cabbage':3,'Carrot':4}
WARM = {'Tomato','Cucumber','Watermelon','Sweet_Pepper','Melon'}


def choose(rng, values, weights):
    p = np.asarray(weights, dtype=float)
    return str(rng.choice(values, p=p/p.sum()))


def farm_conditions(rng):
    location = choose(rng, LOCATIONS, LOCATION_WEIGHTS)
    valley = location in ('Jericho','Tubas')
    season = choose(rng, SEASONS, [34,22,29,15] if not valley else [25,12,36,27])
    land = choose(rng, ['Flat','Sloping','Mountainous'], [78,17,5] if valley else [43,38,19])
    soil = choose(rng, SOILS, [18,50,32] if valley else [32,19,49])
    greenhouse = land != 'Mountainous' and rng.random() < (0.28 if location in ('Jericho','Tulkarm','Qalqilya','Jenin') else 0.16)
    farming = 'Greenhouse' if greenhouse else 'Open_Field'
    if greenhouse:
        water_weights = [0,84,16]
    elif valley:
        water_weights = [3,70,27]
    elif season == 'Summer':
        water_weights = [8,61,31]
    else:
        water_weights = [29,48,23]
    water = choose(rng, ['Rainfed','Regular','Limited'], water_weights)
    sun_mean = {'Spring':8.0,'Summer':9.6,'Autumn':7.0,'Winter':5.5}[season]
    sunlight = round(float(np.clip(rng.normal(sun_mean - (.5 if land=='Mountainous' else 0),1.25),2.0,12.5)),1)
    drainage_weights = {'Clay':[40,43,17],'Sandy':[82,16,2],'Loamy':[65,29,6]}[soil]
    drainage = choose(rng, ['Good','Moderate','Poor'], drainage_weights)
    previous = choose(rng, CROPS+['Other','None'], [8,7,7,5,6,5,6,4,4,4,30,14])
    return [location,season,soil,land,water,sunlight,drainage,previous,farming]


def crop_scores(farm):
    location,season,soil,land,water,sun,drainage,previous,farming = farm
    scores = []
    for crop in CROPS:
        seasons,soils,waters,greenhouse,sun_preference = RULES[crop]
        season_score = seasons[SEASONS.index(season)]
        # Protected cultivation and the warmer Jordan Valley can shift seasons.
        if crop in WARM and crop in ('Tomato','Cucumber','Sweet_Pepper') and farming=='Greenhouse' and season in ('Autumn','Winter'):
            season_score = max(season_score, .65 if location=='Jericho' else .43)
        if crop in ('Watermelon','Melon') and location=='Jericho' and season=='Winter' and farming=='Greenhouse':
            season_score = max(season_score,.65)
        if crop in WARM and location=='Jericho' and season=='Summer':
            season_score *= .65
        water_score = waters[['Rainfed','Regular','Limited'].index(water)]
        if water=='Rainfed' and season=='Summer':
            # Intensify each crop's existing water limitation in hot weather.
            # A common multiplier would cancel when scores become probabilities.
            water_score = water_score ** 2
        soil_score = soils[SOILS.index(soil)]
        drainage_score = DRAINAGE_RULES[crop][['Good','Moderate','Poor'].index(drainage)]
        land_score = .65 if land=='Mountainous' and crop in ('Watermelon','Melon','Carrot','Potato') else 1
        rotation_score = .62 if FAMILIES.get(previous)==FAMILIES[crop] else 1
        sunlight_score = np.exp(-.5*((sun-sun_preference)/2.5)**2)
        environment_score = greenhouse if farming=='Greenhouse' else 1
        score = season_score**2 * water_score * soil_score * drainage_score * land_score * rotation_score * sunlight_score * environment_score
        scores.append(score)
    return np.asarray(scores)


def crop_label(rng, farm):
    # Keep plausible alternatives close to the most suitable option.
    # This defines a relative label, not a claim of absolute crop suitability.
    scores = crop_scores(farm)
    scores[scores < MIN_RELATIVE_SUITABILITY * scores.max()] = 0
    return choose(rng, CROPS, scores ** 2)


def metadata(rng, record_id):
    return [record_id,int(np.clip(round(rng.normal(46,13)),18,90)),
            choose(rng,['No_Formal_Education','Basic','Secondary','University'],[8,31,43,18]),
            choose(rng,['Owned','Rented','Shared'],[66,22,12]),
            choose(rng,['Main_Job','Side_Job'],[59,41])]


def generate():
    rng = np.random.default_rng(SEED)
    rows, seen = [], set()
    while len(rows) < N_ROWS-N_DUPLICATES:
        farm = farm_conditions(rng)
        # Avoid identical underlying X profiles. No ID or metadata in the label rule.
        key = tuple(farm)
        if key in seen:
            continue
        seen.add(key)
        crop = crop_label(rng,farm)
        # Unknown answers simulate imperfect farmer knowledge, not a new soil type.
        if rng.random()<.065:
            farm[2]='Unknown'
        if rng.random()<.045:
            farm[7]='Unknown'
        rows.append(dict(zip(COLUMNS,metadata(rng,1001+len(rows))+farm+[crop])))
    # Reserve clean originals for exact duplicate injection. Use non-overlapping
    # cells for other defects, with at most one defect per row for easy auditing.
    order = rng.permutation(len(rows)).tolist()
    duplicate_indices = order[:N_DUPLICATES]
    cursor = N_DUPLICATES
    def reserve(n):
        nonlocal cursor
        result = order[cursor:cursor+n]
        cursor += n
        return result
    for i in reserve(437):
        col = choose(rng,['Soil_Type','Sunlight','Drainage','Previous_Crop','Water_Access','Farmer_Age','Education_Level','Ownership_Type','Employment_Type'],[25,23,15,12,6,8,5,4,2])
        rows[i][col] = ''
    for i in reserve(87):
        col = choose(rng,['Sunlight','Farmer_Age'],[67,33])
        rows[i][col] = int(rng.choice([-3,-1,25,27,31] if col=='Sunlight' else [-4,8,111,149,183]))
    category_cols = ['Location','Season','Soil_Type','Land_Type','Water_Access','Drainage','Previous_Crop','Farming_Type','Education_Level','Ownership_Type','Employment_Type']
    for i in reserve(219):
        col = choose(rng,category_cols,[20,15,14,6,8,6,6,10,7,4,4])
        value = rows[i][col]
        # Reversible known variations: case or underscore-to-space.
        rows[i][col] = value.replace('_',' ') if '_' in value and rng.random()<.55 else value.upper() if rng.random()<.5 else value.lower()
    for i in reserve(143):
        col = choose(rng,category_cols,[18,14,12,6,8,6,6,12,8,5,5])
        value = rows[i][col]
        rows[i][col] = (' '+value+' ') if rng.random()<.5 else value+'  '
    rows.extend(rows[i].copy() for i in duplicate_indices)
    rng.shuffle(rows)
    assert len(rows)==N_ROWS and len(COLUMNS)==15
    assert len(rows)-len({tuple(row[c] for c in COLUMNS) for row in rows})==N_DUPLICATES
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('deepharvest_raw_v2.csv'))
    args=parser.parse_args()
    rows=generate()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    print(f'Saved {len(rows):,} synthetic records, {len(COLUMNS)} columns to {args.output}')
    print('Target distribution:',dict(Counter(r['Recommended_Crop'] for r in rows)))

if __name__=='__main__':
    main()
