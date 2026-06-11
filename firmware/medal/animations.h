// firmware/medal/animations.h
// Pure animation logic — NO Arduino.h. Compiles on host and on target.
#pragma once
#include <stdint.h>

constexpr uint8_t NUM_LEDS = 8;
static_assert(NUM_LEDS >= 3, "comet tail assumes at least 3 LEDs in the ring");

// Total brightness budget, in summed 0..255 units across all LEDs (~3 LEDs at full).
// Frames that light many LEDs at once are scaled down to this so the CR2032 doesn't
// sag/brown-out. See limit_current().
constexpr uint16_t CURRENT_BUDGET = 3 * 255;

// --- Frame generators: fill out[0..NUM_LEDS-1] with brightness 0..255 for time t_ms. ---

// Clockwise "comet": a bright lead LED with a short fading tail, advancing one LED
// position every (period_ms / NUM_LEDS). At most 3 LEDs lit.
void spin_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]);

// Synchronized triangle-wave pulse: all LEDs share one brightness ramping 0->255->0
// over period_ms. Used for the rank victory intro.
void pulse_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]);

// Ping-pong bounce: a bright dot sweeps 0 -> last -> 0 across the ring with a soft
// glow on each side. On-theme signature. At most 3 LEDs lit.
void bounce_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]);

// Fill & drain: LEDs light one-by-one around the ring until full (first half of
// period), then empty one-by-one (second half).
void fill_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]);

// Twinkle: each LED sparkles on its own incommensurate period, sparse and async.
void twinkle_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]);

// Theater chase: every 3rd LED lit, the pattern marching around the ring.
void chase_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]);

// Breathe: the whole ring eases up and down with a smoothstep curve (gentler than
// the linear rank pulse).
void breathe_frame(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]);

// Proportionally scale a frame so summed brightness stays within CURRENT_BUDGET.
// No-op when the frame is already under budget. Protects the coin cell.
void limit_current(uint8_t out[NUM_LEDS]);

// --- Power-on rotation: the medal advances one step through this table each boot. ---
typedef void (*anim_fn)(uint32_t t_ms, uint32_t period_ms, uint8_t out[NUM_LEDS]);
struct Anim { anim_fn fn; uint16_t period_ms; };
extern const Anim ROTATION[];
extern const uint8_t NUM_ROTATION;
