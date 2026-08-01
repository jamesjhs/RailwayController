# Four-Output PWA-Controlled DC Controller Components List

This is a research bill of materials for a custom ESP32-hosted PWA controller for four conventional analogue DC model railway outputs. DCC packet generation and DCC booster planning have been removed from this design.

This is not a build-ready certified design. It is a component architecture for feasibility work, schematic planning, bench testing, and risk review. The only retained assumptions from the earlier RailwayController work are:

- the AC toroidal transformer;
- the ESP32 WROOM DevKit 1 board;
- the existing buck-converter approach for logic power.

Everything else should be selected for a reliable DC-only controller.

## Design Target

The device should provide a locally hosted Progressive Web App served by the ESP32. The PWA should operate as the main throttle, configuration, status, and diagnostics surface.

Each of the four track outputs should provide:

- reversible analogue DC control using an H-bridge;
- variable speed using PWM with measured-bus duty caps;
- an 18-20 V unloaded motor bus for headroom, while the normal locomotive profile caps track output to about 12 V effective;
- acceleration and deceleration ramps;
- short-circuit and stall protection;
- visible enabled/fault/power state;
- safe default-off behaviour during boot, reset, Wi-Fi loss, and brownout.

The 18-20 V target applies to the raw motor bus after rectification and smoothing. It should not be treated as a normal full-throttle rail voltage. Firmware must compute the duty cap from measured bus voltage, and any old-locomotive profile that exceeds the normal 12 V effective cap should be deliberately enabled, current-limited, ramp-limited, and thermally supervised.

## DCC Removed From Scope

DCC is not part of this BOM. Do not include DCC packet scheduler hardware, DCC programming output, RailCom detection, DCC booster districts, DCC packet timing references, or decoder programming support in the first build.

This keeps the device focused on the achievable problem: reliable four-output DC motor control from a locally hosted ESP32 PWA.

## Architecture Summary

| Subsystem | Preferred component class | Purpose | Notes |
| --- | --- | --- | --- |
| Controller | ESP32 WROOM DevKit 1 | Hosts PWA, Wi-Fi setup, command API, DC control loop, diagnostics | Use hardware PWM peripherals for output; keep browser timing out of motor control. |
| Power source | Existing isolated AC toroidal transformer | Provides low-voltage isolated AC supply | Target about 18-20 V DC unloaded after rectification/smoothing; measure no-load and full-load secondary voltage before selecting capacitors, TVS, and driver ratings. |
| Rectification | Bridge rectifier modules | Create DC motor buses from transformer secondaries | Use one rectifier per secondary/bus; current and heat must be rated for the chosen track current and capacitor inrush. |
| Bulk energy storage | Ripple-rated electrolytic capacitor banks plus ceramic bypassing | Smooth rectified buses and support motor transients | Too much capacitance increases inrush and fault energy. |
| Logic regulation | Existing buck converters | Produces stable 5 V/3.3 V logic rails | Confirm input-voltage rating exceeds worst rectified transformer voltage plus motor transients. |
| Track power driver | Protected brushed-DC H-bridge carriers | Generate rail polarity and PWM speed control for four independent outputs | Must tolerate inductive loads, dirty track, derailments, and stalls. |
| Current measurement | Driver current-sense output, shunt amplifier, or comparator plus ADC telemetry | Detects stalls/shorts and reports load to the PWA | Hardware limiting should act before slow telemetry. |
| Bus voltage measurement | Resistor divider into protected ADC input | Lets firmware compute DC duty cap and detect low/high bus | Must be scaled and protected for worst bus voltage; normal full-throttle cap is about 12 V effective. |
| Protection | Fuse/PPTC/e-fuse, TVS, snubbers, thermal sensing | Limits fault energy and voltage spikes | Short handling should latch visibly and require deliberate reset. |
| User controls | Emergency stop, track enable, setup button, status LEDs | Provides physical safety and setup control independent of PWA | Emergency stop should inhibit track energy without relying only on web UI. |
| Connectors and enclosure | Touch-safe terminals, strain relief, ventilation, separation | Makes the educational build mechanically safe | No mains-side transformer wiring should be exposed to learners. |

## Core Components

