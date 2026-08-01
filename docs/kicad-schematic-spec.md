# KiCad-Ready Schematic Specification

This document translates the current RailwayController component flow into a KiCad schematic plan. It defines sheet structure, exact project net names, connector names, ESP32 and expander pin mappings, and a reusable one-channel sheet layout.

The standard build is four independent channels at `2.5 A` maximum per channel. One old or unknown locomotive per channel is the normal rule. Up to two measured low-current modern locomotives may share one channel only when their combined current remains safely below the configured channel limit.

The motor-power target is an unloaded rectified bus of about `18-20 V DC`, with firmware capping the normal track output to about `12 V` effective using measured-bus PWM limiting. Any old-locomotive profile that exceeds the normal cap must be separately configured and protected by tighter current, thermal, and ramp limits.

This is a schematic-capture specification, not a certified final circuit. Before PCB layout, calculate and verify current-limit values, current-sense scaling, TVS selection, fuse selection, switch ratings, thermal paths, creepage/clearance, and wire gauges against the exact manufacturer datasheets and bench measurements.

## Sheet Hierarchy

Recommended KiCad project path:

```text
hardware/kicad/RailwayController/
```

Recommended schematic sheets:

```text
RailwayController.kicad_sch
|
+-- 00_root.kicad_sch
+-- 01_power_input.kicad_sch
+-- 02_logic_power.kicad_sch
+-- 03_esp32_control.kicad_sch
+-- 04_i2c_io.kicad_sch
+-- 05_panel_controls.kicad_sch
+-- 10_track_channel.kicad_sch  instantiated as CH1
+-- 10_track_channel.kicad_sch  instantiated as CH2
+-- 10_track_channel.kicad_sch  instantiated as CH3
+-- 10_track_channel.kicad_sch  instantiated as CH4
```

Use hierarchical labels for every signal crossing a sheet boundary. Keep global labels limited to protected rails such as `+3V3`, `+5V_LOGIC`, and `GND_LOGIC`.

## Net Names

Use uppercase net names with explicit channel suffixes.

| Net | Purpose |
| --- | --- |
| `+3V3` | ESP32, ADC, MCP23017, and panel logic rail |
| `+5V_LOGIC` | Buck-regulated 5 V logic rail |
| `GND_LOGIC` | Logic and signal ground |
| `I2C_SDA` | ESP32 I2C data |
| `I2C_SCL` | ESP32 I2C clock |
| `IOX_INT_N` | Optional active-low GPIO expander interrupt |
| `IOX_RESET_N` | Optional shared MCP23017 reset |
| `ADC_ALERT_N` | Optional ADS1015/ADS1115 alert/ready output |
| `ESP_TX0` | Optional ESP32 programming UART TX |
| `ESP_RX0` | Optional ESP32 programming UART RX |
| `ESP_EN` | Optional ESP32 enable/reset header net |
| `ESP_IO0_BOOT` | Optional ESP32 boot/program header net |

Channel-pattern nets:

