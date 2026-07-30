# RailwayController Four-Channel Components List

This bill of materials is for the centre-biased physical controller design: four rotary controls, each with centre stop, anti-clockwise reverse, and clockwise forward. It is a draft procurement list for bench prototyping and design validation, not a certified production parts list.

UK supplier suggestions prioritise established distributors with traceable parts: RS UK, Farnell UK, Mouser UK, DigiKey UK, Rapid Electronics, CPC/Farnell, and The Pi Hut. Equivalent parts are acceptable only when their datasheets meet or exceed the listed ratings.

## Veroboard And Package Standard

This build uses 0.1 inch (2.54 mm) pitch stripboard/veroboard rather than an etched PCB. No loose surface-mount component is to be hand-soldered in this assembly.

The ESP32, precision ADC, efficient buck regulator, and a suitably protected 2.5 A-class motor driver are not realistically available as bare, modern, 2.54 mm through-hole ICs. For those functions only, use a factory-assembled carrier/development module whose user connections are through-hole 2.54 mm headers or separate wired power terminals. The SMD devices already fitted by the module manufacturer are not soldered to the veroboard by the builder. If “no SMD anywhere, including inside purchased modules” is mandatory, this architecture is not buildable as documented and needs a different controller and power-stage design.

Procurement rules:

- Bare ICs must be PDIP/SPDIP or another package whose leads actually fit the 2.54 mm hole grid; do not order SOIC, SSOP, TSSOP, HTSSOP, VSSOP, QFN, DFN, SOT, PowerSO, or similar variants.
- Resistors must be axial leaded; small capacitors must be radial leaded with 2.5 mm or 5.0 mm pitch; electrolytics must be radial leaded with pitch confirmed from the exact datasheet.
- Modules must expose 0.1 inch (2.54 mm) through-hole headers. Do not assume a module is stripboard-compatible merely because the IC name is correct.
- High-current paths must not use veroboard copper strips or ordinary 0.1 inch headers. Use short 1.0-1.5 mm2 wires, terminal blocks, fuse holders, and star points mechanically supported off-board.
- Multiwatt and staggered-lead packages are through-hole but are not automatically compatible with a 2.54 mm grid. Mount such power parts off-board and wire them, or reject them.

### Package Audit Of Named Electronic Parts

| Function | Previously suggested item | Audit result | Veroboard selection |
| --- | --- | --- | --- |
| MCU | ESP32-DevKitC / ESP32-WROOM DevKit | Module is acceptable; the ESP32 itself is SMD. Board width and row spacing vary. | Buy a complete DevKit with two rows of fitted or fit-able 2.54 mm headers. Mount in two female header strips on a stripboard area with the copper tracks cut between the rows, or use a short 2.54 mm header breakout harness. |
| External ADC | Bare ADS1015/ADS1115 | Reject bare IC: current packages are surface mount. | Adafruit ADS1115 breakout, product 1085, or an equivalent genuine module with a single 0.1 inch through-hole header row. |
| GPIO expander | Unqualified MCP23017 | Package suffix is essential; several SMD versions exist. | Microchip `MCP23017-E/SP`, 28-lead SPDIP, 2.54 mm pitch. Do not substitute `/SO`, `/SS`, or `/ML`. |
| Motor driver | Bare TI DRV8876/DRV8251A | Reject the bare ICs: HTSSOP/VQFN/WQFN packages and thermal-pad PCB layout are incompatible with veroboard. | M5Stack ATOMIC H-Bridge Driver Base, SKU `A092`, is a valid mounted/veroboard construction option: connect it by flying leads or its 0.1 inch pitch through-hole interface. Its published 1.5 A output/2 A peak rating means it is suitable only if the channel envelope is reduced accordingly; see the track-output section. |
| 5 V regulator | Unqualified buck IC/module | A bare modern buck IC is normally SMD and its layout is unsuitable for stripboard. | Use a complete regulator module with 2.54 mm through-holes or wired terminals, rated for at least 30 V input and 1 A output. Record the exact module before purchase. |
| Potentiometer | Bourns `PTV09A-4225F-B103` | Through-hole pins, but it is a PCB-mount control and its pin/lug geometry is not a simple 2.54 mm inline footprint. | Prefer panel-mounted, solder-lug 10 kOhm linear centre-detent potentiometers wired to the board. Retain the Bourns part only if mounted mechanically at the panel/board edge after its footprint is checked full-size. |

### Pre-Mounted Motor-Driver Assessment

The figures below are carrier-board capabilities, not the headline maximum of the IC. “Continuous” means the module manufacturer's demonstrated or published carrier result under its stated test conditions; enclosure temperature, airflow, PWM frequency, wiring, and heatsinking can reduce it.

