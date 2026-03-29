import board
import digitalio
import time

# -------------------------------------------------------
# Grove Line Finder v1.1 — Maker Pi RP2040
# Les GPIO des capteurs correspondent aux câbles jaunes
# des connecteurs Grove. Respectivement :
# Connecteur Grove 1 > GP1
# Connecteur Grove 2 > GP3
# Connecteur Grove 3 > GP5
# Connecteur Grove 6 > GP27
# Connecteur Grove 7 > GP28
# -------------------------------------------------------

line_sensor = digitalio.DigitalInOut(board.GP27)
line_sensor.direction = digitalio.Direction.INPUT

print("Détecteur de ligne démarré...")

while True:
    if line_sensor.value:
        print("⬛ Ligne NOIRE détectée")
    else:
        print("⬜ Surface BLANCHE détectée")

    time.sleep(0.2)
