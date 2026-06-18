/*
  ESP-32 LED Brightness Control via Hand Gesture
  
  Der Python-Code sendet Werte im Format: L:XXX\n
  Wobei XXX ein Wert von 0-255 ist (LED Helligkeit)
  
  Hardwareverbindung:
  - LED+ -> GPIO Pin (siehe unten) über 220Ω Widerstand
  - LED- -> GND
  - USB -> Computer (für Daten-Transfer)
*/

// --- Konfiguration ---
// 🎯 HIER DEN GPIO PIN ÄNDERN falls du einen anderen verwendest!
const int LED_PIN = 5;          // ← GPIO Pin für LED (D5, rechte Seite)
const int PWM_CHANNEL = 0;      // PWM Channel (0-15)
const int PWM_FREQUENCY = 1000; // 1 kHz PWM Frequenz
const int PWM_RESOLUTION = 8;   // 8-bit (0-255)

String inputBuffer = "";         // Buffer für emfangene Daten

void setup() {
  // Serielle Kommunikation starten
  Serial.begin(115200);
  delay(1000);
  
  // PWM konfigurieren
  ledcSetup(PWM_CHANNEL, PWM_FREQUENCY, PWM_RESOLUTION);
  ledcAttachPin(LED_PIN, PWM_CHANNEL);
  
  // Initiale LED-Wert (aus)
  ledcWrite(PWM_CHANNEL, 0);
  
  Serial.println("ESP-32 bereit!");
  Serial.println("Empfange Signale im Format: L:XXX (0-255)");
}

void loop() {
  // Daten vom Python-Skript empfangen
  if (Serial.available()) {
    char inChar = Serial.read();
    inputBuffer += inChar;
    
    // Auf Zeilenumbruch warten
    if (inChar == '\n') {
      processCommand(inputBuffer);
      inputBuffer = "";  // Buffer leeren
    }
  }
  
  delay(10);  // Kleine Verzögerung
}

void processCommand(String command) {
  // Kommando parsen: "L:123"
  if (command.startsWith("L:")) {
    String valueStr = command.substring(2);  // "123" extrahieren
    valueStr.trim();                          // Whitespace entfernen
    
    int brightness = valueStr.toInt();  // String zu Int
    
    // Sicherheitscheck: Wert zwischen 0-255
    brightness = constrain(brightness, 0, 255);
    
    // LED-Helligkeit setzen
    ledcWrite(PWM_CHANNEL, brightness);
    
    // Debug-Ausgabe (optional)
    Serial.print("LED auf ");
    Serial.print(brightness);
    Serial.println("% gesetzt");
  }
}