| Rank/use | Carrier | Voltage and carrier current | Required interfaces | Veroboard/flying-lead assessment | Decision |
| --- | --- | --- | --- | --- | --- |
| **Preferred standard driver** | Pololu DRV8874 Single Brushed DC Motor Driver Carrier, item `4035` | 4.5-37 V; about 2.1 A continuous without added cooling; adjustable active limiting; 4.4 A default limit with 5 V on SLEEP | 1.8-5.5 V logic, current sense about 1.13 V/A, open-drain fault, sleep/enable | Supplied with breakaway 0.1 inch headers; logic may plug into sockets. Solder motor supply/output wires directly or use appropriately rated separate terminals rather than carrying motor current through veroboard strips. | **Best functional match.** Configure VREF/current regulation for a 2.5 A short-duration ceiling and retain the 1.5 A initial firmware limit. Treat 2.1 A as the uncooled carrier's continuous ceiling, subject to enclosure thermal testing. |
| **Lower-current/easy UK purchase** | M5Stack ATOMIC H-Bridge Driver Base (DRV8876), SKU `A092` | 9-24 V; 1.5 A output, 2 A peak | 3.3 V logic; current regulation/sense and fault functions are present | Factory-mounted unit available from The Pi Hut; connect by flying leads or its 0.1 inch pitch interface. | Good for a deliberately reduced 1.5 A channel build. **Not suitable for the 2.5 A maximum envelope.** |
| **Exact continuous-current alternative** | Pololu MC33926 Motor Driver Carrier, item `1212` | 5-28 V; 2.5 A specified continuous, nearly 3 A under favourable open-air conditions; 5 A peak | 3-5 V logic, current feedback about 0.525 V/A, open-drain status flag | Includes 0.1 inch header and 3.5 mm power/motor terminals. Mechanically very suitable. | Strong thermal/current alternative, but its internal protection acts around 5 A and it has no user-adjustable 2.5 A active current regulator. Use only with a separately validated hardware current limiter/e-fuse if the 2.5 A electronic ceiling is mandatory. |
| Higher-margin custom option | Pololu MPQ6612A carrier, item `5286` with fitted connectors (`5285` bare connector version) | 4-40 V; about 4 A continuous; 7.5 A default regulation threshold | 1.5-5 V logic, 0.2 V/A current sense, open-drain fault, sleep | Fitted version has 0.1 inch control header and 3.5 mm power/motor terminal block. | Electrically robust but unsafe as a drop-in at its 7.5 A default limit. Reducing the limit requires replacing the fitted SMD ISET resistor or ordering a manufacturer-customised value. Use only as a documented customised module. |
| Sustained-current fallback | Pololu TB9051FTG Single Brushed DC Motor Driver Carrier, item `2997` | 4.5-28 V; about 2.6 A continuous; typical fixed chopping threshold about 6.5 A | 5 V VCC, 3.3 V-compatible control inputs, 0.5 V/A monitor; DIAG pulled up to 5 V | 0.1 inch control header and 3.5 mm power terminals; flying-lead friendly. | Mechanically good, but requires 5-to-3.3 V DIAG level adaptation and does not enforce the required 2.5 A ceiling. Not preferred. |
| Compact alternatives | Pololu DRV8256E/P items `4038`/`4039`, or DRV8876 item `4036` | Up to 48 V/37 V; about 1.9 A or 1.3 A continuous respectively | Adjustable regulation and fault; DRV8256 lacks analogue current feedback on these carriers | 0.1 inch headers; easy to socket. | Valid only where their lower continuous rating and telemetry differences are accepted. DRV8876 item 4036 is not an upgrade over A092 for this design. |
| Rejected legacy/general modules | L298N/L298P boards, generic BTS7960 boards, DFRobot 2x7 A board, Cytron 3 A shield | Ratings and interfaces vary; L298 has substantial bipolar voltage loss; many high-current boards have protection thresholds far above 2.5 A | Often no calibrated current feedback or adjustable 2.5 A regulation | Usually accept flying leads/headers | Reject for the standard build: inefficient, oversized, inadequately documented, missing the required hardware limit/telemetry, or unnecessarily dual-channel. |

Selection outcome:

- Use four Pololu `4035` DRV8874 carriers for the standard prototype, subject to availability and bench validation.
- Set each carrier's active current regulation to `2.5 A` using the carrier manufacturer's VREF/current-limit method; measure the setting before connecting a locomotive.
- Keep the initial operational firmware threshold at `1.5 A`. A 2.5 A limit is a stall/fault ceiling, not the intended continuous operating current.
- Fit each carrier in replaceable 2.54 mm female headers for logic/control only. Take `VIN`, `GND`, `OUT1`, and `OUT2` through short, suitably rated wires or terminals with mechanical strain relief.
- If testing proves that more than about 2.1 A must be sustained, do not “solve” it by raising the DRV8874 limit. Move to MC33926 plus an independent 2.5 A hardware limiter, or a manufacturer-customised MPQ6612A carrier, and repeat the protection/thermal validation.

## Design Basis

- Four independent OO-gauge analogue DC track channels.
- Traditional 12 V DC effective track-output target.
- Recommended standard build: four independent channels, one old/unknown locomotive per channel by default, up to two measured low-current modern locomotives per channel only as an explicit exception, and a 2.5 A maximum electronic channel limit.
- Initial firmware current limit should default lower, around 1.5 A per channel, until each locomotive and channel have been measured during bench testing.
- The bill of materials deliberately excludes any output mode beyond the standard channel limit because higher loads raise short-circuit energy, wiring heat, switchgear cost, and enclosure complexity beyond the intended educational build.
- Prefer off-the-shelf supplies and ordinary catalogue parts. The default build uses one certified 120 VA, 2 x 12 V toroidal transformer, with one secondary feeding channels 1-2 and the other feeding channels 3-4. Each channel still has its own fuse/PPTC and hardware current limit so a fault remains local to one output.
- ESP32 ADC1 pins dedicated to the four centre-biased throttles so Wi-Fi remains reliable.
- Current-sense telemetry routed through an external I2C ADC because ESP32 ADC2 is shared with Wi-Fi.
- Panel LEDs, debounced channel switches, buttons, driver sleep controls, and fault inputs routed through I2C GPIO expanders to keep ESP32 boot-strapping pins away from panel wiring.

