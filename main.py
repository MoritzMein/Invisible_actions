import cv2
import mediapipe as mp
import math
import numpy as np
import time
import serial
import serial.tools.list_ports

mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles
mp_hands = mp.solutions.hands

# Webcam öffnen
cap = cv2.VideoCapture(0)

# --- Combo-Variablen ---
last_gesture = "None"
last_change_time = 0
combo_text = ""
combo_display_end = 0

# --- Serielle Verbindung zu ESP-32 ---
ser = None
try:
    # Suche ESP-32 (in der Regel /dev/cu.SLAB_USBtoUART oder ähnlich)
    ports = serial.tools.list_ports.comports()
    esp32_port = None
    
    for port in ports:
        print(f"Verfügbarer Port: {port.device} - {port.description}")
        # Suche nach typischen ESP-32 Beschreibungen
        if "SLAB_USBtoUART" in port.description or "CP210x" in port.description or "CP2102" in port.description or "CH340" in port.description:
            esp32_port = port.device
            break
    
    if esp32_port:
        ser = serial.Serial(esp32_port, 115200, timeout=1)
        print(f"✓ Mit ESP-32 verbunden auf {esp32_port}")
        time.sleep(2)  # Kurze Pause für ESP-32 Initialisierung
        
        # MicroPython REPL: LED Setup direkt senden
        # Warte bis REPL bereit ist und leere den Buffer
        ser.read_all()
        # Ctrl+C senden um eventuell laufendes Skript zu stoppen
        ser.write(b'\x03\x03')
        time.sleep(0.5)
        ser.read_all()
        # PWM Setup-Befehle an die MicroPython REPL senden
        setup_commands = [
            b'from machine import Pin, PWM\r\n',
            b'led = PWM(Pin(5))\r\n',
            b'led.freq(1000)\r\n',
            b'led.duty(0)\r\n',
        ]
        for cmd in setup_commands:
            ser.write(cmd)
            time.sleep(0.3)
            ser.read_all()  # Antwort leeren
        print("✓ LED auf ESP-32 initialisiert (GPIO 5)")
    else:
        print("⚠ ESP-32 nicht gefunden! Nur lokale Steuerung aktiv.")
        print("Verfügbare Ports kannst du mit folgender Liste identifizieren:")
        for port in ports:
            print(f"  - {port.device}: {port.description}")
except Exception as e:
    print(f"⚠ Fehler bei Verbindung: {e}")

