import board  # Contient la définition de chacune des Pins de la carte
import simpleio  # pour gérer les entrées/sorties de la carte
import time  # pour gérer le temps

# Melody

MELODY_NOTE = [ 880, 0, 1047, 0, 1175, 0, 1319, 0, 1397, 0, 1175, 0, 1319, 0, 1175, 0, 1047, 0]
MELODY_DURATION = [ 0.15, 0.05, 0.15, 0.05, 0.15, 0.05, 0.15, 0.05, 0.30, 0.10, 0.15, 0.05, 0.15, 0.05, 0.15, 0.05, 0.30, 0.20, 0.00]

# Define pin connected to piezo buzzer# Definition du connecteur (pin) sur lequel est branché le buzzerPIEZO_PIN = board.GP22

# Boucle unique de lecture des données du tableau
for i in range(len(MELODY_NOTE)):
    simpleio.tone(PIEZO_PIN, MELODY_NOTE[i], duration=MELODY_DURATION[i])

# Boucle principale du programme
while True:
    time.sleep(1)
