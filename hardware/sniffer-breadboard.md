# Sniffer on a breadboard

Six 220k/47k voltage dividers on a breadboard, read by an ESP32 on USB power. No
soldering. Everything is connected with Dupont jumpers, so every connection can be
checked with a multimeter. The MC04/05 still drives the heater, and the sniffer only
listens in parallel. Firmware: [`../sniffer.yaml`](../sniffer.yaml).
Drawings (open in a browser): [`sniffer-breadboard.html`](sniffer-breadboard.html) (ESP32).

## Parts

| Qty | Part | Notes |
|---|---|---|
| 1 | ESP32 DevKit V1 (30-pin, male header pins) | Powered from USB: power bank or 12 V→USB car charger |
| 1 | Breadboard, 830 or 400 tie points | |
| 6 | 220 kΩ resistor | Divider top |
| 6 | 47 kΩ resistor | Divider bottom |
| 8 | Dupont jumper male–male | Male end into the heater harness plugs |
| 15 | Dupont jumper female–male | 8 onto the MC04 pins, 7 onto the ESP32 pins |

The buck converter, the protection diode, the fuse and the capacitors are gone.
`samples: 8` in `sniffer.yaml` does the averaging the capacitors used to do.

## The one rule

**Left of the centre gap (a–e) = heater lines, up to 15 V. Right of the gap (f–j) =
divider outputs, under 3 V.** Only the 220k resistors cross the gap. An ESP32 jumper
in an a–e hole means 12 V on a GPIO.

## Wiring

| Row | Line | Harness wire → a | MC04 pin → b | 220k | 47k | h → ESP32 |
|---|---|---|---|---|---|---|
| 2 | +12 V (pass-through only) | X9(b).1 red | X9(b).1 | — | — | — |
| 5 | X7.2 | X9(a).3 red | X9(a).3 | d5–g5 | j5 → GND rail | GPIO36 (VP) |
| 8 | X7.6 ON | X9(a).4 black | X9(a).4 | d8–g8 | j8 → GND rail | GPIO39 (VN) |
| 11 | X7.11 setpoint+ | X9(a).1 blue | X9(a).1 | d11–g11 | j11 → GND rail | GPIO34 |
| 14 | X7.8 setpoint− | X9(a).2 white | X9(a).2 | d14–g14 | j14 → GND rail | GPIO35 |
| 17 | X7.7 multifunction | X9(b).4 white/red | X9(b).4 | d17–g17 | j17 → GND rail | GPIO32 |
| 20 | X7.1 status | X9(b).3 yellow/red | X9(b).3 | d20–g20 | j20 → GND rail | GPIO33 |
| rail | GND | X9(b).2 brown | X9(b).2 | — | — | GND |

GND rail = the right-hand blue (−) rail. Harness GND, MC04 GND and ESP32 GND all go
into it. **Without this GND jumper every reading is meaningless**, even with USB power.

- Harness side: the male end of each jumper goes into the harness 2x2 female plug.
  Use the wire colour at the plug to pick the right one.
- MC04 side: the female end of each jumper goes onto the MC04 2x2 shrouded header. If
  four single housings do not fit in the shroud, shave their sides with a knife.
- Breadboard contacts do not like vibration: capture with the vehicle parked.


## Bring-up (ESP32 not connected yet)

1. Fit the resistors and the GND rail only. With the multimeter on Ω, check:
   a-row↔h-row ≈ 220 kΩ, h-row↔GND rail ≈ 47 kΩ, for each of the 6 rows.
2. Plug in the harness and the MC04 and switch on the heater from the MC04. The heater
   must behave exactly as before (that proves the pass-through).
3. Voltmeter, black probe on the GND rail: a-row = real line voltage, h-row ≈ a-row ÷ 5.7
   (12 V → about 2.1 V). **No h-row may be above 3 V.**
4. Only now plug the 7 ESP32 jumpers into the h holes and the GND rail, power the ESP32
   from USB, and run `esphome run sniffer.yaml`.
5. Calibrate: compare one line on the multimeter with HA and adjust `divider` in
   `sniffer.yaml`.