## Main Controller

| Qty | Reference | Component | Suggested part/specification | Suggested UK suppliers | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | MCU1 | ESP32 WROOM development board | ESP32-DevKitC or ESP32-WROOM DevKit v1 with exposed GPIO32-GPIO35 | RS UK, The Pi Hut, Pimoroni, Mouser UK, DigiKey UK | Use 3.3 V GPIO only. Do not use ESP32 ADC2 for live throttle controls while Wi-Fi is active. |
| 1 | ADC1 | Factory-assembled external I2C ADC module | Adafruit ADS1115 breakout product 1085, or equivalent ADS1015/ADS1115 module with 2.54 mm through-hole header holes | The Pi Hut, Pimoroni, Mouser UK, DigiKey UK, RS UK | Do not buy the bare ADS IC. Reads four motor-current feedback signals. Confirm the exact module pin order before wiring. |
| 2 | IOX1-IOX2 | I2C GPIO expanders, through-hole | Microchip `MCP23017-E/SP`, 28-lead SPDIP, 3.3 V compatible, configured with different I2C addresses | RS UK, Farnell UK, Mouser UK, DigiKey UK | The `/SP` suffix is mandatory for the through-hole part. Fit each IC in a quality 28-pin, datasheet-matched DIP socket. |
| 1 | BOARD1 | 0.1 inch stripboard/veroboard | 2.54 mm hole pitch, sized for logic only; use separate supported wiring and terminals for power paths | Rapid Electronics, CPC/Farnell, RS UK | Do not carry transformer, rectifier, motor, or track current in the thin copper strips. Cut tracks beneath DIP/module row separations as required and continuity-test every cut. |
| 1 | ENC1 | Enclosure | Vented ABS or polycarbonate enclosure with space for transformer, heatsinks, wiring, and strain relief | RS UK, Farnell UK, CPC/Farnell | If mains transformer is inside, use proper cord grip, fuse holder, earth/insulation practice, and competent-person assembly. |

## Large Component Pinout Connection Reference

These mappings are the intended logical connections for schematic capture and harness planning. Confirm the exact silkscreen, module orientation, and package pin numbers against the purchased board or IC datasheet before wiring, because DevKit clones and breakout boards vary.

### ESP32 WROOM DevKit v1 / ESP32-DevKitC

| Board pin / GPIO | Connects to | Direction | Notes |
| --- | --- | --- | --- |
| `VIN` or `5V` | `+5V_LOGIC` from `REG5V` buck output | Power input | Use only if feeding the DevKit regulator. Do not also force-feed `3V3` unless the board power path is understood. |
| `3V3` | `+3V3` logic rail | Power output or regulated input | Usually supplied by the DevKit regulator when `VIN/5V` is used. May feed light logic only within board limits. |
| `GND` | `GND_LOGIC` | Power return | Tie to logic star point; do not carry track current through DevKit ground pins. |
| `GPIO21` | `I2C_SDA` | Bidirectional | Shared SDA for ADS1015/ADS1115 and both MCP23017 expanders, pulled up to `+3V3`. |
| `GPIO22` | `I2C_SCL` | Output | Shared SCL for ADS1015/ADS1115 and both MCP23017 expanders, pulled up to `+3V3`. |
| `GPIO32` | `THROTTLE_CH1_ADC` | Input | ADC1 input from RV1 wiper through 1 kOhm / 100 nF filter. |
| `GPIO33` | `THROTTLE_CH2_ADC` | Input | ADC1 input from RV2 wiper through 1 kOhm / 100 nF filter. |
| `GPIO34` | `THROTTLE_CH3_ADC` | Input | ADC1 input-only pin from RV3 wiper through 1 kOhm / 100 nF filter. |
| `GPIO35` | `THROTTLE_CH4_ADC` | Input | ADC1 input-only pin from RV4 wiper through 1 kOhm / 100 nF filter. |
| `GPIO16` | `PWM_CH1_A` | Output | Channel 1 H-bridge IN1/PWM input through 100-330 Ohm series resistor. |
| `GPIO17` | `PWM_CH1_B` | Output | Channel 1 H-bridge IN2/DIR input through 100-330 Ohm series resistor. |
| `GPIO18` | `PWM_CH2_A` | Output | Channel 2 H-bridge IN1/PWM input through 100-330 Ohm series resistor. |
| `GPIO19` | `PWM_CH2_B` | Output | Channel 2 H-bridge IN2/DIR input through 100-330 Ohm series resistor. |
| `GPIO23` | `PWM_CH3_A` | Output | Channel 3 H-bridge IN1/PWM input through 100-330 Ohm series resistor. |
| `GPIO25` | `PWM_CH3_B` | Output | Channel 3 H-bridge IN2/DIR input through 100-330 Ohm series resistor. |
| `GPIO26` | `PWM_CH4_A` | Output | Channel 4 H-bridge IN1/PWM input through 100-330 Ohm series resistor. |
| `GPIO27` | `PWM_CH4_B` | Output | Channel 4 H-bridge IN2/DIR input through 100-330 Ohm series resistor. |
| `GPIO36` | `IOX_INT_N`, optional | Input | Optional shared MCP23017 interrupt with external pull-up. |
| `GPIO1/TX0` | `ESP_TX0` programming header, optional | Output | Leave available for serial diagnostics/programming. |
| `GPIO3/RX0` | `ESP_RX0` programming header, optional | Input | Leave available for serial diagnostics/programming. |
| `GPIO0` | `ESP_IO0_BOOT` programming header, optional | Input | Boot/program pin; do not use for track-power control. |
| `EN` | `ESP_EN` reset/programming header, optional | Input | Pull/reset according to DevKit design. |

