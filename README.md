# RailwayController

Bi-directional, short-circuit-aware, locally hosted ESP32 PWM controller for a two-rail OO-gauge model railway.

## Project Aims

RailwayController aims to create a self-hosted, fully PWA-compliant, logoed, stylishly branded web app that can run on a local network from an ESP32 chip. The app will control a two-rail OO-gauge railway remotely and physically, supporting variable speed in both forward and reverse for older Tri-ang, Hornby Tri-ang, Mainline, and modern Hornby locomotives.

The project is educational first: it should help children and adults learn about product design, software engineering, electronics, embedded systems, power control, and safe hardware construction while still being genuinely fun to use with model railways.

## Background

This project grew from a children's Hornby set and the practical limits of some official controller products: cost, product quality, adaptability, and limited remote-control options. The goal is to build a more open, hackable, locally hosted controller that can be understood, modified, and improved by its users.

The railway should remain a toy and learning platform, not a black-box appliance. Documentation, code, circuit decisions, and build scripts should therefore be easy to follow while still teaching the real engineering behind them.

## Design Stipulations

- The controller must be self-hosted from an ESP32 and usable on a local network without depending on cloud services.
- The web interface must be installable as a Progressive Web App and meet current PWA expectations for manifest, service worker, icons, offline behaviour where practical, and responsive layout.
- The user interface must be minimal, modern, fast, and branded with project logos and graphics.
- The app must provide rapid control feedback suitable for model railway operation.
- Physical controls and remote controls must share one coherent control model, so local and web input cannot fight each other.
- The system must provide visible channel output power status LEDs.
- The system must include a Wi-Fi setup path suitable for first-time configuration and network changes.
- The hardware design must prioritise safe educational construction, with protection against short circuits, voltage spikes, excessive current, overheating, reverse polarity, and unsafe exposed power.
- Documentation must be accessible to beginners while remaining accurate enough for careful builders.

## Expert And Literature Sources

Project documentation and design notes should cite official or trusted sources wherever they influence a technical decision. Initial reference sources include:

