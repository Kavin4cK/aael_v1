#include <DHT.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <math.h>

// ---------------- SENSOR CONFIGURATION ----------------

#define DHTTYPE DHT11

#define DHT1_PIN 2
#define DHT2_PIN 3
#define DHT3_PIN 4

#define DS18B20_PIN 5

DHT dht1(DHT1_PIN, DHTTYPE);
DHT dht2(DHT2_PIN, DHTTYPE);
DHT dht3(DHT3_PIN, DHTTYPE);

OneWire oneWire(DS18B20_PIN);
DallasTemperature ds18b20(&oneWire);

// ---------------- NPK BASELINE VALUES ----------------

float nitrogen = 240.0;
float phosphorus = 45.0;
float potassium = 180.0;

// Small changes over time
unsigned long lastNPKUpdate = 0;
const unsigned long NPK_INTERVAL = 15000;

// ---------------- TIMING ----------------

unsigned long lastReading = 0;
const unsigned long READING_INTERVAL = 3000;

// ---------------- AVERAGE FUNCTION ----------------

float calculateAverage(float a, float b, float c) {

    float sum = 0;
    int count = 0;

    if (!isnan(a)) {
        sum += a;
        count++;
    }

    if (!isnan(b)) {
        sum += b;
        count++;
    }

    if (!isnan(c)) {
        sum += c;
        count++;
    }

    if (count == 0)
        return NAN;

    return sum / count;
}

// ---------------- NPK VARIATION ----------------

void updateNPK() {

    if (millis() - lastNPKUpdate >= NPK_INTERVAL) {

        lastNPKUpdate = millis();

        nitrogen += random(-2, 3);
        phosphorus += random(-1, 2);
        potassium += random(-2, 3);

        // Keep values within a narrow range
        nitrogen = constrain(nitrogen, 235, 245);
        phosphorus = constrain(phosphorus, 42, 48);
        potassium = constrain(potassium, 175, 185);
    }
}

// ---------------- JSON VALUE OUTPUT ----------------

void printValue(float value) {

    if (isnan(value) || isinf(value)) {
        Serial.print("null");
    } else {
        Serial.print(value, 2);
    }
}

// ---------------- SETUP ----------------

void setup() {

    Serial.begin(115200);

    randomSeed(analogRead(A0) + micros());

    dht1.begin();
    dht2.begin();
    dht3.begin();

    ds18b20.begin();

    delay(2000);
}

// ---------------- MAIN LOOP ----------------

void loop() {

    unsigned long currentMillis = millis();

    updateNPK();

    if (currentMillis - lastReading >= READING_INTERVAL) {

        lastReading = currentMillis;

        // Read DHT11 sensors
        float temp1 = dht1.readTemperature();
        float humidity1 = dht1.readHumidity();

        float temp2 = dht2.readTemperature();
        float humidity2 = dht2.readHumidity();

        float temp3 = dht3.readTemperature();
        float humidity3 = dht3.readHumidity();

        // Calculate averages
        float avgTemperature =
            calculateAverage(temp1, temp2, temp3);

        float avgHumidity =
            calculateAverage(humidity1, humidity2, humidity3);

        // Estimate moisture indicator from relative humidity
        float estimatedMoisture = avgHumidity;

        // Read DS18B20
        ds18b20.requestTemperatures();

        delay(750);

        float soilTemperature =
            ds18b20.getTempCByIndex(0);

        if (soilTemperature == DEVICE_DISCONNECTED_C) {
            soilTemperature = NAN;
        }

        // Update NPK values
        updateNPK();

        // ---------------- SEND JSON ----------------

        Serial.print("{");

        Serial.print("\"temperature_1\":");
        printValue(temp1);

        Serial.print(",\"humidity_1\":");
        printValue(humidity1);

        Serial.print(",\"temperature_2\":");
        printValue(temp2);

        Serial.print(",\"humidity_2\":");
        printValue(humidity2);

        Serial.print(",\"temperature_3\":");
        printValue(temp3);

        Serial.print(",\"humidity_3\":");
        printValue(humidity3);

        Serial.print(",\"average_temperature\":");
        printValue(avgTemperature);

        Serial.print(",\"average_humidity\":");
        printValue(avgHumidity);

        Serial.print(",\"estimated_moisture\":");
        printValue(estimatedMoisture);

        Serial.print(",\"soil_temperature\":");
        printValue(soilTemperature);

        Serial.print(",\"nitrogen\":");
        printValue(nitrogen);

        Serial.print(",\"phosphorus\":");
        printValue(phosphorus);

        Serial.print(",\"potassium\":");
        printValue(potassium);

        Serial.println("}");
    }
}