| Pattern | Example | Purpose |
| --- | --- | --- |
| `AC_SEC_A1` / `AC_SEC_A2` | `AC_SEC_A1` | First isolated 12 V secondary from the 2 x 12 V toroidal transformer, expected to produce about 18-20 V DC unloaded after rectification/smoothing |
| `AC_SEC_B1` / `AC_SEC_B2` | `AC_SEC_B1` | Second isolated 12 V secondary from the 2 x 12 V toroidal transformer, expected to produce about 18-20 V DC unloaded after rectification/smoothing |
| `VM_BUS_A` / `PGND_BUS_A` | `VM_BUS_A` | Rectified motor bus for channels 1-2 |
| `VM_BUS_B` / `PGND_BUS_B` | `VM_BUS_B` | Rectified motor bus for channels 3-4 |
| `VM_CHx` | `VM_CH1` | Per-channel fused motor bus branch |
| `PGND_CHx` | `PGND_CH1` | Track-power return for one channel, returning to the matching bus star point |
| `TRK_CHx_A` / `TRK_CHx_B` | `TRK_CH1_A` | H-bridge outputs to the two rails |
| `PWM_CHx_A` / `PWM_CHx_B` | `PWM_CH1_A` | ESP32 H-bridge command signals |
| `NSLEEP_CHx` | `NSLEEP_CH1` | Driver enable/sleep control |
| `NFAULT_CHx` | `NFAULT_CH1` | Driver active-low fault report |
| `IPROPI_CHx` | `IPROPI_CH1` | Driver current-proportional raw output |
| `ISENSE_CHx_ADC` | `ISENSE_CH1_ADC` | Filtered current-sense net into ADC |
| `THROTTLE_CHx_RAW` | `THROTTLE_CH1_RAW` | Potentiometer wiper before protection resistor |
| `THROTTLE_CHx_ADC` | `THROTTLE_CH1_ADC` | Filtered ESP32 ADC input |
| `SW_CHx_EN_N` | `SW_CH1_EN_N` | Debounced active-low channel enable input |
| `LED_CHx_ON` | `LED_CH1_ON` | Channel on/enabled LED drive |
| `LED_CHx_FAULT` | `LED_CH1_FAULT` | Channel fault LED drive |

Ground policy:

- Keep `PGND_CH1` to `PGND_CH4` local to each channel's rectifier, smoothing, driver, and track connector.
- Join power returns and `GND_LOGIC` only at the intended star point or through the measurement/protection topology required by the selected driver.
- Do not route track current through ESP32, ADC, or MCP23017 ground traces.
- Use a KiCad net tie or clearly labelled star-point symbol if `PGND_CHx` and `GND_LOGIC` meet on the PCB.

## External Connectors

| Reference | Connector | Pins | Net mapping |
| --- | --- | --- | --- |
| `JAC1` | Transformer secondary A input for channels 1-2 | 2 | 1 `AC_SEC_A1`, 2 `AC_SEC_A2` |
| `JAC2` | Transformer secondary B input for channels 3-4 | 2 | 1 `AC_SEC_B1`, 2 `AC_SEC_B2` |
| `JTRK1` | Channel 1 track output | 2 | 1 `TRK_CH1_A`, 2 `TRK_CH1_B` |
| `JTRK2` | Channel 2 track output | 2 | 1 `TRK_CH2_A`, 2 `TRK_CH2_B` |
| `JTRK3` | Channel 3 track output | 2 | 1 `TRK_CH3_A`, 2 `TRK_CH3_B` |
| `JTRK4` | Channel 4 track output | 2 | 1 `TRK_CH4_A`, 2 `TRK_CH4_B` |
| `JPANEL1` | Throttle harness | 8 | 1 `+3V3`, 2 `GND_LOGIC`, 3 `THROTTLE_CH1_RAW`, 4 `THROTTLE_CH2_RAW`, 5 `THROTTLE_CH3_RAW`, 6 `THROTTLE_CH4_RAW`, 7 spare, 8 spare |
| `JPANEL2` | Switch harness | 12 | 1 `+3V3`, 2 `GND_LOGIC`, 3 `SW_CH1_EN_N`, 4 `SW_CH2_EN_N`, 5 `SW_CH3_EN_N`, 6 `SW_CH4_EN_N`, 7 `SW_ESTOP_N`, 8 `SW_MASTER_EN_N`, 9 `SW_WIFI_SETUP_N`, 10 `SW_SERVICE_N`, 11 spare, 12 spare |
| `JPANEL3` | LED harness | 14 | 1 `+3V3`, 2 `GND_LOGIC`, 3 `LED_CH1_ON`, 4 `LED_CH2_ON`, 5 `LED_CH3_ON`, 6 `LED_CH4_ON`, 7 `LED_CH1_FAULT`, 8 `LED_CH2_FAULT`, 9 `LED_CH3_FAULT`, 10 `LED_CH4_FAULT`, 11 `LED_WIFI`, 12 `LED_APP`, 13 `LED_FAULT_GLOBAL`, 14 spare |
| `JI2C1` | Optional I2C debug header | 4 | 1 `+3V3`, 2 `GND_LOGIC`, 3 `I2C_SDA`, 4 `I2C_SCL` |
| `JPROG1` | Optional serial/programming header | 6 | 1 `+3V3`, 2 `GND_LOGIC`, 3 `ESP_TX0`, 4 `ESP_RX0`, 5 `ESP_EN`, 6 `ESP_IO0_BOOT` |

