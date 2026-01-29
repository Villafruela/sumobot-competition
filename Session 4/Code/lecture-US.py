import time
import board
import digitalio

class GroveUltrasonicRanger:
    """Classe (objet) pour le capteur à ultrasons Grove (1 pin SIG)"""
    
    def __init__(self, sig_pin):
        """
        Initialise le capteur ultrason
        :param sig_pin: broche GPIO pour le signal (trigger et echo)
        """
        self.sig_pin = sig_pin
    
    def get_distance(self):
        """
        Mesure la distance en centimètres
        :return: distance en cm
        """
        # Configure la broche en sortie pour envoyer le trigger
        sig = digitalio.DigitalInOut(self.sig_pin)
        sig.direction = digitalio.Direction.OUTPUT
        
        # Envoie une impulsion de 10µs sur SIG
        sig.value = False
        time.sleep(0.000002)  # 2µs
        sig.value = True
        time.sleep(0.00001)   # 10µs
        sig.value = False
        
        # Configure la broche en entrée pour recevoir l'écho
        sig.direction = digitalio.Direction.INPUT
        
        # Attend le début de l'impulsion d'écho (HIGH)
        timeout = time.monotonic() + 0.1  # Timeout de 100ms
        while not sig.value:
            if time.monotonic() > timeout:
                sig.deinit()
                return -1  # Timeout, pas de réponse
        
        # Mesure le début de l'impulsion
        start_time = time.monotonic()
        
        # Attend la fin de l'impulsion d'écho (LOW)
        timeout = time.monotonic() + 0.1
        while sig.value:
            if time.monotonic() > timeout:
                sig.deinit()
                return -1  # Timeout
        
        # Mesure la fin de l'impulsion
        end_time = time.monotonic()
        
        # Libère la broche
        sig.deinit()
        
        # Calcule la durée de l'impulsion en secondes
        pulse_duration = end_time - start_time
        
        # Calcule la distance en cm
        # Vitesse du son = 343 m/s = 34300 cm/s
        # Distance = (durée en secondes * vitesse) / 2 (aller-retour)
        distance = (pulse_duration * 34300) / 2
        
        return distance


# Configuration pour le connecteur Grove 4 sur Maker Pi RP2040
# Grove 4 utilise GP17 pour le signal (SIG)
SIG_PIN = board.GP17

# Initialise le capteur
sensor = GroveUltrasonicRanger(SIG_PIN)

print("Capteur ultrason Grove - Maker Pi RP2040")
print("Connecteur Grove 4")
print("Signal: GP17")
print("-" * 40)

# Boucle de mesure
while True:
    try:
        distance = sensor.get_distance()
        
        if distance > 0 and distance < 500:  # Filtre les valeurs aberrantes
            print(f"Distance: {distance:.1f} cm")
        else:
            print("Hors portée ou erreur de mesure")
        
        time.sleep(0.2)  # Mesure toutes les 500ms
        
    except KeyboardInterrupt:
        print("\nArrêt du programme")
        break
    except Exception as e:
        print(f"Erreur: {e}")
        time.sleep(0.2)
