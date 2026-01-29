import board  # Contient la définition de chacune des Pins de la carte
import digitalio  # pour gérer les entrées/sorties de la carte
import time  # pour gérer le temps

# Gestion des LEDS
# LED 0
led0 = digitalio.DigitalInOut(board.GP0)
led0.direction = digitalio.Direction.OUTPUT
# LED 1
led1 = digitalio.DigitalInOut(board.GP1)
led1.direction = digitalio.Direction.OUTPUT
# LED 2
led2 = digitalio.DigitalInOut(board.GP2)
led2.direction = digitalio.Direction.OUTPUT
# LED 3
led3 = digitalio.DigitalInOut(board.GP3)
led3.direction = digitalio.Direction.OUTPUT
# LED 4
led4 = digitalio.DigitalInOut(board.GP4)
led4.direction = digitalio.Direction.OUTPUT
# LED 5
led5 = digitalio.DigitalInOut(board.GP5)
led5.direction = digitalio.Direction.OUTPUT
# LED 6
led6 = digitalio.DigitalInOut(board.GP6)
led6.direction = digitalio.Direction.OUTPUT
# LED 7
led7 = digitalio.DigitalInOut(board.GP7)
led7.direction = digitalio.Direction.OUTPUT
# LED 8
led8 = digitalio.DigitalInOut(board.GP16)
led8.direction = digitalio.Direction.OUTPUT
# LED 9
led9 = digitalio.DigitalInOut(board.GP17)
led9.direction = digitalio.Direction.OUTPUT
# LED 10
led10 = digitalio.DigitalInOut(board.GP26)
led10.direction = digitalio.Direction.OUTPUT
# LED 11
led11 = digitalio.DigitalInOut(board.GP27)
led11.direction = digitalio.Direction.OUTPUT
# LED 12
led12 = digitalio.DigitalInOut(board.GP28)
led12.direction = digitalio.Direction.OUTPUT

while True:
    # On fait tout clignoter !!
    led0.value = not led0.value
    led1.value = not led1.value
    led2.value = not led2.value
    led3.value = not led3.value
    led4.value = not led4.value
    led5.value = not led5.value
    led6.value = not led6.value
    led7.value = not led7.value
    led8.value = not led8.value
    led9.value = not led9.value
    led10.value = not led10.value
    led11.value = not led11.value
    led12.value = not led12.value

    time.sleep(0.5)  # en secondes
