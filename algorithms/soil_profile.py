def _band(value, low, ideal_low, ideal_high, high):
    if value is None:
        return "Unavailable"
    if ideal_low <= value <= ideal_high:
        return "Favourable"
    if low <= value < ideal_low or ideal_high < value <= high:
        return "Moderate"
    return "Outside reference range"

def build_profile(fused, status):
    t = fused.get("temperature")
    h = fused.get("humidity")
    npk = {k: fused.get(k) for k in ("nitrogen", "phosphorus", "potassium")}
    return {
        "air_temperature_c": t,
        "relative_humidity_pct": h,
        "estimated_moisture_pct": fused.get("estimated_moisture"),
        "probe_temperature_c": fused.get("soil_temperature"),
        "npk": npk,
        "temperature_assessment": _band(t, 10, 22, 32, 45),
        "humidity_assessment": _band(h, 20, 45, 75, 100),
        "sensor_reliability": status.get("message", ""),
        "accepted_fields": fused.get("accepted_fields", []),
        "rejected_fields": fused.get("rejected_fields", []),
    }
