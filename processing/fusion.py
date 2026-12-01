import math
import statistics
from collections import deque
from config import HISTORY_LENGTH

def valid_number(x, lo, hi):
    try:
        x = float(x)
        return math.isfinite(x) and lo <= x <= hi
    except (TypeError, ValueError):
        return False

class SensorFusion:
    """
    Validates each sensor channel, uses a three-sensor consensus for DHT11
    readings, and smooths accepted values with a short rolling median.
    A sensor is not rejected merely because its value changes over time.
    """
    def __init__(self):
        self.history = {}
        self._status = {"accepted": [], "rejected": [], "message": "Waiting for readings"}

    def _median_filter(self, key, value):
        q = self.history.setdefault(key, deque(maxlen=HISTORY_LENGTH))
        q.append(float(value))
        return float(statistics.median(q))

    def process(self, raw):
        ranges = {
            "temperature_1": (-10, 60), "temperature_2": (-10, 60),
            "temperature_3": (-10, 60),
            "humidity_1": (0, 100), "humidity_2": (0, 100),
            "humidity_3": (0, 100),
            "soil_temperature": (-55, 125),
            "nitrogen": (0, 2000), "phosphorus": (0, 2000),
            "potassium": (0, 2000),
            "average_temperature": (-10, 60),
            "average_humidity": (0, 100),
            "estimated_moisture": (0, 100),
        }
        clean = {}
        accepted, rejected = [], []

        for key, bounds in ranges.items():
            value = raw.get(key)
            if valid_number(value, *bounds):
                clean[key] = float(value)
                accepted.append(key)
            elif value is not None:
                rejected.append(key)

        # Fuse the individual DHT readings. A single channel far from the
        # three-sensor median is marked suspect; two agreeing channels form
        # the consensus. Tolerances suit DHT11's relatively coarse accuracy.
        fused = {}
        for prefix, tolerance in (("temperature", 5.0), ("humidity", 20.0)):
            keys = [f"{prefix}_{i}" for i in (1, 2, 3) if f"{prefix}_{i}" in clean]
            vals = [clean[k] for k in keys]
            if vals:
                med = statistics.median(vals)
                kept = [(k, v) for k, v in zip(keys, vals) if abs(v - med) <= tolerance]
                dropped = [k for k, v in zip(keys, vals) if abs(v - med) > tolerance]
                rejected.extend(dropped)
                if kept:
                    fused[prefix] = statistics.median([v for _, v in kept])
                    fused[prefix + "_valid_count"] = len(kept)
                    for k, v in kept:
                        fused[k] = self._median_filter(k, v)

        # DS18B20 is independent. Reject common disconnected sentinel (-127).
        if "soil_temperature" in clean and clean["soil_temperature"] > -55:
            fused["soil_temperature"] = self._median_filter(
                "soil_temperature", clean["soil_temperature"]
            )

        # NPK channels are passed through after range validation.
        for key in ("nitrogen", "phosphorus", "potassium"):
            if key in clean:
                fused[key] = clean[key]

        # Humidity-derived indicator is retained as an air-humidity proxy.
        # It is NOT treated as measured volumetric soil water content.
        if "humidity" in fused:
            fused["humidity"] = fused["humidity"]
            fused["estimated_moisture"] = clean.get(
                "estimated_moisture", fused["humidity"]
            )
        fused["accepted_fields"] = accepted
        fused["rejected_fields"] = sorted(set(rejected))
        self._status = {
            "accepted": accepted,
            "rejected": sorted(set(rejected)),
            "message": f"{len(accepted)} valid fields; {len(set(rejected))} rejected",
        }
        return fused

    def status(self):
        return dict(self._status)