### ADS1015 / ADS1115 I2C ADC

| ADC pin/function | Connects to | Direction | Notes |
| --- | --- | --- | --- |
| `VDD` | `+3V3` | Power input | Keep ADC input voltages inside the selected ADC supply range. |
| `GND` | `GND_LOGIC` | Power return | Return with logic ground, not through track-current paths. |
| `SDA` | `I2C_SDA` | Bidirectional | Shared I2C bus to ESP32 `GPIO21`. |
| `SCL` | `I2C_SCL` | Input | Shared I2C bus from ESP32 `GPIO22`. |
| `ADDR` | `GND_LOGIC` | Input | Default address; change only if another device conflicts. |
| `ALERT/RDY` | `ADC_ALERT_N` or no-connect | Output | Optional conversion-ready/alert signal. |
| `A0` | `ISENSE_CH1_ADC` | Input | Filtered current-sense signal from channel 1 H-bridge. |
| `A1` | `ISENSE_CH2_ADC` | Input | Filtered current-sense signal from channel 2 H-bridge. |
| `A2` | `ISENSE_CH3_ADC` | Input | Filtered current-sense signal from channel 3 H-bridge. |
| `A3` | `ISENSE_CH4_ADC` | Input | Filtered current-sense signal from channel 4 H-bridge. |

### MCP23017 IOX1, Driver Control And Channel LEDs

Set IOX1 address pins for `0x20`: `A0`, `A1`, and `A2` to `GND_LOGIC`.

| MCP23017 pin/function | Connects to | Direction | Notes |
| --- | --- | --- | --- |
| `VDD` | `+3V3` | Power input | 3.3 V operation to match ESP32 GPIO levels. |
| `VSS` | `GND_LOGIC` | Power return | Shared logic ground. |
| `SDA` | `I2C_SDA` | Bidirectional | Shared I2C bus. |
| `SCL` | `I2C_SCL` | Input | Shared I2C bus. |
| `RESET` | `+3V3` through pull-up, optional `IOX_RESET_N` | Input | Keep out of reset during normal operation. |
| `INTA` / `INTB` | `IOX_INT_N` or no-connect | Output | Optional interrupt outputs. |
| `A0`, `A1`, `A2` | `GND_LOGIC` | Inputs | I2C address `0x20`. |
| `GPA0` | `NSLEEP_CH1` | Output | Driver sleep/enable for channel 1; add physical pull-down at driver side. |
| `GPA1` | `NSLEEP_CH2` | Output | Driver sleep/enable for channel 2; add physical pull-down at driver side. |
| `GPA2` | `NSLEEP_CH3` | Output | Driver sleep/enable for channel 3; add physical pull-down at driver side. |
| `GPA3` | `NSLEEP_CH4` | Output | Driver sleep/enable for channel 4; add physical pull-down at driver side. |
| `GPA4` | `NFAULT_CH1` | Input | Active-low channel 1 driver fault. |
| `GPA5` | `NFAULT_CH2` | Input | Active-low channel 2 driver fault. |
| `GPA6` | `NFAULT_CH3` | Input | Active-low channel 3 driver fault. |
| `GPA7` | `NFAULT_CH4` | Input | Active-low channel 4 driver fault. |
| `GPB0` | `LED_CH1_ON` | Output | Channel 1 enabled/on LED through resistor or buffer. |
| `GPB1` | `LED_CH2_ON` | Output | Channel 2 enabled/on LED through resistor or buffer. |
| `GPB2` | `LED_CH3_ON` | Output | Channel 3 enabled/on LED through resistor or buffer. |
| `GPB3` | `LED_CH4_ON` | Output | Channel 4 enabled/on LED through resistor or buffer. |
| `GPB4` | `LED_CH1_FAULT` | Output | Channel 1 fault LED through resistor or buffer. |
| `GPB5` | `LED_CH2_FAULT` | Output | Channel 2 fault LED through resistor or buffer. |
| `GPB6` | `LED_CH3_FAULT` | Output | Channel 3 fault LED through resistor or buffer. |
| `GPB7` | `LED_CH4_FAULT` | Output | Channel 4 fault LED through resistor or buffer. |

### MCP23017 IOX2, Panel Inputs And General Status

Set IOX2 address pins for `0x21`: `A0` to `+3V3`, and `A1`/`A2` to `GND_LOGIC`.

