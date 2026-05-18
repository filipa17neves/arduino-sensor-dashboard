# Arduino Sensor Dashboard

A real-time multi-sensor monitoring system built with Arduino and Python.
An Arduino board reads four environmental sensors and streams the
measurements over serial; a Tkinter desktop app plots them live and shows
warnings when the proximity sensor reports an object too close.

Originally developed as the second assignment for the *Instrumentation and
Control* course (2022/2023). Grade: **16.8 / 20**.

![Physical system](images/physical-system.jpg)

## Features

- Four sensors sampled with two independent timing loops (20 ms and 1 s)
  using a cooperative, non-blocking scheduler.
- 16x2 I2C LCD shows live readings on the device itself.
- Tkinter dashboard with:
  - Two real-time line charts (temperature + light intensity) backed by
    Matplotlib, with a sliding-window X-axis.
  - Distance progress bar with a visual proximity warning (image swap +
    label colour change) when the obstacle is closer than 10 cm.
  - Humidity arc gauge.
- CSV-encoded serial frames, easy to parse / log / replay.

## Hardware

| Component       | Model         | Pin(s)          |
| --------------- | ------------- | --------------- |
| Microcontroller | Arduino Uno   | —               |
| Temperature     | TMP36         | A0              |
| Light           | LDR (10 kΩ divider) | A3        |
| Distance        | HC-SR04       | trig 7, echo 6  |
| Humidity + temp | DHT11         | D2              |
| Display         | 16x2 I2C LCD  | I2C addr `0x27` |

Wiring follows the standard recipe for each sensor (TMP36 powered from 5 V
with output on the analog pin, LDR in a voltage divider with a 10 kΩ
fixed resistor, HC-SR04 powered from 5 V with separate trigger/echo,
DHT11 with a pull-up on data). See `docs/report.pdf` (in Portuguese) for
the full schematic.

![Tinkercad schematic](images/tinkercad-schematic.jpg)

## Repository layout

```
arduino-sensor-dashboard/
├── arduino/
│   └── sensor_dashboard/
│       └── sensor_dashboard.ino   # Firmware (Arduino sketch)
├── python/
│   ├── main.py                    # Entry point: GUI + serial reader thread
│   ├── interface.py               # Tkinter dashboard layout
│   ├── time_plots.py              # Matplotlib-in-Tk live chart widget
│   └── requirements.txt
├── images/                        # Screenshots + photos of the build
├── docs/
│   └── report.pdf                 # Original academic report (Portuguese)
├── LICENSE
└── README.md
```

## Setup

### 1. Flash the Arduino

1. Open `arduino/sensor_dashboard/sensor_dashboard.ino` in the Arduino IDE.
2. Install the required libraries via *Sketch → Include Library → Manage
   Libraries…*:
   - `LiquidCrystal_I2C` (Frank de Brabander)
   - `DHT sensor library` (Adafruit)
3. Select your board and serial port, then upload.

The board will start streaming CSV lines at 9600 baud as soon as power is
applied.

### 2. Run the Python dashboard

Requires **Python 3.8+**.

```bash
cd python
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Edit `main.py` and set `SERIAL_PORT` to match your environment:

```python
SERIAL_PORT = "COM7"               # Windows
# SERIAL_PORT = "/dev/ttyACM0"     # Linux
# SERIAL_PORT = "/dev/tty.usbmodem14101"  # macOS
```

Make sure the background image files (`apagado1.png`, `acesas.png`,
`apagado3.png`) live next to `interface.py`. If you don't have them, the
GUI will fail to load — either supply your own assets or remove the
PhotoImage / Label lines from `interface.py`.

Then launch:

```bash
python main.py
```

## Serial protocol

The Arduino emits one CSV frame per second:

```
temperature, mean_10, cm, ldr_value, h, t, hic, lux
```

| Field         | Unit | Source                          |
| ------------- | ---- | ------------------------------- |
| `temperature` | °C   | TMP36 (raw)                     |
| `mean_10`     | °C   | TMP36 (10-sample moving average)|
| `cm`          | cm   | HC-SR04                         |
| `ldr_value`   | 0–1023 | LDR (raw ADC)                 |
| `h`           | %    | DHT11 humidity                  |
| `t`           | °C   | DHT11 temperature               |
| `hic`         | °C   | Heat index (computed)           |
| `lux`         | lux  | LDR (converted)                 |

The Python side currently uses the first five fields; extending it to
plot the rest is a one-line change in `main.py`.

## Gallery

### Dashboard

<img src="dashboard-screenshot.png" width="600" alt="Control Monitor Dashboard">

### Hardware

| Physical setup | Circuit diagram |
| --- | --- |
| <img src="hardware-setup.jpg" width="420" alt="Hardware setup"> | <img src="circuit-diagram.png" width="420" alt="Circuit diagram"> |

### LCD & Status LEDs

| LCD output | LEDs / status overlay |
| ------------------- | --------------------- |
| ![LCD](images/lcd-display.jpg) | ![LEDs on](images/leds-on.png) ![LEDs off](images/leds-off.png) |

## Authors

- **Filipa Neves**
- **Maria João Mota**

Instrumentation and Control, 2022/2023.

## License

[MIT](LICENSE) — feel free to reuse, adapt, and rebuild.