Use touch-safe, strain-relieved connectors for `JAC1`, `JAC2`, and `JTRKx`. Logic harness connectors should not be mechanically interchangeable with track-power connectors.

## Power Input Sheet

Default off-the-shelf build: one 120 VA, 2 x 12 V toroidal transformer feeds two protected DC buses. Secondary A feeds channels 1-2; secondary B feeds channels 3-4. After rectification and smoothing, each bus should be measured and treated as an approximately 18-20 V unloaded motor bus; normal firmware output remains capped to about 12 V effective at the rails.

| Reference pattern | Component | Connection |
| --- | --- | --- |
| `JAC1` / `JAC2` | 2-pin isolated 12 V AC secondary inputs | `JAC1` receives `AC_SEC_A1/A2`; `JAC2` receives `AC_SEC_B1/B2` |
| `FAC1` / `FAC2` | Secondary low-voltage AC fuses | In series with one conductor of each secondary, close to connector entry |
| `SWMAIN` | Main multi-pole low-voltage power switch | Break both conductors of both isolated 12 V secondaries before rectification |
| `NTC1` / `NTC2` | Inrush limiter or pre-charge element | In series with each fused, switched AC feed where bench testing confirms placement |
| `BR1` / `BR2` | Bridge rectifiers, 10 A or larger | `BR1` AC pins to secondary A; `+` to `VM_BUS_A`; `-` to `PGND_BUS_A`. `BR2` AC pins to secondary B; `+` to `VM_BUS_B`; `-` to `PGND_BUS_B` |
| `CBULK1` / `CBULK2` | Bulk electrolytic capacitor banks | Positive to matching `VM_BUS_A/B`; negative to matching `PGND_BUS_A/B` |
| `CBULK1_HF` / `CBULK2_HF` | 100 nF ceramic bypass | Across each bus, close to rectifier/input |
| `TVS1` / `TVS2` | Motor-bus TVS diodes | Across each bus, selected after measuring the bus |
| `RBLEED1` / `RBLEED2` | Bus bleed resistors | Across each bus, power rating calculated |
| `LEDVM1` / `LEDVM2` | Optional motor-bus present LEDs | Matching `VM_BUS_A/B` through calculated resistor and LED to matching `PGND_BUS_A/B` |
| `FCH1` / `FCH2` | Channel 1-2 output fuses/PPTCs | From `VM_BUS_A` to `VM_CH1` / `VM_CH2`, selected around the protected channel limit |
| `FCH3` / `FCH4` | Channel 3-4 output fuses/PPTCs | From `VM_BUS_B` to `VM_CH3` / `VM_CH4`, selected around the protected channel limit |

## Logic Power Sheet

| Reference | Component | Connection |
| --- | --- | --- |
| `REG5V` | 5 V buck regulator, at least 1 A | Input from selected validated VM source or separate logic supply; input rating must exceed worst-case no-load bus plus transients; output to `+5V_LOGIC`; return to `GND_LOGIC` |
| `C5VIN` | Buck input capacitor | Per regulator datasheet |
| `C5VOUT` | Buck output capacitor | Per regulator datasheet |
| `LED5V` | Logic power LED | `+5V_LOGIC` or `+3V3` through calculated resistor and LED to `GND_LOGIC` |
| `ULM317` | Optional LM317 auxiliary rail | Mark `DNP` until an auxiliary rail is required |
| `ULM337` | Optional LM337 negative rail | Mark `DNP` for the first digital-only build |