| MCP23017 pin/function | Connects to | Direction | Notes |
| --- | --- | --- | --- |
| `VDD` | `+3V3` | Power input | 3.3 V operation to match ESP32 GPIO levels. |
| `VSS` | `GND_LOGIC` | Power return | Shared logic ground. |
| `SDA` | `I2C_SDA` | Bidirectional | Shared I2C bus. |
| `SCL` | `I2C_SCL` | Input | Shared I2C bus. |
| `RESET` | `+3V3` through pull-up, optional `IOX_RESET_N` | Input | Keep out of reset during normal operation. |
| `INTA` / `INTB` | `IOX_INT_N` or no-connect | Output | Optional interrupt outputs. |
| `A0` | `+3V3` | Input | I2C address bit for `0x21`. |
| `A1`, `A2` | `GND_LOGIC` | Inputs | I2C address bits for `0x21`. |
| `GPA0` | `SW_CH1_EN_N` | Input | Active-low debounced channel 1 enable switch. |
| `GPA1` | `SW_CH2_EN_N` | Input | Active-low debounced channel 2 enable switch. |
| `GPA2` | `SW_CH3_EN_N` | Input | Active-low debounced channel 3 enable switch. |
| `GPA3` | `SW_CH4_EN_N` | Input | Active-low debounced channel 4 enable switch. |
| `GPA4` | `SW_ESTOP_N` | Input | Emergency stop/re-arm input; add hardware gating if used as hard safety. |
| `GPA5` | `SW_MASTER_EN_N` | Input | Master track enable input. |
| `GPA6` | `SW_WIFI_SETUP_N` | Input | Wi-Fi setup/provisioning button. |
| `GPA7` | `SW_SERVICE_N` | Input | Spare guarded/service input. |
| `GPB0` | `LED_WIFI` | Output | Wi-Fi status LED through resistor or buffer. |
| `GPB1` | `LED_APP` | Output | App/controller status LED through resistor or buffer. |
| `GPB2` | `LED_FAULT_GLOBAL` | Output | Global fault LED through resistor or buffer. |
| `GPB3` | `BUZZER_EN` or no-connect | Output | Optional buzzer or spare output. |
| `GPB4`-`GPB7` | Spare test pads or no-connect | Output/spare | Reserve for later indicators or service functions. |

### Header-Mounted H-Bridge Carrier, Repeated Per Channel

The bare DRV8876, DRV8874, and DRV8251A ICs are excluded because they are surface-mount packages requiring PCB thermal copper. The preferred carrier is Pololu item `4035`, with the DRV8874 factory-mounted. Use this functional mapping with the carrier pinout and verify every connection against the purchased board revision.

| Driver pin/function | Connects to | Direction | Notes |
| --- | --- | --- | --- |
| `VM` / motor supply | `VM_CHx` after `FCHx` | Power input | Add local 470-1,000 uF electrolytic and 100 nF ceramic to driver power ground. |
| `PGND` / power ground | `PGND_CHx` | Power return | Return high current to the matching bus star point. |
| `GND` / logic ground | `GND_LOGIC` or datasheet-required ground join | Power return | Follow the selected driver's ground guidance. |
| `VCC` / logic supply, if present | `+3V3` or datasheet-required logic rail | Power input | Some drivers do not have a separate logic supply; check datasheet. |
| `IN1` | `PWM_CHx_A` through 100-330 Ohm | Input | ESP32 PWM/direction command. |
| `IN2` | `PWM_CHx_B` through 100-330 Ohm | Input | ESP32 PWM/direction command. |
| `nSLEEP` / enable | `NSLEEP_CHx` through 100-330 Ohm | Input | Add pull-down so output stays disabled during boot/reset. |
| `nFAULT` | `NFAULT_CHx` | Output | Pull up to `+3V3` if open-drain; also feed MCP23017 and optional buffered fault LED. |
| `IPROPI` / current sense | `IPROPI_CHx` then 1 kOhm to `ISENSE_CHx_ADC` | Output | Add 1-10 nF filter capacitor from ADC side to `GND_LOGIC`. |
| `ILIM` / current-limit input | `RILIMx` / trim network per datasheet | Input | Calculate for the selected 2.5 A maximum channel limit; verify with dummy load. |
| `OUT1` | `TRK_CHx_A` / `JTRKx` pin 1 | Power output | Track rail A. |
| `OUT2` | `TRK_CHx_B` / `JTRKx` pin 2 | Power output | Track rail B. |
| Carrier thermal area/heatsink provision | Free air or mechanically supported heatsink as specified | Thermal | Do not press a heatsink against adjacent stripboard wiring. Validate at sustained load inside the final enclosure. |

## Low-Voltage Power Input

Preferred educational build: use a certified enclosed low-voltage transformer assembly where practical and keep mains away from the controller PCB. The agreed default is an off-the-shelf 120 VA toroidal transformer with two isolated 12 V secondaries, such as the Multicomp Pro MCTA120/12 class. Use the two secondaries independently: secondary A feeds channels 1-2, and secondary B feeds channels 3-4. If an open-frame or toroidal transformer is mounted inside the enclosure, mains wiring must be treated as a separate certified/competent build activity.

| Qty | Reference | Component | Suggested part/specification | Suggested UK suppliers | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | T1 | Low-voltage controller transformer | Certified safety-isolating toroidal transformer, 120 VA, 2 x 12 V secondaries, nominally about 5 A per secondary. Use the secondaries independently, one per two-channel bus. | Farnell UK, RS UK, CPC/Farnell | Example class: Multicomp Pro MCTA120/12. Do not series or parallel secondaries for the default build. Mains must remain inside a certified external/enclosed supply or be assembled only by a competent person. |
| 2 + 4 | FAC1-FAC2/FCH1-FCH4 | Secondary and per-channel fuses | One secondary fuse per 12 V winding below the winding, switch, bridge, and wiring limit, plus 2.5-3.15 A per-channel fuses/PPTCs selected around the driver and track-wiring limit. | RS UK, Farnell UK, CPC/Farnell | Per-channel protection is mandatory. Do not rely on the transformer primary fuse or secondary protection to clear derailments or stalled locomotives on one channel. |
| 2 | NTC1-NTC2 | Inrush limiters | Low-voltage NTC or pre-charge resistor/relay sized for each two-channel bus capacitance | RS UK, Farnell UK, Mouser UK | Required because smoothing capacitors can draw a large charging surge. Validate cold and hot restart behaviour. |
| 1 | SWMAIN | Main low-voltage power switch | 4-pole low-voltage AC switch, or two linked DPST switch sections, rated above secondary current and inrush. | RS UK, Farnell UK, CPC/Farnell | Switch only the isolated low-voltage secondaries. Do not route mains through the educational PCB. Break both conductors of both 12 V secondaries together. |
| 2 | JAC1-JAC2 | Secondary input connectors | Touch-safe 2-way terminal or locking connector, at least 7.5 A per secondary, 50 V minimum. | RS UK, Farnell UK, CPC/Farnell | Use strain relief and label clearly as isolated low-voltage AC secondary A/B. Use proper crimped or ferruled terminations. |