| Qty | Reference | Component | Suggested specification | Reason |
| --- | --- | --- | --- | --- |
| 1 | MCU1 | ESP32 WROOM DevKit 1 | Genuine or well-documented DevKit with accessible GPIO, USB programming, stable 3.3 V regulator | Required retained controller board. |
| 1 | T1 | Isolated toroidal transformer | Existing AC toroidal transformer, preferably dual secondary and sized for intended current | Required retained power source. Keep mains wiring outside the learner-facing PCB/enclosure area unless built by a competent person. |
| 1 | REG5V | Buck converter | Existing buck module, input rating above measured no-load DC bus and transients, output 5 V at logic load with thermal margin | Required retained regulator approach. |
| 1 | REG3V3 or DevKit regulator | 3.3 V logic supply | Use DevKit regulator from 5 V unless a validated external 3.3 V rail is selected | Avoid backfeeding the DevKit. |
| 2 | BR1, BR2 | Bridge rectifier | At least 2x expected continuous current for the two channels on that bus, 50 V or higher, heatsinkable | Creates two DC buses: channels 1-2 and channels 3-4. |
| 2 banks | CBUS1, CBUS2 | Bulk capacitor banks | 50 V ripple-rated electrolytic banks sized after transformer measurement | Smooth rectified AC on both motor buses; start conservatively to reduce inrush. |
| 2 | TVS_BUS1, TVS_BUS2 | Bus TVS diodes | Standoff above measured no-load bus, clamp below H-bridge maximum | Suppress motor and wiring transients on both buses. |
| 2 | FSEC1, FSEC2 | Secondary fuses | Sized below transformer secondary, rectifier, switch, and wiring limits | Protect both low-voltage AC feeds. |
| 4 | FTRACK/eFuse | Track output protection | Fast electronic current limit plus replaceable fuse or resettable protection per output | Handles derailment and rail short events independently on all four outputs. |

## Track Driver Options

The track driver is the key component. For this DC-only design, it should be selected as a protected brushed-DC motor driver, not a DCC booster.

| Option | Description | Strengths | Risks | Recommendation |
| --- | --- | --- | --- | --- |
| Integrated smart H-bridge carrier | DRV8874/DRV8876/DRV8256/DRV8251A-class module with current sense, fault output, and thermal protection | Good educational fit, compact, supports reversible PWM control | Carrier thermal performance may be below IC headline rating; exact current-limit method varies | Best first prototype path. |
| Discrete MOSFET H-bridge | Gate driver plus MOSFETs, current shunt, comparator, thermal design | Best long-term performance and repairability | More layout and protection work; easier to make unsafe mistakes | Defer until a carrier-based prototype proves requirements. |
| Relay polarity plus low-side PWM | Relay reverses polarity and MOSFET controls speed | Conceptually simple | Relay direction changes need careful interlock; less elegant braking/coast control | Possible educational fallback, not preferred. |
| L298N/L298P module | Older bipolar H-bridge modules common in hobby builds | Cheap and familiar | High voltage loss, heat, weak telemetry, poor modern protection | Reject except as a throwaway learning demo. |

## Recommended Four-Output BOM

| Qty | Reference | Component | Suggested specification | Notes |
| --- | --- | --- | --- | --- |
| 4 | UDRV1-UDRV4 | Track H-bridge drivers | Protected brushed-DC H-bridge carriers, 4.5-37 V or better, current sense, fault output, active current regulation preferred | Must tolerate an 18-20 V unloaded bus plus transients. Validate current limit and thermal behaviour on each output with dummy loads before track use. |
| 4 | CMP_FAST1-CMP_FAST4 | Optional fast current-trip comparators | Current sense to hardware shutdown latch, response target in microseconds to low milliseconds | Use if the driver modules' own current regulation/fault response is not sufficient. |
| 4 or 1 quad | LATCH_FAULT1-LATCH_FAULT4 | Hardware fault latches/gates | Logic latch, supervisor, or four-channel latch that disables driver enable until ESP32/user reset | Prevents automatic re-energising after a hard short on any output. |
| 4 | RSENSE1-RSENSE4 | Current-sense resistors or driver sense outputs | Sized for track current and comparator/ADC range | Use Kelvin routing if using discrete shunts. |
| 2 | ADC_BUS1, ADC_BUS2 | ADC input paths | Resistor divider and filter for each VM bus voltage | Lets firmware compute DC duty caps and detect supply faults for both motor buses. |
| 4 channels | ADC_CUR1-ADC_CUR4 | ADC/current telemetry | ESP32 ADC1 inputs or a 4-channel external ADC if resolution/noise requires it | Telemetry for PWA display and slow supervision on every output. |
| 2 | IOX1, IOX2 | GPIO expanders | MCP23017-class I2C expanders if following the KiCad panel/control plan | Covers nSLEEP, nFAULT, LEDs, and switch inputs without exhausting ESP32 GPIO. |
| 4 | GATE_EN1-GATE_EN4 | Track output enable interlocks | Normally-off driver enable path or solid-state gate per output | Guarantees all outputs remain off during boot/reset/brownout. |
| 1 | SW_ESTOP | Emergency stop | Latching low-voltage switch that disables driver enable/gate | Prefer a direct hardware inhibit path. |
| 1 | SW_MASTER_EN | Master track enable | Maintained switch, fail-safe input | Prevents surprise movement after boot or firmware update. |
| 4 | SW_CH1_EN-SW_CH4_EN | Channel enable switches | Maintained switches, fail-safe inputs | Allows each output to be physically disabled independently. |
| 1 | SW_SETUP | Wi-Fi/setup button | Momentary button to enter provisioning mode | Required for headless PWA device. |
| 12+ | LEDs | Power, Wi-Fi/app, four track enabled, four channel fault, global fault, optional bus indicators | Panel LEDs with calculated resistors | Keep status readable without opening the PWA. |
| 4 sets | JTRACK1-JTRACK4 | Track terminals | Touch-safe, strain-relieved, rated above current | Use real terminals, not breadboard or Dupont wiring. |
| 1 set | ENC/WIRE | Enclosure and wiring | Vented insulated enclosure, ferrules, separate power/logic harnessing | Keep track current out of light headers and logic wiring. |

