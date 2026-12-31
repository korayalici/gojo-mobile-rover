# Motor-driver technical notes

The recovered motor-driver board was designed by Koray Alici in KiCad for two standard TT drive motors. U2 is an L293DNE. The integrated clamp diodes handle inductive commutation; the device has significant output-stage voltage drop and limited current capability. The 60% PWM cap reduces average drive but is not itself a guarantee of safe motor current or junction temperature. The protection board and wiring must be independently reviewed.

## Interfaces (schematic-derived)

These are the saved schematic's connector pin numbers, not physical Pico header pin numbers. GP numbers are the suggested GPIO mapping in the recovered bench-test script; no final harness wiring was recovered.

| J4 pin | Net | Pico bench GPIO / function |
| --- | --- | --- |
| 1 | +5V | regulated logic rail |
| 2 | Earth | board return |
| 3 | +3V3 | fault pull-up rail |
| 4 | IN1 | GP2 |
| 5 | IN2 | GP3 |
| 6 | EN1 | GP4 (PWM) |
| 7 | IN3 | GP5 |
| 8 | IN4 | GP6 |
| 9 | EN2 | GP7 (PWM) |
| 10 | FAULT | GP8 (active low) |

| J5 pin | Net |
| --- | --- |
| 1, 2 | +9V6 |
| 3 | +5V |
| 4, 5 | Earth (motor-side return; routed to OCP) |
| 6 | FAULT |

J2: pin 1 Motor_A-, pin 2 Motor_A+. J3: pin 1 Motor_B-, pin 2 Motor_B+.

TP4 = FAULT, TP5 = +5V, TP6 = Earth.

Verify the actual inter-board harness, polarity, reference ground and fault voltage levels against the hardware before connecting. In particular, the recovered OCP reference diagram shows pull-ups to 5 V, whereas the motor-driver FAULT network uses 3.3 V. A schematic revision mismatch or as-built wiring changes may exist. Do not assume the Pico input is 5 V tolerant or connect an unverified fault output directly.

## Opening the design

Open `hardware/motor-driver/MotorDriver.kicad_pro` with KiCad 10. The archived board and schematic contain embedded footprints/symbol definitions. Original vendor component-library packages and absolute library-table paths are excluded; for library updates or replacement components, obtain the appropriate libraries separately from their publishers.

The PCB and electrical connectivity are preserved. The schematic project-instance names and project sheet filename were updated only to match the descriptive filename. The DRC/ERC rerun used the renamed project. No layout, nets, or component values were changed.

```sh
kicad-cli pcb drc --schematic-parity hardware/motor-driver/MotorDriver.kicad_pcb
kicad-cli sch erc hardware/motor-driver/MotorDriver.kicad_sch
```

## Design reference

The [TI L293D datasheet](https://www.ti.com/lit/ds/symlink/l293d.pdf) provides output-stage, input threshold, thermal and operating specifications. The as-built board photo is in the README. The archived schematic specifies C1 and C2 as 0.1 µF bypass capacitors and C3 as a 100 µF bulk capacitor, along with three indicator footprints and test points. In the assembled-board photo, the LED positions are unpopulated. C1 and C2 appear to differ physically from the intended schematic bypass parts; their installed capacitance and exact part type have not been verified. The photo documents an assembled board revision, not a verified as-built BOM. Indicator operation is not claimed. Engineering claims in the archive refer to the course build; there is no new physical test of the hardware.
