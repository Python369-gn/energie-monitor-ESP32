#include <WiFi.h>
#include <PubSubClient.h>

const int POT = 34;  // ADC1, utilisable avec le Wi-Fi
const int LED = 23;
const char* TOPIC = "ame/guinee/6222dccd-ad75-47de-871a-0a2f2e794c67/watts";

WiFiClient wifi;
PubSubClient mqtt(wifi);
unsigned long dernierEnvoi = 0;
unsigned long dernierEssai = 0;

void setup() {
  Serial.begin(115200);
  pinMode(LED, OUTPUT);
  analogReadResolution(12);  // 0 à 4095
  WiFi.begin("Wokwi-GUEST", "", 6);
  WiFi.setAutoReconnect(true);
  mqtt.setServer("test.mosquitto.org", 1883);
  Serial.println("Connexion au Wi-Fi virtuel...");
}

void loop() {
  int watts = map(analogRead(POT), 0, 4095, 0, 3000);
  digitalWrite(LED, watts > 2000 ? HIGH : LOW);

  unsigned long maintenant = millis();
  if (WiFi.status() == WL_CONNECTED) {
    if (!mqtt.connected() && maintenant - dernierEssai >= 5000) {
      dernierEssai = maintenant;
      String id = "ame-" + String(esp_random(), HEX);
      if (mqtt.connect(id.c_str())) {
        Serial.println("MQTT connecté");
      } else {
        Serial.printf("Échec MQTT (%d), nouvel essai dans 5 s\n", mqtt.state());
      }
    }
    mqtt.loop();
    if (mqtt.connected() && maintenant - dernierEnvoi >= 2000) {
      dernierEnvoi = maintenant;
      if (mqtt.publish(TOPIC, String(watts).c_str())) {
        Serial.printf("Puissance simulée envoyée : %d W\n", watts);
      }
    }
  }
  delay(50);
}
