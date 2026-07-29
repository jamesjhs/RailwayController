# RailwayController KiCad Scaffold

This directory contains a KiCad-compatible schematic scaffold generated from `docs/kicad-schematic-spec.md`.

Open `RailwayController.kicad_pro` in KiCad. The root sheet contains the project hierarchy and channel interfaces. The child sheets contain hierarchical labels and design notes for the power input, logic power, ESP32 control, I2C devices, panel controls, and reusable track-channel block.

This is not yet a finished electrical schematic. It is a KiCad starting point for schematic capture.

## Current Status

- KiCad version used for CLI upgrade/export: `10.0.5`.
- `RailwayController.kicad_sch` was upgraded successfully by `kicad-cli`.
- `RailwayController.pdf` was exported successfully.
- `RailwayController.net` was exported successfully.
- `erc.rpt` exists and currently reports expected scaffold violations, mostly unconnected sheet pins and labels.

## Required Next Steps

- Place exact KiCad symbols for ESP32, ADS1015/ADS1115, MCP23017, H-bridge driver, bridge rectifiers, fuses, switches, connectors, LEDs, resistors, capacitors, TVS diodes, and regulators.
- Replace text placeholders with the exact manufacturer-recommended application circuits.
- Choose whether the track channel sheet remains one reused hierarchical sheet or is expanded into four separate channel sheets before PCB layout.
- Wire parent sheet pins to the intended channel-specific nets.
- Assign footprints only after exact parts are chosen.
- Run ERC again and resolve every violation before moving to PCB layout.

