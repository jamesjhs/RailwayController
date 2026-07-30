# Four-Channel Centre-Biased Circuit Diagram

This diagram shows the intended electrical architecture for four centre-biased variable-resistor throttles. The physical assembly target is 0.1 inch (2.54 mm) stripboard/veroboard for logic, with separately supported heavy wiring and terminals for track power. No loose surface-mount component is to be hand-soldered. Factory-assembled ESP32, ADC, regulator, and motor-driver modules may be used only through their 2.54 mm through-hole headers or wired power terminals.

The motor-driver block is currently unresolved under these construction constraints. The formerly suggested bare DRV8876/DRV8251A parts are surface mount and are not permitted. The diagram remains an architecture and must not be treated as a build-ready wiring plan until a carrier module meeting the 2.5 A current-limit, continuous-current, thermal, bus-voltage, and 3.3 V interface requirements is selected.

## Top-Level Circuit

```mermaid
flowchart LR
    ACIN["Certified 120 VA toroidal transformer<br/>2 x isolated 12 V secondaries"]
    F0["FAC1-FAC2 secondary fuses<br/>plus FCH1-FCH4 channel protection"]
    SWMAIN["SWMAIN 4-pole low-voltage<br/>AC main power switch"]
    NTC["NTC1-NTC2 / pre-charge<br/>inrush limiters"]
    BR["BR1-BR2 two-channel<br/>10 A+ bridge rectifiers"]
    BUSA["VM_BUS_A<br/>channels 1-2<br/>approx. 16-21 V normal"]
    BUSB["VM_BUS_B<br/>channels 3-4<br/>approx. 16-21 V normal"]
    CBANK["CbulkA/CbulkB<br/>one bank per two-channel bus"]
    TVS["TVS1/TVS2 across buses<br/>selected after bus measurement"]
    BLEED["Rbleed1/Rbleed2<br/>bus discharge"]
    BUCK["REG5V buck regulator<br/>5 V >= 1 A"]
    ESP["ESP32-WROOM DevKit v1<br/>3.3 V logic"]
    ADC["ADS1015/ADS1115 I2C ADC<br/>current telemetry"]
    IOX1["MCP23017 IOX1<br/>nSLEEP, nFAULT, channel LEDs"]
    IOX2["MCP23017 IOX2<br/>debounced switches, buttons, status LEDs"]

    ACIN --> F0 --> SWMAIN --> NTC --> BR
    BR --> BUSA
    BR --> BUSB
    BUSA --> CBANK
    BUSB --> CBANK
    BUSA --> TVS
    BUSB --> TVS
    BUSA --> BLEED
    BUSB --> BLEED
    BUSA --> BUCK --> ESP
    ESP <-->|SDA/SCL| ADC
    ESP <-->|SDA/SCL| IOX1
    ESP <-->|SDA/SCL| IOX2

    BUSA --> FCH1["FCH1 channel fuse/PPTC<br/>2.5 A max channel limit"] --> DRV1["U1 protected H-bridge carrier channel 1<br/>exact 2.54 mm-header module TBD"] --> TRK1["JTRK1 track 1"]
    BUSA --> FCH2["FCH2 channel fuse/PPTC<br/>2.5 A max channel limit"] --> DRV2["U2 protected H-bridge carrier channel 2<br/>exact module TBD"] --> TRK2["JTRK2 track 2"]
    BUSB --> FCH3["FCH3 channel fuse/PPTC<br/>2.5 A max channel limit"] --> DRV3["U3 protected H-bridge carrier channel 3<br/>exact module TBD"] --> TRK3["JTRK3 track 3"]
    BUSB --> FCH4["FCH4 channel fuse/PPTC<br/>2.5 A max channel limit"] --> DRV4["U4 protected H-bridge carrier channel 4<br/>exact module TBD"] --> TRK4["JTRK4 track 4"]

    ESP -->|IN1/IN2 PWM| DRV1
    ESP -->|IN1/IN2 PWM| DRV2
    ESP -->|IN1/IN2 PWM| DRV3
    ESP -->|IN1/IN2 PWM| DRV4
    IOX1 -->|nSLEEP| DRV1
    IOX1 -->|nSLEEP| DRV2
    IOX1 -->|nSLEEP| DRV3
    IOX1 -->|nSLEEP| DRV4
    DRV1 -->|nFAULT| IOX1
    DRV2 -->|nFAULT| IOX1
    DRV3 -->|nFAULT| IOX1
    DRV4 -->|nFAULT| IOX1
    DRV1 -->|IPROPI| ADC
    DRV2 -->|IPROPI| ADC
    DRV3 -->|IPROPI| ADC
    DRV4 -->|IPROPI| ADC
```

