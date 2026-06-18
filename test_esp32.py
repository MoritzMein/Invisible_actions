"""Schneller Test: Prüft ob der ESP-32 Daten empfängt und die LED steuern kann."""
import serial
import serial.tools.list_ports
import time

# Port finden
ports = serial.tools.list_ports.comports()
port = None
for p in ports:
    if "CP2102" in p.description or "CP210x" in p.description or "CH340" in p.description:
        port = p.device
        break

if not port:
    print("ESP-32 nicht gefunden!")
    for p in ports:
        print(f"  {p.device}: {p.description}")
    port = input("Port eingeben: ").strip()

print(f"Verbinde mit {port}...")
ser = serial.Serial(port, 115200, timeout=2)
time.sleep(2)

# Alles lesen was der ESP-32 beim Start gesendet hat
while ser.in_waiting:
    line = ser.readline().decode(errors='ignore').strip()
    print(f"  ESP sagt: {line}")

print("\n--- LED Test ---")
print("Setze LED auf 100%...")
ser.write(b"L:255\n")
time.sleep(0.5)

# Antwort lesen
while ser.in_waiting:
    print(f"  ESP sagt: {ser.readline().decode(errors='ignore').strip()}")

time.sleep(2)

print("Setze LED auf 50%...")
ser.write(b"L:128\n")
time.sleep(0.5)
while ser.in_waiting:
    print(f"  ESP sagt: {ser.readline().decode(errors='ignore').strip()}")

time.sleep(2)

print("Setze LED auf 0%...")
ser.write(b"L:0\n")
time.sleep(0.5)
while ser.in_waiting:
    print(f"  ESP sagt: {ser.readline().decode(errors='ignore').strip()}")

ser.close()
print("\nTest fertig! Hat sich die LED-Helligkeit verändert?")