- [MDN Progressive Web Apps](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps) for PWA concepts, service workers, installability, and offline-capable web app behaviour.
- [MDN Web App Manifest](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Manifest) and [web.dev Web App Manifest](https://web.dev/learn/pwa/web-app-manifest) for manifest structure, icons, theme metadata, and app installation expectations.
- [Espressif ESP32 Technical Reference Manual](https://documentation.espressif.com/esp32_technical_reference_manual_en.pdf) for ESP32 peripherals, Wi-Fi, timers, GPIO, PWM/LEDC behaviour, and embedded constraints.
- [Texas Instruments LM317 datasheet](https://www.ti.com/lit/ds/symlink/lm317.pdf) and [Texas Instruments LM137/LM337 datasheet](https://www.ti.com/lit/ds/symlink/lm137.pdf) for adjustable positive and negative regulator operating limits, thermal behaviour, and protection characteristics.
- [NMRA Standards and Recommended Practices](https://www.nmra.org/index-nmra-standards-and-recommended-practices) and [NMRA electrical guidance](https://www.nmra.org/electrical) for model railway electrical conventions, block wiring concepts, and compatibility considerations.
- [NMRA Digital Command Control resources](https://www.nmra.org/digital-command-control-dcc) as a comparison point, even though this project currently targets conventional two-rail DC/PWM control rather than full DCC.
- [jamesjhs/taskit](https://github.com/jamesjhs/taskit) as a practical repository reference for PWA structure, app assets, icons, and installable web app conventions.

Additional references should be recorded in the development log when they are used for design decisions.

## Technical Design Specifications

### Control Model

- Target track type: two-rail OO-gauge DC model railway.
- Target locomotives: older Tri-ang, Hornby Tri-ang, Mainline, and modern Hornby engines.
- Direction modes: forward, reverse, and neutral/stop.
- Speed control: variable PWM output with a defined minimum, maximum, ramp-up, and ramp-down profile.
- Channel model: support for multiple output channels where the hardware build provides them, with each channel exposing speed, direction, enable state, and power/fault status.
- Fail-safe behaviour: default to stopped output on boot, disconnect, watchdog timeout, detected fault, or invalid command.

### Embedded Software

- Platform: ESP32-family microcontroller.
- Runtime priorities: low-latency control updates, predictable PWM timing, small memory footprint, and resilient Wi-Fi handling.
- Network mode: local web server hosted by the ESP32, with Wi-Fi setup for joining or creating a local network.
- API design: concise local endpoints or websocket-style control messages for rapid UI-to-controller interaction.
- State handling: authoritative controller state lives on the ESP32 and is reflected in the PWA.
- Persistence: configuration such as Wi-Fi credentials, channel calibration, and safe speed limits should be stored in non-volatile memory only when deliberately changed.

### PWA And User Interface

- The app must include a valid web app manifest with name, short name, theme colour, display mode, start URL, and appropriate icon sizes.
- A service worker must provide app-shell caching and graceful behaviour if the network connection drops.
- The UI should be responsive for phones, tablets, and desktop browsers on the local network.
- Primary controls should be clear under play conditions: direction, stop, speed, channel selection, and fault/power status.
- Branding should include consistent logo assets, favicons, maskable icons, and splash-friendly colours.
- Design should be minimal and modern, avoiding clutter while keeping safety states obvious.

### Safety And Electrical Behaviour

- Track output must be electrically isolated and appropriately fused or current limited for the chosen transformer and track load.
- Short-circuit detection must cut or limit output quickly and visibly report fault state.
- Voltage spikes from motor loads must be suppressed with appropriate flyback, snubber, TVS, filtering, or equivalent protection once the final driver topology is selected.
- Thermal limits must be considered for linear regulators, H-bridge or driver components, rectifiers, and enclosure ventilation.
- The controller must include an emergency stop path in software and, where practical, a physical stop or power-disconnect control.
- Documentation must clearly distinguish low-voltage model railway wiring from mains wiring. Mains-side transformer wiring should only use safe, enclosed, certified components.

## Hardware Requirements

Planned hardware areas:

- ESP32 WROOM Devkit 1 controller board.
- Step-down 40v AC power transformer suitable for model railway use.
- Bridge rectifier sized for expected current and thermal load.
- Smoothing capacitors sized for the rectified supply and load ripple.
- LM317 and LM337 regulator stages where appropriate for adjustable regulated rails or reference/control sections.
- PWM-controlled motor output stage suitable for bi-directional DC track control.
- Output driver protection for short circuits, inductive spikes, overheating, and reverse polarity.
- Channel output power status LEDs.
- Physical controls for speed, direction, stop, pairing/setup, or maintenance mode as the design evolves.
- Enclosure, strain relief, terminals, wire gauge, heatsinking, and ventilation appropriate to the selected power levels.

Final component values, schematics, PCB layouts, and build instructions must be validated before being presented as build-ready.

## Planned Development Phases

### Phase 0: Repository Foundation

- Establish README, licence, source policy, development log, and contribution conventions.
- Record initial goals, design constraints, and reference sources.

### Phase 1: Research And Architecture

- Compare viable output-stage designs for OO-gauge DC/PWM operation.
- Define safe voltage/current limits for supported locomotive classes.
- Choose ESP32 framework and project structure.
- Produce initial block diagram and risk register.

### Phase 2: PWA Prototype

- Build the branded local web interface.
- Add app manifest, icons, service worker, responsive layout, and installability checks.
- Prototype throttle, direction, stop, channel state, Wi-Fi setup, and status LED indicators in software.

### Phase 3: Firmware Prototype

- Implement ESP32-hosted web server and control API.
- Implement PWM output abstraction, direction state, watchdog stop, and fault-state handling.
- Add persistent configuration for calibration and network setup.

### Phase 4: Bench Electronics

- Prototype rectification, smoothing, regulator, and driver stages on the bench.
- Measure voltage, current, ripple, PWM behaviour, heat, and fault response with dummy loads before connecting track or locomotives.
- Document safe test procedures and known limits.

### Phase 5: Integrated Railway Test

- Test with representative old and modern locomotives.
- Tune PWM frequency, duty limits, acceleration curves, and protection thresholds.
- Validate usability from phone, tablet, desktop, and physical controls.

### Phase 6: Build Documentation And Release

- Publish beginner-friendly build guide, diagrams, bill of materials, firmware flashing instructions, and troubleshooting notes.
- Add compliance checklist for PWA behaviour and electrical safety assumptions.
- Tag the first reproducible educational release.

## Development Progress

| Date | Phase | Progress |
| --- | --- | --- |
| 2026-07-29 | Phase 0 | Repository initialised with GPL-3.0 licence and project README describing aims, background, design stipulations, sources, hardware requirements, phases, and development log. |

## Development Log

### 2026-07-29

- Created the initial project documentation.
- Captured the core aim: an ESP32-hosted local PWA for controlling a two-rail OO-gauge railway with variable speed and forward/reverse operation.
- Recorded educational motivation, target locomotive compatibility, PWA expectations, safety principles, hardware direction, and staged development plan.

## Licence

This repository is licensed under the GNU General Public License v3.0. See [LICENSE](LICENSE).
