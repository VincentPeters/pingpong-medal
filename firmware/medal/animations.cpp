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

void bounce_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]) {
  for (uint8_t i = 0; i < NUM_LEDS; i++) out[i] = 0;
  if (period_ms == 0) { out[0] = 255; return; }
  uint32_t phase = t_ms % period_ms;
  uint32_t half  = period_ms / 2; if (half == 0) half = 1;
  const uint32_t span = NUM_LEDS - 1;               // dot travels 0..span..0
  uint32_t pos = (phase < half) ? ((uint64_t)phase * span / half)
                                : ((uint64_t)(period_ms - phase) * span / half);
  if (pos > span) pos = span;
  out[pos] = 255;                                   // bright ball + soft glow each side
  if (pos > 0)            out[pos - 1] = 50;
  if (pos < NUM_LEDS - 1) out[pos + 1] = 50;
}

void fill_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]) {
  for (uint8_t i = 0; i < NUM_LEDS; i++) out[i] = 0;
  if (period_ms == 0) { for (uint8_t i = 0; i < NUM_LEDS; i++) out[i] = 255; return; }
  uint32_t phase = t_ms % period_ms;
  uint32_t half  = period_ms / 2; if (half == 0) half = 1;
  uint32_t count = (phase < half) ? ((uint64_t)phase * (NUM_LEDS + 1) / half)         // 0..NUM_LEDS
                                  : ((uint64_t)(period_ms - phase) * (NUM_LEDS + 1) / half);
  if (count > NUM_LEDS) count = NUM_LEDS;
  for (uint32_t i = 0; i < count; i++) out[i] = 255;  // limit_current() dims the full ring
}

void twinkle_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]) {
  if (period_ms == 0) period_ms = 1;
  // Incommensurate per-LED periods + staggered phases => organic async sparkle.
  static const uint8_t mult[NUM_LEDS] = { 7, 9, 11, 13, 8, 10, 12, 14 };
  for (uint8_t i = 0; i < NUM_LEDS; i++) {
    uint32_t per_i = period_ms * mult[i] / 8; if (per_i == 0) per_i = 1;
    uint32_t ph    = (t_ms + (uint32_t)i * 131u) % per_i;
    uint32_t half  = per_i / 2; if (half == 0) half = 1;
    uint32_t up    = (ph < half) ? ph : (per_i - ph);
    uint8_t  v     = (uint8_t)((uint64_t)up * 255 / half);   // triangle 0..255
    // Threshold to the top ~40% so each LED is dark most of the time, then sparkles.
    out[i] = (v > 150) ? (uint8_t)((uint32_t)(v - 150) * 255 / 105) : 0;
  }
}

void chase_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]) {
  for (uint8_t i = 0; i < NUM_LEDS; i++) out[i] = 0;
  if (period_ms == 0) { out[0] = 200; return; }
  uint32_t phase = t_ms % period_ms;
  uint8_t  step  = (uint8_t)((uint64_t)phase * 3 / period_ms);  // 0,1,2 marching
  for (uint8_t i = 0; i < NUM_LEDS; i++)
    if ((uint8_t)((i + step) % 3) == 0) out[i] = 200;
}

void breathe_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]) {
  uint8_t level = 0;
  if (period_ms > 1) {
    uint32_t phase = t_ms % period_ms;
    uint32_t half  = period_ms / 2; if (half == 0) half = 1;
    uint32_t up    = (phase < half) ? phase : (period_ms - phase);
    uint32_t t     = (uint32_t)((uint64_t)up * 255 / half);    // linear triangle 0..255
    level = (uint8_t)(t * t * (765 - 2 * t) / 65025u);         // smoothstep: t^2(3-2t)
  }
  for (uint8_t i = 0; i < NUM_LEDS; i++) out[i] = level;
}

void limit_current(uint8_t out[NUM_LEDS]) {
  uint32_t sum = 0;
  for (uint8_t i = 0; i < NUM_LEDS; i++) sum += out[i];
  if (sum > CURRENT_BUDGET)
    for (uint8_t i = 0; i < NUM_LEDS; i++)
      out[i] = (uint8_t)((uint32_t)out[i] * CURRENT_BUDGET / sum);
}

// Order the medal cycles through on successive power-ons (period per animation).
const Anim ROTATION[] = {
  { spin_frame,     800 },   // comet
  { bounce_frame,  1100 },   // ping-pong ball
  { fill_frame,    2200 },   // fill & drain
  { twinkle_frame, 1600 },   // sparkle
  { chase_frame,    900 },   // marquee
  { breathe_frame, 2600 },   // breathing ring
};
const uint8_t NUM_ROTATION = (uint8_t)(sizeof(ROTATION) / sizeof(ROTATION[0]));
