# ============================================================
#  SUMOBOT — Maker Pi RP2040 — CircuitPython
#  Basé sur les codes du Fablab Moebius (sumobot-competition)
# ============================================================
#
#  Câblage des capteurs (câble jaune = signal) :
#    Grove 2  → GP3   : IR avant droit   (Line Finder v1.1)
#    Grove 3  → GP5   : IR arrière        (Line Finder v1.1)
#    Grove 4  → GP17  : Ultrason          (Grove Ultrasonic Ranger)
#    Grove 6  → GP27  : IR avant gauche  (Line Finder v1.1)
#
#  Moteurs (adafruit_motor) :
#    M1 → GP8 / GP9   : moteur GAUCHE
#    M2 → GP10 / GP11 : moteur DROIT
#
#  Bouton démarrage : GP20 (bouton intégré Maker Pi RP2040)
#  Buzzer           : GP22 (buzzer intégré Maker Pi RP2040)
#
#  Librairies requises dans /lib :
#    - adafruit_motor (adafruit_motor/motor.py)
# ============================================================

import time
import board
import digitalio
import pwmio
import pulseio
from adafruit_motor import motor

# ─────────────────────────────────────────────────────────────
#  PARAMÈTRES
# ─────────────────────────────────────────────────────────────
DISTANCE_ATTAQUE_CM = 30   # Attaque si l'adversaire est à moins de 30 cm
VITESSE_ATTAQUE     = 1.0  # Vitesse max (entre -1.0 et 1.0)
VITESSE_RECHERCHE   = 0.6  # Vitesse de rotation lors de la recherche
VITESSE_RECUL       = 0.8  # Vitesse de recul sur bord détecté
DUREE_RECUL         = 0.35 # Durée du recul en secondes
DUREE_PIVOT         = 0.3  # Durée du pivot après recul

# ─────────────────────────────────────────────────────────────
#  MOTEURS — depuis Session 5/Code/motors.py
# ─────────────────────────────────────────────────────────────
M1A = pwmio.PWMOut(board.GP8,  frequency=10000)
M1B = pwmio.PWMOut(board.GP9,  frequency=10000)
M2A = pwmio.PWMOut(board.GP10, frequency=10000)
M2B = pwmio.PWMOut(board.GP11, frequency=10000)

motor_gauche = motor.DCMotor(M1A, M1B)
motor_droit  = motor.DCMotor(M2A, M2B)

def avancer(v=VITESSE_ATTAQUE):
    motor_gauche.throttle = v
    motor_droit.throttle  = v

def reculer(v=VITESSE_RECUL):
    motor_gauche.throttle = -v
    motor_droit.throttle  = -v

def pivoter_droite(v=VITESSE_RECHERCHE):
    motor_gauche.throttle =  v
    motor_droit.throttle  = -v

def pivoter_gauche(v=VITESSE_RECHERCHE):
    motor_gauche.throttle = -v
    motor_droit.throttle  =  v

def stop():
    motor_gauche.throttle = 0
    motor_droit.throttle  = 0

# ─────────────────────────────────────────────────────────────
#  CAPTEUR ULTRASON — depuis Session 4/Code/lecture-US.py
#  Grove 4 → GP17 (câble jaune = signal unique)
# ─────────────────────────────────────────────────────────────
SIG_PIN      = board.GP17
TIMEOUT_MS   = 70
US_TO_CM     = 34300.0 / 2_000_000.0   # ≈ 0.01715 cm/µs

def lire_distance():
    """
    Envoie un trigger et mesure l'écho sur la même broche (GP17).
    Retourne la distance en cm, ou -1 si timeout.
    """
    # --- Trigger ---
    trig = digitalio.DigitalInOut(SIG_PIN)
    trig.direction = digitalio.Direction.OUTPUT
    trig.value = False
    time.sleep(0.000002)
    trig.value = True
    time.sleep(0.000010)
    trig.value = False
    trig.deinit()

    # --- Écho ---
    pulse = pulseio.PulseIn(SIG_PIN, maxlen=1, idle_state=False)
    debut = time.monotonic()
    while len(pulse) == 0:
        if (time.monotonic() - debut) * 1000 > TIMEOUT_MS:
            pulse.deinit()
            return -1
    distance = pulse[0] * US_TO_CM
    pulse.deinit()
    return distance

