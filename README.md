# Webasto MC04/05 Smart Display (Air Top Evo 40/55 replacement panel)

An ESP32-S3 rotary display, running ESPHome, takes the place of the Webasto MultiControl
MC04/05 panel on an Air Top Evo 40/55 air heater. It adds a **countdown timer** and a **daily
on/off schedule** just by mounting it. **Home Assistant is not required**; it is an optional extra.

![Render of the knob on its cover plate](docs/media/render-mounted.jpg)

*3D render. Real photos below.*

![The knob mounted where the MC04 was](docs/media/knob.jpg)

![In the camper, next to the control panel](docs/media/camper.jpg)

The 10" panel in the photo is a separate project:
[cbe-ds300-esphome-panel](https://github.com/danderik88/cbe-ds300-esphome-panel), an ESP32-P4
replacement for the CBE motorhome panel.

## Read this first

This drives a **fuel-burning heater**. A wiring or firmware mistake can start it unattended,
leave it in lock-out or damage the heater control unit.

- You do this at your own risk. No warranty (see [LICENSE](LICENSE)). It may void the Webasto
  warranty and may not be allowed by your vehicle's type approval or insurance.
- Never run the heater in a closed space. Keep a CO detector in the cabin.
- Keep the original MC04/05: plugging it back restores the factory control.
- **Fit the 4.7 kΩ pull-down** on the relay input. GPIO44 has a pull-up while the ESP32 boots and
  the relay could close, which starts the heater. The author's own install does **not** have it yet,
  so the boot behaviour with the resistor in place is untested.
- Schedule and timer start and stop the heater **with nobody there**.
- Independent project, not affiliated with or endorsed by Webasto.

### What has been tested

On one heater: Air Top Evo 40/55 with MC04, in the author's camper, December 2026.

| Function | State |
|---|---|
| On / off from the knob | works |
| Status line read, including the cool-down phase | works |
| Countdown timer | works |
| Night screen, LED ring | works |
| Setpoint from the knob | wired; the module output voltage was measured, **the heater's response to it was not verified** |
| Daily schedule | **not verified on the heater** |
| Fault code from the blinking status line | **never seen a real fault**: pulse widths are not measured |
| Mode (Eco / Normal / Plus / Ventilation / Mountain) | **does not work**: the mode wire is left unconnected, because driving it stopped the heater from starting. The screen still shows the page |
| Winter / long-term use | not yet |

During reverse engineering, repeated failed starts put the heater in lock-out (F12). It was
cleared by switching the heater on and pulling its 20 A fuse for 20 s.

## Screens

![Screen carousel](docs/media/screens.gif)

![All screens](docs/media/screens.png)

The screen language is Italian. These are renders from the desktop simulator (`knob/sim.yaml`).
The indoor temperature and the night mode come from Home Assistant; without it the temperature is blank.

| Screen | Meaning |
|---|---|
| Spenta / Riscalda | off / heating; turn = setpoint |
| Accendi, Spegnere la stufa? | switch on, confirm switch off |
| Timer, Accendi per | run for a chosen time |
| Programma | daily start and stop time |
| F10 … | fault page |
| Clock | dimmed screensaver |

The clock comes from the internet (NTP), so the schedule needs Wi-Fi. The time zone is
`Europe/Rome`: change it in `knob/device.yaml`.

## From this to this

![Original MC04](docs/media/mc04-original.jpg)

The MC04 is unplugged and the knob uses the same two 2x2 connectors, X9(a) and X9(b).
Nothing on the heater harness is cut.

![Printed connectors mated to the heater harness](docs/media/connectors-mated.jpg)

## Wiring

Drawing and wire list: [hardware/interface-v1.html](hardware/interface-v1.html) (Italian).
Pinout: [hardware/x9-pinout.png](hardware/x9-pinout.png) (the GPIO column there is the
reverse-engineering sniffer, not the knob).

| Heater line | Goes to | ESP32-S3 |
|---|---|---|
| X9(a).3 red + X9(a).4 black (ON) | relay contacts COM / NO | GPIO44 → relay input, 4.7 kΩ to GND |
| X9(b).3 yellow/red (status) | PC817 input | PC817 output → GPIO43 |
| X9(a).1 blue (setpoint +, 0–2.5 V) | PWM → 0–10 V module output | GPIO38 (PWM) |
| X9(a).2 white (setpoint −) | GND | |
| X9(b).1 red (+12 V, heater's 1 A fuse) | buck, relay, modules | |
| X9(b).2 brown (GND) | common GND | GND |
| X9(b).4 white/red (mode) | **not connected** | |

**Check the wire colours and voltages on your heater before connecting anything.**

## Parts

Links marked "example" were not the ones the author bought from: check voltage, pinout and
connector before ordering.

| Qty | Part | Link |
|---|---|---|
| 1 | Elecrow CrowPanel 1.28" HMI ESP32-S3 rotary display | [Elecrow wiki](https://www.elecrow.com/wiki/CrowPanel_1.28inch-HMI_ESP32_Rotary_Display.html) |
| 1 | DollaTek PWM → 0–10 V module (jumper on the low-voltage PWM level; the firmware constant `VMAX` matches the author's trimmer: measure yours) | [Amazon](https://amzn.eu/d/06Y2iyf1) |
| 1 | Relay module, 1 channel, **12 V coil, high-level trigger** (pins S / + / −) | [Amazon](https://www.amazon.it/dp/B0CG2TL6H5) |
| 1 | PC817 optocoupler module, 1 channel. Leave its output-side VCC unconnected | [Amazon](https://www.amazon.it/dp/B09TF7LKVF) |
| 1 | Buck 12 V → 5 V, USB-C output, ≥ 2 A | [Amazon](https://www.amazon.it/dp/B09B7XZYJQ) |
| 1 | Resistor 4.7 kΩ, 1/4 W | any |
| 2 | Cable with 4-pin **1.25 mm** plug, to the panel's I2C and UART connectors | [example](https://core-electronics.com.au/1-25mm-pitch-4-pin-cable-20cm-long-1-n-cable-molex-picoblade-compatible.html) |
| 1 | Cable from the buck's USB-C to the panel's 4-pin 1.25 mm USB header (made from a USB-C cable and another 1.25 mm cable) | as above |
| 2 | Wago 221-415 lever connector (+12 V and GND) | [RS](https://uk.rs-online.com/web/p/standard-terminal-blocks/8837557) |
| 8 | Male crimp pins, 2.54 mm "Dupont", 22–28 AWG (for the 2 plugs) | [Pololu 1931](https://www.pololu.com/product/1931) |
| 2 | Screws M2 × 6 (knob into the wall frame) | any |
| 4 | Countersunk screws, head 5 mm, for the 4 old MC04 holes | any |
| – | Wire 22–24 AWG, heat shrink | any |

## Printed parts

All models are original, with their FreeCAD script.

![Render, exploded view: cover plate, diffuser ring, knob, wall frame](docs/media/render-exploded.jpg)

![Render of the two printed connectors: plug (left) and socket (right)](docs/media/render-connectors.jpg)

| Part | Files | Print |
|---|---|---|
| **2× plug 2x2**: receives the heater's X9(a) / X9(b) housings, takes male crimp pins from the back | [plug_2x2.stl](hardware/connector/plug_2x2.stl) · [step](hardware/connector/plug_2x2.step) · [source](hardware/connector/connector.py) | PETG, **no brim** |
| Socket 2x2 with key tab: goes into the MC04 (female pins, [Pololu 1930](https://www.pololu.com/product/1930)). Only needed to sniff with the MC04 still connected | [socket_2x2.stl](hardware/connector/socket_2x2.stl) · [step](hardware/connector/socket_2x2.step) | ASA, 0.12 mm, **no brim** |
| Wall frame (try `fit_test` first) | [wall_frame.stl](hardware/knob-frutto/wall_frame.stl) · [fit_test.stl](hardware/knob-frutto/fit_test.stl) | face down, no brim, supports inside the bore only |
| Cover plate (the silver one in the photos) | [knob_plate.stl](hardware/knob-frutto/knob_plate.stl) | face down, 0.2 mm, no supports, no brim |
| LED diffuser ring | [knob_ring.stl](hardware/knob-frutto/knob_ring.stl) | clear (transparent) PLA, standing, no brim |

The connector dimensions fit the author's harness; print one and try it before crimping.
An enclosure for the interface boards is not published yet.

## Flash

```sh
cp secrets.yaml.example secrets.yaml   # fill in
esphome run knob/device.yaml           # first time over USB
```

Then join the `Webasto-Setup` hotspot with your phone and pick your Wi-Fi.

## Home Assistant (optional)

With the ESPHome integration you get the same controls as on the screen (on/off, setpoint,
timer, schedule, state, fault code). `knob/ha.yaml` also reads two entities for night mode and
indoor temperature: change their `entity_id` or ignore them.

## Alternative: keep the MC04 and press its button

`webasto.yaml` is a simpler variant for a plain ESP32 relay board: it reads the MC04 spare plug
through an optocoupler and "presses" the MC04 button with a relay. It is **not** part of the
tested setup above. See the comments in the file.

## Reverse engineering

How the MC04 ↔ heater lines were measured: [docs/reverse-engineering.md](docs/reverse-engineering.md).
