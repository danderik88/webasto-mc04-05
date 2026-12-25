#pragma once
#include <cstdint>
// Fault blink on the status line: 5 short pulses, then N long ones = code F N.
// ponytail: pulse widths never measured on a real fault; thresholds as in ../webasto.yaml, tune after the first one.
struct FaultDecoder {
  uint32_t up = 0;
  int shorts = 0, longs = 0;
  // Call on every edge. Returns 0 = nothing, -1 = fault (code not known yet), N = code F N.
  int edge(bool high, uint32_t now) {
    if (high) {
      if (now - up > 5000) shorts = longs = 0;   // silence: new sequence
      up = now;
      return 0;
    }
    if (!up) return 0;
    const uint32_t w = now - up;
    if (w < 600) { shorts++; longs = 0; return shorts >= 3 ? -1 : 0; }   // 3 of 5: one glitch must not stop the heater
    if (w < 3000 && shorts >= 3) return ++longs;
    return 0;
  }
};