## Rectifier And DC Bus

| Qty | Reference | Component | Suggested part/specification | Suggested UK suppliers | Notes |
| --- | --- | --- | --- | --- | --- |
| 2 | BR1-BR2 | Bridge rectifiers | One bridge per 12 V secondary/two-channel bus, rated above the secondary current, typically 10 A or larger with heatsinking. | Farnell UK, RS UK, Mouser UK, DigiKey UK | Bus A feeds channels 1-2; bus B feeds channels 3-4. Mount and heatsink according to the rectifier datasheet and measured load. |
| build-calculated | CbulkA-CbulkB | Bulk electrolytic capacitors | One ripple-current-rated capacitor bank per two-channel bus, starting around 4,700 uF to 10,000 uF at 50 V per bus, plus local driver capacitors. | Farnell UK, RS UK, Mouser UK, DigiKey UK | More capacitance increases inrush. Validate ripple current, discharge time, rectifier heating, and switch stress before increasing capacitance. |
| 4 | Cvm1-Cvm4 | Local H-bridge electrolytic capacitors | 470 uF to 1,000 uF, 50 V, low ESR | Farnell UK, RS UK, Mouser UK, DigiKey UK | Place near each motor driver VM/GND input. Check driver datasheet recommendations. |
| 12 | Cdec | Ceramic decoupling capacitors | 100 nF, X7R, 50 V | Farnell UK, RS UK, Mouser UK, DigiKey UK | One near each IC supply plus extras across bus/control rails. |
| 2 | TVS1-TVS2 | DC bus TVS diodes | 600 W or higher, standoff above worst normal bus, clamp below motor-driver absolute maximum | Littelfuse/Vishay parts via Farnell UK, RS UK, Mouser UK, DigiKey UK | One per two-channel bus. For a 12 V AC transformer with possible 21 V no-load bus, select after measuring the actual bus. |
| 2 | Rbleed1-Rbleed2 | Bus bleed resistors | 4.7 kOhm to 10 kOhm, 1 W or higher | Farnell UK, RS UK, Mouser UK | Discharges bulk capacitors after power-off. Confirm temperature and discharge time. |
| 2 | LEDBUS1-LEDBUS2 | DC bus indicator LEDs | LED plus 2.2 kOhm to 4.7 kOhm resistor, rated for bus voltage | RS UK, Farnell UK, Rapid Electronics | Shows each two-channel bus is charged. Use calculated resistor power. |

## Four Track Output Channels

| Qty | Reference | Component | Suggested part/specification | Suggested UK suppliers | Notes |
| --- | --- | --- | --- | --- | --- |
| 4 | U1-U4 | Protected H-bridge carrier module | Pololu DRV8874 Single Brushed DC Motor Driver Carrier, item `4035`; 4.5-37 V, about 2.1 A carrier continuous without added cooling, adjustable active current regulation, current feedback and fault output | Pololu and authorised Pololu distributors | **Preferred standard prototype selection.** Install via 0.1 inch headers for control and separately supported power wires/terminals. Set regulation to a 2.5 A short-duration ceiling and retain the 1.5 A initial firmware threshold. Thermally validate inside the enclosure; do not describe 2.5 A as continuous capability. M5Stack `A092` remains the preferred reduced-current alternative. |
| 4 | FCH1-FCH4 | Per-channel output fuse/PPTC or blade fuse | Selected around the 2.5 A channel limit and below wiring, connector, transformer, and driver limits. | Littelfuse parts via RS UK, Farnell UK, Mouser UK, DigiKey UK | Mandatory per channel. Do not rely on shared transformer/input protection to clear derailments or a stalled locomotive pair. |
| 4 | JTRK1-JTRK4 | Track output terminal block | 5 A minimum, 50 V minimum, touch-safe, with strain relief. | RS UK, Farnell UK, CPC/Farnell | One pair per track/channel. Track outputs need real terminals, not breadboard, Dupont, or light PCB headers. |
| 4 | Rvref trim / current-limit config | Current-limit setting network | Fixed resistor, multi-turn trimmer, DIP setting, or module configuration calculated from the chosen driver/module datasheet | RS UK, Farnell UK, Mouser UK | Set hardware current regulation. Do not rely on firmware for primary current limiting. |
| 4 | Ciprop | Current-sense filter capacitor | 1 nF to 10 nF, C0G/X7R | RS UK, Farnell UK, Mouser UK | Forms RC filter for IPROPI before external ADC. Validate against response time. |
| 4 | Riprop | Current-sense filter resistor | 1 kOhm, 1 percent | RS UK, Farnell UK, Mouser UK | Protects ADC input and forms low-pass filter. |
| 4 | Cfault | Fault-line filter capacitor | 1 nF to 10 nF | RS UK, Farnell UK, Mouser UK | Optional; keep nFAULT response fast enough. |
| 4 | Rfault | Fault pull-up resistor | 10 kOhm to 3.3 V | RS UK, Farnell UK, Mouser UK | Use if the selected driver fault pin is open-drain. |
| 8 | Rin | ESP32-to-driver input resistors | 100 Ohm to 330 Ohm series | RS UK, Farnell UK, Mouser UK | Reduces ringing and protects GPIO during development. |

