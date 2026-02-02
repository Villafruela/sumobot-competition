import time
import board
import digitalio
import pwmio

# ------------------------------------------------------------------
# Robot settings
# ------------------------------------------------------------------

# --- Pin assignment ------------------------------------------------
# Change these if you wired the driver to different GPIOs.
MOTOR_A_IN1 = board.GP0   # Direction pin 1 for motor A
MOTOR_A_IN2 = board.GP1   # Direction pin 2 for motor A
MOTOR_A_PWM = board.GP2   # Speed (PWM) pin for motor A

MOTOR_B_IN1 = board.GP3   # Direction pin 1 for motor B
MOTOR_B_IN2 = board.GP4   # Direction pin 2 for motor B
MOTOR_B_PWM = board.GP5   # Speed (PWM) pin for motor B

# --- PWM settings ---------------------------------------------------
PWM_FREQUENCY = 20000          # 20 kHz – quiet for most small drivers
MAX_DUTY_CYCLE = 65535         # 16‑bit resolution (full speed)

# --- Motion profile -------------------------------------------------
FORWARD_SPEED = int(0.75 * MAX_DUTY_CYCLE)   # 75 % of full speed
REVERSE_SPEED = int(0.60 * MAX_DUTY_CYCLE)   # 60 % of full speed
RUN_TIME_SEC = 3            # seconds each direction
STOP_TIME_SEC = 1           # pause between moves

# ------------------------------------------------------------------
# Initialize GPIO & PWM Objects
# ------------------------------------------------------------------

# Helper to create a digital output pin (high‑impedance default = False)
def make_output(pin):
    out = digitalio.DigitalInOut(pin)
    out.direction = digitalio.Direction.OUTPUT
    out.value = False
    return out

# Motor‑A direction pins
a_in1 = make_output(MOTOR_A_IN1)
a_in2 = make_output(MOTOR_A_IN2)

# Motor‑B direction pins
b_in1 = make_output(MOTOR_B_IN1)
b_in2 = make_output(MOTOR_B_IN2)

# PWM objects for speed control
a_pwm = pwmio.PWMOut(MOTOR_A_PWM, frequency=PWM_FREQUENCY,
                     duty_cycle=0)   # start stopped
b_pwm = pwmio.PWMOut(MOTOR_B_PWM, frequency=PWM_FREQUENCY,
                     duty_cycle=0)

# ------------------------------------------------------------------
# Motor controll functions
# ------------------------------------------------------------------

def set_direction(in1, in2, forward=True):
    """
    Set the two direction pins for a single motor.
    forward=True  → IN1 HIGH, IN2 LOW
    forward=False → IN1 LOW,  IN2 HIGH
    """
    if forward:
        in1.value = True
        in2.value = False
    else:
        in1.value = False
        in2.value = True


def set_speed(pwm_obj, duty):
    """Clamp duty to the allowed range and apply."""
    duty = max(0, min(duty, MAX_DUTY_CYCLE))
    pwm_obj.duty_cycle = duty


def stop_motor(in1, in2, pwm_obj):
    """Coast the motor (both direction pins low, PWM zero)."""
    in1.value = False
    in2.value = False
    pwm_obj.duty_cycle = 0


def run_both(forward=True, speed=MAX_DUTY_CYCLE, duration=1.0):
    """
    Run Motor A and Motor B together.
    - forward: True → forward, False → reverse
    - speed:   PWM duty (0‑65535)
    - duration: seconds to keep running
    """
    # Set direction
    set_direction(a_in1, a_in2, forward)
    set_direction(b_in1, b_in2, forward)

    # Apply speed
    set_speed(a_pwm, speed)
    set_speed(b_pwm, speed)

    # Keep running for the requested time
    time.sleep(duration)

    # Stop both motors (coast)
    stop_motor(a_in1, a_in2, a_pwm)
    stop_motor(b_in1, b_in2, b_pwm)


# ------------------------------------------------------------------
# MAIN LOOP – demo sequence
# ------------------------------------------------------------------

print("\n=== MakerPi RP2040 Dual‑Motor Demo ===")
print("Forward → {:>4}% speed for {} s".format(
    int(FORWARD_SPEED / MAX_DUTY_CYCLE * 100), RUN_TIME_SEC))
print("Reverse → {:>4}% speed for {} s".format(
    int(REVERSE_SPEED / MAX_DUTY_CYCLE * 100), RUN_TIME_SEC))
print("Press Ctrl‑C to stop.\n")

try:
    while True:
        # ---- Forward ------------------------------------------------
        print("→ Forward")
        run_both(forward=True,
                 speed=FORWARD_SPEED,
                 duration=RUN_TIME_SEC)

        # Short pause
        time.sleep(STOP_TIME_SEC)

        # ---- Reverse ------------------------------------------------
        print("← Reverse")
        run_both(forward=False,
                 speed=REVERSE_SPEED,
                 duration=RUN_TIME_SEC)

        # Short pause before next cycle
        time.sleep(STOP_TIME_SEC)

except KeyboardInterrupt:
    # Graceful exit – make sure everything is stopped
    print("\nStopping motors …")
    stop_motor(a_in1, a_in2, a_pwm)
    stop_motor(b_in1, b_in2, b_pwm)
    print("Done.")