Choose either ESP32 board `VIN/5V` input or a validated direct `+3V3` module supply. Do not populate both paths unless the schematic explicitly prevents backfeeding.

## ESP32 Pin Mapping

Use an ESP32-WROOM DevKit v1 or ESP32-DevKitC style module symbol with visible board pin names. Confirm the exact board footprint before layout because DevKit clone pin order varies.

| Function | ESP32 GPIO | Net |
| --- | --- | --- |
| I2C SDA | `GPIO21` | `I2C_SDA` |
| I2C SCL | `GPIO22` | `I2C_SCL` |
| Throttle channel 1 ADC | `GPIO32` | `THROTTLE_CH1_ADC` |
| Throttle channel 2 ADC | `GPIO33` | `THROTTLE_CH2_ADC` |
| Throttle channel 3 ADC | `GPIO34` | `THROTTLE_CH3_ADC` |
| Throttle channel 4 ADC | `GPIO35` | `THROTTLE_CH4_ADC` |
| Channel 1 H-bridge input A | `GPIO16` | `PWM_CH1_A` |
| Channel 1 H-bridge input B | `GPIO17` | `PWM_CH1_B` |
| Channel 2 H-bridge input A | `GPIO18` | `PWM_CH2_A` |
| Channel 2 H-bridge input B | `GPIO19` | `PWM_CH2_B` |
| Channel 3 H-bridge input A | `GPIO23` | `PWM_CH3_A` |
| Channel 3 H-bridge input B | `GPIO25` | `PWM_CH3_B` |
| Channel 4 H-bridge input A | `GPIO26` | `PWM_CH4_A` |
| Channel 4 H-bridge input B | `GPIO27` | `PWM_CH4_B` |
| Optional MCP23017 interrupt | `GPIO36` | `IOX_INT_N` |
| Optional UART TX header | `GPIO1/TX0` | `ESP_TX0` |
| Optional UART RX header | `GPIO3/RX0` | `ESP_RX0` |
| Optional boot/program header | `GPIO0` | `ESP_IO0_BOOT` |
| Optional enable/reset header | `EN` | `ESP_EN` |

Power mapping:

| ESP32 pin group | Net |
| --- | --- |
| `VIN` or `5V`, if using the DevKit regulator | `+5V_LOGIC` |
| `3V3`, if powering the module directly | `+3V3` |
| `GND` | `GND_LOGIC` |

## I2C Devices

### I2C Bus

| Net | Starting pull-up | Note |
| --- | --- | --- |
| `I2C_SDA` | `R_I2C_SDA`, 4.7 kOhm to `+3V3` | Validate rise time with final bus capacitance |
| `I2C_SCL` | `R_I2C_SCL`, 4.7 kOhm to `+3V3` | Keep panel harnesses off raw I2C where practical |

### ADC1, ADS1015 Or ADS1115

| ADC pin/function | Net |
| --- | --- |
| `VDD` | `+3V3` |
| `GND` | `GND_LOGIC` |
| `SDA` | `I2C_SDA` |
| `SCL` | `I2C_SCL` |
| `ADDR` | `GND_LOGIC` for default address |
| `ALERT/RDY` | `ADC_ALERT_N` or no-connect |
| `A0` | `ISENSE_CH1_ADC` |
| `A1` | `ISENSE_CH2_ADC` |
| `A2` | `ISENSE_CH3_ADC` |
| `A3` | `ISENSE_CH4_ADC` |

### IOX1, MCP23017 Driver Control And Channel LEDs

Set address pins for `0x20`: `A0`, `A1`, and `A2` to `GND_LOGIC`.

