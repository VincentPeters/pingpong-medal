// firmware/test/test_main.cpp
#include "../medal/animations.h"
#include <cstdio>
#include <cstdlib>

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

int main() {
  test_pulse_triangle();
  test_spin_lead_position();
  if (g_failures == 0) { printf("ALL TESTS PASSED\n"); return 0; }
  printf("%d FAILURE(S)\n", g_failures); return 1;
}
