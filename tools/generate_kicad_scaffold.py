from pathlib import Path
from uuid import uuid4


PROJECT = "RailwayController"
OUT = Path("hardware/kicad/RailwayController")


def u():
    return str(uuid4())


def esc(text):
    return text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def text_block(text, x, y, size=1.27):
    return (
        f'  (text "{esc(text)}"\n'
        f"    (at {x:.2f} {y:.2f} 0)\n"
        f"    (effects (font (size {size:.2f} {size:.2f})) (justify left))\n"
        f"    (uuid {u()})\n"
        f"  )\n"
    )


def hier_label(name, shape, x, y):
    return (
        f'  (hierarchical_label "{name}" (shape {shape})\n'
        f"    (at {x:.2f} {y:.2f} 0)\n"
        f"    (effects (font (size 1.27 1.27)) (justify left))\n"
        f"    (uuid {u()})\n"
        f"  )\n"
    )


def root_label(name, shape, x, y):
    return (
        f'  (global_label "{name}" (shape {shape})\n'
        f"    (at {x:.2f} {y:.2f} 0)\n"
        f"    (effects (font (size 1.27 1.27)) (justify left))\n"
        f"    (uuid {u()})\n"
        f"  )\n"
    )


def sheet(name, filename, x, y, w, h, pins, page):
    sid = u()
    body = (
        f"  (sheet\n"
        f"    (at {x:.2f} {y:.2f})\n"
        f"    (size {w:.2f} {h:.2f})\n"
        f"    (stroke (width 0.1524) (type solid))\n"
        f"    (fill (color 0 0 0 0.0000))\n"
        f"    (uuid {sid})\n"
        f'    (property "Sheetname" "{name}" (at {x:.2f} {y - 1.27:.2f} 0)\n'
        f"      (effects (font (size 1.27 1.27)) (justify left bottom))\n"
        f"    )\n"
        f'    (property "Sheetfile" "{filename}" (at {x:.2f} {y + h + 1.27:.2f} 0)\n'
        f"      (effects (font (size 1.27 1.27)) (justify left top))\n"
        f"    )\n"
    )
    for idx, (pin_name, pin_type, side) in enumerate(pins):
        py = y + 5 + idx * 4
        if side == "left":
            px, angle = x, 180
        else:
            px, angle = x + w, 0
        body += (
            f'    (pin "{pin_name}" {pin_type}\n'
            f"      (at {px:.2f} {py:.2f} {angle})\n"
            f"      (effects (font (size 1.27 1.27)))\n"
            f"      (uuid {u()})\n"
            f"    )\n"
        )
    body += (
        f"    (instances\n"
        f'      (project "{PROJECT}"\n'
        f'        (path "/{sid}" (page "{page}"))\n'
        f"      )\n"
        f"    )\n"
        f"  )\n"
    )
    return body


def schematic(title, page, body, paper="A4"):
    return (
        f"(kicad_sch (version 20230121) (generator codex)\n"
        f"  (uuid {u()})\n"
        f'  (paper "{paper}")\n'
        f'  (title_block\n'
        f'    (title "{esc(title)}")\n'
        f'    (company "RailwayController")\n'
        f'    (comment 1 "Generated scaffold from docs/kicad-schematic-spec.md")\n'
        f'    (comment 2 "Replace placeholders with exact datasheet symbols before PCB layout")\n'
        f"  )\n"
        f"  (lib_symbols)\n"
        f"{body}"
        f"  (sheet_instances\n"
        f'    (path "/" (page "{page}"))\n'
        f"  )\n"
        f")\n"
    )


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def project_file():
    return """{
  "meta": {
    "filename": "RailwayController.kicad_pro",
    "version": 1
  },
  "project": {
    "name": "RailwayController"
  },
  "schematic": {
    "annotate_start_num": 0,
    "drawing": {
      "dashed_lines_dash_length_ratio": 12.0,
      "dashed_lines_gap_length_ratio": 3.0,
      "default_line_thickness": 6.0,
      "default_text_size": 50.0,
      "field_names": [],
      "intersheets_ref_own_page": false,
      "intersheets_ref_prefix": "",
      "intersheets_ref_short": false,
      "intersheets_ref_show": false,
      "intersheets_ref_suffix": "",
      "junction_size_choice": 3,
      "label_size_ratio": 0.375,
      "pin_symbol_size": 25.0,
      "text_offset_ratio": 0.15
    }
  }
}
"""