| MCP23017 IOX1 pin | Net | Direction |
| --- | --- | --- |
| `VDD` | `+3V3` | Power |
| `VSS` | `GND_LOGIC` | Power |
| `SDA` | `I2C_SDA` | I2C |
| `SCL` | `I2C_SCL` | I2C |
| `RESET` | `+3V3` through pull-up, optional `IOX_RESET_N` | Input |
| `INTA` | `IOX_INT_N` or separate `IOX1_INTA_N` | Output |
| `INTB` | `IOX_INT_N` or separate `IOX1_INTB_N` | Output |
| `GPA0` | `NSLEEP_CH1` | Output |
| `GPA1` | `NSLEEP_CH2` | Output |
| `GPA2` | `NSLEEP_CH3` | Output |
| `GPA3` | `NSLEEP_CH4` | Output |
| `GPA4` | `NFAULT_CH1` | Input |
| `GPA5` | `NFAULT_CH2` | Input |
| `GPA6` | `NFAULT_CH3` | Input |
| `GPA7` | `NFAULT_CH4` | Input |
| `GPB0` | `LED_CH1_ON` | Output |
| `GPB1` | `LED_CH2_ON` | Output |
| `GPB2` | `LED_CH3_ON` | Output |
| `GPB3` | `LED_CH4_ON` | Output |
| `GPB4` | `LED_CH1_FAULT` | Output |
| `GPB5` | `LED_CH2_FAULT` | Output |
| `GPB6` | `LED_CH3_FAULT` | Output |
| `GPB7` | `LED_CH4_FAULT` | Output |

Every `NSLEEP_CHx` net needs a physical pull-down so outputs remain disabled during ESP32, I2C, or MCP23017 reset.

### IOX2, MCP23017 Panel Inputs And General Status

Set address pins for `0x21`: `A0` to `+3V3`, `A1` and `A2` to `GND_LOGIC`.

| MCP23017 IOX2 pin | Net | Direction |
| --- | --- | --- |
| `VDD` | `+3V3` | Power |
| `VSS` | `GND_LOGIC` | Power |
| `SDA` | `I2C_SDA` | I2C |
| `SCL` | `I2C_SCL` | I2C |
| `RESET` | `+3V3` through pull-up, optional `IOX_RESET_N` | Input |
| `INTA` | `IOX_INT_N` or separate `IOX2_INTA_N` | Output |
| `INTB` | `IOX_INT_N` or separate `IOX2_INTB_N` | Output |
| `GPA0` | `SW_CH1_EN_N` | Input |
| `GPA1` | `SW_CH2_EN_N` | Input |
| `GPA2` | `SW_CH3_EN_N` | Input |
| `GPA3` | `SW_CH4_EN_N` | Input |
| `GPA4` | `SW_ESTOP_N` | Input |
| `GPA5` | `SW_MASTER_EN_N` | Input |
| `GPA6` | `SW_WIFI_SETUP_N` | Input |
| `GPA7` | `SW_SERVICE_N` | Input |
| `GPB0` | `LED_WIFI` | Output |
| `GPB1` | `LED_APP` | Output |
| `GPB2` | `LED_FAULT_GLOBAL` | Output |
| `GPB3` | `BUZZER_EN` or no-connect | Output |
| `GPB4` | Spare/test pad | No-connect |
| `GPB5` | Spare/test pad | No-connect |
| `GPB6` | Spare/test pad | No-connect |
| `GPB7` | Spare/test pad | No-connect |

If `SW_ESTOP_N` is intended to be a hard safety input, add direct hardware gating to the driver enable chain as well as software handling. The schematic should distinguish software emergency stop from physical removal of motor energy.

## Panel Controls

### Centre-Biased Throttle Pattern

Repeat for channels 1 to 4.

| Reference pattern | Component | Connection |
| --- | --- | --- |
| `RVx` | 10 kOhm linear centre-detent potentiometer | End A to `+3V3`; end B to `GND_LOGIC`; wiper to `THROTTLE_CHx_RAW` |
| `RPOTx` | 1 kOhm series resistor | `THROTTLE_CHx_RAW` to `THROTTLE_CHx_ADC` |
| `CPOTx` | 100 nF capacitor | `THROTTLE_CHx_ADC` to `GND_LOGIC`, placed near ESP32 ADC input |
| `TP_THROTTLE_CHx` | Test point | `THROTTLE_CHx_ADC` |

