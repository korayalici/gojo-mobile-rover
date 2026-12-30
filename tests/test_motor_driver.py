"""Host-side tests for the archived MicroPython bench logic, not hardware tests."""
import importlib.util
from pathlib import Path
import sys
import types
import unittest


class Pin:
    IN, OUT, PULL_UP = 0, 1, 2

    def __init__(self, number, mode=None, pull=None):
        self.number = number
        self.level = int(pull == self.PULL_UP)

    def value(self):
        return self.level

    def high(self):
        self.level = 1

    def low(self):
        self.level = 0


class PWM:
    def __init__(self, pin):
        self.pin = pin
        self.duty = 0

    def freq(self, frequency):
        self.frequency = frequency

    def duty_u16(self, value):
        self.duty = value


sys.modules["machine"] = types.SimpleNamespace(Pin=Pin, PWM=PWM)
spec = importlib.util.spec_from_file_location(
    "motor_driver_test",
    Path(__file__).resolve().parents[1] / "firmware" / "motor_driver_test.py",
)
motor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(motor)


class MotorDriverTests(unittest.TestCase):
    def setUp(self):
        self.driver = motor.MotorDriver()

    def test_initial_stop(self):
        self.assertEqual(self.driver.en1.duty, 0)
        self.assertEqual(self.driver.en2.duty, 0)

    def test_duty_clamp(self):
        self.driver.forward(100)
        self.assertEqual(self.driver.en1.duty, motor.MAX_DUTY)
        self.assertEqual(self.driver.en2.duty, motor.MAX_DUTY)
        self.driver._set_pwm(-1)
        self.assertEqual(self.driver.en1.duty, 0)

    def test_direction(self):
        for move, expected in [
            ("forward", [1, 0, 1, 0]),
            ("reverse", [0, 1, 0, 1]),
            ("left", [0, 1, 1, 0]),
            ("right", [1, 0, 0, 1]),
        ]:
            self.assertTrue(getattr(self.driver, move)(40))
            self.assertEqual(
                [p.value() for p in (self.driver.in1, self.driver.in2,
                                     self.driver.in3, self.driver.in4)], expected
            )

    def test_active_low_fault_blocks_motion(self):
        self.driver.forward()
        self.driver.ocp.pin.low()
        self.assertFalse(self.driver.reverse())
        self.assertEqual(self.driver.en1.duty, 0)
        self.assertEqual(self.driver.en2.duty, 0)

    def test_stop(self):
        self.driver.forward()
        self.driver.stop()
        self.assertEqual(self.driver.en1.duty, 0)
        self.assertEqual(self.driver.en2.duty, 0)
        self.assertEqual(
            [p.value() for p in (self.driver.in1, self.driver.in2,
                                 self.driver.in3, self.driver.in4)], [0, 0, 0, 0]
        )

    def test_default_manual_mode(self):
        self.assertEqual(motor.MODE, "serial")

    def test_fault_hold_after_clear(self):
        self.driver.forward()
        self.driver.ocp.pin.low()
        now = [0]
        original_time = motor.time

        def sleep_ms(ms):
            now[0] += ms
            # clear at 100 ms, reassert at 200 ms, clear at 300 ms
            if 100 <= now[0] < 200 or now[0] >= 300:
                self.driver.ocp.pin.high()
            else:
                self.driver.ocp.pin.low()

        motor.time = types.SimpleNamespace(
            ticks_ms=lambda: now[0],
            ticks_diff=lambda a, b: a-b,
            sleep_ms=sleep_ms,
        )
        try:
            self.assertTrue(motor.handle_fault(self.driver))
            self.assertGreaterEqual(now[0], 300 + motor.FAULT_HOLD_MS)
            self.assertEqual(self.driver.en1.duty, 0)
        finally:
            motor.time = original_time


if __name__ == "__main__":
    unittest.main()
