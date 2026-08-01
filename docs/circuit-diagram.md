# PWA-Controlled DC Circuit And Logic Flow

This document describes a simplified DC-only circuit and control flow for a custom ESP32/PWA railway controller. DCC function planning has been removed. The only retained design assumptions are the AC toroidal transformer, ESP32 WROOM DevKit 1, and buck converters.

The design is a feasibility architecture, not a build-ready schematic.

## Top-Level Circuit

```mermaid
flowchart LR
    T1["Existing isolated AC toroidal transformer"]
    FSEC["Low-voltage secondary fuse"]
    SWPWR["Low-voltage power switch"]
    INRUSH["Inrush limiter / pre-charge"]
    BR1["Bridge rectifier"]
    VM["VM DC bus<br/>18-20 V unloaded target"]
    CBUS["Bulk capacitor bank<br/>plus HF bypass"]
    TVS["TVS clamp and bleed resistor"]
    BUCK["Existing buck converters<br/>5 V / 3.3 V logic"]
    ESP["ESP32 WROOM DevKit 1<br/>PWA host and DC control authority"]
    GATE["Hardware enable gate<br/>normally off"]
    FAST["Current limit / fault trip<br/>driver or comparator"]
    DRV["Protected brushed-DC H-bridge<br/>current sense + fault"]
    TRACK["DC track output"]
    ADC["Voltage/current telemetry<br/>ADC inputs"]
    UI["Local PWA throttle<br/>phone/tablet/desktop"]
    ESTOP["Physical e-stop and track enable"]

    T1 --> FSEC --> SWPWR --> INRUSH --> BR1 --> VM
    VM --> CBUS
    VM --> TVS
    VM --> BUCK --> ESP
    VM --> DRV
    ESP <-->|local Wi-Fi HTTP/WebSocket| UI
    ESP -->|PWM + direction| DRV
    ESP --> GATE
    ESTOP --> GATE
    FAST --> GATE
    GATE --> DRV
    DRV --> TRACK
    DRV -->|fault/current| FAST
    DRV -->|sense/fault telemetry| ADC --> ESP
```

## Electrical Behaviour

### Off/Safe State

Off is the default state after boot, reset, brownout, watchdog timeout, invalid configuration, detected fault, Wi-Fi setup mode, or user emergency stop.

In off state:

- the H-bridge enable gate is deasserted;
- PWM outputs are forced inactive;
- driver sleep/enable is held disabled where supported;
- the PWA shows `Track Off`;
- re-enable requires a deliberate user action after diagnostics are clear.

### DC Run State

DC run state behaves like a conventional analogue controller, but implemented with a protected H-bridge.

```text
speed command -> profile limit -> ramp generator -> duty cap -> H-bridge PWM
direction command -> ramp to zero -> settle delay -> polarity change -> ramp up
current sense -> stall/short supervision -> fault latch if unsafe
```

The rectified transformer bus may be higher than nominal 12 V after smoothing, especially at light load. Firmware must therefore cap duty cycle from measured bus voltage:

```text
dc_max_duty = target_effective_track_voltage / measured_vm_bus
```

For a 12 V effective target and an 18 V measured bus, the first duty cap is about 67 percent before locomotive-specific limits reduce it further.

The design target is therefore an 18-20 V unloaded motor bus for load headroom, with the normal profile capped to about 12 V effective at the rails. A deliberately selected old-locomotive profile may allow a modestly higher effective cap, but only with lower acceleration, active current limiting, thermal supervision, and clear UI indication.

### Fault-Latched State

Any over-current, driver fault, thermal warning, brownout, watchdog failure, or emergency stop should move the controller into a latched fault or safe-off state.

Fault recovery flow:

```text
fault detected
    -> hardware or driver disables output
    -> ESP32 records fault source
    -> PWA and panel LEDs show fault
    -> user removes cause
    -> user acknowledges reset
    -> ESP32 verifies current near zero and driver fault clear
    -> controller returns to off/safe
    -> user may deliberately re-enable track
```

Primary short-circuit handling must not depend on Wi-Fi, service-worker state, JavaScript, or slow telemetry tasks.

## ESP32 Logic Flow

```text
boot
    -> configure all output GPIO safe/inactive
    -> hold hardware gate disabled
    -> start watchdog and brownout handling
    -> read persisted configuration
    -> validate limits and Wi-Fi settings
    -> start Wi-Fi/AP provisioning as needed
    -> serve PWA app shell and API
    -> enter controller loop

controller loop
    -> sample emergency stop, track enable, fault latch
    -> sample current, VM bus voltage, temperature if fitted
    -> process PWA/API commands
    -> update authoritative state
    -> run DC output task
    -> publish telemetry to PWA
```

## DC Output Task

