import board  # Contient la définition de chacune des Pins de la carte
import simpleio  # pour gérer les entrées/sorties de la carte
import time  # pour gérer le temps

# Melodie (Tableaux)
MELODY_NOTE = [659, 659, 0, 659, 0, 523, 659, 0, 784]
MELODY_DURATION = [0.15, 0.15, 0.15, 0.15, 0.15, 0.15, 0.15, 0.15, 0.2]
# Definition du connecteur (pin) sur lequel est branché le buzzer
PIEZO_PIN = board.GP22

# Boucle unique de lecture des données du tableau
for i in range(len(MELODY_NOTE)):
    simpleio.tone(PIEZO_PIN, MELODY_NOTE[i], duration=MELODY_DURATION[i])

# Boucle principale du programme
while True:
    time.sleep(1)
