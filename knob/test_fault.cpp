// c++ -std=c++11 test_fault.cpp -o /tmp/t && /tmp/t
#include <cassert>
#include "fault.h"
int main() {
  FaultDecoder d; uint32_t t = 10000; int code = 0;
  auto pulse = [&](uint32_t w) { d.edge(true, t); t += w; int r = d.edge(false, t); t += 300; if (r) code = r; };
  pulse(200); pulse(200); assert(code == 0);                       // two glitches are not a fault
  t += 10000;
  for (int i = 0; i < 5; i++) pulse(200);
  assert(code == -1);
  for (int i = 0; i < 10; i++) pulse(1000);
  assert(code == 10);
  t += 10000; code = 0;
  for (int i = 0; i < 60; i++) pulse(1000);                        // maintenance blink 1 s on/off
  pulse(220000);                                                   // normal run + cool-down
  assert(code == 0);
}