```text
if not armed:
    target duty = 0
    actual duty = ramp toward 0
    driver disabled when duty reaches 0
else:
    read requested speed/direction
    apply profile limits
    apply bus-voltage duty cap, normally about 12 V effective
    if direction changed:
        ramp actual duty to zero
        wait settle delay
        change H-bridge polarity
    ramp actual duty toward target
    update PWM peripheral
    monitor current and fault line
```

The direction-change rule is deliberately conservative. A locomotive should not be commanded from forward to reverse without first passing through zero output and a short settle interval.

## PWA Control Flow

```text
load app shell from ESP32
    -> connect websocket/local API
    -> request authoritative state
    -> render track power, speed, direction, current, voltage, faults
    -> user sends speed/direction/stop commands
    -> UI marks command pending until ESP32 confirms applied state
    -> if connection drops, show stale state and offer local reconnect
```

The browser must not be trusted as the safety controller. It should be a responsive control surface over an ESP32-owned state machine.

## DCC Rejection Note

DCC planning has been removed because it would require deterministic packet timing, booster-grade short handling, decoder roster semantics, and likely programming-track support while the ESP32 is also handling Wi-Fi and PWA service. That is too much risk and scope for the intended educational DC controller.

Do not include:

- DCC packet generation;
- DCC programming output;
- RailCom;
- DCC booster districts;
- DCC mode switching;
- decoder roster/function UI.

## Similarities And Differences From The Earlier Design

| Area | Earlier RailwayController design | New simplified DC design |
| --- | --- | --- |
| Reused parts | ESP32, transformer, buck regulators plus many analogue four-channel assumptions | Only ESP32 WROOM DevKit 1, AC toroidal transformer, and buck converters are guaranteed retained |
| Main purpose | Four independent analogue DC/PWM channels | One robust DC output first, with later replication possible |
| Control model | Physical centre-biased throttles plus PWA arbitration | PWA-first throttle with optional physical safety controls |
| Track output | Variable-duty H-bridge motor drive per channel | Variable-duty H-bridge motor drive for one validated output |
| Timing burden | PWM timing is forgiving and mostly handled by LEDC | Same; no DCC packet timing burden |
| Locomotive compatibility | DC locomotives by default | DC locomotives only |
| Safety risk | Short/stall protection per DC channel | One protection chain can be fully proven before adding more channels |
| Scaling | Four DC channels from two transformer secondaries | Start with one output; add channels only after validation |
| Software complexity | Throttle profiles, ramps, physical/PWA arbitration | PWA throttle, ramps, profiles, telemetry, and fault handling; no DCC roster or packet logic |

## Feasibility Analysis

The simplified DC concept is feasible and much better matched to the ESP32/PWA constraints.

The strongest feasibility points are:

- an ESP32 can host a local PWA and maintain an authoritative DC control state machine;
- ESP32 PWM peripherals can generate stable motor PWM while Wi-Fi is active;
- protected H-bridge motor drivers are designed for reversible brushed-DC loads;
- the retained transformer and buck converters can remain useful if measured voltage/current/thermal limits fit the output stage;
- an 18-20 V unloaded motor bus gives older OO-gauge locomotives more load headroom while PWM caps protect normal 12 V running;
- short-circuit handling can be made hardware-backed without DCC booster complexity.

The hardest remaining parts are:

- selecting a driver that survives real locomotive stalls and dirty-track shorts;
- validating current limits and thermal rise inside the enclosure;
- suppressing motor EMI enough to keep ESP32, ADC, and Wi-Fi stable;
- ensuring boot/reset/brownout states never energise the rails;
- making PWA disconnect/reconnect behaviour unambiguous.

Recommended feasibility verdict:

```text
Single-output ESP32/PWA DC prototype: feasible.
Reliable public educational DC build: feasible after bench validation.
Four-output DC controller: feasible later if the proven channel is replicated carefully.
DCC-capable controller: removed from scope for this project phase.
```

## Bench Validation Checklist

- Measure transformer secondary voltage at no-load and under expected load.
- Measure rectified VM bus voltage, ripple, inrush, and capacitor discharge time; target about 18-20 V unloaded.
- Verify buck converters at worst bus voltage, motor transient margin, and worst logic current.
- Scope DC PWM output with dummy loads before track testing, including the 12 V effective normal cap.
- Test H-bridge shutdown on hard short at the terminals.
- Confirm hardware trip remains effective if ESP32 firmware is paused or rebooting.
- Confirm boot, reset, brownout, Wi-Fi loss, and PWA reload leave output safe.
- Test known analogue locomotives one at a time before raising current limits.
- Measure running, startup, and stall current for each locomotive profile.
- Validate any old-locomotive profile separately, with stricter current and thermal limits than the normal profile.