## Centre-Biased Physical Controls

| Qty | Reference | Component | Suggested part/specification | Suggested UK suppliers | Notes |
| --- | --- | --- | --- | --- | --- |
| 4 | RV1-RV4 | Centre-detent throttle potentiometer | 10 kOhm linear, 1-turn, centre detent, panel mount with solder lugs preferred | Farnell UK, RS UK, Mouser UK, Rapid Electronics | Wire panel lugs to the veroboard; do not depend on the pot pins matching the 2.54 mm grid. Bourns `PTV09A-4225F-B103` is leaded but its mechanical footprint must be checked and it is not the default “standard-grid” choice. |
| 4 | Rpot1-Rpot4 | Wiper protection resistor | 1 kOhm, 1 percent | RS UK, Farnell UK, Mouser UK | Series resistor between wiper and ESP32 ADC pin. |
| 4 | Cpot1-Cpot4 | ADC input filter capacitor | 100 nF, X7R, 16 V or higher | RS UK, Farnell UK, Mouser UK | From ESP32 ADC pin to GND for low-pass filtering of wiper noise. |
| 4 | KNOB1-KNOB4 | Knobs | 6 mm D-shaft or matching shaft knob with centre marking | RS UK, Farnell UK, Rapid Electronics, CPC/Farnell | Use clear tactile/visual centre line. |
| 1 | SWSTOP | Emergency stop | Latching mushroom or prominent maintained pushbutton, low-voltage contacts | RS UK, Farnell UK, CPC/Farnell | Wire to ESP32 input and optionally to driver enable/shutdown logic. |
| 1 | SWEN | Track enable switch | Guarded toggle or key switch, low-voltage contacts | RS UK, Farnell UK, CPC/Farnell | Prevents surprise movement after boot/configuration. |
| 4 | SWCH1-SWCH4 | Channel enable switches | Maintained SPST or SPDT toggle switch, low-voltage logic contacts | RS UK, Farnell UK, CPC/Farnell, Rapid Electronics | One physical on/off switch per channel. OFF forces channel stop. ON permits the most recent non-switch PWA or physical throttle command after debounce and safety checks. |
| 1 | SWSETUP | Wi-Fi setup button | Momentary pushbutton | RS UK, Farnell UK, Rapid Electronics | Enters setup AP/provisioning mode. |
| 6 | Rsw | Switch debounce resistors | 10 kOhm, 1 percent or 5 percent | RS UK, Farnell UK, Mouser UK | Pull-up or pull-down resistors for four channel switches, master enable, and Wi-Fi setup. Use a wiring convention where an open or broken switch input is interpreted as disabled where practical. |
| 6 | Csw | Switch debounce capacitors | 100 nF, X7R, 16 V or higher | RS UK, Farnell UK, Mouser UK | From switch input to GND for RC debounce/noise suppression. Firmware should still require a stable input for about 25 ms to 50 ms. |

## Indicators

| Qty | Reference | Component | Suggested part/specification | Suggested UK suppliers | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | LED5V | Logic power LED | Green LED, panel or PCB | RS UK, Farnell UK, Rapid Electronics | Shows controller logic power. |
| 1 | LEDWIFI | Wi-Fi status LED | Blue LED, panel or PCB | RS UK, Farnell UK, Rapid Electronics | Blink/solid patterns defined in firmware. |
| 4 | LEDCH1-LEDCH4 | Channel on/enabled LEDs | Green LEDs, panel or PCB | RS UK, Farnell UK, Rapid Electronics | Indicates debounced channel switch state and firmware-enabled channel state. Reuses the existing GPIO-expander channel LED allocation; no additional core IC is needed. |
| 4 | LEDFLT1-LEDFLT4 | Channel fault LEDs | Red LEDs, panel or PCB | RS UK, Farnell UK, Rapid Electronics | Prefer direct indication from each driver nFAULT line through a suitable transistor or buffered LED circuit, while the same nFAULT line is also read by the MCP23017. |
| 10 | Rled | LED resistors | 1 kOhm for 3.3 V GPIO LEDs, adjust for chosen LED current | RS UK, Farnell UK, Mouser UK | Keep ESP32 GPIO LED current modest. |

## Logic Power And Regulation

| Qty | Reference | Component | Suggested part/specification | Suggested UK suppliers | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | REG5V | Factory-assembled buck regulator module | 5 V, 1 A or higher, input at least 30 V (36 V preferred), with 2.54 mm through-hole connection pads or wired terminals | Pololu via Pimoroni/The Pi Hut, RS UK, Farnell UK, Mouser UK | Do not buy a bare SMD buck IC. The exact module part number remains open and must be checked for pin pitch, maximum input voltage, thermal derating, and absence of backfeed before purchase. |
| as required | Creg | Buck regulator capacitors | Values per selected buck regulator datasheet | RS UK, Farnell UK, Mouser UK | Use manufacturer layout guidance and keep switching-current loops short. |
| as required | HSreg | Regulator heatsink or thermal pad | Only if required by the selected regulator module or IC | RS UK, Farnell UK, CPC/Farnell | Validate regulator temperature at worst-case logic load. |

