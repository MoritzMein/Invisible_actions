"""
Lädt neuen MicroPython-Code auf den ESP-32 hoch.
"""
import subprocess
import serial.tools.list_ports

# Port finden
ports = serial.tools.list_ports.comports()
port = None
for p in ports:
    if "CP2102" in p.description:
        port = p.device
        break

if not port:
    for p in ports:
        print(f"  {p.device}: {p.description}")
    port = input("Port eingeben: ").strip()

print(f"Lade Code hoch auf {port}...")
result = subprocess.run(
    ["mpremote", "connect", port, "cp", "esp32_main.py", ":main.py"],
    capture_output=True, text=True
)
if result.returncode == 0:
    print("✅ Hochgeladen!")
    # Neustart
    subprocess.run(["mpremote", "connect", port, "reset"], capture_output=True)
    print("✅ ESP-32 neu gestartet!")
else:
    print(f"❌ Fehler: {result.stderr}")