with mp_hands.Hands(
    model_complexity=0,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5) as hands:
  
  print("Webcam gestartet. Drücke 'ESC' zum Beenden.")
  
  while cap.isOpened():
    success, image = cap.read()
    if not success:
      print("Leeres Kamerabild ignoriert.")
      continue

    # Bild horizontal spiegeln für Selfie-Ansicht (damit alles intuitiv ist)
    image = cv2.flip(image, 1)

    # Bild als nicht beschreibbar markieren für bessere Performance
    image.flags.writeable = False
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    # Handerkennung durchführen
    results = hands.process(image)

    # Bild wieder beschreibbar machen und zurück zu BGR konvertieren
    image.flags.writeable = True
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    
    # Bildgröße holen für Koordinaten-Umrechnung
    h, w, _ = image.shape

    # Wenn Hände erkannt wurden, zeichne die Landmarks (das Exoskelett)
    if results.multi_hand_landmarks:
      for hand_landmarks in results.multi_hand_landmarks:
        mp_drawing.draw_landmarks(
            image,
            hand_landmarks,
            mp_hands.HAND_CONNECTIONS,
            mp_drawing_styles.get_default_hand_landmarks_style(),
            mp_drawing_styles.get_default_hand_connections_style())
        

        # Fingerzähler
        finger_status = []

        finger_top_ids = [8, 12, 16, 20]  # Zeigefinger, Mittelfinger, Ringfinger, kleiner Finger

        if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
           finger_status.append(1)  # Daumen ist oben
        else:
            finger_status.append(0)  # Daumen ist unten

        for id in finger_top_ids:
            if hand_landmarks.landmark[id].y < hand_landmarks.landmark[id - 2].y:
                finger_status.append(1)  # Finger ist oben
            else:
                finger_status.append(0)  # Finger ist unten

        if finger_status == [1, 1, 1, 1, 1]:
            status = "Flache Hand"
            color = (0, 255, 0) # Grün
        elif finger_status == [0, 0, 0, 0, 0]:
            status = "Faust"
            color = (255, 0, 0) # Blau
        elif finger_status == [0, 1, 1, 0, 0]:
            status = "Control"
            color = (255, 0, 0) # Blau
        elif finger_status == [1, 1, 1, 0, 0]:
            status = "swish"
            color = (255, 0, 0) # Blau
        else:
            status = ""
            color = (0, 0, 255) # Rot

        # Status oben links im Bild anzeigen
        cv2.putText(image, status, (10, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        cv2.putText(image, f"Fingers: {finger_status}", (10, 60), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

        # --- COMBO LOGIK ---
        # Wir prüfen nur, wenn wir eine gültige Geste haben (nicht leer)
        enter_code = False
        
        if status != "" and status != last_gesture:
            current_time = time.time()
            time_diff = current_time - last_change_time
            
            # Prüfen auf Combo: Control -> Faust
            # (Muss innerhalb von 1.5 Sekunden passieren)
            if last_gesture == "Control" and status == "Faust":
                if time_diff < 1.5:
                    enter_code = True

            # Status aktualisieren
            last_gesture = status

            if enter_code == True:
               cv2.putText(image, 'Code eingegeben!', (10, 120))

            
        # --- NEU: Werte anzeigen ---
        # Zeigefingerspitze ist Index 8
        finger_spitze = hand_landmarks.landmark[8]
        
        # Umrechnen in Pixel
        cx = int(finger_spitze.x * w)
        cy = int(finger_spitze.y * h)
        
        # Text erstellen
        wert_text = f"Y: {finger_spitze.y:.2f}"
        
        # Text ins Bild schreiben
        cv2.putText(image, wert_text, (cx, cy - 20), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

        # --- Entfernung Daumen (4) und Zeigefinger (8) ---
        daumen = hand_landmarks.landmark[4]
        zeigefinger = hand_landmarks.landmark[8]

        # Koordinaten in Pixel umrechnen
        x4, y4 = int(daumen.x * w), int(daumen.y * h)
        x8, y8 = int(zeigefinger.x * w), int(zeigefinger.y * h)

        # Euklidische Distanz berechnen (Satz des Pythagoras)
        distanz = math.hypot(x8 - x4, y8 - y4)

        # --- Distanz in Prozent umrechnen ---
        # Bereich: 50 (0%) bis 350 (100%)
        # np.interp mappt einen Wert von einem Bereich in einen anderen
        distance_percent = np.interp(distanz, [70, 350], [0, 100])
        
        # --- Daten an ESP-32 senden ---
        if ser:
            try:
                # Wert auf 0-1023 für ESP-32 PWM umrechnen
                # Motor braucht Mindest-PWM (~200) um anzulaufen, darunter = aus
                if distance_percent < 5:
                    pwm_value = 0  # Komplett aus bei fast geschlossenen Fingern
                else:
                    pwm_value = int(np.interp(distance_percent, [5, 100], [200, 1023]))
                # Direkt Python-Befehl an MicroPython REPL senden
                ser.write(f"led.duty({pwm_value})\r\n".encode())
                ser.read_all()  # Antwort leeren
            except Exception as e:
                print(f"Fehler beim Senden: {e}")

        # Linie zwischen den Fingern zeichnen
        cv2.line(image, (x4, y4), (x8, y8), (255, 0, 255), 3)

        # Distanz anzeigen (Mitte der Linie)
        cx_line = (x4 + x8) // 2
        cy_line = (y4 + y8) // 2
        cv2.putText(image, f"Dist: {int(distance_percent)}%", (cx_line, cy_line), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 255), 2)
            
    # Bild anzeigen (Flip wurde schon oben gemacht)
    cv2.imshow('MediaPipe Hands - Exoskelett', image)
    
    # Beenden mit ESC-Taste
    if cv2.waitKey(5) & 0xFF == 27:
      break

cap.release()
cv2.destroyAllWindows()

# Serielle Verbindung schließen
if ser and ser.is_open:
    ser.close()
    print("Verbindung zum ESP-32 geschlossen.")
