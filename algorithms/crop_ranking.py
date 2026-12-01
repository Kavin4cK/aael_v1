import csv
from pathlib import Path
from algorithms.topsis import topsis

DATA = Path(__file__).resolve().parents[1] / "data" / "crops.csv"

def range_score(value, low, ideal_low, ideal_high, high):
    """Piecewise compatibility score: 1 inside ideal band, decays to 0."""
    if value is None:
        return 0.50  # neutral treatment when a criterion is unavailable
    value, low, ideal_low, ideal_high, high = map(
        float, (value, low, ideal_low, ideal_high, high)
    )
    if ideal_low <= value <= ideal_high:
        return 1.0
    if value < ideal_low:
        return max(0.0, (value - low) / max(ideal_low - low, 1e-9))
    return max(0.0, (high - value) / max(high - ideal_high, 1e-9))

def read_crops():
    with DATA.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def recommend(profile):
    t = profile.get("air_temperature_c")
    h = profile.get("relative_humidity_pct")
    npk = profile.get("npk", {})
    crops = read_crops()
    names, matrix, feasible = [], [], []

    for c in crops:
        # Five criteria: air temperature, relative humidity, N, P and K.
        scores = [
            range_score(t, c["temp_min"], c["temp_ideal_min"], c["temp_ideal_max"], c["temp_max"]),
            range_score(h, c["humidity_min"], c["humidity_ideal_min"], c["humidity_ideal_max"], c["humidity_max"]),
            range_score(npk.get("nitrogen"), c["n_min"], c["n_ideal_min"], c["n_ideal_max"], c["n_max"]),
            range_score(npk.get("phosphorus"), c["p_min"], c["p_ideal_min"], c["p_ideal_max"], c["p_max"]),
            range_score(npk.get("potassium"), c["k_min"], c["k_ideal_min"], c["k_ideal_max"], c["k_max"]),
        ]
        # Hard feasibility gate only on temperature and humidity, when present.
        climate_ok = True
        if t is not None:
            climate_ok &= float(c["temp_min"]) <= t <= float(c["temp_max"])
        if h is not None:
            climate_ok &= float(c["humidity_min"]) <= h <= float(c["humidity_max"])
        names.append(c["crop"])
        matrix.append(scores)
        feasible.append(bool(climate_ok))

    # Weights sum to 1; climate is emphasised, nutrients remain influential.
    scores = topsis(matrix, [0.30, 0.25, 0.15, 0.12, 0.18], [True] * 5)
    results = []
    for i, name in enumerate(names):
        if feasible[i]:
            results.append({
                "crop": name,
                "score": float(scores[i]),
                "suitability": round(float(scores[i]) * 100, 1),
                "criteria_scores": [round(v * 100, 1) for v in matrix[i]],
            })
    results.sort(key=lambda x: x["score"], reverse=True)
    return results
