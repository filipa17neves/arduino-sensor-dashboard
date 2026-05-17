"""
main.py — Sensor Dashboard entry point
--------------------------------------
Spawns the Tkinter GUI and a background thread that reads the Arduino's
serial output (one CSV-encoded sample per line) and pushes each value into
the matching widget.

Serial frame format (sent by the Arduino sketch at 1 Hz):

    temp, mean_temp, distance_cm, ldr_value, humidity

Where:
    temp        — raw TMP36 reading in °C
    mean_temp   — 10-sample moving average of `temp`
    distance_cm — HC-SR04 distance in cm
    ldr_value   — raw analog LDR reading (0–1023)
    humidity    — DHT11 humidity in % (also re-used to drive the arc gauge)

NOTE: edit `SERIAL_PORT` below to match the port the Arduino is connected
to on your machine (e.g. "COM7" on Windows, "/dev/ttyACM0" on Linux,
"/dev/tty.usbmodem*" on macOS).
"""

import threading
import time

import serial

from interface import GUI

# --- Configuration -----------------------------------------------------------
SERIAL_PORT = "COM7"   # change to your Arduino's serial port
BAUD_RATE = 9600
EXPECTED_FIELDS = 5    # number of comma-separated values per frame

# Flag flipped to False when the GUI is closed so the reader thread exits.
windowIsOpen = True


def update():
    """Background loop: read one CSV line per iteration and update the GUI."""
    while windowIsOpen:
        # decode() turns bytes into str; strip() removes whitespace/CR/LF
        line = ser.readline().decode().strip()
        print(line)

        # Split the CSV frame into individual values
        values = line.split(",")
        print(values)

        # Defensive check: skip malformed frames
        if len(values) == EXPECTED_FIELDS:
            try:
                # Convert every field to float in one pass
                values = [float(v) for v in values]

                # Temperature chart: raw, moving average, DHT11 (3 series)
                gui.timePlot1.update([values[0], values[1], values[4]])

                # Light chart: LDR only (1 series)
                gui.timePlot2.update([values[3]])

                # Distance progress bar (0–100 cm)
                gui.pb['value'] = [values[2]]

                # Proximity warning: under 10 cm flip the label red and
                # swap the lights overlay to the "off" image
                if gui.pb['value'] <= 10:
                    gui.distance_label['fg'] = 'red'
                    print('Distance too short!')
                    gui.luzlabel.config(image=gui.light_off_img)
                else:
                    gui.distance_label['fg'] = '#003152'
                    gui.luzlabel.config(image=gui.light_on_img)

                # Humidity arc gauge (driven from the same LDR slot for
                # demo purposes — replace with the DHT11 humidity field if
                # you prefer the literal mapping)
                gui.update_progress(values[3])

            except Exception:
                # Garbled frame — skip silently and wait for the next one
                pass

        time.sleep(0.1)


if __name__ == "__main__":
    # Series legend for the temperature chart
    gui = GUI("Sensor Dashboard", ["TMP36", "Moving Avg", "DHT11"])

    # Open the serial connection to the Arduino
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE)

    # Run the reader loop in a daemon-like background thread
    updateThread = threading.Thread(target=update)
    updateThread.start()

    # Hand control to the Tk event loop
    gui.mainloop()

    # Tk window closed: stop the reader thread and release the port
    windowIsOpen = False
    ser.close()