## Centre-Biased Throttle Inputs

Each channel uses one 10 kOhm linear centre-detent potentiometer wired as a 3.3 V divider. The centre detent is calibrated in firmware as stop. Anti-clockwise is reverse; clockwise is forward.

```text
3.3 V ---- RVx end A
             |
             < 10 kOhm linear centre-detent potentiometer
             |
GND   ---- RVx end B

RVx wiper ---- 1 kOhm ---- ESP32 ADC1 pin
                         |
                       100 nF
                         |
                        GND
```

Suggested ADC1 pin allocation:

| Channel | Potentiometer | ESP32 ADC1 pin | Function |
| --- | --- | --- | --- |
| 1 | RV1 | GPIO32 | Reverse/stop/forward speed demand |
| 2 | RV2 | GPIO33 | Reverse/stop/forward speed demand |
| 3 | RV3 | GPIO34 | Reverse/stop/forward speed demand |
| 4 | RV4 | GPIO35 | Reverse/stop/forward speed demand |

GPIO34 and GPIO35 are input-only, which is fine for analogue throttle inputs.

Firmware mapping:

```text
0.00 V to 1.45 V  = reverse, scaled by distance from centre
1.45 V to 1.85 V  = stop deadband
1.85 V to 3.30 V  = forward, scaled by distance from centre
```

The exact centre voltage must be measured and stored per channel because real potentiometers have tolerance.

Noise and arbitration requirements:

- Keep potentiometer wiring short, or use paired signal/ground wiring if the front panel is remote from the PCB.
- Route potentiometer wiring away from H-bridge outputs, transformer wiring, and track wiring.
- The 1 kOhm / 100 nF network provides input protection and analogue low-pass filtering at the ESP32 ADC pin.
- Firmware should oversample or median-filter ADC readings, then apply light smoothing.
- A centre stop deadband handles normal control feel. A wider takeover threshold handles control arbitration, so PWA-selected values are not overruled by ADC jitter or by a physical knob that has not been deliberately moved.

## Debounced Channel Enable Switches

Each channel has a maintained physical on/off switch. These switches are safety gates rather than throttle sources: off forces stop, on allows the last meaningful PWA or physical throttle command to continue after debounce and safety checks.

Recommended fail-safe active-low wiring for each channel switch:

```text
3.3 V ---- 10 kOhm ---- MCP23017 input
                            |
                          100 nF
                            |
                           GND

MCP23017 input ---- switch ---- GND
```

With this arrangement, switch closed reads low and means channel enabled; switch open reads high and means channel disabled. A broken switch wire therefore tends toward disabled rather than enabled. Firmware should invert the logic, require a stable input for about 25 ms to 50 ms, and treat any invalid or rapidly changing switch state as disabled.

If bench testing shows false switching from long panel wiring or motor noise, add one or more of the following before committing the PCB:

- Schmitt-trigger buffering between the RC switch node and the MCP23017 input.
- Twisted signal/ground pairs or shielded panel cable for switch and potentiometer wiring.
- Ferrite beads or common-mode suppression on panel harnesses.
- Separate panel ground return joined at the logic star point rather than sharing track-current return wiring.

## One Track Channel

Repeat this block four times.

```text
VM bus + ---- FCHx ---- protected H-bridge VM
GND bus ------------+- protected H-bridge GND
                   |
                  star ground return

ESP32 GPIO IN1x ---- 220R ---- H-bridge IN1 / PWM
ESP32 GPIO IN2x ---- 220R ---- H-bridge IN2 / DIR
MCP23017 GPIO SLPx ---- 220R ---- H-bridge enable / nSLEEP
H-bridge enable/nSLEEP also has a pull-down so outputs stay disabled during ESP32 boot.

H-bridge nFAULT ---- 10k pull-up to 3.3 V ---- MCP23017 GPIO fault input

H-bridge current-sense output ---- 1k ---- ADS1015/ADS1115 Ax
                         |
                       1-10 nF
                         |
                        GND

H-bridge current-limit setting ---- fixed resistor / trimmer / module configuration
                                    Set current regulation from the chosen driver datasheet.

H-bridge OUT1 ---- JTRKx rail A
H-bridge OUT2 ---- JTRKx rail B

Local at H-bridge:
VM to GND: 470-1000 uF electrolytic, 50 V
VM to GND: 100 nF ceramic, close to pins
```

