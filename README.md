# AgriIntellect — Raspberry Pi application

## What it does
- Reads newline-delimited JSON from the Arduino over USB serial.
- Validates sensor ranges and fuses the three DHT11 readings.
- Displays the sensor values in English.
- Builds a soil/environment profile and ranks candidate crops using constraint filtering + a custom TOPSIS implementation.
- Recalculates rankings whenever a new serial reading arrives.

## Important interpretation
- DHT11 measures **air relative humidity**, not soil water content. The field named `estimated_moisture` in the Arduino stream currently mirrors average relative humidity. This application labels it as a humidity-derived indicator and does not treat it as a calibrated soil-moisture percentage.
- N, P and K values are accepted from the Arduino stream. Their agronomic validity depends on how those values are obtained.
- `data/crops.csv` contains starter reference ranges for demonstrating the algorithm. They are illustrative, not a verified local agronomy database. Replace them with documented, region-appropriate crop requirements before using the output for planting decisions.
- TOPSIS produces a relative ranking among the listed candidates; it does not predict yield or guarantee crop success.
- Humidity is used once in the ranking. The humidity-derived indicator is not added as a second criterion because that would double-count the same measurement.

## 1. Copy project and install
```bash
sudo apt update
sudo apt install -y python3-venv python3-pip python3-pygame python3-serial
cd AgriIntellect_RPi
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
pip install -r requirements.txt
```

If the system package `python3-pygame` is unavailable, install pygame inside the environment with `pip install pygame`.

## 2. Serial permissions
Find the Arduino:
```bash
ls -l /dev/ttyUSB*
ls -l /dev/ttyACM*
```
If it appears as `/dev/ttyACM0`, edit `config.py` and change `SERIAL_PORT`.
Add your account to the serial group:
```bash
sudo usermod -aG dialout $USER
```
Log out and back in (or reboot) for group membership to apply.

## 3. GPIO TFT display
This project renders through Pygame. A GPIO-connected SPI TFT is not automatically a standard Linux display: its exact controller and driver determine whether it appears as `/dev/fb1`, `/dev/fb0`, or another device.

- Install/enable the kernel driver for your particular TFT first.
- Check framebuffer devices: `ls -l /dev/fb*`
- If the TFT is `/dev/fb1`, keep `FRAMEBUFFER = "/dev/fb1"` in `config.py`.
- If it is `/dev/fb0`, change the setting accordingly.
- If the driver exposes the display through the desktop instead, set `FRAMEBUFFER = None`.

The display dimensions are set to 480x320 as a common landscape TFT size. Change `SCREEN_WIDTH` and `SCREEN_HEIGHT` in `config.py` if your panel differs. No HDMI display is required when the GPIO TFT is configured as a framebuffer.

**The exact TFT controller/driver cannot be inferred from “3-inch GPIO TFT”.** If it does not expose a framebuffer, the driver must be configured for its controller before this UI can render.

## 4. Run
```bash
python main.py
```

The application expects the Arduino to send one JSON object per line at 115200 baud. It first tries `/dev/ttyUSB0`, then scans serial ports.

## 5. Navigation (no touchscreen)
- `1`: Soil Profile
- `2`: Crop Recommendation
- `3`: Algorithm Analysis
- Left/Right arrows: previous/next tab
- `Q` or `Esc`: quit

Optional physical buttons can be connected:
- Previous button: BCM GPIO 17 to GND
- Next button: BCM GPIO 27 to GND

Install GPIO support if using buttons:
```bash
sudo apt install -y python3-gpiozero
```
Then set `BUTTON_PREVIOUS_BCM = 17` and `BUTTON_NEXT_BCM = 27` in `config.py`.
Do not connect a button to 5V; use GPIO-to-GND with the configured pull-up.

## Algorithm notes
For three DHT11s, the code compares each reading against the median of the available sensors. A reading more than 5°C (temperature) or 20 percentage points (humidity) from the median is marked as an outlier. This is a conservative demonstration threshold, not a laboratory calibration.

The accepted readings are smoothed with a rolling median. If all three sensors are exposed to a temperature/humidity change, the fused value will move and the crop ranking will update. If only one sensor is heated while the other two remain unchanged, the consensus filter may correctly classify that lone reading as an outlier. For a demonstration, expose all three sensors to the same changed air, or adjust the consensus tolerance after testing.

The crop ranking uses:
- Temperature compatibility
- Relative-humidity compatibility
- Nitrogen compatibility
- Phosphorus compatibility
- Potassium compatibility

Weights: 0.30, 0.25, 0.15, 0.12, 0.18 respectively. These are project starting weights and should be justified/validated for your chosen crop set.

The DS18B20 temperature is displayed as probe temperature, but it is not used as soil moisture or as a crop-ranking criterion in this initial model.