## Optional Later Expansion Components

| Component | When to add | Why not in first prototype |
| --- | --- | --- |
| Physical throttle knobs | After PWA control model is stable | Add ADC filtering and authority arbitration. |
| External ADC | If ESP32 ADC noise/resolution is inadequate | More parts and I2C complexity; may be worthwhile for current telemetry. |
| GPIO expander | If panel controls/LEDs exceed available pins | Avoid until I/O count justifies it. |
| Occupancy/load detection | After current telemetry is stable | Needs reliable low-current detection without false trips. |

## Software Components

| Component | Purpose |
| --- | --- |
| ESP32 web server | Serves the PWA app shell, manifest, icons, configuration pages, and local API. |
| Service worker | Caches the PWA shell so the throttle UI remains available during local network hiccups. |
| WebSocket or low-latency local API | Streams throttle commands, emergency stop, enable state, and live telemetry. |
| Authoritative state machine | Lives on the ESP32; the browser reflects state but does not own safety state. |
| DC controller | Maps speed/direction to H-bridge polarity and PWM duty, with ramps, measured-bus duty cap, and current limit. Normal profile caps full throttle to about 12 V effective. |
| Fault manager | Handles fast-trip input, driver fault, current over-limit, thermal warning, brownout, watchdog, and user acknowledgement. |
| Persistent config | Stores Wi-Fi credentials, locomotive profiles, channel name, duty cap, current limit, old-locomotive profile allowance, and safe defaults only after deliberate save. |

## Component-Level Comparison With The Earlier Design

| Component area | Earlier analogue design | New simplified DC design | Component impact |
| --- | --- | --- | --- |
| Transformer | Reused as two supplies for four DC channels | Reused as two isolated sources for four protected DC outputs | Keep if it produces an acceptable 18-20 V unloaded DC bus after rectification, but remeasure voltage/current before choosing duty caps and protection. |
| ESP32 DevKit | PWM controller plus PWA host | PWA host, DC controller, state machine, fault authority | Keep; timing demands are now realistic. |
| Buck converters | Logic supply | Logic supply | Keep if input-voltage and thermal margins survive measured bus conditions. |
| Track drivers | Four DC H-bridge motor channels | Four protected DC H-bridge outputs | Keep four drivers; validate one channel thoroughly before repeating test results across all channels. |
| Physical throttles | Core control surface | Optional physical input alongside PWA control | Populate four only if the front panel will include manual throttles. |
| GPIO expanders/external ADC | Needed for many panel inputs and four current channels | Useful for LEDs, switch inputs, and cleaner four-channel telemetry | Include when implementing the KiCad four-output panel/control plan. |
| Per-channel fuses | Four output protectors | Four output protectors | Keep one independent fuse/eFuse path per output. |
| KiCad/veroboard assumptions | Logic stripboard plus off-board high current | Logic stripboard remains possible; high current still needs supported wiring | Treat veroboard as logic-only. |

## Component Feasibility Analysis

The retained transformer, ESP32 DevKit, and buck converters are plausible for a four-output DC-only design if measured limits match the target current. The deciding repeated component is now a protected H-bridge channel rather than a DCC-capable booster.

Feasibility by component group:

- `High confidence`: ESP32-hosted PWA, Wi-Fi setup, local API, buck-derived logic power, panel LEDs, emergency stop input.
- `Medium confidence`: four-channel DC control through protected H-bridges, bus-voltage measurement, current telemetry, mode-state persistence.
- `Needs bench proof`: exact current-limit behaviour, H-bridge thermal rise, short-circuit response, motor EMI, ADC noise, boot/reset output disable, and total transformer loading with multiple outputs active.
- `Defer`: occupancy/load detection and any physical throttle arbitration beyond the defined four-channel panel plan.

Recommended component strategy:

```text
Buy enough hardware for four protected DC outputs, but commission one channel first.
Prove both rectified buses reach the intended 18-20 V unloaded range and prove the buck converters first.
Prove PWM with dummy loads on each channel.
Verify the normal 12 V effective track cap before locomotive tests.
Prove current limiting and short handling per output.
Only then connect known analogue locomotives.
```

## Source References

- Espressif ESP32 technical reference: https://documentation.espressif.com/esp32_technical_reference_manual_en.pdf
- MDN Progressive Web Apps: https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps
- Texas Instruments DRV8876 datasheet: https://www.ti.com/lit/ds/symlink/drv8876.pdf
- Texas Instruments DRV8251A product page: https://www.ti.com/product/DRV8251A
- Littelfuse TVS diode guidance: https://www.littelfuse.com/assetdocs/tvs-diode-overview-application-note?assetguid=26685cec-30be-4b68-b9f2-6956384c9129
- Littelfuse PolySwitch resettable PPTC devices: https://www.littelfuse.com/products/fuses-overcurrent-protection/polyswitch-resettable-pptc-devices
