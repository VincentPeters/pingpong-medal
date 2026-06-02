// firmware/medal/medal.ino  — megaTinyCore, ATtiny1616
#include <Arduino.h>
#include <avr/sleep.h>
#include "animations.h"
#include "config.h"

// LED pin map — MUST match the schematic (see plan header contract).
static const uint8_t LED_PINS[NUM_LEDS] = {
  PIN_PA1, PIN_PA2, PIN_PA3, PIN_PA4, PIN_PA5, PIN_PA6, PIN_PA7, PIN_PB0
};

// Display one frame for ~frame_ms using bit-banged software PWM (256 steps).
static void show_frame(const uint8_t b[NUM_LEDS], uint16_t frame_ms) {
  uint32_t end = millis() + frame_ms;
  while ((int32_t)(end - millis()) > 0) {
    for (uint16_t step = 0; step < 256; step++) {
      for (uint8_t i = 0; i < NUM_LEDS; i++) {
        digitalWrite(LED_PINS[i], (b[i] > step) ? HIGH : LOW);
      }
    }
  }
}

static void all_off() {
  for (uint8_t i = 0; i < NUM_LEDS; i++) digitalWrite(LED_PINS[i], LOW);
}

static void sleep_forever() {
  all_off();
  for (uint8_t i = 0; i < NUM_LEDS; i++) pinMode(LED_PINS[i], INPUT); // minimize draw
  set_sleep_mode(SLEEP_MODE_PWR_DOWN);
  sleep_enable();
  sleep_cpu();            // no wake source configured: replay by toggling the switch
  while (1) {}
}

void setup() {
  for (uint8_t i = 0; i < NUM_LEDS; i++) { pinMode(LED_PINS[i], OUTPUT); digitalWrite(LED_PINS[i], LOW); }

#if BLINK_TEST
  for (;;) {
    for (uint8_t i = 0; i < NUM_LEDS; i++) {
      all_off(); digitalWrite(LED_PINS[i], HIGH); delay(200);
    }
  }
#else
  uint8_t f[NUM_LEDS];
  // Intro: RANK victory pulses.
  for (uint8_t p = 0; p < RANK; p++) {
    uint32_t t0 = millis();
    while (millis() - t0 < 700) { pulse_frame(millis() - t0, 700, f); show_frame(f, 8); }
  }
  // Main: spinning comet until SHOW_MS elapses.
  uint32_t start = millis();
  while (millis() - start < SHOW_MS) { spin_frame(millis() - start, 800, f); show_frame(f, 8); }
  sleep_forever();
#endif
}

void loop() {}
