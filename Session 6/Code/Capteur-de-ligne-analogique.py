import board
import analogio
import time

# Connect sensor A0 to GP26 (ADC0), GP27 (ADC1), or GP28 (ADC2)
line_sensor = analogio.AnalogIn(board.GP27)

def read_voltage(pin):
    # Convert raw 16-bit ADC value to voltage (3.3V reference)
    return (pin.value * 3.3) / 65535

while True:
    raw = line_sensor.value        # 0–65535
    voltage = read_voltage(line_sensor)

    # Lower voltage = more reflected IR = lighter surface (white/no line)
    # Higher voltage = less reflected IR = darker surface (black line)
    print(f"Raw: {raw:5d}  |  Voltage: {voltage:.3f}V  |  Surface: {'DARK (line)' if voltage > 1.5 else 'LIGHT'}")

    time.sleep(0.1)