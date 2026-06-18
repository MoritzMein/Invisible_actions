#!/usr/bin/env python3
"""
ESP-32 Setup-Skript: MicroPython flashen + Code hochladen
Führe dieses Skript einmalig aus, um deinen ESP-32 vorzubereiten.
"""
import subprocess
import sys
import serial.tools.list_ports
import time

def find_esp32_port():
    """Suche den ESP-32 Port automatisch."""
    ports = serial.tools.list_ports.comports()
    for port in ports:
        print(f"  Gefunden: {port.device} - {port.description}")
        if any(name in port.description for name in ["CP210x", "CP2102", "CH340", "SLAB_USBtoUART", "usbserial"]):
            return port.device
    return None

def main():
    print("=" * 50)
    print("  ESP-32 MicroPython Setup")
    print("=" * 50)
    
    # 1. Port finden
    print("\n🔍 Suche ESP-32...")
    port = find_esp32_port()
    
    if not port:
        print("❌ ESP-32 nicht gefunden!")
        print("   Stelle sicher, dass der ESP-32 per USB angeschlossen ist.")
        # Alle Ports anzeigen
        ports = serial.tools.list_ports.comports()
        if ports:
            print("\n   Verfügbare Ports:")
            for p in ports:
                print(f"   - {p.device}: {p.description}")
            port = input("\n   Port manuell eingeben (z.B. /dev/cu.usbserial-0001): ").strip()
            if not port:
                sys.exit(1)
        else:
            print("   Keine USB-Ports gefunden. USB-Kabel prüfen!")
            sys.exit(1)
    
    print(f"✅ ESP-32 gefunden auf: {port}")
    
    firmware = "/tmp/esp32_micropython.bin"
    
    # 2. Flash löschen
    print("\n🗑️  Flash wird gelöscht...")
    result = subprocess.run(
        ["esptool.py", "--port", port, "erase_flash"],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        print(f"❌ Fehler: {result.stderr}")
        sys.exit(1)
    print("✅ Flash gelöscht")
    
    # 3. MicroPython flashen
    print("\n📦 MicroPython wird geflasht...")
    result = subprocess.run(
        ["esptool.py", "--port", port, "--baud", "460800",
         "write_flash", "-z", "0x1000", firmware],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        print(f"❌ Fehler: {result.stderr}")
        sys.exit(1)
    print("✅ MicroPython geflasht!")
    
    # Kurze Pause für Neustart
    print("\n⏳ Warte auf ESP-32 Neustart...")
    time.sleep(3)
    
    # 4. Python-Code hochladen
    print("\n📤 Lade esp32_main.py als main.py auf den ESP-32...")
    result = subprocess.run(
        ["mpremote", "connect", port, "cp", "esp32_main.py", ":main.py"],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        print(f"❌ Fehler: {result.stderr}")
        sys.exit(1)
    print("✅ Code hochgeladen!")
    
    print("\n" + "=" * 50)
    print("  🎉 FERTIG! ESP-32 ist bereit!")
    print("=" * 50)
    print(f"\n  Port: {port}")
    print(f"  LED Pin: GPIO 5 (D5)")
    print(f"\n  Starte jetzt: python main.py")

if __name__ == "__main__":
    main()
