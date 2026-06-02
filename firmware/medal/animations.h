// firmware/medal/animations.h
// Pure animation logic — NO Arduino.h. Compiles on host and on target.
#pragma once
#include <stdint.h>

constexpr uint8_t NUM_LEDS = 8;
static_assert(NUM_LEDS >= 3, "comet tail assumes at least 3 LEDs in the ring");

// Clockwise "comet": a bright lead LED with a short fading tail, advancing one
// LED position every (period_ms / NUM_LEDS). Fills out[0..NUM_LEDS-1] with
// brightness 0..255. At most 3 LEDs are lit at once (keeps coin-cell current low).
void spin_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]);

// Synchronized triangle-wave pulse: all LEDs share one brightness that ramps
// 0 -> 255 over the first half of period_ms and 255 -> 0 over the second half.
void pulse_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]);