def root():
    body = text_block(
        "RailwayController KiCad scaffold\\n"
        "Standard build: four independent 2.5 A max channels.\\n"
        "Motor bus target: 18-20 V DC unloaded, with normal track output capped to about 12 V effective.\\n"
        "This file captures sheet hierarchy and named interfaces only; symbols and footprints remain to be selected.",
        15,
        12,
    )
    power_pins = [
        ("AC_CH1_A", "passive", "left"),
        ("AC_CH1_B", "passive", "left"),
        ("AC_CH2_A", "passive", "left"),
        ("AC_CH2_B", "passive", "left"),
        ("AC_CH3_A", "passive", "left"),
        ("AC_CH3_B", "passive", "left"),
        ("AC_CH4_A", "passive", "left"),
        ("AC_CH4_B", "passive", "left"),
        ("VM_CH1", "output", "right"),
        ("PGND_CH1", "passive", "right"),
        ("VM_CH2", "output", "right"),
        ("PGND_CH2", "passive", "right"),
        ("VM_CH3", "output", "right"),
        ("PGND_CH3", "passive", "right"),
        ("VM_CH4", "output", "right"),
        ("PGND_CH4", "passive", "right"),
    ]
    body += sheet("01_power_input", "01_power_input.kicad_sch", 15, 32, 58, 76, power_pins, 2)
    body += sheet(
        "02_logic_power",
        "02_logic_power.kicad_sch",
        92,
        32,
        48,
        34,
        [("VM_CH1", "input", "left"), ("PGND_CH1", "passive", "left"), ("+5V_LOGIC", "output", "right"), ("+3V3", "output", "right"), ("GND_LOGIC", "passive", "right")],
        3,
    )
    body += sheet(
        "03_esp32_control",
        "03_esp32_control.kicad_sch",
        156,
        26,
        56,
        72,
        [
            ("+5V_LOGIC", "input", "left"),
            ("+3V3", "input", "left"),
            ("GND_LOGIC", "passive", "left"),
            ("I2C_SDA", "bidirectional", "right"),
            ("I2C_SCL", "output", "right"),
            ("THROTTLE_CH1_ADC", "input", "left"),
            ("THROTTLE_CH2_ADC", "input", "left"),
            ("THROTTLE_CH3_ADC", "input", "left"),
            ("THROTTLE_CH4_ADC", "input", "left"),
            ("PWM_CH1_A", "output", "right"),
            ("PWM_CH1_B", "output", "right"),
            ("PWM_CH2_A", "output", "right"),
            ("PWM_CH2_B", "output", "right"),
            ("PWM_CH3_A", "output", "right"),
            ("PWM_CH3_B", "output", "right"),
            ("PWM_CH4_A", "output", "right"),
            ("PWM_CH4_B", "output", "right"),
        ],
        4,
    )
    body += sheet(
        "04_i2c_io",
        "04_i2c_io.kicad_sch",
        92,
        80,
        52,
        78,
        [
            ("+3V3", "input", "left"),
            ("GND_LOGIC", "passive", "left"),
            ("I2C_SDA", "bidirectional", "left"),
            ("I2C_SCL", "input", "left"),
            ("ISENSE_CH1_ADC", "input", "left"),
            ("ISENSE_CH2_ADC", "input", "left"),
            ("ISENSE_CH3_ADC", "input", "left"),
            ("ISENSE_CH4_ADC", "input", "left"),
            ("NSLEEP_CH1", "output", "right"),
            ("NSLEEP_CH2", "output", "right"),
            ("NSLEEP_CH3", "output", "right"),
            ("NSLEEP_CH4", "output", "right"),
            ("NFAULT_CH1", "input", "right"),
            ("NFAULT_CH2", "input", "right"),
            ("NFAULT_CH3", "input", "right"),
            ("NFAULT_CH4", "input", "right"),
            ("SW_CH1_EN_N", "input", "left"),
            ("SW_CH2_EN_N", "input", "left"),
        ],
        5,
    )
    body += sheet(
        "05_panel_controls",
        "05_panel_controls.kicad_sch",
        15,
        125,
        58,
        64,
        [
            ("+3V3", "input", "left"),
            ("GND_LOGIC", "passive", "left"),
            ("THROTTLE_CH1_ADC", "output", "right"),
            ("THROTTLE_CH2_ADC", "output", "right"),
            ("THROTTLE_CH3_ADC", "output", "right"),
            ("THROTTLE_CH4_ADC", "output", "right"),
            ("SW_CH1_EN_N", "output", "right"),
            ("SW_CH2_EN_N", "output", "right"),
            ("SW_CH3_EN_N", "output", "right"),
            ("SW_CH4_EN_N", "output", "right"),
            ("SW_ESTOP_N", "output", "right"),
            ("SW_MASTER_EN_N", "output", "right"),
            ("SW_WIFI_SETUP_N", "output", "right"),
        ],
        6,
    )
    channel_pins = [
        ("VM_IN", "input", "left"),
        ("PGND_IN", "passive", "left"),
        ("GND_LOGIC", "passive", "left"),
        ("+3V3", "input", "left"),
        ("PWM_A", "input", "left"),
        ("PWM_B", "input", "left"),
        ("NSLEEP", "input", "left"),
        ("NFAULT", "output", "right"),
        ("IPROPI_RAW", "output", "right"),
        ("ISENSE_ADC", "output", "right"),
        ("TRACK_A", "output", "right"),
        ("TRACK_B", "output", "right"),
    ]
    for idx, y in enumerate([176, 236, 296, 356], start=1):
        body += sheet(f"CH{idx}_track_channel", "10_track_channel.kicad_sch", 92, y, 62, 54, channel_pins, 6 + idx)
        body += text_block(
            f"CH{idx} binding note: VM_IN=VM_CH{idx}, PGND_IN=PGND_CH{idx}, PWM_A/PWM_B=PWM_CH{idx}_A/B, "
            f"NSLEEP=NSLEEP_CH{idx}, NFAULT=NFAULT_CH{idx}, ISENSE_ADC=ISENSE_CH{idx}_ADC, TRACK_A/B=TRK_CH{idx}_A/B",
            158,
            y + 4,
            1.0,
        )
    return schematic("RailwayController Root", 1, body, paper="A2")