For the standard build, each factory-assembled H-bridge carrier must be configured for no more than `2.5 A` per channel and thermally validated at the expected sustained current. Bare `DRV8876` and `DRV8251A` devices are excluded because their surface-mount packages and thermal pads require a designed PCB. No currently documented carrier is approved for purchase: the mechanically suitable Pololu DRV8876 carrier is only rated about 1.3 A continuous without added cooling, while the 2.6 A Pololu TB9051FTG carrier does not provide the required adjustable 2.5 A hardware limit and has a 5 V diagnostic interface that would require adaptation.

## Recommended Standard Operating Envelope

The standard educational build should be designed around:

```text
4 independent channels
1 old or unknown locomotive per channel by default
up to 2 measured low-current modern locomotives per channel as an exception
2.5 A maximum electronic current limit per channel
1.5 A initial default channel limit until measurements are complete
1 x 120 VA, 2 x 12 V toroidal transformer
one isolated secondary per two channels
per-secondary rectification/smoothing plus per-channel fusing, driver, and track terminals
```

This gives children up to four independently controllable moving groups while keeping short-circuit energy within the intended standard-current design. If two locomotives are placed on one channel, the PWA should require that channel to be marked as `multi-loco`, should show that both locomotives will share the same movement, and should apply a conservative ramp/current profile.

## Suggested ESP32 Pin Map

This pin map avoids ADC2 for analogue controls and avoids common boot-strapping pins for outputs where practical. Confirm against the exact DevKit v1 board silkscreen before wiring.

| Function | ESP32 GPIO |
| --- | --- |
| Throttle 1 ADC | GPIO32 |
| Throttle 2 ADC | GPIO33 |
| Throttle 3 ADC | GPIO34 |
| Throttle 4 ADC | GPIO35 |
| I2C SDA to ADS1015/ADS1115 | GPIO21 |
| I2C SCL to ADS1015/ADS1115 | GPIO22 |
| Channel 1 IN1 | GPIO16 |
| Channel 1 IN2 | GPIO17 |
| Channel 2 IN1 | GPIO18 |
| Channel 2 IN2 | GPIO19 |
| Channel 3 IN1 | GPIO23 |
| Channel 3 IN2 | GPIO25 |
| Channel 4 IN1 | GPIO26 |
| Channel 4 IN2 | GPIO27 |
| MCP23017 interrupt, optional | GPIO36 with external pull-up |

MCP23017 suggested allocation:

IOX1 handles driver control and high-priority channel status.

| Function | MCP23017 pin group |
| --- | --- |
| Channel 1-4 nSLEEP | GPA0-GPA3 |
| Channel 1-4 nFAULT | GPA4-GPA7 |
| Channel 1-4 on/enabled LEDs | GPB0-GPB3 |
| Channel 1-4 fault LEDs or buffered fault indicators | GPB4-GPB7 |

IOX2 handles front-panel switch inputs and general status.

| Function | MCP23017 pin group |
| --- | --- |
| Channel 1-4 enable switches | GPA0-GPA3 |
| Emergency stop release/re-arm input | GPA4 |
| Master track enable | GPA5 |
| Wi-Fi setup | GPA6 |
| Spare guarded/service input | GPA7 |
| Wi-Fi ready/setup status LED | GPB0 |
| Logic/app status LEDs or future indicators | GPB1-GPB7 |

Use hardware pull-downs on every H-bridge `nSLEEP` line so all drivers remain disabled while the ESP32 and I/O expander boot.

Channel fault LEDs should be driven from the corresponding `nFAULT` signals through suitable buffering or LED-resistor circuits, while those same fault lines are read by `GPA4-GPA7`.

The power LED does not need a GPIO pin. Wire it from the regulated 5 V or 3.3 V logic rail through a calculated resistor so it indicates that the controller electronics are powered. If a separate VM bus indicator is fitted, use a resistor sized for the worst-case rectified bus voltage and power dissipation.

The Wi-Fi setup pushbutton and Wi-Fi ready LED fit on IOX2. The four channel on/enabled LEDs fit on IOX1. This keeps the requested indicators and setup control within the existing two-MCP23017 core design.

## Physical Power Switch And Surge Control

Use the main physical power switch on the isolated low-voltage AC secondary, before the bridge rectifier and bulk capacitors:

```text
certified isolated 12 V AC secondary
    |
    v
F0 low-voltage fuse, close to entry connector
    |
    v
SWMAIN DPST switch, breaks both secondary conductors
    |
    v
NTC1 or pre-charge inrush limiter
    |
    v
BR1 bridge rectifier
    |
    v
VM bus bulk capacitors, TVS clamp, bleed resistor
```

