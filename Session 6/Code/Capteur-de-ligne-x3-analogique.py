import board
import analogio
import time

# Connect sensor A0 to GP26 (ADC0), GP27 (ADC1), or GP28 (ADC2)
irD = analogio.AnalogIn(board.A0)
irG = analogio.AnalogIn(board.A2)
irAR = analogio.AnalogIn(board.A1)

def read_voltage(pin):
    # Convert raw 16-bit ADC value to voltage (3.3V reference)
    return (pin.value * 3.3) / 65535

while True:
    rawD = irD.value
    rawG = irG.value
    rawAR = irAR.value # 0–65535
    voltageAD = read_voltage(irD)
    voltageAG = read_voltage(irG)
    voltageAR = read_voltage(irAR)

    # Lower voltage = more reflected IR = lighter surface (white/no line)
    # Higher voltage = less reflected IR = darker surface (black line)
    print(f"RawD: {rawD:5d} | RawG: {rawG:5d} | rawAR: {rawAR:5d}  |  VoltageAD: {voltageAD:.3f}V  |  VoltageAG: {voltageAG:.3f}V  |  VoltageAR: {voltageAR:.3f}V ")

    time.sleep(0.05)

