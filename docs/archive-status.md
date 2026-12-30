# Archive status and provenance

## Recovered and included

- Motor-driver KiCad project, schematic and board from the latest local project. The board is byte-identical to the separately named OneDrive motor-driver board and latest backup.
- IR controller and overcurrent-protection board files from the team OneDrive archive, credited to their authors. Companion project settings and final editable schematics were not present.
- Selected team report figures (fabricated motor board, chassis, rover, motor layout and schematic, OCP documentation). The OCP schematic screenshot appears to depict a different connector revision than the saved board; it is a historical visual reference, not a wiring specification.
- Two recovered CircuitJS simulation snapshots; their original dates are retained in the filenames.
- Motor driver bench-test script from the local project, with minor archive-publication safety and usability changes documented in the firmware README.
- Derived motor-driver schematic PDF, PCB plot and fresh KiCad checks.

## Evidence reviewed

The shared folder contained the team's final presentation (GOJO Mobile) and completed report ('Final Report - gojo.docx'), including the second-place tournament result and the tested drive, scoring and protection behaviors. The final presentation documents intermediate bring-up issues (narrow OCP supply traces, shared/incorrect IR PCB button wiring and subsequent rewiring). Those are important context: successful system-level operation does not establish that each archived board is fabrication-ready. The report and slides themselves are not included wholesale, to avoid distributing embedded metadata, third-party assets or unrelated coursework.

## Missing / withheld

- Final integrated Pico competition firmware, IR transmitter/receiver code, and servo/ultrasonic gripper firmware.
- Editable as-built schematics and KiCad project files for the IR and OCP boards. An earlier combined motor/OCP schematic exists privately, but was not verified against the final split board and is not mislabeled as final here.
- Team OneDrive contains Fusion 360 assembly files, STL and STEP exports named Robot Smart Car Kit. Redistribution provenance of the raw kit-based CAD is not established, so the public archive contains the mechanical evidence, not a potentially third-party CAD library or full assembly.
- Manufacturer datasheets, third-party standalone component libraries, KiCad demos, personal resumes, drafts, backup archives, large embedded videos and local dependency/cache folders are excluded. Original local materials were not modified.

This snapshot is a portfolio and historical archive rather than a build-ready release. No fabricated missing source files, measured performance figures, or fabricated Gerbers are supplied.