LM317 and LM337 regulators are not required for the standard centre-biased digital controller and are deliberately omitted from the default procurement list. If a later bench experiment genuinely needs an adjustable positive auxiliary rail or a negative analogue rail, add those regulators as `DNP` optional circuits with their datasheet resistor networks, protection diodes, capacitors, and heatsinking calculated for that specific use.

## Interconnect, Protection, And Build Hardware

| Qty | Reference | Component | Suggested part/specification | Suggested UK suppliers | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 set | WIREPWR | Power wire | 1.0 mm2 to 1.5 mm2 stranded equipment wire for channel power paths, or another gauge justified by current, length, and installation method | RS UK, Farnell UK, CPC/Farnell | Size by current, length, temperature, and enclosure conditions. Keep channel power returns separate until the intended star point. |
| 1 set | WIRELOGIC | Logic wire | 22-26 AWG stranded wire or ribbon cable | RS UK, Farnell UK, Rapid Electronics | Keep separate from motor wiring where practical. |
| 1 set | TERM | Ferrules/crimps | Bootlace ferrules, spade/FASTON terminals for bridge rectifier, crimp housings | RS UK, Farnell UK, CPC/Farnell | Avoid loose stranded wire in screw terminals. |
| 1 set | MOUNT | Mounting hardware | Standoffs, insulating washers, transformer mounting kit, bridge/heatsink compound | RS UK, Farnell UK, CPC/Farnell | Keep clearance around transformer and hot parts. |
| 1 | LABELS | Safety and channel labels | Printed labels or engraved panel markings | Any UK print supplier | Mark low-voltage AC input, track outputs, channel numbers, stop, and Wi-Fi setup. |

## Suggested Supplier Strategy

- Use Farnell UK or RS UK for transformer, enclosure, terminals, fuses, bridge rectifier, wiring, and safety-related mechanical parts.
- Use Mouser UK or DigiKey UK for the `MCP23017-E/SP`, leaded precision passives, axial TVS diodes, and other exact through-hole parts when UK catalogue stock is thin.
- Use The Pi Hut, Pimoroni, or RS UK for ESP32 development boards and small prototyping modules.
- Use Rapid Electronics or CPC/Farnell for knobs, panel LEDs, switches, stripboard/prototyping supplies, and educational spares.

## Source References

- Espressif ESP32-DevKitC documentation: https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html
- Texas Instruments DRV8876 datasheet: https://www.ti.com/lit/ds/symlink/drv8876.pdf
- Texas Instruments DRV8251A product page/datasheet (surface-mount audit reference only): https://www.ti.com/product/DRV8251A
- Texas Instruments ADS1015 datasheet: https://www.ti.com/lit/ds/symlink/ads1015.pdf
- Texas Instruments ADS1115 datasheet: https://www.ti.com/lit/ds/symlink/ads1115.pdf
- Microchip MCP23017 product page/datasheet: https://www.microchip.com/en-us/product/mcp23017
- Adafruit ADS1115 breakout product 1085: https://www.adafruit.com/product/1085
- The Pi Hut M5Stack ATOMIC H-Bridge Driver Base, SKU A092: https://thepihut.com/products/atomic-h-bridge-driver-base-drv8876
- M5Stack ATOMIC H-Driver Base documentation, SKU A092: https://docs.m5stack.com/en/atom/atom_hdriver
- Pololu DRV8874 carrier item 4035: https://www.pololu.com/product/4035
- Pololu MC33926 carrier item 1212: https://www.pololu.com/product/1212
- Pololu MPQ6612A carrier with fitted connectors, item 5286: https://www.pololu.com/product/5286
- Pololu TB9051FTG carrier item 2997: https://www.pololu.com/product/2997
- Pololu DRV8256E/P carrier item 4038/4039: https://www.pololu.com/product/4038
- Pololu DRV8876 carrier item 4036 (mechanical fit but inadequate continuous-current margin): https://www.pololu.com/product/4036
- RS UK MCP23017 example: https://uk.rs-online.com/web/p/io-expanders/0403806
- Farnell UK toroidal transformers: https://uk.farnell.com/c/transformers/toroidal-power-transformers
- Farnell UK Multicomp Pro MCTA120/12 120 VA, 2 x 12 V example: https://uk.farnell.com/multicomp-pro/mcta120-12/transformer-toroidal-2-x-12v-120va/dp/9530517
- Farnell MCTA series datasheet: https://www.farnell.com/datasheets/3169994.pdf
- Farnell UK KBPC2504 bridge rectifier example: https://uk.farnell.com/multicomp-pro/kbpc2504/diode-bridge-rect-1-ph-400v-module/dp/2675387
- Farnell UK Panasonic 2,200 uF 50 V capacitor example: https://uk.farnell.com/panasonic/eca1hm222e/cap-alumn-elec-2200uf-50vdc-radial/dp/4703942
- Farnell UK Bourns 10 kOhm centre-detent potentiometer example: https://uk.farnell.com/bourns/ptv09a-4225f-b103/potentiometer-10k-0-05w-20-panel/dp/2663537
- RS UK potentiometer catalogue/example: https://uk.rs-online.com/web/p/potentiometers/7377833
- Littelfuse TVS diode guidance: https://www.littelfuse.com/assetdocs/tvs-diode-overview-application-note?assetguid=26685cec-30be-4b68-b9f2-6956384c9129
- Littelfuse PolySwitch resettable PPTC devices: https://www.littelfuse.com/products/fuses-overcurrent-protection/polyswitch-resettable-pptc-devices
