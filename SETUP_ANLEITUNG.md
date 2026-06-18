# LED Steuerung mit ESP-32 und Handgestos - Aufbauanleitung

## 🎯 Übersicht
Dein Python-Programm erkennt die Distanz zwischen Daumen und Zeigefinger und sendet diese Werte an den ESP-32. Der ESP-32 steuert damit die Helligkeit einer LED.

---

## 📋 Hardware-Anforderungen
- **ESP-32 Microcontroller Board**
- **LED** (beliebige Farbe)
- **Stromwiderstand** (optional, z.B. 220Ω - schützt die LED)
- **USB-Kabel** (für Datenübertragung)
- **Breadboard & Jumperkabel**

---

## 🔌 Verdrahtung auf dem Breadboard

```
ESP-32                              
├─ GPIO Pin (z.B. 5, 18, 19, etc.) ──── Resistor (220Ω) ──── LED+ (positive Seite)
│                                                                LED- ──── GND
└─ GND ──── Gemeinsamer GND ───────────────────────────────────────────

USB-Kabel: ESP-32 USB → Computer
```

### ESP-32 Pinbelegung (DevKit v1)

Das Pinout-Layout des ESP-32:

```
                USB
                ✓
        ┌───────────────┐
    GND │  ·  ·  ·  ·   │ VIN (5V)
    GND │  ·  ·  ·  ·   │ GND ✓ (HIER!)
    15  │  ·  ·  ·  ·   │ D34
    13  │  ·  ·  ·  ·   │ D35
    12  │  ·  ·  ·  ·   │ D32
    14  │  ·  ·  ·  ·   │ D33
    27  │  ·  ·  ·  ·   │ D25
    26  │  ·  ·  ·  ·   │ D26
    25  │  ·  ·  ·  ·   │ D27
    33  │  ·  ·  ·  ·   │ D14
    32  │  ·  ·  ·  ·   │ D12
    35  │  ·  ·  ·  ·   │ GND ✓ (auch gut!)
    34  │  ·  ·  ·  ·   │ D13
    39  │  ·  ·  ·  ·   │ D9
    36  │  ·  ·  ·  ·   │ D10
    EN  │  ·  ·  ·  ·   │ D11
    5   │  ·  ·  ·  ·   │ D8 ✓ (GPIO 5 alternativ)
    18  │  ·  ·  ·  ·   │ D7 ✓ (GPIO 18 gut!)
    19  │  ·  ·  ·  ·   │ D6
        └───────────────┘
          Micro-USB
```

### 🎯 GPIO Pins für LED (PWM-fähig):

| Priorität | GPIO Pin | Position | Bemerkung |
|-----------|----------|----------|-----------|
| **🏆 1. Wahl** | GPIO 18 | Rechts oben | Sehr einfach zu finden |
| ⭐ 2. Wahl | GPIO 5 | Unten links | Neben "18" |
| ⭐ 3. Wahl | GPIO 27 | Mitte links | Auch gut |
| 4. Wahl | GPIO 26 | Mitte links | Auch möglich |

### Detailliert:
| Komponente | ESP-32 Pin | Bemerkung |
|-----------|-----------|-----------|
| LED+ (positive Seite) | **GPIO 18** (empfohlen!) oder GPIO 5, 27, 26 | Über 220Ω Widerstand |
| LED- (negative Seite) | GND (irgendein GND Pin!) | Alle GND Pins funktionieren |
| USB | Micro-USB Port | Daten + Stromversorgung |

---

## 💻 Software Setup

### 1️⃣ Arduino IDE auf ESP-32 vorbereiten

