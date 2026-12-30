"""
Red Raider Basketball — Motor driver + overcurrent bring-up (MicroPython / Pico)

IMPORTANT — Overcurrent PCB needs NO firmware of its own.
  That board is analog (shunt → amp → comparator). It only outputs FAULT.
  All software for OCP lives here on the Pico:
    1) read FAULT (active LOW)
    2) stop motors immediately
    3) wait until FAULT clears before driving again

Tests:
  - L293D drive (2 TT motors)
  - FAULT handling from overcurrent PCB
  - Optional IR commands (fill in codes from your teammate)

Archived bench-test script (not tournament firmware). Verify the pin map and use a current-limited bench setup with wheels raised before running.
"""

from machine import Pin, PWM
import sys
import time

# =============================================================================
# PIN MAP — J4 → Pico (recommended)
# =============================================================================
PIN_IN1 = 2       # left / motor A direction
PIN_IN2 = 3
PIN_EN1 = 4       # left / motor A PWM enable
PIN_IN3 = 5       # right / motor B direction
PIN_IN4 = 6
PIN_EN2 = 7       # right / motor B PWM enable
PIN_FAULT = 8     # from OCP board via J5 → FAULT (active LOW)
PIN_IR = 15       # IR receiver data pin (only used if USE_IR = True)

# =============================================================================
# SETTINGS
# =============================================================================
PWM_FREQ_HZ = 1000
MAX_DUTY_PERCENT = 60          # soft limit (safer current / heat)
FAULT_ACTIVE_LOW = True        # OCP comparator pulls FAULT low on trip
USE_IR = False
FAULT_HOLD_MS = 500            # keep motors off this long after FAULT clears
FAULT_POLL_MS = 10             # how often to check FAULT in OCP test mode


# ---------- helpers ----------
def percent_to_u16(percent):
    percent = max(0, min(100, percent))
    return int(percent / 100 * 65535)


MAX_DUTY = percent_to_u16(MAX_DUTY_PERCENT)


# =============================================================================
# OVERCURRENT (OCP) — software side only
# Hardware on OCP PCB: shunt + LM324 + LM339 → open-collector FAULT
# Software on Pico: monitor FAULT + cut PWM
# =============================================================================
class OvercurrentMonitor:
    """Reads the OCP board FAULT line and tracks trips."""

    def __init__(self, pin_number=PIN_FAULT, active_low=FAULT_ACTIVE_LOW):
        self.pin = Pin(pin_number, Pin.IN, Pin.PULL_UP)
        self.active_low = active_low
        self.trip_count = 0
        self._was_active = False
        self.last_trip_ms = None

    def active(self):
        """True when overcurrent PCB is asserting FAULT."""
        v = self.pin.value()
        return (v == 0) if self.active_low else (v == 1)

    def raw(self):
        """Raw pin level: 0 or 1."""
        return self.pin.value()

    def update(self):
        """
        Call often. Returns:
          'trip'   — FAULT just became active
          'clear'  — FAULT just cleared
          None     — no change
        """
        now = self.active()
        event = None
        if now and not self._was_active:
            self.trip_count += 1
            self.last_trip_ms = time.ticks_ms()
            event = "trip"
        elif (not now) and self._was_active:
            event = "clear"
        self._was_active = now
        return event

    def status_line(self):
        return "FAULT raw={} active={} trips={}".format(
            self.raw(), self.active(), self.trip_count
        )


