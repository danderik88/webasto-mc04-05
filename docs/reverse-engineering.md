# Reverse engineering the MC04/05 ↔ heater interface

Goal: replace the MultiControl MC04/05 with an ESP32-S3 round display.

## Known from the Air Top Evo 40/55 service manual

Connector X7 (heater control unit 1580):

| X7 | Function | MC04 side (X9) |
|---|---|---|
| 1 | Battery disconnect / operation indicator | X9(b).3 yellow/red |
| 2 | Power supply control element / error code output | X9(a).3 red |
| 3 | Battery disconnect / operation indicator | (same function as 1) |
| 4 | +12 V (terminal 30) | X9(b).1 red, via F3 1 A |
| 5 | GND (terminal 31) | X9(b).2 brown |
| 6 | Switch-on signal (ON/OFF) | X9(a).4 black |
| 7 | Multifunction (ventilation, boost, ECO) | X9(b).4 white/red |
| 8 | Set-point sensor − | X9(a).2 white |
| 9 | CO2 setting | – |
| 11 | Set-point sensor + | X9(a).1 blue |
| 12 | W-bus (diagnosis) | X9(c) per drawing |

Pin numbers and colours from Figure 16 (wiring diagram with MC04) of the service manual.

Inside the MC04 (Figure 16, simplified symbols):
- The **setpoint knob is a variable resistor** between X9(a).1 blue (X7.11) and X9(a).2
  white (X7.8). The value range is still unknown.
- X9(a).4 black (X7.6, ON) comes out of a switching element (button + latch logic).
- An electronic block powered from X9(a).3 red (X7.2) drives the LEDs and the
  X9(b).4 white/red (X7.7) and X9(b).3 yellow/red (X7.1) lines.
- X9(a) and X9(b) are identical 4-way (2x2) latched housings. The manual shows their
  shape and pin numbering but not the manufacturer or part number.

- The heater also works with a plain **rotary selector** ("rheostat": ON switch +
  temperature potentiometer, setpoint +5…+35 °C). So X7.6 + X7.8/X7.11 alone are
  enough to run it; X7.7 only adds the Eco/Normal/Plus/Ventilation modes.
- The room temperature sensor is inside the heater control unit (or an optional
  external one). The panel does **not** measure the temperature.
- Indicator patterns:
  - **Fault**: 5 short pulses, then N long pulses = fault code F N.
  - **Maintenance / restricted mode**: 1 s on / 1 s off for 60 s at every start.
    The heater keeps running.
- Hypothesis: the spare plug red wire, which drops together with the status line, is
  X7.2 ("power supply control element / error code output").

**Still unknown:** the setpoint resistance or voltage range, the X7.6 level and
current, how X7.7 encodes the modes.

## Sniffer (preferred over manual readings)

The lines are analog (voltages / a resistance), not a data bus: there is no
protocol to decode, only levels to record over time. `sniffer.yaml` is a 6-channel
voltmeter that logs every change to Home Assistant.

- Breadboard build: [hardware/sniffer-breadboard.md](../hardware/sniffer-breadboard.md).
- For each line: line → 220 kΩ → ADC pin → 47 kΩ → GND. The tap is in parallel;
  the MC04 stays connected and nothing gets cut.
  - GPIO36 = X7.2 red
  - GPIO39 = X7.6 black
  - GPIO34 = X7.11 blue
  - GPIO35 = X7.8 white
  - GPIO32 = X7.7 white/red
  - GPIO33 = X7.1 yellow/red
- Before each action, set "Azione in corso" in HA. Afterwards, export the HA history
  (CSV) of the device.
- A value that keeps jumping means pulses that are too fast for the ADC: that line
  then needs a scope.

The tables below are the manual fallback (multimeter), and they list the states
to go through.

## Measurements

GND reference = brown wire X9(b).2. Back-probe the connectors with the MC04 plugged
in (thin needles, never short neighbouring pins).

### A. MC04 connected, voltages vs GND

