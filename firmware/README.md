# Motor-driver bring-up firmware (MicroPython)

This is the recovered motor-driver bench-test program; it does not implement the final IR serial protocol or gripper logic. IR decode is explicitly a placeholder.

The original program offered USB serial, overcurrent monitor, automatic demo and placeholder IR modes. For publication, the default is changed from automatic movement to manual serial control; negative PWM values are clamped, shutdown on exit is attempted, the fault-clear delay uses a continuous fault-free interval, and an unsafe suggestion to short a circuit was removed. These small post-project changes were not part of the tournament firmware. The original local file is preserved outside this repository.

The host-side tests use simulated Pin/PWM objects; they are not a substitute for hardware tests. The FAULT logic is polling-based, with no guaranteed physical response latency, fail-safe disconnect detection or hardware interlock. The serial polling fallback can block; do not use this test script as a production safety control. Verify connector wiring, 3.3 V input compatibility, safety shutdown and current limits before applying power. Use a supervised current-limited bench setup with wheels off the ground, not an operational competition rover.

Default serial controls: w/s/a/d for forward/reverse/turn, x for stop, 1–6 for speed selection (10–60%), f/o for fault status. Select a mode only after verifying hardware. Turn off power before wiring changes.

Host syntax and behavioral tests:

```sh
python3 -m unittest discover -s tests -v
```
