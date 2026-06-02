// firmware/medal/animations.cpp
#include "animations.h"

void spin_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]) {
  for (uint8_t i = 0; i < NUM_LEDS; i++) out[i] = 0;
  if (period_ms == 0) { out[0] = 255; return; }
  uint32_t phase = t_ms % period_ms;
  uint8_t pos = (uint8_t)(((uint64_t)phase * NUM_LEDS) / period_ms);  // 0..NUM_LEDS-1
  // Head + two decaying steps; values tuned by eye for a visible fade. At most 3 LEDs lit.
  const uint8_t tail[3] = {255, 90, 25};
  for (uint8_t k = 0; k < 3; k++) {
    uint8_t idx = (uint8_t)((pos + NUM_LEDS - k) % NUM_LEDS);
    out[idx] = tail[k];
  }
}

void pulse_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]) {
  uint8_t level = 0;
  if (period_ms > 1) {                 // period_ms <= 1 is degenerate -> all off; also guards half==0
    uint32_t phase = t_ms % period_ms;
    uint32_t half = period_ms / 2;
    uint32_t up = (phase < half) ? phase : (period_ms - phase);
    level = (uint8_t)(((uint64_t)up * 255) / half);
  }
  for (uint8_t i = 0; i < NUM_LEDS; i++) out[i] = level;
}