def simple_sheet(title, page, labels, notes):
    body = ""
    y = 20
    for note in notes:
        body += text_block(note, 15, y, 1.15)
        y += 14
    x = 15
    y = 120
    for idx, (name, shape) in enumerate(labels):
        body += hier_label(name, shape, x + (idx // 20) * 58, y + (idx % 20) * 5)
    return schematic(title, page, body)


def main():
    write(OUT / "RailwayController.kicad_pro", project_file())
    write(OUT / "RailwayController.kicad_sch", root())
    write(
        OUT / "01_power_input.kicad_sch",
        simple_sheet(
            "01 Power Input",
            2,
            [(f"AC_CH{i}_A", "passive") for i in range(1, 5)]
            + [(f"AC_CH{i}_B", "passive") for i in range(1, 5)]
            + [(f"VM_CH{i}", "output") for i in range(1, 5)]
            + [(f"PGND_CH{i}", "passive") for i in range(1, 5)],
            [
                "Capture four isolated 12 V AC inputs with FACx fusing, SWMAIN low-voltage switching, NTC/pre-charge, BRx rectifiers, CBULKx, TVSx, RBLEEDx, and optional LEDVMx.",
                "Design each rectified motor bus for about 18-20 V DC unloaded; select fuse, TVS, bridge, inrush, and capacitor values from datasheets and bench measurements.",
            ],
        ),
    )
    write(
        OUT / "02_logic_power.kicad_sch",
        simple_sheet(
            "02 Logic Power",
            3,
            [("VM_CH1", "input"), ("PGND_CH1", "passive"), ("+5V_LOGIC", "output"), ("+3V3", "output"), ("GND_LOGIC", "passive")],
            [
                "Capture REG5V buck regulator, LED5V, and optional DNP LM317/LM337 auxiliary rails.",
                "Buck input rating must exceed worst-case motor bus plus transients. Choose either ESP32 VIN/5V input or direct +3V3 supply; do not allow accidental backfeeding.",
            ],
        ),
    )
    esp_labels = [
        ("+5V_LOGIC", "input"),
        ("+3V3", "input"),
        ("GND_LOGIC", "passive"),
        ("I2C_SDA", "bidirectional"),
        ("I2C_SCL", "output"),
    ] + [(f"THROTTLE_CH{i}_ADC", "input") for i in range(1, 5)] + [
        (f"PWM_CH{i}_{s}", "output") for i in range(1, 5) for s in ("A", "B")
    ]
    write(
        OUT / "03_esp32_control.kicad_sch",
        simple_sheet(
            "03 ESP32 Control",
            4,
            esp_labels,
            [
                "Place ESP32-WROOM DevKit v1/DevKitC symbol here. Confirm exact module footprint and clone pin order before layout.",
                "GPIO map: SDA GPIO21, SCL GPIO22, throttles GPIO32-35, PWM pairs GPIO16/17, 18/19, 23/25, 26/27. Firmware caps normal output to about 12 V effective from measured bus voltage.",
            ],
        ),
    )
    i2c_labels = [
        ("+3V3", "input"),
        ("GND_LOGIC", "passive"),
        ("I2C_SDA", "bidirectional"),
        ("I2C_SCL", "input"),
    ] + [(f"ISENSE_CH{i}_ADC", "input") for i in range(1, 5)] + [(f"NSLEEP_CH{i}", "output") for i in range(1, 5)] + [
        (f"NFAULT_CH{i}", "input") for i in range(1, 5)
    ] + [(f"SW_CH{i}_EN_N", "input") for i in range(1, 5)] + [
        ("SW_ESTOP_N", "input"),
        ("SW_MASTER_EN_N", "input"),
        ("SW_WIFI_SETUP_N", "input"),
        ("LED_WIFI", "output"),
        ("LED_APP", "output"),
        ("LED_FAULT_GLOBAL", "output"),
    ]
    write(
        OUT / "04_i2c_io.kicad_sch",
        simple_sheet(
            "04 I2C IO",
            5,
            i2c_labels,
            [
                "Place ADS1015/ADS1115 plus two MCP23017 expanders here. IOX1 address 0x20, IOX2 address 0x21.",
                "IOX1 maps nSLEEP, nFAULT, channel LEDs, and fault LEDs. IOX2 maps switch inputs, Wi-Fi setup, and general LEDs.",
            ],
        ),
    )
    panel_labels = [
        ("+3V3", "input"),
        ("GND_LOGIC", "passive"),
    ] + [(f"THROTTLE_CH{i}_ADC", "output") for i in range(1, 5)] + [(f"SW_CH{i}_EN_N", "output") for i in range(1, 5)] + [
        ("SW_ESTOP_N", "output"),
        ("SW_MASTER_EN_N", "output"),
        ("SW_WIFI_SETUP_N", "output"),
        ("LED_WIFI", "input"),
    ] + [(f"LED_CH{i}_ON", "input") for i in range(1, 5)] + [(f"LED_CH{i}_FAULT", "input") for i in range(1, 5)]
    write(
        OUT / "05_panel_controls.kicad_sch",
        simple_sheet(
            "05 Panel Controls",
            6,
            panel_labels,
            [
                "Capture RV1-RV4 centre-detent potentiometers with 1 kOhm series resistors and 100 nF ADC filters.",
                "Capture active-low switch inputs with 10 kOhm pull-ups and 100 nF debounce capacitors. Capture LED resistors and panel connectors.",
            ],
        ),
    )
    channel_labels = [
        ("VM_IN", "input"),
        ("PGND_IN", "passive"),
        ("GND_LOGIC", "passive"),
        ("+3V3", "input"),
        ("PWM_A", "input"),
        ("PWM_B", "input"),
        ("NSLEEP", "input"),
        ("NFAULT", "output"),
        ("IPROPI_RAW", "output"),
        ("ISENSE_ADC", "output"),
        ("TRACK_A", "output"),
        ("TRACK_B", "output"),
    ]
    write(
        OUT / "10_track_channel.kicad_sch",
        simple_sheet(
            "10 Track Channel Template",
            7,
            channel_labels,
            [
                "Reusable channel template: FCHx, protected H-bridge, nSLEEP pull-down, nFAULT pull-up/filter, IPROPI filter, CVM/CVMHF, and JTRKx.",
                "Map DRV8876 or DRV8251A pins from the selected datasheet. Driver and local capacitors must tolerate an 18-20 V unloaded bus plus transients.",
            ],
        ),
    )


if __name__ == "__main__":
    main()
