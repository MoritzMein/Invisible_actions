# Invisible Actions – Gestengesteuerte LED-Steuerung
## Konzeptpapier zur Kursarbeit Nr. 4

---

**Schüler:** Moritz Mein  
**Kurs:** IF 10 WPII  
**Lehrkraft:** Schm.  
**Abgabedatum:** 12. Juni 2026  

---

## 1. Projektbeschreibung

### Wie heißt das Projekt?

Das Projekt trägt den Namen **„Invisible Actions"** – zu Deutsch: „Unsichtbare Aktionen".

### Worum geht es?

„Invisible Actions" ermöglicht die berührungslose Steuerung einer LED per Handgeste. Eine an den Computer angeschlossene Webcam erfasst in Echtzeit die Position der Finger. Die Software berechnet insbesondere den Abstand zwischen Daumen und Zeigefinger: Je weiter die Finger auseinander gehalten werden, desto heller leuchtet eine an einem ESP-32-Mikrocontroller angeschlossene LED. Zusätzlich erkennt das Programm festgelegte Handformen – etwa eine Faust, eine flache Hand oder spezifische Fingerkombinationen – und wertet bestimmte Gestenabfolgen als eine Art Eingabe-„Code".

Das System besteht aus zwei Teilen:

- **Computer-Seite (`main.py`):** Python-Programm mit Webcam-Zugriff, Echtzeit-Handgestenerkennung mittels der MediaPipe-Bibliothek und serieller Kommunikation zum ESP-32
- **Mikrocontroller-Seite (`esp32_main.py`):** MicroPython-Programm, das auf dem ESP-32 läuft, LED-Helligkeitsbefehle über USB empfängt und die LED per PWM-Signal ansteuert

Dieses Projekt weicht – nach Absprache mit dem Lehrer – vom Calliope-Mini-Standard ab. Die geforderten Funktionen (Display-Anzeige, Sensoreingabe) sind in angepasster Form realisiert:

| Calliope-Funktion | Entsprechung im Projekt |
|---|---|
| LED-Matrix-Display | OpenCV-Fenster mit Echtzeit-Texteinblendungen |
| Buttons A/B | Handgesten als Eingabemethode |
| Sensor | Fingerpositions-Tracking (Y-Koordinate) + Distanzmessung |
| LED | Externe LED am ESP-32, per PWM gedimmt |

### Woher stammt die Idee?

Die Idee entstand aus dem Interesse an berührungsloser Mensch-Computer-Interaktion, wie sie beispielsweise bei Gestensteuerungen in Spielekonsolen oder in der Medizintechnik eingesetzt wird. Als technischer Ausgangspunkt dienten Tutorials zur MediaPipe-Bibliothek von Google, die eine einfache Echtzeiterkennung von Handlandmarks ermöglicht. Die Kombination aus Computerbildverarbeitung und Hardware-Steuerung schien besonders spannend, da man damit physische Objekte „unsichtbar" – also berührungslos – steuern kann. Das Konzept wurde mit dem Lehrer abgesprochen und als genehmigte Abweichung vom Calliope-Standard eingereicht.

---

## 2. Gliederung des Quellcodes

### Display-Anzeige (`main.py`)

Das OpenCV-Fenster übernimmt die Funktion des Calliope-Displays. Verschiedene Informationen werden direkt in das Kamerabild eingeblendet:

