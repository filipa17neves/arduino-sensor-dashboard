/*
 * Sensor Dashboard — Arduino firmware
 * ------------------------------------
 * Reads four sensors and streams the measurements over Serial as a
 * CSV-encoded line, once per second, for the companion Python dashboard
 * to plot in real time. The current readings are also shown on a 16x2
 * I2C LCD.
 *
 * Sensors:
 *   - TMP36   (analog temperature sensor)        -> A0
 *   - HC-SR04 (ultrasonic distance sensor)       -> trigger pin 7, echo pin 6
 *   - LDR     (light-dependent resistor)         -> A3
 *   - DHT11   (digital humidity + temperature)   -> D2
 *
 * Display:
 *   - 16x2 I2C LCD at address 0x27
 *
 * Serial frame (1 Hz, 9600 baud):
 *   temperature, mean_10, cm, ldr_value, h, t, hic, lux
 *
 * The fast sensors (TMP36, LDR) are sampled every 20 ms; the slow ones
 * (HC-SR04, DHT11) every 1 s. Two non-blocking timers (Timeout20 and
 * Timeout1000) coordinate the schedules so the loop never calls delay().
 *
 * Authors: Filipa Neves, Maria João Mota
 * Course:  Instrumentation and Control (2022/2023)
 */

#include <LiquidCrystal_I2C.h>
#include "DHT.h"

// --- Pin map ----------------------------------------------------------------
#define ADC_PIN A0           // TMP36 analog output
#define PING_PIN 7           // HC-SR04 trigger pin
#define ECHO_PIN 6           // HC-SR04 echo pin
#define PIN_LDR A3           // LDR analog output
#define DHTPIN 2             // DHT11 data pin
#define DHTTYPE DHT11        // DHT11 sensor type

// HC-SR04: speed of sound rule-of-thumb (~58 µs per cm round-trip)
#define MICROSECONDS_PER_CENTIMETERS 59

// --- Peripherals ------------------------------------------------------------
LiquidCrystal_I2C lcd(0x27, 16, 2);   // 16x2 I2C LCD at address 0x27
DHT dht(DHTPIN, DHTTYPE);

// --- Sensor readings --------------------------------------------------------
unsigned int ADC_value = 0;
unsigned long duration, inches, cm;
float ADC_voltage = 0.0;
float temperature = 0.0;     // raw TMP36 reading in °C
float mean_10 = 0.0;         // 10-sample moving average of `temperature`
int ldr_value = 0;
float h = 0.0;               // DHT11 humidity (%)
float t = 0.0;               // DHT11 temperature (°C)
float hic = 0.0;             // computed heat index
float resistance = 0.0;      // LDR resistance (ohms)
float lux = 0.0;             // LDR illuminance (lux)

// --- Cooperative scheduler --------------------------------------------------
unsigned long delay20 = 20;          // fast loop period (ms)
unsigned long delay1000 = 1000;      // slow loop period (ms)
bool Timeout20 = false;
bool Timeout1000 = false;
unsigned long delayStart = 0;
int incomingByte = 0;


long microsecondsToCentimeters(long microseconds) {
    return microseconds / MICROSECONDS_PER_CENTIMETERS;
}

// Drains incoming serial bytes (currently unused by the Python side, but
// kept so the buffer never fills up).
void updateSerial() {
    if (Serial.available() > 0) {
        incomingByte = Serial.read();
    }
}

void setup() {
    Serial.begin(9600);
    pinMode(PING_PIN, OUTPUT);
    pinMode(ECHO_PIN, INPUT);
    lcd.init();
    lcd.backlight();
    DHT dht(DHTPIN, DHTTYPE);
}

// Sets Timeout20 = true every `delay20` milliseconds (non-blocking).
void updateTimer20() {
    if ((millis() - delayStart) >= delay20) {
        delayStart += delay20;
        Timeout20 = true;
    }
}

// Sets Timeout1000 = true every `delay1000` milliseconds (non-blocking).
void updateTimer1000() {
    if ((millis() - delayStart) >= delay1000) {
        delayStart += delay1000;
        Timeout1000 = true;
    }
}

// --- Sensor read routines ---------------------------------------------------

// TMP36 — analog temperature sensor.
// Datasheet conversion: V = ADC * 5 / 1023, T(°C) = (V - 0.5) * 100.
void tmp36() {
    ADC_value = analogRead(ADC_PIN);
    ADC_voltage = ADC_value * 5. / 1023.;
    temperature = (ADC_voltage - 0.5) * 100.;
    // Exponential moving average: smooths out fast noise (~10 samples)
    mean_10 = mean_10 * .9 + temperature * .1;
}

// HC-SR04 — ultrasonic distance sensor.
// Sends a 10 µs trigger pulse, measures echo pulse width, converts to cm.
void sonar() {
    digitalWrite(PING_PIN, LOW);
    delayMicroseconds(2);
    digitalWrite(PING_PIN, HIGH);
    delayMicroseconds(10);
    digitalWrite(PING_PIN, LOW);
    duration = pulseIn(ECHO_PIN, HIGH);
    cm = microsecondsToCentimeters(duration);
}

// LDR — light-dependent resistor in a voltage divider with a 10 kΩ resistor.
// Computes resistance from the divider equation and converts to lux.
void ldr() {
    ldr_value = analogRead(PIN_LDR);
    resistance = (1023 - ldr_value) * 10000 / ldr_value;
    lux = 500 / resistance;
}

// DHT11 — digital humidity + temperature sensor (returns NaN on read error).
void dht11() {
    h = dht.readHumidity();
    t = dht.readTemperature();
    if (isnan(h) || isnan(t)) {
        // Skip frame on read failure (DHT11 occasionally times out)
        return;
    }
    hic = dht.computeHeatIndex(t, h, false);
}

// Shows lux / temperature / distance on the LCD.
void updateLCD() {
    lcd.setCursor(0, 0);
    lcd.print("L:");
    lcd.print(lux);
    lcd.setCursor(0, 1);
    lcd.print("T:");
    lcd.print(temperature);
    lcd.print(" deg");
    lcd.setCursor(10, 0);
    lcd.print("D:");
    lcd.print(cm);
    lcd.print("cm");
}

void loop() {
    // --- Fast loop (every 20 ms): noisy analog sensors --------------------
    updateTimer20();
    if (Timeout20 == true) {
        tmp36();
        ldr();
        Timeout20 = false;
    }

    // --- Slow loop (every 1 s): sonar + DHT11 + serial frame --------------
    updateTimer1000();
    if (Timeout1000 == true) {
        sonar();
        dht11();
        Timeout1000 = false;
        updateSerial();

        // CSV frame consumed by main.py on the host side
        Serial.print(temperature); Serial.print(",");   // value 1
        Serial.print(mean_10);     Serial.print(",");   // value 2
        Serial.print(cm);          Serial.print(",");   // value 3
        Serial.print(ldr_value);   Serial.print(",");   // value 4
        Serial.print(h);           Serial.print(",");   // value 5
        Serial.println(t);                              // value 6
        Serial.print(",");
        Serial.print(hic);         Serial.print(",");   // value 7
        Serial.println(lux);                            // value 8
    }
    updateLCD();
    delay(20);
}
