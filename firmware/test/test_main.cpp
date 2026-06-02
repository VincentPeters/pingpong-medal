// firmware/test/test_main.cpp
#include "../medal/animations.h"
#include <cstdio>

static int g_failures = 0;
#define CHECK(cond) do { \
  if (!(cond)) { printf("FAIL %s:%d  %s\n", __FILE__, __LINE__, #cond); g_failures++; } \
} while (0)

static void test_spin_lead_position() {
  uint8_t f[NUM_LEDS];
  // period 800ms over 8 LEDs => 100ms per step.
  spin_frame(0, 800, f);
  CHECK(f[0] == 255);            // lead at LED0 at t=0
  CHECK(f[7] == 90);             // one-step tail
  CHECK(f[6] == 25);             // two-step tail
  CHECK(f[1] == 0 && f[2] == 0); // ahead of the comet is dark

  spin_frame(100, 800, f);
  CHECK(f[1] == 255);            // lead advanced to LED1
  CHECK(f[0] == 90);
}

static void test_pulse_triangle() {
  uint8_t f[NUM_LEDS];
  pulse_frame(0, 1000, f);
  CHECK(f[0] == 0);                       // starts dark
  for (int i = 1; i < NUM_LEDS; i++) CHECK(f[i] == f[0]);  // all LEDs equal

  pulse_frame(500, 1000, f);
  CHECK(f[0] == 255);                     // peak at half period

  pulse_frame(250, 1000, f);
  CHECK(f[0] > 120 && f[0] < 135);        // ~half brightness on the up-ramp
}

static void test_spin_wraparound() {
  uint8_t f[NUM_LEDS];
  // period 800ms => 100ms/step; t=700 => head at LED7, tail wraps to 6 and 5.
  spin_frame(700, 800, f);
  CHECK(f[7] == 255);
  CHECK(f[6] == 90);
  CHECK(f[5] == 25);
  CHECK(f[0] == 0);
}

static void test_spin_zero_period() {
  uint8_t f[NUM_LEDS];
  spin_frame(0, 0, f);          // degenerate: head on LED0, rest dark
  CHECK(f[0] == 255);
  CHECK(f[1] == 0);
}

static void test_pulse_downramp() {
  uint8_t f[NUM_LEDS];
  pulse_frame(750, 1000, f);    // symmetric descent: ~half brightness
  CHECK(f[0] > 120 && f[0] < 135);
}

static void test_pulse_degenerate_period() {
  uint8_t f[NUM_LEDS];
  pulse_frame(0, 1, f);         // period_ms <= 1 -> all off, no div-by-zero
  CHECK(f[0] == 0);
}

int main() {
  test_spin_wraparound();
  test_spin_zero_period();
  test_pulse_downramp();
  test_pulse_degenerate_period();
  test_pulse_triangle();
  test_spin_lead_position();
  if (g_failures == 0) { printf("ALL TESTS PASSED\n"); return 0; }
  printf("%d FAILURE(S)\n", g_failures); return 1;
}