class MotorDriver:
    def __init__(self, ocp=None):
        self.in1 = Pin(PIN_IN1, Pin.OUT)
        self.in2 = Pin(PIN_IN2, Pin.OUT)
        self.in3 = Pin(PIN_IN3, Pin.OUT)
        self.in4 = Pin(PIN_IN4, Pin.OUT)

        self.en1 = PWM(Pin(PIN_EN1))
        self.en2 = PWM(Pin(PIN_EN2))
        self.en1.freq(PWM_FREQ_HZ)
        self.en2.freq(PWM_FREQ_HZ)

        # Shared OCP monitor (or create one if not passed in)
        self.ocp = ocp if ocp is not None else OvercurrentMonitor()
        # keep old name used elsewhere
        self.fault = self.ocp.pin

        self._duty = 0
        self.stop()

    def fault_active(self):
        return self.ocp.active()

    def _set_pwm(self, duty_u16):
        duty_u16 = max(0, min(duty_u16, MAX_DUTY))
        self._duty = duty_u16
        self.en1.duty_u16(duty_u16)
        self.en2.duty_u16(duty_u16)

    def stop(self):
        """Immediate safe stop — used on FAULT and by user stop command."""
        self.en1.duty_u16(0)
        self.en2.duty_u16(0)
        self.in1.low()
        self.in2.low()
        self.in3.low()
        self.in4.low()
        self._duty = 0

    def _apply(self, a_fwd, b_fwd, duty_percent=None):
        """a_fwd/b_fwd: True=forward, False=reverse for each motor."""
        if self.fault_active():
            self.stop()
            return False

        if duty_percent is None:
            duty = self._duty if self._duty else MAX_DUTY
        else:
            duty = percent_to_u16(duty_percent)

        if a_fwd:
            self.in1.high()
            self.in2.low()
        else:
            self.in1.low()
            self.in2.high()

        if b_fwd:
            self.in3.high()
            self.in4.low()
        else:
            self.in3.low()
            self.in4.high()

        self._set_pwm(duty)
        return True

    def forward(self, duty_percent=MAX_DUTY_PERCENT):
        return self._apply(True, True, duty_percent)

    def reverse(self, duty_percent=MAX_DUTY_PERCENT):
        return self._apply(False, False, duty_percent)

    def left(self, duty_percent=MAX_DUTY_PERCENT):
        return self._apply(False, True, duty_percent)

    def right(self, duty_percent=MAX_DUTY_PERCENT):
        return self._apply(True, False, duty_percent)


def handle_fault(driver):
    """
    OCP response (the only software the overcurrent board needs from you).
    Call often in every main loop.
    """
    event = driver.ocp.update()
    if event == "trip" or driver.fault_active():
        driver.stop()
        if event == "trip":
            print("OCP FAULT TRIP #{} — motors stopped".format(driver.ocp.trip_count))
            print("  Verify the FAULT input using a supervised, current-limited test setup.")
        # Require a continuous fault-free interval before returning.
        cleared_at = None
        while True:
            driver.stop()
            if driver.fault_active():
                cleared_at = None
            elif cleared_at is None:
                cleared_at = time.ticks_ms()
            elif time.ticks_diff(time.ticks_ms(), cleared_at) >= FAULT_HOLD_MS:
                break
            time.sleep_ms(10)
        print("OCP FAULT cleared — ready  |", driver.ocp.status_line())
        return True
    return False


# =============================================================================
# OCP-ONLY TEST MODE
# Watches FAULT continuously. Optionally runs motors so you can stall to trip.
# Commands: w/s/a/d/x same as serial, o = print status, Enter alone = status
# =============================================================================
def run_ocp_test(driver):
    print("=== OVERCURRENT PCB TEST ===")
    print("No code runs on the OCP board — only FAULT is read here.")
    print("Expected wiring: OCP FAULT → motor board J5 → Pico GP{}".format(PIN_FAULT))
    print("At idle: FAULT should be inactive (pin HIGH if active-low).")
    print("Commands: w/s/a/d move, x stop, o status, 1-6 duty")
    print(driver.ocp.status_line())

    duty = 40  # start gentler for stall tests

    while True:
        handle_fault(driver)

        cmd = None
        if sys.stdin in select_poll():
            line = sys.stdin.readline()
            if line is not None:
                cmd = line.strip().lower()

        if cmd == "w":
            ok = driver.forward(duty)
            print("forward {}%".format(duty) if ok else "blocked by FAULT")
        elif cmd == "s":
            ok = driver.reverse(duty)
            print("reverse {}%".format(duty) if ok else "blocked by FAULT")
        elif cmd == "a":
            ok = driver.left(duty)
            print("left {}%".format(duty) if ok else "blocked by FAULT")
        elif cmd == "d":
            ok = driver.right(duty)
            print("right {}%".format(duty) if ok else "blocked by FAULT")
        elif cmd == "x":
            driver.stop()
            print("stop")
        elif cmd in ("1", "2", "3", "4", "5", "6"):
            duty = int(cmd) * 10
            print("duty set to {}%".format(duty))
        elif cmd in ("o", "f", ""):
            print(driver.ocp.status_line())
        elif cmd is not None:
            print("unknown:", cmd)

        time.sleep_ms(FAULT_POLL_MS)


