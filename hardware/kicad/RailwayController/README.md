# RailwayController KiCad Scaffold

This directory contains a KiCad-compatible schematic scaffold generated from `docs/kicad-schematic-spec.md`.

Open `RailwayController.kicad_pro` in KiCad. The root sheet contains the project hierarchy and channel interfaces. The child sheets contain hierarchical labels and design notes for the power input, logic power, ESP32 control, I2C devices, panel controls, and reusable track-channel block.

This is not yet a finished electrical schematic. It is a KiCad starting point for schematic capture.

## Logic Flow Story

The schematic should be read from the transformer secondaries towards the rails, and from the panel controls towards the ESP32. Mains power belongs only inside the certified transformer assembly or a properly enclosed transformer compartment. The KiCad project begins on the isolated low-voltage side, where the two 12 V secondaries from the 120 VA toroidal transformer arrive as separate inputs. After rectification and smoothing, each secondary is expected to produce an unloaded motor bus of about 18-20 V DC. Secondary A feeds the channel 1 and 2 power bus, while secondary B feeds the channel 3 and 4 power bus.

Each secondary passes through its own fuse, the linked low-voltage main switch, an inrush-limiting or pre-charge element, and a bridge rectifier. The rectifier and bulk capacitor for secondary A create `VM_BUS_A` and `PGND_BUS_A`; the matching parts for secondary B create `VM_BUS_B` and `PGND_BUS_B`. Each bus has its own TVS diode, bleed resistor, and bus-present indication. From there the buses split into per-channel fused branches, so channel 1 and channel 2 are supplied from bus A, and channel 3 and channel 4 are supplied from bus B.

The ESP32, GPIO expanders, and current-sense ADC sit on the logic side of the design. The regulator path creates the 5 V and 3.3 V rails from a validated low-voltage source, and those rails power the processing and input circuitry rather than the track itself. The four centre-biased potentiometers feed protected ADC1 inputs on the ESP32, so physical throttle position is read directly by the processor. The switches, buttons, LEDs, driver sleep controls, and fault inputs are routed through MCP23017 expanders over I2C, while the ADS1015 or ADS1115 reports filtered H-bridge current feedback over the same bus.

The ESP32 decides what each channel is allowed to do. It combines physical throttle requests, web-app commands, channel-enable switches, emergency stop state, driver fault reports, current measurements, and measured bus voltage into one safe channel state. When a channel is permitted to move, the ESP32 sends PWM and direction signals to that channel's H-bridge, and the relevant sleep or enable signal allows the driver to wake. The H-bridge then uses its fused motor-bus branch to switch the two track terminals with the requested polarity and duty cycle. Normal profiles cap the effective rail voltage to about 12 V even when the unloaded bus is 18-20 V; any old-locomotive profile needs a deliberate higher cap with stricter current, thermal, and ramp limits. The track output is therefore the end of the chain, not the beginning: transformer isolation, secondary fusing, switching, rectification, smoothing, transient protection, per-channel protection, driver protection, and firmware authority all sit between mains input and rail voltage.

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