Reasons for this order:

- The fuse protects the internal low-voltage wiring and switch feed.
- Switching the isolated AC secondary keeps mains outside the educational controller and is easier on contacts than switching the DC bus.
- The inrush limiter sits after the switch so the bulk capacitors charge through it at every cold turn-on.
- The TVS remains on the rectified VM bus where it can clamp motor and wiring transients close to the drivers.
- The bleed resistor discharges the bulk capacitors after switch-off.

If bench testing shows turn-off contact arcing or resets caused by switching noise, add a suitably rated RC snubber or bidirectional low-voltage TVS/MOV across the switched isolated AC input, selected from manufacturer data for the measured transformer and load.

## Control Logic

The ESP32 should treat every channel as a state machine:

```text
load saved channel profile, or Fairly Old OO Motor default
apply profile frequency, duty cap, current limit, and ramp settings
read debounced channel enable switch
read filtered throttle ADC
calibrate centre and apply stop deadband
read PWA command stream
if PWA profile command changed:
    validate profile against safe bounds
    save profile only after deliberate user action
    apply new PWM frequency/ramp/current settings at safe transition point
if PWA speed/direction command changed:
    active_source = pwa
    physical_baseline = current filtered throttle value
    commanded direction/speed = PWA value
if active_source == pwa and physical throttle moves beyond takeover threshold:
    active_source = physical
if active_source == physical:
    commanded direction/speed = filtered physical throttle value
if channel enable switch is off:
    commanded speed = zero
    channel output disabled
if direction changes:
    ramp PWM to zero
    wait motor settle delay
    change H-bridge direction
    ramp to requested speed
if nFAULT active or current exceeds threshold:
    set channel PWM to zero
    assert nSLEEP if required
    latch fault until user acknowledges
```

Hardware current limiting must be set at the driver. Firmware current telemetry is secondary supervision and user feedback, not the primary safety mechanism.

The source-arbitration rule is deliberately simple: the most recent meaningful PWA or physical throttle action persists. Physical potentiometer noise below the takeover threshold is ignored for authority changes, so a software-selected speed is not immediately overruled by a nearby knob position. Emergency stop, channel switch off, detected faults, brownout, and watchdog failure override this rule.

Expose these values in serial diagnostics and the PWA engineering/status view during bench development:

- raw ADC value
- filtered ADC value
- calibrated centre value
- current active source
- selected locomotive/PWM profile
- selected acceleration profile
- physical takeover threshold
- last takeover reason
- debounced channel switch state
- commanded duty and actual ramped duty
- PWM frequency
- acceleration/deceleration ramp target
- H-bridge `nFAULT`
- measured current feedback
- measured VM bus voltage

Before PCB commitment, test at least these physical/software edge cases:

- PWA sets a nonzero speed while the physical pot is near a different value; pot noise must not retake authority.
- Physical pot is deliberately moved after PWA control; physical control must retake authority only after the takeover threshold is crossed for several consecutive samples.
- Channel switch bounces during ON/OFF; only one debounced state transition should be accepted.
- Channel switch OFF forces stop even if PWA and pot both command speed.
- Channel switch ON resumes only through ramping and safety checks.
- Emergency stop activation is immediate; release/re-arm is deliberate and debounced.
- ESP32 reset, I2C expander reset, firmware upload, Wi-Fi reconnect, and brownout leave every H-bridge disabled.
- Initial power-up with no saved settings loads the `Fairly Old OO Motor` profile for all four channels.
- PWM frequency, duty cap, start duty, current limit, and acceleration/deceleration curves are checked separately for older open-frame motors, modern can motors, and any coreless motors.
- Profile changes from the PWA are applied at a safe transition point and do not bypass direction-change, ramping, current-limit, or fault rules.

## Notes Before Schematic Capture

- Select and validate a factory-assembled H-bridge carrier with 2.54 mm control headers before treating this diagram as buildable. Confirm sustained current, hardware current limit, fault/current-sense voltage levels, and thermal performance in the enclosure.
- Use stripboard only for logic and low-current distribution. Use separately supported heavy-gauge wires, fuses, terminal blocks, and star points for rectifier, bulk-capacitor, driver-supply, and track-current paths.
- TVS part number must be selected after measuring the actual no-load VM bus from the chosen transformer.
- If using an internal mains transformer, separate mains and SELV wiring physically and mechanically. Do not route mains on the controller PCB.
- Do not prototype the track-power path on solderless breadboard.
- Test each channel first with a current-limited bench supply and dummy load before connecting a locomotive.