# =============================================================================
# SERIAL TEST MODE (motor + OCP together)
#   w/s/a/d move   x stop   1-6 duty   f/o = FAULT/OCP status
# =============================================================================
def run_serial_test(driver):
    print("Motor + OCP serial test ready.")
    print("Commands: w/s/a/d move, x stop, 1-6 speed, f/o OCP status")
    print("Max duty = {}%".format(MAX_DUTY_PERCENT))
    print(driver.ocp.status_line())

    duty = MAX_DUTY_PERCENT

    while True:
        handle_fault(driver)

        cmd = None
        if sys.stdin in select_poll():
            line = sys.stdin.readline()
            if line:
                cmd = line.strip().lower()

        if not cmd:
            time.sleep_ms(20)
            continue

        if cmd == "w":
            ok = driver.forward(duty)
            print("forward {}%".format(duty) if ok else "blocked by FAULT")
        elif cmd == "s":
            ok = driver.reverse(duty)
            print("reverse {}%".format(duty) if ok else "blocked by FAULT")
        elif cmd == "a":
            ok = driver.left(duty)
            print("left {}%".format(duty) if ok else "blocked by FAULT")
        elif cmd == "d":
            ok = driver.right(duty)
            print("right {}%".format(duty) if ok else "blocked by FAULT")
        elif cmd == "x":
            driver.stop()
            print("stop")
        elif cmd in ("1", "2", "3", "4", "5", "6"):
            duty = int(cmd) * 10
            print("duty set to {}%".format(duty))
        elif cmd in ("f", "o"):
            print(driver.ocp.status_line())
        else:
            print("unknown:", cmd)


def select_poll():
    """Return objects ready to read. Works on Pico USB CDC."""
    try:
        import select
        poll = select.poll()
        poll.register(sys.stdin, select.POLLIN)
        return [sys.stdin] if poll.poll(0) else []
    except Exception:
        return [sys.stdin]


# =============================================================================
# IR MODE — placeholder (teammate protocol)
# =============================================================================
IR_COMMANDS = {
    # 0x18: "forward",
    # 0x52: "reverse",
    # 0x08: "left",
    # 0x5A: "right",
    # 0x1C: "stop",
}


def read_ir_command():
    """Return 'forward','reverse','left','right','stop', or None."""
    return None


def run_ir_test(driver):
    print("IR mode — waiting for commands (edit read_ir_command / IR_COMMANDS)")
    duty = MAX_DUTY_PERCENT
    while True:
        handle_fault(driver)   # OCP always stays armed, even under IR
        cmd = read_ir_command()
        if cmd == "forward":
            driver.forward(duty)
        elif cmd == "reverse":
            driver.reverse(duty)
        elif cmd == "left":
            driver.left(duty)
        elif cmd == "right":
            driver.right(duty)
        elif cmd == "stop":
            driver.stop()
        time.sleep_ms(10)


# =============================================================================
# AUTO DEMO
# =============================================================================
def run_auto_demo(driver):
    print("Auto demo: FWD → STOP → REV → STOP → LEFT → STOP → RIGHT → STOP")
    seq = [
        ("forward", 1.5),
        ("stop", 0.7),
        ("reverse", 1.5),
        ("stop", 0.7),
        ("left", 1.0),
        ("stop", 0.7),
        ("right", 1.0),
        ("stop", 1.0),
    ]
    while True:
        for name, seconds in seq:
            if handle_fault(driver):
                continue
            if name == "forward":
                driver.forward()
            elif name == "reverse":
                driver.reverse()
            elif name == "left":
                driver.left()
            elif name == "right":
                driver.right()
            else:
                driver.stop()
            print(name)
            t_end = time.ticks_add(time.ticks_ms(), int(seconds * 1000))
            while time.ticks_diff(t_end, time.ticks_ms()) > 0:
                if handle_fault(driver):
                    break
                time.sleep_ms(20)


# =============================================================================
# MAIN — pick one mode
# =============================================================================
MODE = "serial"   # "serial" | "ocp" | "auto" | "ir"


def blink_onboard_led(times=3):
    """Pico green LED is GP25 — it does NOT light just from power. Blink proves code is running."""
    led = Pin(25, Pin.OUT)
    for _ in range(times):
        led.on()
        time.sleep_ms(150)
        led.off()
        time.sleep_ms(150)


def main():
    blink_onboard_led(3)

    ocp = OvercurrentMonitor()
    driver = MotorDriver(ocp=ocp)

    print("Pins IN1/IN2/EN1/IN3/IN4/EN2/FAULT =",
          PIN_IN1, PIN_IN2, PIN_EN1, PIN_IN3, PIN_IN4, PIN_EN2, PIN_FAULT)
    print("OCP at boot:", ocp.status_line())
    print("Note: overcurrent PCB itself has no microcontroller / no code.")

    try:
        if MODE == "auto":
            run_auto_demo(driver)
        elif MODE == "ir":
            run_ir_test(driver)
        elif MODE == "ocp":
            run_ocp_test(driver)
        else:
            run_serial_test(driver)
    finally:
        driver.stop()


if __name__ == "__main__":
    main()