# ─────────────────────────────────────────────────────────────
#  CAPTEURS IR (Line Finder v1.1) — depuis Session 6/Code/Capteur-de-ligne.py
#  HIGH (True) = ligne NOIRE = BORD détecté → danger !
#
#  Grove 2 → GP3   : IR avant droit
#  Grove 3 → GP5   : IR arrière
#  Grove 6 → GP27  : IR avant gauche
# ─────────────────────────────────────────────────────────────
ir_av_droit  = digitalio.DigitalInOut(board.GP3)
ir_av_droit.direction  = digitalio.Direction.INPUT

ir_arriere   = digitalio.DigitalInOut(board.GP5)
ir_arriere.direction   = digitalio.Direction.INPUT

ir_av_gauche = digitalio.DigitalInOut(board.GP27)
ir_av_gauche.direction = digitalio.Direction.INPUT

# ─────────────────────────────────────────────────────────────
#  BOUTON DE DÉMARRAGE — GP20 (intégré Maker Pi RP2040)
# ─────────────────────────────────────────────────────────────
bouton = digitalio.DigitalInOut(board.GP20)
bouton.direction = digitalio.Direction.INPUT
bouton.pull      = digitalio.Pull.UP   # LOW = appuyé

# ─────────────────────────────────────────────────────────────
#  BUZZER — GP22 (intégré Maker Pi RP2040)
#  Mélodie de Mr.Harry.py jouée pendant les 5 s réglementaires
# ─────────────────────────────────────────────────────────────
buzzer = pwmio.PWMOut(board.GP22, duty_cycle=0, frequency=440,
                      variable_frequency=True)

# Notes et rythmes (depuis Mr.Harry.py)
REST = 0
melody = [
    REST, 294, 392, 466, 440, 392, 587, 523,
    440, 392, 466, 440, 349, 415, 294

]
durations = [
    4, 8, 8, 16, 8, 4, 8, 4,
    4, 8, 16, 8, 4, 8, 2

]

def jouer_note(freq, duree_ms):
    if freq == REST:
        buzzer.duty_cycle = 0
    else:
        buzzer.frequency  = int(freq)
        buzzer.duty_cycle = 32768      # 50 % → onde carrée
    time.sleep(duree_ms / 1000.0)
    buzzer.duty_cycle = 0             # silence entre notes
    time.sleep(duree_ms * 1.30 / 1000.0)

def jouer_melodie():
    for i in range(len(durations)):
        jouer_note(melody[i], 1000 // durations[i])

# ─────────────────────────────────────────────────────────────
#  ATTENTE DU DÉMARRAGE
# ─────────────────────────────────────────────────────────────
print("Sumobot prêt. Appuyez sur GP20 pour démarrer...")
stop()

while bouton.value:       # bouton.value = True → pas appuyé (Pull.UP)
    time.sleep(0.05)

print("Décompte 5 secondes — mélodie en cours...")
jouer_melodie()           # ~5 s de musique = délai réglementaire
print("GO !")

# ─────────────────────────────────────────────────────────────
#  BOUCLE PRINCIPALE
# ─────────────────────────────────────────────────────────────
while True:

    bord_av_droit  = ir_av_droit.value   # True = bord détecté
    bord_arriere   = ir_arriere.value
    bord_av_gauche = ir_av_gauche.value
    distance       = lire_distance()

    # ── PRIORITÉ 1 : Bords ──────────────────────────────────

    if bord_av_droit and bord_av_gauche:
        # Les deux capteurs avant sur le bord → recul + pivot
        reculer()
        time.sleep(DUREE_RECUL)
        pivoter_droite()
        time.sleep(DUREE_PIVOT)

    elif bord_av_droit:
        # Bord avant droit → recul + pivot gauche
        reculer()
        time.sleep(DUREE_RECUL)
        pivoter_gauche()
        time.sleep(DUREE_PIVOT)

    elif bord_av_gauche:
        # Bord avant gauche → recul + pivot droit
        reculer()
        time.sleep(DUREE_RECUL)
        pivoter_droite()
        time.sleep(DUREE_PIVOT)

    elif bord_arriere:
        # Bord arrière → avancer pour s'éloigner du bord
        avancer()
        time.sleep(DUREE_RECUL)

    # ── PRIORITÉ 2 : Attaque ────────────────────────────────

    elif 0 < distance < DISTANCE_ATTAQUE_CM:
        avancer(VITESSE_ATTAQUE)

    # ── PRIORITÉ 3 : Recherche ──────────────────────────────

    else:
        pivoter_droite(VITESSE_RECHERCHE)
