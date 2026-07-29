# RailwayController Four-Channel Components List

This bill of materials is for the centre-biased physical controller design: four rotary controls, each with centre stop, anti-clockwise reverse, and clockwise forward. It is a draft procurement list for bench prototyping and design validation, not a certified production parts list.

UK supplier suggestions prioritise established distributors with traceable parts: RS UK, Farnell UK, Mouser UK, DigiKey UK, Rapid Electronics, CPC/Farnell, and The Pi Hut. Equivalent parts are acceptable only when their datasheets meet or exceed the listed ratings.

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
| 1 | ADC1 | External I2C ADC module or IC | ADS1015 or ADS1115, 4-channel, 3.3 V compatible | The Pi Hut, Pimoroni, Mouser UK, DigiKey UK, RS UK | Reads four motor-current feedback signals. ADS1015 is faster; ADS1115 is higher resolution. |
| 2 | IOX1-IOX2 | I2C GPIO expanders | MCP23017, 16-bit, 3.3 V compatible, configured with different I2C addresses | RS UK, Farnell UK, Mouser UK, DigiKey UK, The Pi Hut | Handles LEDs, debounced switches/buttons, channel nSLEEP controls, and nFAULT inputs without using ESP32 boot-strapping pins. |
| 1 | PCB1 | Prototype PCB or custom PCB | 2 oz copper preferred for power areas, or separate control PCB plus bus wiring | JLCPCB, PCBWay, Aisler, local UK PCB services | Keep track-power routes short, wide, and mechanically secure. Breadboard only the logic, never the track-power path. |
| 1 | ENC1 | Enclosure | Vented ABS or polycarbonate enclosure with space for transformer, heatsinks, wiring, and strain relief | RS UK, Farnell UK, CPC/Farnell | If mains transformer is inside, use proper cord grip, fuse holder, earth/insulation practice, and competent-person assembly. |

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
| 4 | U1-U4 | Protected H-bridge motor driver | TI DRV8876 or DRV8251A class protected H-bridge, configured for up to 2.5 A/channel and thermally validated. | Mouser UK, DigiKey UK, Farnell UK, RS UK where stocked | Suitable for one old/unknown locomotive per channel, or two measured low-current modern locomotives only when combined current remains safely below the configured limit. |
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
| 4 | RV1-RV4 | Centre-detent throttle potentiometer | 10 kOhm linear, 1-turn, centre detent, panel or PCB mount | Farnell UK Bourns PTV09A-4225F-B103, RS UK Bourns/RS PRO centre-detent pots, Mouser UK Bourns centre-detent range, Rapid Online Alps 10k detent pot | Wire as voltage dividers from 3.3 V to GND, wiper into ADC1. Centre detent becomes stop. Firmware should ignore small ADC noise and only let the pot retake authority after deliberate movement beyond the takeover threshold. |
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
| 1 | REG5V | Buck regulator | 5 V, 1 A or higher, input at least 30 V, preferably 36 V or higher | Pololu via Pimoroni/The Pi Hut, RS UK, Farnell UK, Mouser UK | Preferred for ESP32 efficiency. Feed ESP32 5 V/VIN according to board documentation. |
| 1 | ULM317 | LM317 auxiliary regulator | LM317T or equivalent TO-220 | RS UK, Farnell UK, Mouser UK, DigiKey UK | Optional low-current adjustable auxiliary rail, typically 9-10 V from this bus unless bench measurements prove 12 V regulation has enough dropout margin. Heatsink from calculation. |
| 1 | ULM337 | LM337 negative regulator | LM337T or equivalent TO-220 | RS UK, Farnell UK, Mouser UK, DigiKey UK | Optional/DNP for later analogue experiments. Not needed for centre-biased pot throttles. |
| 2 | Dreg | Regulator protection diodes | 1N400x or 1N5819, as required by LM317/LM337 datasheet | RS UK, Farnell UK, Rapid Electronics | Protects regulator during capacitor discharge. |
| 4 | Creg | Regulator capacitors | Values per regulator/buck datasheets | RS UK, Farnell UK, Mouser UK | Use manufacturer layout guidance. |
| 2 | HSreg | Heatsinks | TO-220 clip-on or bolted heatsink as calculated | RS UK, Farnell UK, CPC/Farnell | Required if linear regulator dissipation is significant. |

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
- Use Mouser UK or DigiKey UK for TI motor-driver ICs, precision passives, TVS diodes, and current-sense parts when UK catalogue stock is thin.
- Use The Pi Hut, Pimoroni, or RS UK for ESP32 development boards and small prototyping modules.
- Use Rapid Electronics or CPC/Farnell for knobs, panel LEDs, switches, stripboard/prototyping supplies, and educational spares.

## Source References

- Espressif ESP32-DevKitC documentation: https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html
- Texas Instruments DRV8876 datasheet: https://www.ti.com/lit/ds/symlink/drv8876.pdf
- Texas Instruments DRV8251A product page/datasheet: https://www.ti.com/product/DRV8251A
- Texas Instruments ADS1015 datasheet: https://www.ti.com/lit/ds/symlink/ads1015.pdf
- Texas Instruments ADS1115 datasheet: https://www.ti.com/lit/ds/symlink/ads1115.pdf
- Microchip MCP23017 product page/datasheet: https://www.microchip.com/en-us/product/mcp23017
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
