# GOJO Mobile | Red Raider Basketball Rover

**2nd place — ECE 3331 Robotics Project Lab, Texas Tech University · Summer 2026**

A three-person team designed, fabricated, assembled, and competed with a remotely operated ping-pong-ball collection rover. Its drive base uses two TT geared DC motors, a custom L293D dual H-bridge PCB, a Raspberry Pi Pico, infrared joystick teleoperation, and a separate analog overcurrent-protection board. A servo-driven arm and gripper handles scoring.

| Competition rover | Fabricated motor-driver PCB |
| :---: | :---: |
| <img src="media/competition-rover.jpg" alt="Rover with extended arm on the competition floor" width="340"> | <img src="media/assembled-motor-driver.jpg" alt="Assembled motor-driver PCB (indicator footprints unpopulated; capacitor values not physically verified)" width="340"> |

> **Project archive, not a turnkey build.** All three board layouts and the motor-driver schematic/project survive. The complete tournament firmware and equivalent editable final schematics for the other boards have not been recovered. The assembled rover and second-place result are documented in the team's final report; the archived PCB revisions do not necessarily include all wiring fixes made during integration.

## Team

| Team member | Primary contribution |
| --- | --- |
| **Koray Alici** | Motor-driver PCB design and drive firmware, integration of motor driver with overcurrent protection, chassis co-design and rover assembly |
| Johaan Fejo Edwin Geo | Analog overcurrent protection, chassis co-design, arm and gripper mechanism |
| Gregory Flores | Infrared remote controller, joystick/buttons, IR communication integration |

## System architecture

```mermaid
flowchart LR
  Remote["IR joystick / buttons (38 kHz)"] --> Pico["Rover Raspberry Pi Pico"]
  Battery["9.6 V battery"] --> OCP["Analog OCP and power distribution"]
  OCP -->|"9.6 V motor supply / 5 V logic"| Driver["Custom L293D motor driver"]
  OCP -->|"FAULT"| Pico
  OCP -->|"5 V"| Pico
  Pico -->|"4 direction outputs + 2 PWM enables"| Driver
  Driver --> Motors["Two TT motors"]
  Pico --> Arm["Servo-actuated arm and gripper"]
  Battery --> ServoPower["Separate regulated servo supply"]
  ServoPower --> Arm
```

The motor power return is routed through the protection board's current-sense path. The OCP board provides separate motor and servo sensing. The Pico processes movement commands and disables motor PWM when the active-low fault input is asserted. The gripper used ultrasonic-assisted closing and a high-friction jaw surface, as described in the team report.

## Motor-driver PCB — Koray's primary work

<img src="media/motor-driver-layout.jpg" alt="KiCad routing view of the motor-driver PCB" width="720">

- One L293DNE dual H-bridge drives both TT motors from a nominal 9.6 V pack; separate 5 V logic rail.
- Four direction signals and two PWM enable signals from the Pico.
- 1 kHz PWM with a 60% duty ceiling in the recovered bench-test script, intended to reduce average drive and thermal stress.
- The archived schematic specifies C1 and C2 as 0.1 µF bypass capacitors and C3 as a 100 µF bulk capacitor, along with three indicator footprints and test points. In the assembled-board photo, the LED positions are unpopulated. C1 and C2 appear to differ physically from the intended schematic bypass parts; their installed capacitance and exact part type have not been verified. The photo documents an assembled board revision, not a verified as-built BOM. Indicator operation is not claimed.
- Custom two-layer, through-hole PCB with wider power/motor routing and a ground pour.
- Active-low FAULT interface to the separate analog protection board; software response is polling-based.

[Editable KiCad project](hardware/motor-driver/) · [Schematic PDF](docs/motor-driver-schematic.pdf) · [Routing SVG](docs/motor-driver-routing.svg) · [Connector pinout and design details](docs/motor-driver.md)

### Verification

A fresh review of the recovered motor-driver design in KiCad 10.0.3 found:

| Check | Result |
| --- | --- |
| PCB DRC | 0 violations |
| Unconnected pads | 0 |
| Schematic–PCB parity | 0 issues |
| Schematic ERC | 0 violations |

[DRC report](docs/motor-driver-drc.txt) · [ERC report](docs/motor-driver-erc.txt)

Results apply to enabled checks under the archived project settings, not physical qualification, current/thermal validation, or the other PCBs. The team's final report describes successful forward/reverse/turn operation, functional fault-triggered motor stop, integrated IR control, ball collection and tournament operation. No new hardware measurements were performed during the archive review.

## Remaining subsystems

| Subsystem | Archived material |
| --- | --- |
| IR controller | [KiCad board layout](hardware/ir-controller/), 38 kHz IR link, joystick and push buttons |
| Overcurrent protection | [KiCad board layout](hardware/overcurrent-protection/) and [reference schematic screenshot](media/overcurrent-schematic-reference.png), LM324 and LM339 sensing/threshold circuit |
| Mechanical integration | [Chassis documentation](mechanical/), printed differential-drive platform and servo-actuated gripper |
| Firmware | [MicroPython bench-test script](firmware/), not integrated tournament code |
| Simulation | [Recovered CircuitJS files](simulations/) |

## Navigating the archive

- [Project scope, evidence and missing files](docs/archive-status.md)
- [Motor driver technical notes and pin mapping](docs/motor-driver.md)
- [Bench-test firmware and limitations](firmware/README.md)
- [Host-side behavioral tests](tests/)

This is a historical academic project archive, shared with permission. No general open-source license is asserted for the team materials or third-party models. See [NOTICE](NOTICE.md).
