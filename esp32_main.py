# MicroPython Code für ESP-32: LED Helligkeit via Serial
# Dieses Skript läuft direkt auf dem ESP-32!

from machine import Pin, PWM, UART
import time

# --- Konfiguration ---
LED_PIN = 5  # GPIO 5 (D5 auf deinem Board)

# === STARTUP TEST: LED blinkt 3x ===
test_pin = Pin(LED_PIN, Pin.OUT)
for i in range(3):
    test_pin.value(1)
    time.sleep(0.3)
    test_pin.value(0)
    time.sleep(0.3)

# PWM für LED einrichten
led = PWM(Pin(LED_PIN))
led.freq(1000)
led.duty(0)

# UART0 = USB Serial Verbindung
uart = UART(0, 115200)
uart.init(115200, bits=8, parity=None, stop=1)

print("ESP-32 bereit!")

buf = b""

while True:
    if uart.any():
        data = uart.read()
        if data:
            buf += data
            # Suche nach kompletten Zeilen (enden mit \n)
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                line = line.decode().strip()
                if line.startswith("L:"):
                    try:
                        value = int(line[2:])
                        if value < 0:
                            value = 0
                        if value > 255:
                            value = 255
                        duty = int(value * 1023 / 255)
                        led.duty(duty)
                    except:
                        pass
    time.sleep_ms(5)