### Debounced Switch Pattern

Repeat for `SW_CH1_EN_N` to `SW_CH4_EN_N`, `SW_ESTOP_N`, `SW_MASTER_EN_N`, and `SW_WIFI_SETUP_N`.

| Reference pattern | Component | Connection |
| --- | --- | --- |
| `RSW_*` | 10 kOhm pull-up resistor | `+3V3` to switch input net |
| `CSW_*` | 100 nF debounce capacitor | Switch input net to `GND_LOGIC` |
| `SW_*` | Switch or pushbutton | Switch input net to `GND_LOGIC` when active |

For channel enables, firmware treats debounced low as enabled and open/high/invalid as disabled.

### LED Pattern

| Reference | Net | Connection |
| --- | --- | --- |
| `LED5V` | Hardwired power indicator | `+5V_LOGIC` or `+3V3` through calculated resistor and LED to `GND_LOGIC` |
| `LEDWIFI` | `LED_WIFI` | MCP23017 output through resistor and LED |
| `LEDCH1` to `LEDCH4` | `LED_CHx_ON` | MCP23017 output through resistor and LED |
| `LEDFLT1` to `LEDFLT4` | `LED_CHx_FAULT` | MCP23017 output or buffered `NFAULT_CHx` through resistor and LED |

If using direct `NFAULT` LED indication, buffer it so LED current does not load the driver fault pin or corrupt the MCP23017 input.

## Repeated Track Channel Sheet

Create one hierarchical sheet named `10_track_channel.kicad_sch` and instantiate it four times.

### Sheet Pins

| Sheet pin | Direction | CH1 net | CH2 net | CH3 net | CH4 net |
| --- | --- | --- | --- | --- | --- |
| `VM_IN` | Input | `VM_CH1` | `VM_CH2` | `VM_CH3` | `VM_CH4` |
| `PGND_IN` | Passive | `PGND_CH1` | `PGND_CH2` | `PGND_CH3` | `PGND_CH4` |
| `GND_LOGIC` | Passive | `GND_LOGIC` | `GND_LOGIC` | `GND_LOGIC` | `GND_LOGIC` |
| `+3V3` | Input | `+3V3` | `+3V3` | `+3V3` | `+3V3` |
| `PWM_A` | Input | `PWM_CH1_A` | `PWM_CH2_A` | `PWM_CH3_A` | `PWM_CH4_A` |
| `PWM_B` | Input | `PWM_CH1_B` | `PWM_CH2_B` | `PWM_CH3_B` | `PWM_CH4_B` |
| `NSLEEP` | Input | `NSLEEP_CH1` | `NSLEEP_CH2` | `NSLEEP_CH3` | `NSLEEP_CH4` |
| `NFAULT` | Output | `NFAULT_CH1` | `NFAULT_CH2` | `NFAULT_CH3` | `NFAULT_CH4` |
| `IPROPI_RAW` | Output | `IPROPI_CH1` | `IPROPI_CH2` | `IPROPI_CH3` | `IPROPI_CH4` |
| `ISENSE_ADC` | Output | `ISENSE_CH1_ADC` | `ISENSE_CH2_ADC` | `ISENSE_CH3_ADC` | `ISENSE_CH4_ADC` |
| `TRACK_A` | Output | `TRK_CH1_A` | `TRK_CH2_A` | `TRK_CH3_A` | `TRK_CH4_A` |
| `TRACK_B` | Output | `TRK_CH1_B` | `TRK_CH2_B` | `TRK_CH3_B` | `TRK_CH4_B` |

### Channel Components

Use references such as `U1`, `U2`, `U3`, `U4` for the four populated sheet instances, or use KiCad's annotated hierarchical references if preferred.

