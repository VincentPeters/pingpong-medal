// firmware/medal/config.h
#pragma once
// 1 = run the wiring self-test (each LED lights in turn). 0 = run the medal animation.
#define BLINK_TEST 0
// Medal rank 1..4: number of victory pulses played before the spin animation.
#define RANK 1
// How long the animation plays (ms) before the medal goes to sleep.
#define SHOW_MS 12000UL