| Funktion | Datei | Zeilen |
|---|---|---|
| Anzeige des erkannten Gestus-Status (z. B. „Flache Hand") | main.py | 142–143 |
| Anzeige des Fingerstatus-Arrays (z. B. `[1,1,1,0,0]`) | main.py | 144–145 |
| Anzeige der Y-Koordinate der Zeigefingerspitze | main.py | 177–181 |
| Anzeige der prozentualen Distanz zwischen Daumen und Zeigefinger | main.py | 220–221 |
| Rendern und Öffnen des Anzeigefensters | main.py | 224 |
| Hand-Skelett-Zeichnung (Punkte und Verbindungen) | main.py | 100–106 |

### Sound-Ausgabe

Das Projekt wurde in Absprache mit dem Lehrer als Abweichung vom Calliope-Standard genehmigt. Eine explizite Soundausgabe ist in der vorliegenden Version nicht implementiert; die visuelle Rückmeldung im Kamerabild (Farbwechsel des Anzeigetextes und Statuseinblendungen) übernimmt diese Funktion.

### Eingabe (Gesten als Eingabemedium)

| Funktion | Datei | Zeilen |
|---|---|---|
| Erkennung von vier Handgesten (Faust, Flache Hand, Control, Swish) | main.py | 109–139 |
| Kombo-Logik: Control → Faust innerhalb von 1,5 s = „Code eingegeben" | main.py | 149–165 |
| Programm beenden mit ESC-Taste | main.py | 227 |

### Sensor 1 – Fingerposition (Y-Koordinate)

| Funktion | Datei | Zeilen |
|---|---|---|
| Auslesen der Y-Position der Zeigefingerspitze (Landmark 8) | main.py | 170–177 |
| Umrechnung in Pixel und Anzeige im Bild | main.py | 172–181 |

### Sensor 2 – Fingerabstand (Distanzmessung)

| Funktion | Datei | Zeilen |
|---|---|---|
| Auslesen der Koordinaten von Daumen (Landmark 4) und Zeigefinger (Landmark 8) | main.py | 183–189 |
| Euklidische Distanzberechnung mit dem Satz des Pythagoras | main.py | 192 |
| Umrechnung in Prozentwerte (0 % – 100 %) | main.py | 197 |
| Berechnung des PWM-Wertes und Übertragung an den ESP-32 | main.py | 200–212 |

---

## 3. Zeilenweise Erläuterung des Quellcodes

Erläutert werden die Zeilen **109–145** aus `main.py`. Dieser Abschnitt enthält die vollständige Logik zur Erkennung von Handgesten und bildet das Herzstück des Projekts. Leerzeilen werden nicht gezählt.

```python
109  # Fingerzähler
110  finger_status = []
     
112  finger_top_ids = [8, 12, 16, 20]
     
114  if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
115     finger_status.append(1)
116  else:
117      finger_status.append(0)
     
119  for id in finger_top_ids:
120      if hand_landmarks.landmark[id].y < hand_landmarks.landmark[id - 2].y:
121          finger_status.append(1)
122      else:
123          finger_status.append(0)
     
125  if finger_status == [1, 1, 1, 1, 1]:
126      status = "Flache Hand"
127      color = (0, 255, 0)
128  elif finger_status == [0, 0, 0, 0, 0]:
129      status = "Faust"
130      color = (255, 0, 0)
131  elif finger_status == [0, 1, 1, 0, 0]:
132      status = "Control"
133      color = (255, 0, 0)
134  elif finger_status == [1, 1, 1, 0, 0]:
135      status = "swish"
136      color = (255, 0, 0)
137  else:
138      status = ""
139      color = (0, 0, 255)
     
141  # Status oben links im Bild anzeigen
142  cv2.putText(image, status, (10, 30),
143              cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
144  cv2.putText(image, f"Fingers: {finger_status}", (10, 60),
145              cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
```

---

**Zeile 110** – `finger_status = []`  
Eine leere Liste wird angelegt. Sie speichert für jeden der fünf Finger, ob er gestreckt (Wert `1`) oder gebeugt (Wert `0`) ist. Am Ende enthält sie z. B. `[1, 1, 0, 0, 0]`.

**Zeile 112** – `finger_top_ids = [8, 12, 16, 20]`  
Die Nummern der Fingerspitzen-Landmarks für Zeige-, Mittel-, Ring- und kleinen Finger gemäß MediaPipe-Schema. Landmark 4 ist die Daumenspitze und wird gesondert behandelt, weil der Daumen seitlich steht.

**Zeile 114** – `if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:`  
Für den **Daumen** wird die **X-Achse** verglichen: Ist die Daumenspitze (Landmark 4) weiter links als das vorletzte Gelenk (Landmark 3)? Beim Daumen funktioniert die Y-Methode der anderen Finger nicht, weil er horizontal absteht.

**Zeile 115** – `finger_status.append(1)`  
Der Daumen ist gestreckt – der Wert `1` wird der Liste hinzugefügt.

**Zeilen 116–117** – `else: finger_status.append(0)`  
Der Daumen ist eingeklappt – Wert `0` wird hinzugefügt.

**Zeile 119** – `for id in finger_top_ids:`  
Schleife über die vier verbleibenden Finger. `id` nimmt nacheinander die Werte 8, 12, 16 und 20 an.

**Zeile 120** – `if hand_landmarks.landmark[id].y < hand_landmarks.landmark[id - 2].y:`  
Für jeden Finger: Liegt die Fingerspitze (z. B. Landmark 8) **höher** im Bild als das zweitletzte Gelenk (z. B. Landmark 6)? Im Koordinatensystem von MediaPipe zeigt die Y-Achse nach **unten**, daher bedeutet ein kleinerer Y-Wert eine höhere Position im Bild – der Finger ist also gestreckt.

**Zeile 121** – `finger_status.append(1)`  
Finger ist gestreckt, `1` wird hinzugefügt.

**Zeilen 122–123** – `else: finger_status.append(0)`  
Finger ist gebeugt, `0` wird hinzugefügt.

**Zeile 125** – `if finger_status == [1, 1, 1, 1, 1]:`  
Abgleich des vollständigen Arrays: Sind **alle fünf Finger** gestreckt? Das entspricht einer flachen Hand.

**Zeilen 126–127** – `status = "Flache Hand"` / `color = (0, 255, 0)`  
Statustext wird gesetzt. Die Farbe Grün wird für die Textanzeige im Bild festgelegt. In OpenCV wird die Reihenfolge BGR (Blau, Grün, Rot) verwendet – `(0, 255, 0)` ist daher reines Grün.

**Zeile 128** – `elif finger_status == [0, 0, 0, 0, 0]:`  
Sind **alle Finger** eingeklappt? Das entspricht einer Faust.

**Zeilen 129–130** – `status = "Faust"` / `color = (255, 0, 0)`  
Blau in BGR-Notation.

**Zeile 131** – `elif finger_status == [0, 1, 1, 0, 0]:`  
Zeige- und Mittelfinger gestreckt, alle anderen eingeklappt – die sogenannte **Control-Geste** (zwei ausgestreckte Finger wie ein „Schwur").

**Zeilen 132–133** – `status = "Control"` / `color = (255, 0, 0)`  
Statustext und Farbmarkierung für die Control-Geste.

**Zeile 134** – `elif finger_status == [1, 1, 1, 0, 0]:`  
Daumen, Zeige- und Mittelfinger gestreckt – die **Swish-Geste**.

**Zeilen 135–136** – `status = "swish"` / `color = (255, 0, 0)`  
Statustext für die Swish-Geste.

**Zeilen 137–139** – `else: status = ""` / `color = (0, 0, 255)`  
Keine der definierten Gesten erkannt. Status bleibt leer, die Farbe wechselt zu Rot als visueller Hinweis darauf, dass keine gültige Geste vorliegt. Rot in BGR: `(0, 0, 255)`.

**Zeilen 142–143** – `cv2.putText(image, status, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)`  
Der aktuelle Gestus-Name wird links oben in das Kamerabild eingeblendet. `(10, 30)` ist die Pixel-Position, `1` die Schriftgröße, `2` die Strichstärke.

**Zeilen 144–145** – `cv2.putText(image, f"Fingers: {finger_status}", (10, 60), ...)`  
Das vollständige Fingerstatus-Array wird direkt darunter angezeigt, beispielsweise `Fingers: [1, 1, 0, 0, 0]`. Dies ist hilfreich beim Testen neuer Gesten und macht das System transparent.

---

## 4. Reflexion

### Was hat am meisten gefordert?

Die größte Herausforderung war die serielle Kommunikation zwischen dem Python-Programm auf dem Computer und dem ESP-32. Die Verbindung über USB funktioniert nicht immer sofort: Der richtige Port muss automatisch erkannt werden, der ESP-32 braucht nach dem Anschluss eine kurze Initialisierungszeit, und eventuell noch laufende Prozesse auf dem Mikrocontroller mussten per `Ctrl+C`-Signal gestoppt werden, bevor neue Befehle gesendet werden konnten. Das Debuggen dieser Verbindungsprobleme war zeitaufwändig, weil Fehler oft erst im laufenden Betrieb sichtbar wurden.

Herausfordernd war außerdem die Daumen-Erkennung: Alle anderen Finger können über die Y-Koordinate erkannt werden (ist die Spitze höher als das Gelenk?), aber der Daumen steht seitlich ab und benötigt daher einen Vergleich über die X-Achse. Diesen Unterschied zu verstehen und korrekt umzusetzen hat einige Recherche erfordert.

### Was hat am besten gefallen?

Am meisten Spaß hat gemacht, die fertige Geste-zu-LED-Steuerung in Aktion zu sehen: Die LED reagiert flüssig und in Echtzeit auf die Handbewegungen, ohne dass irgendein Button gedrückt werden muss. Diese Art der unsichtbaren, berührungslosen Interaktion wirkt fast wie Magie – und genau das beschreibt der Projektname.

Begeistert hat auch die Leistungsfähigkeit der MediaPipe-Bibliothek: Mit wenigen Zeilen Code lassen sich 21 Handpunkte in Echtzeit erkennen und verfolgen, was sonst komplexe Algorithmen erfordern würde. Das hat gezeigt, wie mächtig moderne Python-Bibliotheken sein können und wie viel sich damit mit vergleichsweise wenig Code umsetzen lässt.

---

*Abgabe: Moritz Mein – IF 10 WPII – Schm. – 12. Juni 2026*
