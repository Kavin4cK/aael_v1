from copy import deepcopy
from algorithms.crop_ranking import recommend

def temperature_sensitivity(profile, offsets=(-4, -2, 0, 2, 4)):
    output = []
    for delta in offsets:
        p = deepcopy(profile)
        if p.get("air_temperature_c") is not None:
            p["air_temperature_c"] += delta
        ranked = recommend(p)
        output.append({
            "temperature_change_c": delta,
            "top_crop": ranked[0]["crop"] if ranked else "No crop passed constraints"
        })
    return output
