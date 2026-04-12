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
#
#  Librairies requises dans /lib :
#    - adafruit_motor (adafruit_motor/motor.py)
# ============================================================


import time
import board
import digitalio
import pwmio
import pulseio
import keypad
from adafruit_motor import motor

# ─────────────────────────────────────────────────────────────
#  PARAMÈTRES
# ─────────────────────────────────────────────────────────────
DISTANCE_ATTAQUE_CM = 30    # Attaque si adversaire à moins de X cm
VITESSE_ATTAQUE     = 1.0   # Pleine vitesse (entre -1.0 et 1.0)
VITESSE_RECHERCHE   = 0.6   # Rotation en phase recherche
VITESSE_RECUL       = 0.9   # Recul sur bord détecté
DUREE_RECUL_S       = 0.3   # Durée du recul (s)
DUREE_PIVOT_S       = 0.25  # Durée du pivot après recul (s)
DELAI_DEPART_S      = 5.0   # Délai réglementaire avant combat

# ─────────────────────────────────────────────────────────────
#  MOTEURS — depuis Session 5/Code/motors.py
# ─────────────────────────────────────────────────────────────
_m1a = pwmio.PWMOut(board.GP8,  frequency=10000)
_m1b = pwmio.PWMOut(board.GP9,  frequency=10000)
_m2a = pwmio.PWMOut(board.GP10, frequency=10000)
_m2b = pwmio.PWMOut(board.GP11, frequency=10000)

_mg = motor.DCMotor(_m1a, _m1b)   # moteur gauche
_md = motor.DCMotor(_m2a, _m2b)   # moteur droit

def avancer():       _mg.throttle =  VITESSE_ATTAQUE;   _md.throttle =  VITESSE_ATTAQUE
def reculer():       _mg.throttle = -VITESSE_RECUL;     _md.throttle = -VITESSE_RECUL
def pivot_droit():   _mg.throttle =  VITESSE_RECHERCHE; _md.throttle = -VITESSE_RECHERCHE
def pivot_gauche():  _mg.throttle = -VITESSE_RECHERCHE; _md.throttle =  VITESSE_RECHERCHE
def stop():          _mg.throttle =  0;                 _md.throttle =  0

# ─────────────────────────────────────────────────────────────
#  CAPTEURS IR — depuis Session 6/Code/Capteur-de-ligne.py
#  HIGH (True) = ligne noire = BORD → danger immédiat
# ─────────────────────────────────────────────────────────────
def _ir(pin):
    p = digitalio.DigitalInOut(pin)
    p.direction = digitalio.Direction.INPUT
    return p

ir_av_droit  = _ir(board.GP3)
ir_arriere   = _ir(board.GP5)
ir_av_gauche = _ir(board.GP27)

# ─────────────────────────────────────────────────────────────
#  CAPTEUR ULTRASON — depuis Session 4/Code/lecture-US.py
#  Grove 4 → GP17 (broche signal unique : trigger + echo)
# ─────────────────────────────────────────────────────────────
_US_PIN       = board.GP17
_US_TO_CM     = 34300.0 / 2_000_000.0  # ≈ 0.01715 cm/µs
_US_TIMEOUT_MS = 30                     # timeout court pour ne pas bloquer

def lire_distance():
    # Trigger
    trig = digitalio.DigitalInOut(_US_PIN)
    trig.direction = digitalio.Direction.OUTPUT
    trig.value = False
    time.sleep(0.000002)
    trig.value = True
    time.sleep(0.000010)
    trig.value = False
    trig.deinit()
    # Echo
    pulse = pulseio.PulseIn(_US_PIN, maxlen=1, idle_state=False)
    t0 = time.monotonic()
    while len(pulse) == 0:
        if (time.monotonic() - t0) * 1000 > _US_TIMEOUT_MS:
            pulse.deinit()
            return 999      # hors portée = pas d'ennemi
    dist = pulse[0] * _US_TO_CM
    pulse.deinit()
    return dist

# ─────────────────────────────────────────────────────────────
#  BOUTON — keypad.Keys = file d'événements non-bloquante
#  C'est l'équivalent CircuitPython des interruptions GPIO.
#  GP20, actif à l'état bas (Pull.UP interne)
# ─────────────────────────────────────────────────────────────
bouton = keypad.Keys((board.GP20,), value_when_pressed=False, pull=True)
ev = keypad.Event()

stop()
print("Sumobot prêt — appuyez sur GP20...")

while True:
    if bouton.events.get(ev) and ev.pressed:
        break

print(f"Départ dans {DELAI_DEPART_S:.0f} s...")
time.sleep(DELAI_DEPART_S)
print("GO !")
bouton.deinit()     # libère GP20, plus besoin

# ─────────────────────────────────────────────────────────────
#  BOUCLE PRINCIPALE — machine d'état ultra-serrée
#
#  Aucun time.sleep() dans la logique de combat.
#  Les durées (recul, pivot) sont gérées par time.monotonic()
#  → les capteurs IR sont relus à chaque tour (~1 ms),
#  → l'ultrason est lu uniquement quand aucun bord n'est actif.
# ─────────────────────────────────────────────────────────────

CHERCHE = 0
RECULE  = 1
PIVOTE  = 2
ATTAQUE = 3

etat     = CHERCHE
t_action = 0.0
pivot_fn = pivot_droit   # pivot par défaut après recul

pivot_droit()            # démarre en cherchant l'adversaire

while True:

    now = time.monotonic()

    # Lecture IR instantanée (priorité maximale)
    bord_ad  = ir_av_droit.value
    bord_ag  = ir_av_gauche.value
    bord_arr = ir_arriere.value

    # ── Machine d'état ──────────────────────────────────────

    if etat == RECULE:
        # Attend la fin du recul, puis enchaîne le pivot
        if now - t_action >= DUREE_RECUL_S:
            pivot_fn()
            etat     = PIVOTE
            t_action = now

    elif etat == PIVOTE:
        # Attend la fin du pivot, puis retourne en recherche
        if now - t_action >= DUREE_PIVOT_S:
            etat = CHERCHE

    else:
        # États CHERCHE / ATTAQUE
        # Les bords sont prioritaires sur tout le reste
        if bord_ad or bord_ag:
            # Choisit le pivot opposé au bord touché
            pivot_fn = pivot_gauche if bord_ad else pivot_droit
            reculer()
            etat     = RECULE
            t_action = now

        elif bord_arr:
            # Bord arrière → fonce pour s'en éloigner
            avancer()
            etat = ATTAQUE

        else:
            # Pas de bord → ultrason pour chercher l'adversaire
            if lire_distance() < DISTANCE_ATTAQUE_CM:
                if etat != ATTAQUE:
                    avancer()
                    etat = ATTAQUE
            else:
                if etat != CHERCHE:
                    pivot_droit()
                    etat = CHERCHE