| Generic reference | CH1 example | Component | Connection |
| --- | --- | --- | --- |
| `FCHx` | `FCH1` | Output fuse/PPTC/blade fuse | `VM_IN` to `VM_FUSED` |
| `Ux` | `U1` | Protected H-bridge driver | `VM` to `VM_FUSED`; power ground to `PGND_IN`; logic reference as required by datasheet |
| `RINxA` | `RIN1A` | 100 Ohm to 330 Ohm series resistor | `PWM_A` to driver `IN1` |
| `RINxB` | `RIN1B` | 100 Ohm to 330 Ohm series resistor | `PWM_B` to driver `IN2` |
| `RSLPx` | `RSLP1` | 100 Ohm to 330 Ohm series resistor | `NSLEEP` to driver `nSLEEP` |
| `RPD_SLPx` | `RPD_SLP1` | 100 kOhm pull-down starting value | Driver-side `nSLEEP` to `GND_LOGIC` |
| `RFAULTx` | `RFAULT1` | 10 kOhm pull-up | `NFAULT` to `+3V3` if the driver fault output is open-drain |
| `CFAULTx` | `CFAULT1` | 1 nF to 10 nF optional filter | `NFAULT` to `GND_LOGIC`, only if response remains acceptable |
| `RIPROPx` | `RIPROP1` | 1 kOhm current-sense filter resistor | Driver current-sense output to `ISENSE_ADC` |
| `CIPROPx` | `CIPROP1` | 1 nF to 10 nF filter capacitor | `ISENSE_ADC` to `GND_LOGIC` |
| `RILIMx` | `RILIM1` | Current-limit resistor/network | Per chosen driver datasheet |
| `RTRIMx` | `RTRIM1` | Optional multi-turn trim/DNP | Only if the current-limit scheme supports safe adjustment |
| `CVMx` | `CVM1` | 470 uF to 1,000 uF electrolytic | `VM_FUSED` to `PGND_IN`, close to driver |
| `CVMHFx` | `CVMHF1` | 100 nF ceramic | `VM_FUSED` to `PGND_IN`, close to driver pins |
| `JTRKx` | `JTRK1` | Track output terminal | Driver `OUT1` to `TRACK_A`; driver `OUT2` to `TRACK_B` |
| `TPVMx` | `TPVM1` | VM test point | `VM_FUSED` |
| `TPISENSEx` | `TPISENSE1` | Current-sense test point | `ISENSE_ADC` |
| `TPFAULTx` | `TPFAULT1` | Fault test point | `NFAULT` |

### Channel Functional Wiring

```text
VM_IN -> FCHx -> VM_FUSED -> H-bridge VM
PGND_IN -> H-bridge PGND/GND power return

PWM_A -> RINxA -> H-bridge IN1
PWM_B -> RINxB -> H-bridge IN2
NSLEEP -> RSLPx -> H-bridge nSLEEP
H-bridge-side nSLEEP -> RPD_SLPx -> GND_LOGIC

H-bridge nFAULT -> NFAULT
NFAULT -> RFAULTx -> +3V3
NFAULT -> optional CFAULTx -> GND_LOGIC

H-bridge IPROPI/current sense -> IPROPI_RAW
IPROPI_RAW -> RIPROPx -> ISENSE_ADC
ISENSE_ADC -> CIPROPx -> GND_LOGIC

H-bridge current-limit pin/network -> RILIMx/RTRIMx per datasheet

H-bridge OUT1 -> TRACK_A -> JTRKx pin 1
H-bridge OUT2 -> TRACK_B -> JTRKx pin 2
```

For `DRV8876`, capture the symbol using the TI-recommended application circuit from the datasheet and map the generic nets above onto the driver pins. For `DRV8251A`, repeat the same process with its datasheet. Do not assume the two drivers are pin-compatible.

## Root-Level Channel Bindings

