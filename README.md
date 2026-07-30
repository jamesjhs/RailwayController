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
- [Espressif ESP-IDF ADC documentation](https://docs.espressif.com/projects/esp-idf/en/v4.4/esp32/api-reference/peripherals/adc.html) for ADC1/ADC2 constraints, ADC noise behaviour, bypass capacitors, and multisampling.
- [Texas Instruments DRV8876 datasheet](https://www.ti.com/lit/ds/symlink/drv8876.pdf) for a protected brushed-DC H-bridge with integrated current sensing, current regulation, and fault reporting.
- [Texas Instruments DRV8251A product and datasheet](https://www.ti.com/product/DRV8251A) for a higher-voltage 50 V, 4.1 A H-bridge option with current-sense feedback in the same protected brushed-DC motor-driver class.
- [Littelfuse TVS diode application guidance](https://www.littelfuse.com/assetdocs/tvs-diode-overview-application-note?assetguid=26685cec-30be-4b68-b9f2-6956384c9129) for suppressing transients from inductive load switching.
- [Littelfuse PolySwitch resettable PPTC devices](https://www.littelfuse.com/products/fuses-overcurrent-protection/polyswitch-resettable-pptc-devices) for resettable over-current protection selection.
- [Vishay aluminium capacitor power-supply guidance](https://www.vishay.com/docs/49663/49663_pl0359.pdf) for ripple-current and smoothing-capacitor design considerations.
- [Jack Ganssle's Guide to Debouncing](https://www.ganssle.com/debouncing.htm) and [hardware debounce notes](https://www.ganssle.com/debouncing-pt2.htm) for measured switch-bounce behaviour and practical debounce methods.
- [BS EN IEC 61558-1 overview](https://www.thenbs.com/publicationindex/documents/details?DocId=326902&Pub=BSI) and [BS EN IEC 61558-2-6 preview](https://webstore.ansi.org/preview-pages/BSI/preview_30158174.pdf) for safety-isolating transformer requirements.
- [NMRA Standards and Recommended Practices](https://www.nmra.org/index-nmra-standards-and-recommended-practices) and [NMRA electrical guidance](https://www.nmra.org/electrical) for model railway electrical conventions, block wiring concepts, and compatibility considerations.
- [NMRA Digital Command Control resources](https://www.nmra.org/digital-command-control-dcc) as a comparison point, even though this project currently targets conventional two-rail DC/PWM control rather than full DCC.
- [MERG Electronics for Model Railways: Motors and DC Controllers](https://www.merg.org.uk/download/chapter/2) for model railway motor-control background and PWM heat considerations.
- [Timpdon Electronics Technical Note 22: Coreless Motors](https://www.timpdon.co.uk/timpdon/telec/pdf/tn22.pdf) for model-railway-specific PWM cautions around coreless motors.
- [Hornby analogue control category](https://uk.hornby.com/catalogue/track-and-power/analogue-controllers) for the project compatibility target of traditional 12 V DC analogue model railway operation.
- [jamesjhs/taskit](https://github.com/jamesjhs/taskit) as a practical repository reference for PWA structure, app assets, icons, and installable web app conventions.

Additional references should be recorded in the development log when they are used for design decisions.

## Technical Design Specifications

### Control Model

- Target track type: two-rail OO-gauge DC model railway.
- Target locomotives: older Tri-ang, Hornby Tri-ang, Mainline, and modern Hornby engines.
- Standard play case: support four independent channels, with one old or unknown locomotive per channel by default, or up to two measured low-current modern locomotives per channel where testing proves the combined load remains within the channel limit.
- Direction modes: forward, reverse, and neutral/stop.
- Speed control: variable PWM output with a defined minimum, maximum, ramp-up, and ramp-down profile.
- Default PWM profile: on initial power-up, every channel must start with a conservative older-locomotive profile intended for fairly old OO-gauge motors and broad compatibility, until a user deliberately selects a different per-channel profile.
- Locomotive profiles: the PWA must allow each channel to select an engine age/type profile that controls PWM frequency, duty cap, current limit, start voltage/duty, acceleration, deceleration, and braking/coast behaviour.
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
- Each channel should expose a compact locomotive profile selector, with defaults such as `Fairly Old OO Motor`, `Older Open-Frame`, `Modern Can Motor`, `Coreless/Sensitive`, and `Custom`.
- Each channel should expose an acceleration profile control for realistic movement, including adjustable start ramp, stop ramp, and optional shunting/express response modes.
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
- Step-down 12 V AC power transformer suitable for model railway use.
- Bridge rectifier sized for expected current and thermal load.
- Smoothing capacitors sized for the rectified supply and load ripple.
- Efficient 5 V buck regulation for the ESP32 logic rail, with any auxiliary adjustable regulators treated as optional DNP experiment circuits only when a real need is proven.
- PWM-controlled motor output stage suitable for bi-directional DC track control.
- Output driver protection for short circuits, inductive spikes, overheating, and reverse polarity.
- Channel output power status LEDs.
- Physical controls for speed, direction, stop, pairing/setup, or maintenance mode as the design evolves.
- Enclosure, strain relief, terminals, wire gauge, heatsinking, and ventilation appropriate to the selected power levels.

Final component values, schematics, PCB layouts, and build instructions must be validated before being presented as build-ready.

Detailed hardware planning documents:

- [Four-channel centre-biased controller BOM](docs/components-list.md)
- [Four-channel centre-biased circuit diagram](docs/circuit-diagram.md)
- [KiCad-ready schematic specification](docs/kicad-schematic-spec.md)
- [KiCad schematic scaffold](hardware/kicad/RailwayController/README.md)

## Proposed Circuit Design

This is the initial safe educational circuit direction. It is a low-voltage design concept to be validated by calculation, simulation, bench testing with dummy loads, and then controlled railway testing. It is not yet a certified product design.

### Safety Boundary

- Use only a certified, enclosed, safety-isolating AC wall transformer or plug-top transformer for the railway supply. The project PCB must receive low-voltage AC only; no mains wiring should appear on the educational controller PCB.
- Recommended starting supply: 12 V AC secondary, current-limited by transformer rating, with an accessible low-voltage connector. Higher secondaries must not be used until the rectified bus voltage, PWM duty cap, heat, and motor compatibility have been validated.
- Add a primary-side fuse only if it is part of a certified transformer assembly. On the controller PCB, add a secondary-side fuse or resettable PPTC sized below the transformer and motor-driver limits.
- Keep logic ground and track power ground joined at one deliberate star point after rectification, unless a later isolated-control design is selected.
- Use an enclosure, strain relief, covered terminals, labelled polarity, heatsinks where required, and ventilation slots around hot components.

### Power Path

```text
Certified 120 VA, 2 x 12 V low-voltage AC transformer
        |
        +---- 12 V secondary A -> fuse/switch -> bridge -> bus A -> channels 1 and 2
        |
        +---- 12 V secondary B -> fuse/switch -> bridge -> bus B -> channels 3 and 4
                                      |
                                      v
                         Bulk smoothing capacitor bank per bus
        |
        +---- TVS diode across each DC bus
        |
        +---- Per-channel fuse/PPTC to protected H-bridge driver
        |
        +---- Buck or LDO 5 V / 3.3 V logic rail for ESP32
```

Recommended initial values:

- `FAC1`/`FAC2`: one secondary fuse per 12 V winding, selected below the winding, switch, bridge, and wiring limits.
- `FCH1`-`FCH4`: one per-channel fuse or resettable PPTC, selected around the channel current limit after measuring worst-case locomotive stall current.
- `BR1`/`BR2`: one 10 A or larger bridge rectifier per two-channel bus, with generous voltage margin and heatsinking or copper area suitable for the measured load.
- `CbulkA`/`CbulkB`: 4,700 uF to 10,000 uF electrolytic capacitor bank per two-channel bus, at least 50 V rating, low ESR preferred, ripple-current rating checked against load current and rectifier frequency.
- `Cceramic`: 100 nF ceramic capacitor close to the bridge/DC bus and close to each IC supply pin.
- `TVS1`/`TVS2`: bidirectional or unidirectional TVS across each rectified motor DC bus, selected so normal peak bus voltage does not conduct but motor transients are clamped below driver limits.
- `Drev`: series Schottky diode or ideal-diode reverse-protection stage on auxiliary rails where accidental polarity reversal is possible.

The rectified DC bus from 12 V AC can approach about 16 V to 18 V with light load after diode drops and transformer regulation, so all bus-connected parts should be rated comfortably above that. A 35 V capacitor is the minimum practical starting point; 50 V gives better margin. Firmware must also set a maximum duty cycle so the effective track output is capped for 12 V analogue operation:

```text
max_pwm_duty = 12.0 / measured_dc_bus_voltage
```

For example, an 18 V measured DC bus should start with a maximum duty of about 67 percent before per-locomotive calibration lowers it further if needed.

### Logic Flow Story

Mains power enters only the certified transformer assembly or the properly enclosed transformer compartment. It is not a signal used by the controller and it is not routed through the educational PCB. The transformer is the safety boundary: it turns the hazardous mains supply into two isolated 12 V AC secondaries. Secondary A belongs to the first half of the controller and secondary B belongs to the second half, so channels 1 and 2 share one low-voltage source while channels 3 and 4 share the other.

Each secondary first passes through its own low-voltage fuse and the linked main power switch. The fuse is there to protect the transformer winding, switch, bridge rectifier, and wiring if that half of the controller develops a fault. The switch gives the user one physical action that removes low-voltage track power from both halves of the controller. After the switch, each secondary passes through its own inrush-limiting or pre-charge path before reaching its bridge rectifier. The bridge rectifier converts the 12 V AC waveform into a pulsing DC supply, and the matching bulk capacitor bank smooths that pulsing supply into a motor bus. This creates `VM_BUS_A` for channels 1 and 2, and `VM_BUS_B` for channels 3 and 4.

Each motor bus has its own local protection and housekeeping parts. The TVS diode sits across the bus waiting for voltage spikes from motor wiring and inductive load changes, clamping them before they exceed the motor-driver limits. The bleed resistor slowly discharges the smoothing capacitor after power is removed so the bus does not stay charged unexpectedly. The bus-present LED gives a direct visual clue that a motor bus is energised. From each bus, power does not go straight to the rails. It first passes through a per-channel fuse or resettable protector, then into that channel's protected H-bridge motor driver.

The logic supply is derived from a validated motor bus or from a separate low-voltage logic supply through the 5 V regulator path, then down to the 3.3 V logic rail used by the ESP32, ADC, and GPIO expanders. The ESP32 is the decision-maker, but it does not directly carry track current. It reads the four centre-biased throttle potentiometers on ADC1 pins, because ADC1 remains usable while Wi-Fi is active. Each potentiometer is a quiet low-voltage divider: one end is 3.3 V, the other is logic ground, and the wiper voltage tells the ESP32 whether that physical control is asking for reverse, stop, or forward.

Panel switches and buttons take a different route. They are debounced in hardware with resistors and capacitors, then read through the MCP23017 GPIO expanders over I2C. The expanders also handle status LEDs and driver sleep/fault lines so the ESP32 does not run out of safe pins or put important controls on boot-strapping pins. The external ADS1015 or ADS1115 current-sense ADC also talks to the ESP32 over I2C. It watches the filtered current feedback from the H-bridge drivers and gives the firmware a measured view of what each motor channel is drawing.

When the user turns a knob, presses a switch, uses the web app, or when a fault signal changes, the ESP32 combines those inputs into one channel state. Safety states have priority over convenience: emergency stop, disabled channel switch, driver fault, over-current, brownout, watchdog timeout, or invalid command all force the affected output, or all outputs where appropriate, towards stop. If a channel is allowed to run, the ESP32 generates PWM using its LEDC peripheral and sends the appropriate command signals to that channel's H-bridge inputs. The GPIO expander holds or releases the driver's `nSLEEP` line as part of the same authority chain.

The H-bridge is the component that finally turns logic intent into track power. It takes energy from its fused `VM_CHx` branch, listens to the ESP32's PWM and direction commands, and switches its output transistors so `OUT1` and `OUT2` drive the two rails with controlled polarity and duty cycle. Reversing the command swaps the effective rail polarity. Reducing the duty cycle lowers the effective track voltage. Stopping the channel disables or brakes the bridge according to the selected firmware mode. The rails therefore only see power after the transformer, secondary fuse, main switch, inrush path, rectifier, capacitor bank, TVS protection, per-channel fuse, H-bridge protection, and firmware safety checks have all played their part.

### Purpose, Ratings, And Signal Flow Of Every IC

The IC descriptions below use “upstream” to mean the source of power, commands, or measurements entering the device, and “downstream” to mean the circuits receiving its outputs. Ratings are the minimum design requirements or intended operating ceilings for this controller, not permission to operate a part at its absolute maximum.

**MCU1 — ESP32-WROOM development board:** This is the central controller. It reads the four physical throttles on ADC1-capable GPIO32-GPIO35, communicates with the external ADC and both GPIO expanders over I2C, generates the eight H-bridge PWM/direction signals, runs the safety state machines, and provides Wi-Fi/PWA control. Upstream, it receives regulated `+5V_LOGIC` from REG5V at the DevKit `VIN/5V` input, physical throttle voltages limited to 0-3.3 V, I2C data from ADC1/IOX1/IOX2, and optional serial programming data. Downstream, it supplies 3.3 V logic commands to the four motor-driver carriers, I2C clock/data to ADC1 and the expanders, and firmware status to the web interface. The selected board must expose all documented GPIOs, operate its GPIO exclusively at 3.3 V, accept the chosen regulated 5 V input method, and remain stable while Wi-Fi and all PWM channels operate. No ESP32 pin may receive 5 V. The ESP32 does not carry or switch motor current.

**ADC1 — ADS1115 factory-assembled breakout:** This IC converts the four analogue motor-current feedback signals into digital readings because ESP32 ADC2 cannot be relied upon while Wi-Fi is active. Upstream, it receives `+3V3`, `GND_LOGIC`, the `I2C_SDA`/`I2C_SCL` bus from MCU1, and one filtered current-sense voltage from each DRV8874 carrier on A0-A3. Downstream, it returns conversion data to MCU1 over I2C and may optionally provide an `ALERT/RDY` signal. The required module must provide four single-ended channels, operate from 3.3 V, accept no analogue input below ground or above its 3.3 V supply, and expose 2.54 mm through-hole connections. Its 860-sample/s ADS1115 maximum is adequate for supervisory current telemetry but is not the primary short-circuit protection; the hardware current regulation in each driver remains responsible for fast limiting. Scale or clamp every carrier current-sense signal so its worst case remains within the ADC input range.

**IOX1 — MCP23017-E/SP driver-control and channel-status expander:** This 28-pin SPDIP expands the ESP32's I/O for the four motor-driver enable/sleep commands, four driver fault inputs, and eight channel enabled/fault indicators. Upstream, it receives `+3V3`, `GND_LOGIC`, I2C commands from MCU1, active-low fault signals from U1-U4, and the address strapping that selects `0x20`. Downstream, GPA0-GPA3 command the four carrier `nSLEEP`/enable inputs through series resistors, while GPB0-GPB7 drive channel LEDs directly at modest current or through buffers. Its required ratings are 1.8-5.5 V supply capability operated here at 3.3 V, 16 GPIO, 400 kHz-or-better I2C operation, and input/output levels compatible with 3.3 V logic. External pull-downs at every driver enable input must keep all tracks disabled before IOX1 is configured. LED loads must remain within the MCP23017 per-pin and total-package current limits; use transistor buffers if the selected LED currents exceed that budget.

**IOX2 — MCP23017-E/SP panel-input and general-status expander:** This second, identical 28-pin SPDIP isolates slow front-panel wiring from scarce ESP32 pins and reads the four channel-enable switches, emergency-stop/re-arm input, master enable, Wi-Fi setup button, and spare service input; its other bank drives general status outputs. Upstream, it receives `+3V3`, `GND_LOGIC`, I2C commands from MCU1, debounced active-low panel-switch signals, and address strapping for `0x21`. Downstream, it reports switch states and optional interrupt status to MCU1 and drives Wi-Fi, application, global-fault, or buffered buzzer indicators. It has the same 3.3 V operating and GPIO current requirements as IOX1. Its inputs must never be exposed to motor-bus voltage, and long panel leads must use the documented pull resistors, capacitors, grounding, and optional Schmitt buffering. A software-read emergency stop is not equivalent to removal of motor energy; if a hard stop is required, the same switch must also gate the driver-enable or motor-power path in hardware.

**U1-U4 — DRV8874 ICs factory-mounted on four Pololu 4035 carriers:** Each carrier is the power interface for one track. It converts the ESP32's low-energy PWM/direction command into reversible, pulse-width-controlled current through one locomotive circuit, while providing active current regulation, analogue current feedback, sleep control, and a fault indication. Upstream, each carrier receives its fused `VM_CHx` supply from the appropriate rectified bus, a short heavy ground return to that bus star point, `IN1`/`IN2` commands from MCU1, and `nSLEEP` from IOX1. Downstream, `OUT1` and `OUT2` feed only the corresponding track terminal, the current-sense output feeds one filtered ADC1 channel, and the open-drain fault output feeds IOX1 with a 3.3 V pull-up. The carrier accepts 4.5-37 V, which covers the expected 16-21 V rectified bus, and its logic accepts 1.8-5.5 V. For this design, set active regulation to a measured 2.5 A short-duration stall/fault ceiling, retain a 1.5 A initial operational threshold, and treat approximately 2.1 A as the uncooled carrier's maximum continuous capability before enclosure derating. The 2.5 A setting is not a continuous-output rating. Motor current must travel through supported heavy wiring, fuses, and suitable terminals rather than veroboard strips or ordinary signal headers.

**REG5V — factory-assembled buck-regulator IC module:** This switching regulator separates the sensitive logic supply from the varying motor bus and efficiently produces the 5 V rail used by the ESP32 DevKit and any explicitly documented 5 V loads. Upstream, it receives one protected rectified VM bus after the relevant fuse and transient protection; that input is expected to be approximately 16-21 V in normal service and can contain motor transients. Downstream, its regulated 5 V output feeds MCU1 `VIN/5V` and any approved light logic load, after which the DevKit generates 3.3 V for the ESP32, ADS1115, MCP23017 devices, and logic pull-ups. The module must accept at least 30 V input, with 36 V or more preferred for margin, provide a regulated 5 V output at no less than 1 A continuous, tolerate the enclosure temperature, and expose through-hole pads or wired terminals. It must include or be accompanied by the manufacturer's required input/output capacitors and must not backfeed USB or another 5 V source. Motor drivers and track outputs must never be powered from REG5V.

### Motor Output Stage

Use a protected brushed-DC H-bridge driver per track channel. `DRV8876` remains a useful design part because the TI datasheet specifies an integrated N-channel H-bridge, current sensing, current regulation, `IPROPI` current feedback, and `nFAULT` reporting. `DRV8251A` or another validated 50 V, 4 A class protected H-bridge may be evaluated as an alternate. The standard build is deliberately limited to `2.5 A` maximum per channel.

```text
ESP32 GPIO PWM_A ----> H-bridge IN1
ESP32 GPIO DIR/PWM_B -> H-bridge IN2
ESP32 GPIO ENABLE ---> H-bridge nSLEEP or enable control
H-bridge nFAULT -----> ESP32 fault input with pull-up
H-bridge current ----> ESP32 ADC input through RC filter, where supported
H-bridge OUT1/OUT2 --> Track channel through output fuse/PTC and terminal block
```

Design rules:

- Use the ESP32 LEDC PWM peripheral for throttle output.
- Clamp the maximum PWM duty cycle from measured bus voltage so the effective track voltage remains within the intended 12 V analogue range.
- On initial power-up, load the conservative `Fairly Old OO Motor` PWM profile for every channel. This should favour broad compatibility, low heat risk, gentle acceleration, modest starting duty, and a capped effective track voltage over maximum smoothness.
- Provide per-channel PWM profiles selectable from the PWA. Start with PWM above the audible range where motor behaviour allows, then test older motors for heat, smooth low-speed running, and noise. If older open-frame motors behave poorly, document lower-frequency alternatives and their trade-offs.
- Store selected locomotive profiles per channel only after deliberate user action. A factory reset or unknown configuration must return to the conservative older-locomotive default.
- Direction changes must pass through stop: ramp PWM to zero, wait for motor decay, switch H-bridge direction, then ramp up again.
- Current limit must be set below the transformer, driver, PCB trace, connector, and wiring limits.
- `nFAULT` must immediately force software stop and light the affected channel fault indicator.
- `IPROPI` current feedback should be sampled by the ESP32 ADC for telemetry and early fault detection, but hardware current limiting must not depend on firmware.
- Add an output terminal block per channel and keep track wiring physically separated from logic wiring.

### Four-Locomotive Peak Sizing

The design target is four older loaded OO-gauge locomotives starting at the same time, either one per channel or all enabled within the same operating moment. Published manufacturer material confirms the project should remain compatible with traditional 12 V DC analogue operation, but exact stall current depends heavily on motor age, magnet condition, lubrication, gearing, wheel slip, load, and track condition. Until measured data exists for the actual locomotives, use this conservative sizing model:

| Quantity | Assumption | Calculation |
| --- | --- | --- |
| Expected older loaded locomotive startup/stall current | 2.0 A per locomotive | Conservative design allowance for older motors and heavy load. |
| Simultaneous locomotives | 4 | Four channels or four engines starting together. |
| Controlled peak output current | 8.0 A | `2.0 A * 4` |
| Per-channel electrical design limit | 2.5 A | 25 percent above the expected 2.0 A locomotive peak, then electronically limited. |
| Whole-layout design assumption | Four channels may be active at once | Each output remains independently limited to its own 2.5 A ceiling. |
| Shared-path design rule | Avoid unprotected shared motor-current paths | One off-the-shelf 2 x 12 V transformer is acceptable when each secondary feeds only two channels and every output has its own fuse/current limit, driver, wiring, and terminal block. |

Circuit implications:

- Use one certified off-the-shelf `120 VA, 2 x 12 V AC` toroidal transformer as the standard build supply. Use the secondaries independently: secondary A feeds channels 1-2, and secondary B feeds channels 3-4.
- Use one bridge rectifier per secondary/two-channel bus, typically `10 A` or larger, with heatsinking or PCB copper sized from measured temperature rise.
- Use two protected DC buses, with per-channel fused branches, connectors, terminal blocks, and PCB copper sized above the protected channel limit.
- Use one protected H-bridge per channel, each rated above the configured `2.5 A` channel current limit and validated thermally with the chosen PCB/heatsink arrangement. A 40 V driver is acceptable only when the TVS clamp, layout, and measured transients preserve the voltage margin.
- Use one per-channel fuse or PPTC with a hold current above normal running current and a trip/current-limit behaviour below the channel wiring and driver limit. Do not rely on the shared transformer fuse to protect a single derailed locomotive.
- Start with one smoothing bank per two-channel bus, around `4,700 uF` to `10,000 uF` at `50 V` per bus, with ripple-current rating checked against the rectified load. Add local ceramic and low-ESR capacitors at each H-bridge as required by the driver datasheet.
- Add a low-voltage DC-bus inrush-control method, such as an NTC limiter or pre-charge path, because smoothing capacitors can create high plug-in current even though the transformer output is isolated.

Worst-case rectified bus estimate:

```text
nominal_secondary = 12 V AC RMS
no_load_transformer_rise = 20 percent
mains_high_tolerance = 10 percent
worst_secondary = 12.0 * 1.20 * 1.10 = 15.84 V AC RMS
worst_bus_peak = 15.84 * sqrt(2) - 1.4 = about 21.0 V DC
voltage_design_margin = 21.0 * 1.5 = 31.5 V
```

The four-channel build therefore uses `50 V` rated capacitors, `50 V` class motor drivers where practical, `50 V` or higher rated low-voltage wiring/connectors, and a TVS selected so it does not conduct at the worst normal bus voltage but clamps transients below the motor-driver absolute maximum rating. A `40 V` driver can be used only after the TVS clamp, layout, and measured transient behaviour prove enough margin.

The firmware duty cap remains mandatory:

```text
max_pwm_duty = 12.0 / measured_dc_bus_voltage
```

At the calculated worst normal bus of about `21.0 V`, the starting maximum duty is about `57 percent`. This protects motors from seeing a sustained effective voltage above the traditional 12 V DC target while still allowing the supply to provide short startup torque within the configured channel current limit.

### Realistic Standard Build Envelope

The project will not include any output mode beyond the standard channel limit. Higher load levels increase short-circuit energy, overheating risk, switchgear requirements, wiring size, transformer cost, and enclosure complexity beyond the intended educational build.

Recommended standard build:

| Item | Recommended standard value | Reason |
| --- | --- | --- |
| Channels | 4 independent channels | Gives children multiple simultaneous trains without piling several motors onto one output. |
| Default old-locomotive allowance | 1 older/high-draw locomotive per channel | Stays inside standard 2.5 A/channel parts and wiring. |
| Optional multi-loco allowance | Up to 2 low-current modern locomotives per channel after measurement | Allows occasional paired running without designing for unsafe worst-case stacks. |
| Absolute policy limit | Do not run more than 2 locomotives on one channel | Keeps channel current within the standard safety and cost envelope. |
| Per-channel current limit | 2.5 A maximum hardware/electronic limit | Matches standard protected H-bridge and small isolated supply design. |
| Initial default limit | 1.5 A until real locomotive measurements are made | Safer first-build setting for unknown old motors. |
| Transformer strategy | One off-the-shelf 120 VA, 2 x 12 V AC toroidal transformer, with one secondary per two channels | Keeps the build aligned with readily available, lower-cost parts while splitting the four outputs across two naturally limited buses. |
| Driver strategy | DRV8876/DRV8251A class protected H-bridge, with thermal validation | Fits the standard-current design and keeps parts ordinary. |

Practical operating rule:

- One old or unknown locomotive per channel is always the normal rule.
- Two locomotives on one channel are allowed only when both have been measured and their combined startup/stall behaviour remains below the configured channel limit with margin.
- If children want more simultaneous moving trains, assign them to separate channels rather than stacking them on one output.
- The PWA should show a warning when a channel is marked as running multiple locomotives, because all locomotives on that channel will start, stop, reverse, and fault together.
- Firmware, the PWA, the circuit diagram, and the bill of materials should enforce the same standard channel limit.

### Logic Regulator Use

The standard centre-biased digital controller does not require LM317 or LM337 regulators. The default build uses an efficient buck regulator for the ESP32 logic supply, feeding either the DevKit `VIN/5V` input or a validated direct `3V3` path.

LM317/LM337 circuits may still be useful as later educational experiments or for a proven auxiliary rail, but they should be marked `DNP`, omitted from the default procurement list, and populated only after their datasheet resistor networks, capacitors, protection diodes, dropout margin, and heatsinking have been calculated for a specific requirement. Do not feed ESP32 GPIO or ADC pins with negative voltage.

### Control And Status I/O

- `STOP`: physical normally-open emergency stop button to an ESP32 input, with firmware configured so activation disables all channel outputs. Stop activation should be acted on immediately; release/re-arm should be debounced and require deliberate acknowledgement.
- `ENABLE`: optional physical guarded master switch to enable track output after boot.
- `CH_ENABLE`: four maintained per-channel on/off switches. Each switch input should use a fail-safe pull-up or pull-down arrangement, an RC debounce network such as 10 kOhm and 100 nF, and firmware debounce requiring a stable state for about 25 ms to 50 ms. A channel switch in the off position is a safety gate and forces that channel to stop regardless of PWA or throttle demand.
- `THROTTLE`: four 10 kOhm linear centre-detent potentiometers into ESP32 ADC1 pins through 1 kOhm series resistors and 100 nF capacitors to ground for input protection and low-pass noise filtering.
- `DIR`: derived from each throttle's centre-biased position: anti-clockwise reverse, centre stop, clockwise forward.
- `LED_POWER`: one hardwired logic-power LED, preferably from the regulated 5 V or 3.3 V logic rail through a calculated resistor so it shows that controller electronics are powered without consuming a GPIO pin.
- `LED_CHANNEL_ON`: one LED per channel, driven through the GPIO expander and a resistor to show debounced channel-enable state. This uses the existing channel LED allocation; no extra controller IC is required.
- `LED_FAULT`: one red LED per channel, driven from the driver `nFAULT` state or ESP32 fault latch.
- `LED_WIFI`: one GPIO-expander-driven LED for Wi-Fi ready/setup/connected state.
- `SWSETUP`: one debounced Wi-Fi setup pushbutton through the GPIO expander.

These indicators fit within the two planned MCP23017 GPIO expanders. No additional core component is required beyond LEDs, resistors, the existing setup pushbutton, and the existing debounce passives.

### Physical Power Switch And Surge Control

The main physical power switch should be placed in the isolated low-voltage supply path, not on a project PCB mains path. For the beginner-friendly build, use a certified external/enclosed transformer and switch its isolated 12 V AC secondary before rectification:

```text
certified isolated 12 V AC transformer secondary
        |
        v
low-voltage input fuse, close to connector/entry
        |
        v
DPST low-voltage power switch, rated above transformer current and inrush
        |
        v
NTC inrush limiter or pre-charge path
        |
        v
bridge rectifier
        |
        v
bulk capacitors + TVS clamp + bleed resistor
        |
        v
motor VM bus and logic regulators
```

Design notes:

- Prefer switching the isolated AC secondary before the bridge rectifier rather than switching the DC bus. DC switching is harder on contacts because arcs do not naturally extinguish at an AC zero crossing.
- Use a double-pole switch to break both isolated secondary conductors. This is clearer for builders and avoids leaving one side of the isolated secondary connected inside the controller when off.
- Put the low-voltage fuse as close as practical to the incoming supply connector so downstream wiring, switch wiring, and PCB traces are protected.
- Keep the existing NTC inrush limiter or pre-charge path after the switch and before the rectifier/capacitor bank. Large smoothing capacitors can draw a very high charging surge at switch-on.
- Keep the TVS diode across the rectified VM bus, close to the driver/bulk capacitor area, so motor and wiring transients are clamped below component limits.
- Keep the bleed resistor across the DC bus so the bulk capacitors discharge after switch-off.
- If bench testing shows switch-contact arcing or electrical noise at turn-off, add a suitably rated RC snubber or bidirectional low-voltage TVS/MOV across the switched isolated AC input, selected from manufacturer guidance for the actual transformer and load. Do not improvise mains-rated suppression parts on the primary side in the educational build.

### Physical And PWA Control Arbitration

The ESP32 must be the single authority for channel state. Physical controls and PWA controls submit requests; they do not directly drive the track output.

Per channel, firmware should keep:

- `active_source`: `physical` or `pwa`.
- `last_command_time`: the time of the last meaningful PWA or physical throttle command.
- `physical_baseline`: the filtered potentiometer value captured when PWA control last took authority.
- `commanded_speed`, `commanded_direction`, `channel_enabled`, and `fault_latched`.

Control rule:

- The most recently used meaningful control method wins and keeps driving the locomotive.
- A PWA speed/direction change takes authority immediately and updates `active_source` to `pwa`.
- After PWA control is active, ordinary potentiometer jitter must not retake control. The physical throttle only becomes authoritative again when its filtered value moves deliberately beyond the captured baseline by a configured takeover threshold, such as at least 3 percent of ADC range for several consecutive samples.
- When physical control is active, the filtered potentiometer value continues to define speed and direction, with a calibrated centre stop deadband.
- Per-channel on/off switches are debounced safety gates, not speed sources. Switching a channel off forces stop. Switching it back on restores the latest non-switch speed command only after debounce, fault checks, and ramping rules.
- The emergency stop, detected faults, brownout, watchdog failure, and invalid output state always override both physical and PWA commands.

Potentiometer handling:

- Sample ADC1 only, because ESP32 ADC2 conflicts with Wi-Fi use.
- Use analogue RC filtering at the pin, short signal wiring, a solid ground reference, and separation from motor wiring.
- Apply firmware oversampling or median filtering followed by light smoothing.
- Use a centre deadband for stop and a separate takeover threshold for source arbitration. The takeover threshold should be wider than ADC noise and mechanical wiper noise so a software-selected speed is not immediately overruled by a nearby physical knob position.
- Store per-channel centre calibration and end-stop calibration in non-volatile memory only after deliberate calibration.

### Pre-Commit Design Review Lessons

Builds of this nature commonly fail at the boundary between clean software intent and messy electrical reality. The following lessons are incorporated before schematic commitment:

- ESP32 analogue readings should be treated as noisy control signals, not precise truth. Use ADC1 pins only for the four throttles, keep the RC filter at each ADC pin, oversample, smooth, and use separate stop and takeover thresholds.
- Long front-panel wiring can pick up PWM motor noise. Keep potentiometer and switch wiring short where practical, pair each signal with ground, avoid running it beside track or transformer wiring, and reserve the option to add ferrites, shielded cable, or Schmitt-trigger input buffers if bench tests show false movement or switch chatter.
- Switches should be debounced in hardware and software. The RC network reduces contact chatter and wiring noise; firmware still requires a stable state for about 25 ms to 50 ms before accepting non-emergency switch changes.
- Emergency stop should be asymmetric: activation is immediate, while release/re-arm is debounced and deliberate.
- Per-channel enable switches are safety gates. OFF must force the channel stopped. ON may restore the last PWA or physical throttle command to honour the last-input-wins rule, but only through the normal ramp-up path and only after fault, brownout, and watchdog checks pass.
- If surprise motion during child use becomes a concern, add a configuration option for `zero_to_reenable`, requiring the latest controlling throttle source to command stop before a switched-off channel can move again.
- The H-bridge `nSLEEP` lines should have hardware pull-downs so every output is disabled during ESP32 reset, boot, firmware upload, I2C expander reset, or brownout.
- Fault handling must not depend only on the web app. Driver `nFAULT`, current regulation, per-channel fusing/PPTC protection, and firmware latching all remain separate layers.
- PWM frequency should be a per-locomotive profile rather than a single assumption. Older open-frame motors, modern can motors, and any coreless motors may have different heat, noise, and low-speed behaviour.
- The initial boot profile should be conservative and old-engine-friendly. Users can tune profiles later, but first power-up must not assume a modern low-current motor or a perfectly clean mechanism.
- The first bench prototype should expose telemetry for raw ADC, filtered ADC, active source, takeover events, switch debounce state, duty command, current sense, `nFAULT`, and bus voltage so real behaviour can be measured before PCB layout.

### PWM And Acceleration Profiles

Each channel should use a profile object rather than hard-coded PWM behaviour. The selected profile is part of the authoritative ESP32 state and is shown in the PWA.

Initial profile set:

| Profile | Intended use | Behaviour |
| --- | --- | --- |
| `Fairly Old OO Motor` | Default at first power-up and after factory reset | Conservative compatibility profile for older but serviceable Hornby/Tri-ang/Mainline-style motors. Gentle ramping, cautious duty cap, moderate PWM frequency, and low initial current limit until measured. |
| `Older Open-Frame` | Older Tri-ang/Hornby open-frame motors after testing | Allows tuning for motors that may prefer a different PWM frequency or starting duty for smooth low-speed running. Requires thermal observation. |
| `Modern Can Motor` | Modern Hornby and similar conventional can motors | Allows smoother high-frequency PWM where bench and railway testing show low heat and good running. |
| `Coreless/Sensitive` | Any locomotive suspected of using a coreless motor | Uses high-frequency PWM, conservative current limit, low duty cap, and clear warnings until the exact motor is confirmed safe. |
| `Custom` | Measured individual locomotives | User-defined frequency, duty cap, current limit, start duty, acceleration curve, and stop curve within firmware-enforced safe bounds. |

Recommended profile fields:

- `pwm_frequency_hz`
- `max_effective_track_voltage`
- `max_duty_percent`
- `start_duty_percent`
- `minimum_moving_duty_percent`
- `current_limit_amps`
- `acceleration_ms_0_to_100`
- `deceleration_ms_100_to_0`
- `direction_change_settle_ms`
- `brake_or_coast`
- `zero_to_reenable`

Acceleration behaviour:

- All requested speed changes should pass through a ramp generator rather than directly changing PWM duty.
- The PWA should offer simple named ramp styles, such as `Shunting`, `Normal`, and `Express`, plus an advanced custom editor.
- The ramp must still obey current limits, fault state, channel enable, emergency stop, bus-voltage duty cap, and direction-change rules.
- Emergency stop and fault stop bypass decorative realism and force output off immediately.

### Initial Four-Channel Core Bill Of Materials

| Ref | Part | Starting specification | Reason |
| --- | --- | --- | --- |
| T1 | Certified low-voltage transformer | One 120 VA, 2 x 12 V AC safety-isolating toroidal transformer; use one secondary for channels 1-2 and the other for channels 3-4 | Keeps mains outside the project and uses an ordinary off-the-shelf part. Per-channel protection bounds fault energy at each output. |
| SWMAIN | Main low-voltage power switch | 4-pole low-voltage AC switch, or two linked DPST switch sections, rated above secondary current and inrush | Provides physical power isolation on the isolated low-voltage side without switching mains in the educational PCB. |
| F1 | Fuse or PPTC | Per-channel protection selected around the 2.5 A channel limit, plus transformer-side input protection | Limits fault energy from transformer, wiring, and derailments/stalls. |
| BR1-BR2 | Bridge rectifiers | One bridge per 12 V secondary/two-channel bus, typically 10 A or larger with thermal validation | Rectifies each transformer secondary with thermal and startup-current margin. |
| C1-C2 | Electrolytic smoothing capacitors | One capacitor bank per two-channel bus, starting around 4,700 uF to 10,000 uF, 50 V, ripple-current rated, plus local driver capacitors | Reduces rectified bus ripple before PWM driver and gives voltage headroom above worst no-load bus. |
| C2-C5 | Ceramic bypass capacitors | 100 nF near IC supply pins | Controls local high-frequency noise. |
| TVS1 | TVS diode | Standoff above maximum normal bus, clamp below driver abs max | Suppresses inductive and wiring transients. |
| U1 | H-bridge motor driver | TI DRV8876 or DRV8251A class, configured for up to 2.5 A/channel and thermally validated | Provides PWM motor drive, current regulation, current feedback, and fault reporting within the standard build envelope. |
| U2 | Logic regulator | Efficient 5 V buck plus 3.3 V ESP32 regulator, or validated dev-board input regulator | Avoids overheating the ESP32 supply path. |
| U3/U4 | Optional auxiliary regulators | DNP LM317/LM337 or other regulators only if a later tested auxiliary function requires them | Not part of the default build or procurement list. |
| R/C network | Sense/filter parts | Datasheet-calculated values | Sets current limit and filters current feedback. |
| SW1 | Emergency stop | Latching or prominent momentary input | Provides immediate user stop path. |
| J1/J2 | Screw terminals | Rated above channel current | Safe transformer and track connections. |
| LEDs | Status indicators | Power, Wi-Fi, channel active, channel fault | Makes power and fault states visible. |


### Validation Checklist

- Confirm transformer secondary no-load and full-load voltage.
- Confirm rectified DC bus voltage stays below capacitor, TVS, and motor-driver limits.
- Measure each locomotive's free-running, loaded-running, start, and stall current before raising the per-channel current limit above 1 A.
- Calculate regulator dissipation: `(Vin - Vout) * Iload`, then verify heatsink temperature during continuous operation.
- Set current limit using the motor-driver datasheet equations and verify with a dummy load before connecting locomotives.
- Test short-circuit response at the track terminals with current-limited bench equipment first.
- Test old and modern locomotive stall current individually before setting production current limits.
- Verify ESP32 brownout behaviour: outputs must remain off during boot, reset, Wi-Fi reconnect, firmware crash, and low-voltage recovery.
- Check PCB trace widths, connector ratings, fuse ratings, wire gauge, and enclosure temperature at sustained load.



## Planned Development Phases

### Phase 0: Repository Foundation

Goal: establish the repository as a serious educational engineering project with a clear safety boundary, traceable design intent, and enough written context that later hardware and firmware work is not guesswork.

Work:

- Establish README, licence, source policy, development log, and contribution conventions.
- Record the educational origin of the project, the intended users, and the target model railway use case.
- Define the first design stipulations for local hosting, PWA compliance, ESP32 use, physical controls, and visible fault/status feedback.
- Capture official and reliable reference sources for PWA design, ESP32 behaviour, regulator use, protected H-bridges, transient suppression, model railway electrical practice, and transformer safety.
- Capture practical lessons from similar embedded motor-controller builds: ADC noise, switch bounce, motor EMI, PWM motor heating, boot-state output hazards, and surprise re-enable behaviour.
- Create initial hardware planning notes without presenting untested values as build-ready instructions.

Exit criteria:

- The README explains what the project is, why it exists, and what must remain true as it grows.
- The project has a licence and a documented development log.
- Safety-critical assumptions are written down and clearly marked as requiring validation.
- Detailed hardware planning documents are linked from the README.

### Phase 1: Research And Architecture

Goal: turn the concept into a defensible architecture before committing to firmware, PCB layout, or a public build guide.

Work:

- Compare viable output-stage designs for OO-gauge DC/PWM operation, including integrated protected H-bridges, discrete MOSFET H-bridges, relay-assisted polarity switching, and linear-regulator approaches.
- Define safe voltage and current limits for older Tri-ang, Hornby Tri-ang, Mainline, and modern Hornby locomotives.
- Keep the project aligned with traditional 12 V DC analogue railway behaviour while accounting for rectified transformer no-load voltage.
- Select the physical control model: four centre-biased variable resistors, each mapping anti-clockwise to reverse, centre to stop, and clockwise to forward.
- Decide how ESP32 pins are allocated, avoiding ADC2 for live analogue controls while Wi-Fi is active.
- Decide which peripherals need expansion: external I2C ADC for current telemetry and I2C GPIO expansion for panel controls, LEDs, sleep enables, and fault inputs.
- Produce a hardware block diagram, draft BOM, pin map, current-limit strategy, and fault-handling model.
- Produce a pre-commit design review covering physical control wiring, software arbitration, debounce, ADC filtering, EMI, boot safety, and per-locomotive PWM profiles.
- Create a risk register covering mains isolation, low-voltage track-power wiring, capacitor inrush, derailment/short-circuit faults, motor transients, thermal behaviour, firmware boot states, and accidental motion.

Exit criteria:

- A preferred architecture is documented with named component classes and alternates.
- The four-channel current and voltage sizing model is documented with explicit assumptions and safety margins.
- The centre-biased physical control design is documented and linked from the README.
- The pin plan avoids known ESP32 Wi-Fi/ADC and boot-strapping traps.
- Open risks are known before schematic capture begins.

### Phase 2: PWA Prototype

Goal: prove the browser interface can act like a fast, installable local controller rather than a decorative web page.

Work:

- Choose the web stack and embedded serving strategy suitable for ESP32 storage, memory, and latency constraints.
- Build the branded local web interface as the first screen, centred on railway operation rather than marketing.
- Add a valid app manifest, maskable icons, favicons, theme colour, offline shell, service worker, cache versioning, and installability checks.
- Implement four channel controls with speed, direction, stop, enable, power, and fault state.
- Add per-channel locomotive profile selection, showing the current PWM profile and acceleration profile in the channel controls.
- Add realistic acceleration/deceleration settings that remain simple for children and play use, with advanced tuning kept behind a deliberate settings action.
- Mirror the physical centre-biased throttle model in the UI so remote and physical operation share the same semantics.
- Add Wi-Fi setup/provisioning screens for first-time use and network changes.
- Add local API/websocket client behaviour with reconnect, stale-state warnings, and fail-safe stop behaviour on lost connection.
- Reuse suitable PWA structure and asset practices from trusted existing repositories such as TaskIt where they fit the embedded ESP32 constraints.

Exit criteria:

- The app installs as a PWA on phone and desktop from the local ESP32-hosted site.
- The UI remains responsive on the local network and does not require cloud services.
- Four channel states can be simulated without hardware.
- Disconnect, reload, and service-worker update behaviour do not create unsafe control ambiguity.

### Phase 3: Firmware Prototype

Goal: make the ESP32 the authoritative controller for physical inputs, PWA commands, PWM outputs, current telemetry, and fail-safe state.

Work:

- Choose the ESP32 framework and repository structure, likely Arduino-ESP32 for approachability or ESP-IDF for stricter production control.
- Implement the ESP32-hosted web server, static asset serving, and local control API.
- Implement LEDC PWM output for four H-bridge channels with direction, ramping, braking/coast choice, and stop states.
- Implement default boot loading of the `Fairly Old OO Motor` PWM profile for every channel when no saved profile exists.
- Implement per-channel PWM and acceleration profiles, with firmware-enforced safe bounds for frequency, duty, current, and ramp rates.
- Read four centre-biased analogue throttle inputs on ADC1 with calibration, smoothing, deadband, and per-channel reversal configuration.
- Read four debounced per-channel enable switches, plus emergency stop and setup controls, through GPIO expansion.
- Reconcile PWA commands and physical potentiometer changes with a last-meaningful-input-wins arbitration rule, including physical takeover thresholds so ADC noise cannot steal control from the PWA.
- Read current telemetry from the external ADS1015/ADS1115 and fault/sleep/status lines through MCP23017 GPIO expanders.
- Implement hardware and software fault handling: driver `nFAULT`, over-current threshold, emergency stop, watchdog timeout, brownout recovery, Wi-Fi reconnect, and invalid command rejection.
- Store Wi-Fi configuration, throttle calibration, channel names, duty caps, current limits, and safe defaults in non-volatile memory.
- Add serial diagnostics and a bench-test mode that can exercise outputs only with deliberate user action.

Exit criteria:

- On boot, every channel remains disabled until the firmware has completed safety checks.
- Physical throttles and PWA commands are reconciled by one documented control-arbitration rule.
- Direction changes always pass through stop and a settle delay.
- Faults latch visibly and require deliberate acknowledgement before re-enable.
- Firmware can run a full simulated-control session with dummy outputs and logged telemetry.

### Phase 4: Bench Electronics

Goal: validate the power and motor-control electronics with instruments and dummy loads before any locomotive or track is connected.

Work:

- Build and test the isolated low-voltage AC input, fuse/PPTC protection, bridge rectifier, smoothing capacitors, TVS clamp, bleed resistor, and inrush-limiting path.
- Measure transformer no-load voltage, full-load voltage, rectified bus voltage, ripple, capacitor discharge time, and inrush behaviour.
- Validate the buck regulator, ESP32 supply stability, and any optional DNP auxiliary regulator rails only if a specific later circuit requires them.
- Prototype one H-bridge channel first, then repeat across four channels only after the single-channel design behaves predictably.
- Set hardware current regulation from datasheet equations, then verify with current-limited bench supply and dummy loads.
- Test short-circuit handling, fault reporting, thermal rise, reset/retry behaviour, and software latch handling.
- Measure PWM waveform quality, switching noise, supply dips, and current telemetry accuracy.
- Document every test setup, instrument reading, limit, and design change.

Exit criteria:

- A single channel can drive dummy loads through the full forward/stop/reverse range without unsafe heat or unstable behaviour.
- A deliberate output short is detected and handled without damaging the driver, wiring, transformer, rectifier, or firmware state.
- The four-channel power bus can tolerate the calculated startup load and capacitor inrush within component ratings.
- Actual measured values replace draft assumptions in the README and BOM.

### Phase 5: Integrated Railway Test

Goal: prove the controller on real track with representative locomotives while preserving the educational safety boundary.

Work:

- Measure each locomotive's free-running, loaded-running, startup, and stall current before raising per-channel limits.
- Test older Tri-ang/Hornby Tri-ang motors, Mainline locomotives, and modern Hornby locomotives separately before multi-train operation.
- Tune PWM frequency, duty cap, acceleration curve, braking/coast behaviour, and centre deadband for smooth low-speed use without overheating older motors.
- Validate the default `Fairly Old OO Motor` profile first, then tune older open-frame, modern can-motor, coreless/sensitive, and custom profiles separately.
- Validate four simultaneous loaded starts against the documented 8 A expected peak and 10 A controlled limit.
- Test derailments, dirty track, wheel stalls, reverse-direction mistakes, Wi-Fi dropouts, browser reloads, physical emergency stop, and power cycling.
- Validate usability from phone, tablet, desktop, and physical controls with children supervised and adults using it as a real play controller.
- Record known locomotive-specific behaviour and safe default profiles.

Exit criteria:

- Representative old and modern locomotives move predictably in forward and reverse from both physical and PWA controls.
- No single channel fault can energise another channel or defeat the stop/fault state.
- Four-channel operation stays within measured thermal, voltage, and current limits.
- The build documentation can name what has actually been tested, not merely what is expected.

### Phase 6: Build Documentation And Release

Goal: turn the validated prototype into a reproducible educational release that a careful builder can follow without hidden knowledge.

Work:

- Publish beginner-friendly build guide, circuit diagrams, bill of materials, enclosure notes, wiring diagrams, calibration instructions, firmware flashing instructions, and troubleshooting notes.
- Replace provisional component values with validated values, supplier-neutral specifications, and clear alternates.
- Add a PWA compliance checklist covering manifest, icons, service worker, offline behaviour, installability, cache update, and local-network operation.
- Add an electrical validation checklist covering transformer isolation, fusing, short-circuit response, current limits, thermal measurements, TVS selection, capacitor discharge, and enclosure safety.
- Add firmware release notes, versioning, known limitations, and safe update/recovery instructions.
- Add photos or diagrams showing the completed educational build and safe wiring separation.
- Tag the first reproducible educational release.

Exit criteria:

- A careful builder can reproduce the controller from the repository without guessing safety-critical values.
- Documentation clearly distinguishes validated instructions from future experiments.
- The release contains firmware, PWA assets, hardware docs, BOM, safety notes, and test evidence.
- The repository has a changelog entry and version tag for the first educational release.

## Development Progress

Current status as of 2026-07-29: the project is in **Phase 1: Research And Architecture**. Phase 0 is complete. Phase 1 has meaningful documentation progress, but it is not complete until component calculations, a schematic-ready architecture, and a formal risk register are finished. Firmware, PWA implementation, bench electronics, integrated railway testing, and release documentation have not started.

| Phase | Status | Evidence | Remaining work |
| --- | --- | --- | --- |
| Phase 0: Repository Foundation | Complete | GPL-3.0 licence, README, aims, background, design stipulations, trusted sources, hardware direction, development log. | Add contribution conventions if external contributors are expected. |
| Phase 1: Research And Architecture | In progress | Source-backed circuit direction, four-channel standard-current sizing, realistic standard build envelope, centre-biased control decision, debounced channel-enable switch decision, draft BOM, circuit diagram, ESP32 pin/peripheral strategy, last-input-wins arbitration model, pre-commit physical/software design-review lessons. | Select and validate the final standard-current driver configuration, calculate current-limit/current-sense values, select exact TVS/fuse/inrush/switch/transformer parts after measurements, create formal risk register, produce schematic-ready design. |
| Phase 2: PWA Prototype | Not started | PWA goals, TaskIt reference policy, per-channel locomotive profile selection, and acceleration profile requirements are documented. | Choose web stack, create app shell, manifest, service worker, icons, and simulated four-channel UI. |
| Phase 3: Firmware Prototype | Not started | Firmware requirements, default old-engine PWM profile, per-channel profile persistence, and ramp-generator behaviour are documented. | Choose ESP32 framework, implement web server, PWM state machine, ADC reads, I2C peripherals, safety latch, and persistent config. |
| Phase 4: Bench Electronics | Not started | Bench-validation checklist exists. | Build one-channel bench prototype, measure bus/regulator/driver behaviour, validate protection, then scale to four channels. |
| Phase 5: Integrated Railway Test | Not started | Test goals and locomotive classes are documented. | Measure real locomotives, tune PWM/current limits, validate physical and PWA controls under railway conditions. |
| Phase 6: Build Documentation And Release | Not started | Documentation outline exists. | Publish build guide, validated BOM, flashing instructions, troubleshooting, compliance checks, and first release tag. |

## Development Log

### 2026-07-30

- Added a KiCad-ready schematic specification covering sheet hierarchy, net names, connector names, ESP32 pin mappings, I2C device mappings, panel control wiring, and the repeated track-channel sheet layout.

### 2026-07-29

- Created the initial project documentation.
- Captured the core aim: an ESP32-hosted local PWA for controlling a two-rail OO-gauge railway with variable speed and forward/reverse operation.
- Recorded educational motivation, target locomotive compatibility, PWA expectations, safety principles, hardware direction, and staged development plan.
- Added an initial source-backed circuit design using an isolated low-voltage AC supply, bridge rectification, smoothing, protected H-bridge PWM motor drive, auxiliary-regulator notes, status LEDs, and a bench-validation checklist.
- Added a four-channel centre-biased variable-resistor hardware design with complete draft bill of materials and circuit diagram.
- Added debounced per-channel physical on/off switches and a documented control-arbitration rule: the most recent meaningful PWA or physical throttle command persists, while switch-off, emergency stop, and faults remain safety overrides.
- Added pre-commit physical/software design-review lessons covering ADC noise, panel wiring, switch bounce, emergency-stop asymmetry, re-enable behaviour, boot-state safety, layered fault handling, PWM motor profiles, and required telemetry.
- Added the default `Fairly Old OO Motor` boot profile, per-channel PWA locomotive profile selection, and adjustable acceleration/deceleration profile requirements.
- Confirmed the standard build envelope: four independent 2.5 A channels, one old/unknown locomotive per channel by default, and two measured low-current modern locomotives per channel only as an exception.

## Licence

This repository is licensed under the GNU General Public License v3.0. See [LICENSE](LICENSE).
Copyright Dr James Rowson, 2026
