import time
import board
import digitalio
import pulseio

# ------------------------------------------------------------------
# Paramètres globaux
# ------------------------------------------------------------------
SIG_PIN = board.GP17               # Broche SIG du Grove 4
MAX_DISTANCE_CM = 350              # Filtrage optionnel
TIMEOUT_MS = 70                    # Timeout maximal (≈ 70 ms ≈ 12 m)

# Vitesse du son (cm / s) et facteur de conversion µs → cm
SOUND_SPEED_CM_S = 34300.0
US_TO_CM_FACTOR = SOUND_SPEED_CM_S / 2_000_000.0   # ≈ 0.01715 cm/µs


# ------------------------------------------------------------------
# Fonctions utilitaires
# ------------------------------------------------------------------
def send_trigger(sig_pin):
    """
    Envoie l’impulsion de 10 µs requise par le capteur.
    Le pin est configuré en sortie puis libéré immédiatement.
    """
    trig = digitalio.DigitalInOut(sig_pin)
    trig.direction = digitalio.Direction.OUTPUT
    trig.value = False
    time.sleep(0.000002)          # 2 µs (pré‑trigger)
    trig.value = True
    time.sleep(0.000010)          # 10 µs (trigger)
    trig.value = False
    trig.deinit()                  # libère le pin pour le PulseIn


def measure_pulse(sig_pin, timeout_ms):
    """
    Crée un PulseIn sur le même pin, attend l’écho et renvoie
    la durée de l’impulsion en microsecondes.
    Retourne -1 si le timeout est atteint.
    """
    pulse = pulseio.PulseIn(
        sig_pin,
        maxlen=1,          # on ne garde que la première impulsion
        idle_state=False   # niveau au repos = LOW
    )

    start = time.monotonic()
    while len(pulse) == 0:
        if (time.monotonic() - start) * 1000 > timeout_ms:
            pulse.deinit()
            return -1          # timeout → aucune réponse
    # Impulsion reçue
    pulse_us = pulse[0]           # durée en µs
    pulse.deinit()
    return pulse_us


def distance_from_pulse(pulse_us):
    """Convertit une durée (µs) en distance (cm)."""
    return pulse_us * US_TO_CM_FACTOR


def read_distance(sig_pin, timeout_ms=TIMEOUT_MS):
    """
    Procédure complète : trigger → mesure → conversion.
    Retourne la distance en cm ou -1 si le capteur ne répond pas.
    """
    send_trigger(sig_pin)
    pulse_us = measure_pulse(sig_pin, timeout_ms)
    if pulse_us == -1:
        return -1
    return distance_from_pulse(pulse_us)


# ------------------------------------------------------------------
# Boucle principale
# ------------------------------------------------------------------
print("=== Grove Ultrasonic Ranger – Maker Pi RP2040 ===")
print("Connecteur Grove 4 → SIG = GP17")
print("-" * 45)

while True:
    try:
        dist = read_distance(SIG_PIN)

        if 0 < dist < MAX_DISTANCE_CM:
            print(f"Distance : {dist:.1f} cm")
        elif dist == -1:
            print("Timeout / pas de réponse")
        else:
            print("Hors portée ou valeur aberrante")

        # 200 ms entre deux mesures (modifiable)
        time.sleep(0.2)

    except KeyboardInterrupt:
        print("\nProgramme interrompu par l'utilisateur.")
        break
    except Exception as exc:          # pragma: no cover
        print(f"Erreur inattendue : {exc}")
        time.sleep(0.2)