| Sheet instance | Property | Net bindings |
| --- | --- | --- |
| `CH1` | `CHANNEL=1` | `VM_IN=VM_CH1`, `PGND_IN=PGND_CH1`, `PWM_A=PWM_CH1_A`, `PWM_B=PWM_CH1_B`, `NSLEEP=NSLEEP_CH1`, `NFAULT=NFAULT_CH1`, `ISENSE_ADC=ISENSE_CH1_ADC`, `TRACK_A=TRK_CH1_A`, `TRACK_B=TRK_CH1_B` |
| `CH2` | `CHANNEL=2` | `VM_IN=VM_CH2`, `PGND_IN=PGND_CH2`, `PWM_A=PWM_CH2_A`, `PWM_B=PWM_CH2_B`, `NSLEEP=NSLEEP_CH2`, `NFAULT=NFAULT_CH2`, `ISENSE_ADC=ISENSE_CH2_ADC`, `TRACK_A=TRK_CH2_A`, `TRACK_B=TRK_CH2_B` |
| `CH3` | `CHANNEL=3` | `VM_IN=VM_CH3`, `PGND_IN=PGND_CH3`, `PWM_A=PWM_CH3_A`, `PWM_B=PWM_CH3_B`, `NSLEEP=NSLEEP_CH3`, `NFAULT=NFAULT_CH3`, `ISENSE_ADC=ISENSE_CH3_ADC`, `TRACK_A=TRK_CH3_A`, `TRACK_B=TRK_CH3_B` |
| `CH4` | `CHANNEL=4` | `VM_IN=VM_CH4`, `PGND_IN=PGND_CH4`, `PWM_A=PWM_CH4_A`, `PWM_B=PWM_CH4_B`, `NSLEEP=NSLEEP_CH4`, `NFAULT=NFAULT_CH4`, `ISENSE_ADC=ISENSE_CH4_ADC`, `TRACK_A=TRK_CH4_A`, `TRACK_B=TRK_CH4_B` |

## ERC Checklist

- Every `NSLEEP_CHx` has a real pull-down so the channel is disabled during boot/reset.
- Every `NFAULT_CHx` has a pull-up only if the selected driver requires one.
- Every throttle ADC net has a 1 kOhm series resistor and 100 nF local filter capacitor.
- Every switch input has a pull-up, debounce capacitor, and active-low name.
- No ESP32 ADC2 pins are used for live throttles.
- No ESP32 boot-strapping output pins are used for H-bridge drive, sleep, or track-power control unless deliberately justified.
- `PGND_CHx` current paths do not pass through `GND_LOGIC` traces.
- Every `VM_CHx` path has per-channel fuse/protection before the H-bridge.
- Every track output uses a rated connector and has no solderless-breadboard path.
- VM bus capacitor voltage rating is at least `50 V`.
- H-bridge drivers, buck input paths, ADC dividers, and TVS clamps are selected for an 18-20 V unloaded bus plus credible motor transients.
- Firmware notes include measured-bus PWM limiting to about 12 V effective for the normal profile.
- Low-voltage AC and track-power connectors cannot be confused with panel logic connectors.
- Optional LM317/LM337 circuits are marked `DNP` unless required by a tested auxiliary function.

## Open Values Before Final Schematic

Keep these as `TBD` or `CALC_FROM_DATASHEET` in the first KiCad draft:

| Item | Reason |
| --- | --- |
| H-bridge current-limit resistor values | Depend on selected driver and target current limit |
| H-bridge current-sense scale | Depends on selected driver and ADC range |
| TVS diode part number | Depends on measured no-load VM bus and driver absolute maximum |
| Fuse/PPTC exact part numbers | Depend on transformer, wiring, enclosure temperature, and measured locomotive currents |
| Inrush limiter/pre-charge values | Depend on final capacitor bank and switch behaviour |
| Buck regulator input/output capacitors | Must follow chosen regulator datasheet and layout notes |
| LM317/LM337 resistor/capacitor values | Optional/DNP until an auxiliary rail is actually needed |