Falls noch nicht geschehen:
1. [Arduino IDE installieren](https://www.arduino.cc/en/software)
2. In Arduino IDE:
   - `Preferences` → `Additional Boards Manager URLs`
   - Folgende URL hinzufügen:
     ```
     https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
     ```
   - `Tools` → `Board Manager` → Nach "ESP32" suchen → Installieren

### 2️⃣ Arduino Code auf ESP-32 laden

1. `esp32_led_control.ino` in Arduino IDE öffnen
2. `Tools` → Board: **ESP32 Dev Module** auswählen
3. Richtigen **COM-Port** auswählen:
   - **macOS/Linux**: `/dev/cu.SLAB_USBtoUART` oder `/dev/cu.usbserial-*`
   - Wenn mehrere: `Tools` → `Serial Monitor` öffnen und schauen welche sich rührt
4. **Upload** Button klicken (⬆️)
5. Warten bis "Leaving... Hard resetting via RTS pin..." erscheint ✓

### 3️⃣ Python Dependencies installieren

Im Terminal im Projektordner:
```bash
pip install pyserial
```

Überprüfen ob es funktioniert:
```bash
python -m serial.tools.list_ports
```

---

## ▶️ Projekt starten

### Mit ESP-32 verbunden:
```bash
python main.py
```

Das Programm wird:
1. Nach verfügbaren USB-Ports suchen
2. Automatisch ESP-32 erkennen ✓
3. Webcam starten und Handgesten erkennen
4. **Ziehe Daumen und Zeigefinger zusammen/auseinander** → LED wird heller/dunkler!

### Ohne ESP-32 (Testvariante):
```bash
python main.py
```
funktioniert auch weiter local - zeigt nur keine LED-Steuerung

---

## 🐛 Troubleshooting

### ❌ "ESP-32 nicht gefunden"
- **USB-Kabel prüfen** (echtes Datenkabel, nicht nur Ladekabel!)
- **Arduino IDE**: 
  - Code erfolgreich auf ESP-32 geladen?
  - Tools → Board → Board Manager → "CP210x" oder "CH340" driver installiert?
- **Terminal prüfen**:
  ```bash
  python -c "import serial.tools.list_ports; print(list(serial.tools.list_ports.comports()))"
  ```

### ❌ LED leuchtet nicht
- **Verkabelung prüfen**: Positiv/Negativ richtig?
- **LED testen**: Mit Arduino IDE Serial Monitor senden:
  ```
  L:255
  ```
- **Widerstand prüfen**: 220Ω ist korrekt?

### ❌ LED blinkt wild
- **Baud Rate anpassen**: In Python `115200` ↔️ Arduino `115200` müssen gleich sein
- **Kabel kurz/hochwertig**: Interferenzen vermeiden

### ✅ LED dimmt langsam
Das ist normal! Wenn zu träge:
- In `main.py` Line mit `cv2.waitKey(5)` erhöhen (z.B. auf 10)
- In `esp32_led_control.ino`: `delay(10)` reduzieren

---

## 📡 Daten-Protokoll (falls du es verändern möchtest)

**Von Python zu ESP-32**:
```
L:XXX\n
```
- `L` = LED Kommando
- `XXX` = 0-255 (Helligkeit)
- `\n` = Zeilenumbruch (wichtig!)

**Beispiele**:
- `L:0\n` → LED aus
- `L:128\n` → LED halbhell
- `L:255\n` → LED vollständig an

---

## 🎮 Erweiterte Ideen

- **Mehrere LEDs**: GPIO 5, 6, 7, ... verwenden
- **Andere Gesten**: "Finger spreizen" → andere LED
- **Farbe**: Mit RGB LEDs und 3 PWM Pins (R, G, B)
- **Sound**: Buzzer steuern statt LED
- **Speicherung**: Gesten aufzeichnen → Datei speichern

---

## 📚 Nützliche Links
- [ESP-32 Pinout Diagramm](https://randomnerdtutorials.com/esp32-pinout-reference-gpios/)
- [PWM Tutorial](https://www.arduino.cc/en/Tutorial/Foundations/PWM)
- [MediaPipe Hand Tracking](https://google.github.io/mediapipe/solutions/hands.html)

Viel Spaß beim Projekt! 🚀