| State | X7.2 red | X7.6 black | X7.11 blue | X7.8 white | X7.7 wht/red | X7.1 yel/red |
|---|---|---|---|---|---|---|
| Off | | | | | | |
| On, starting (first 2 min) | | | | | | |
| On, running | | | | | | |
| Cool-down after off | | | | | | |
| Running, knob min | | | | | | |
| Running, knob max | | | | | | |
| Mode Eco | | | | | | |
| Mode Normal | | | | | | |
| Mode Plus | | | | | | |
| Mode Ventilation | | | | | | |

If a reading jumps around instead of settling, the line carries pulses: note it.
It needs a scope (or a logic analyser) on that line.

### B. Setpoint, MC04 connected, heater running

Voltage blue↔white (X7.11−X7.8) at knob min, ¼, ½, ¾, max.

### C. MC04 unplugged, heater side, heater powered

Voltage vs GND on every X9 heater-side pin: what the heater supplies on its own.
Then the open-circuit voltage blue↔white.

### D. MC04 unplugged, MC04 side, unpowered

Resistance blue↔white at knob min / ½ / max. If it reads open or does not change
with the knob, the MC04 sets the value electronically: rely on B.

### E. Current on the ON line

MC04 connected, heater on: ammeter (mA) in series with the black wire.

## Bench test before building anything

MC04 unplugged, heater side:

1. A pot (value from D, or try 10 kΩ) between blue and white, set to mid.
2. Switch the ON line the way A/E show (most likely: X7.6 to X7.2 or to +12 V).

The heater should start and the indicator line should go low. Then turn the pot:
the fan speed should follow after a while.

## Logic analyzer captures (2026-12-10, 250 kHz)

Tapped on the harness side of the breadboard through 1N5819 diodes (band towards the
heater). 

| Line | Heating | After OFF |
|---|---|---|
| X7.6 ON (black) | 1 (level, held while ON, not a pulse) | 0 at the button press |
| X7.1 status (yellow/red) | 1, rises ~0.65 s after ON | stays 1 for the whole cool-down (~221 s), then 0 |
| X7.7 multifunction (white/red, Eco mode) | 1, rises with ON | 0 about 2.4 s after status |
| X7.2 (red) | 1 | 1 |

- No serial traffic on any line: plain on/off levels.
- Setpoint, MC04 unplugged, ohmmeter blue (+) to white (−): min 1.5 Ω, half 1.2 kΩ, max
  ~607 kΩ; with the probes reversed the meter never settles. So X7.11/X7.8 on the MC04 is not
  a plain potentiometer (polarity-dependent, electronics in the path): measure it live in V.
- Setpoint live (heater on, Eco), voltage blue (+) to white (−): min 0 V, ¼ 1 V, ½ 1.5 V,
  ¾ 2 V, max 2.5 V. Roughly linear: the MC04 outputs a 0–2.5 V setpoint voltage.
  Ohms with the MC04 unplugged (red on blue): min 1.5 Ω, ⅓ 617 Ω, ½ 1.2 kΩ, ¾ 6.12 kΩ, max ~607 kΩ.
- Start capture (Eco): ON and X7.7 rise together, status 0.73 s later; then 23 status glitches
  of 8–12 µs every 100 ms for 2.2 s (likely glow-plug/fan switching noise, not a signal).
- The mode is a voltage level on X7.7 (heater on, white/red to GND, measured twice). The
  logic analyzer reads 1 in every mode, so it cannot see it:

  | Mode knob | X7.7 |
  |---|---|
  | Normal | 1.16 V |
  | Plus | 2.3 V |
  | Ventilation | 4.17 V |
  | High altitude (mountain symbol) | 6.33 V |
  | Eco | 8.67 V |
- Failed starts tonight led to fault F12 (heater lock-out, 12 slow flashes). Reset: heater ON
  at the MC04, pull the 20 A heater fuse for 20 s. Pulling it with the heater off did not reset.
- Breadboard lessons: thick diode legs loosen the contacts (the +12 V row lost the MC04 supply,
  the heater then ran the fan only); the +12 V row is not tapped any more.

