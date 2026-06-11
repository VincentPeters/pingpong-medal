// firmware/medal/config.h
#pragma once
// All three can be overridden at build time with -D (see flash.ps1), e.g.
//   arduino-cli compile --build-property "build.extra_flags=-DRANK=3 -DBLINK_TEST=0"
// 1 = run the wiring self-test (each LED lights in turn). 0 = run the medal animation.
#ifndef BLINK_TEST
#define BLINK_TEST 0
#endif
// Medal rank 1..4: number of victory pulses played before the spin animation.
#ifndef RANK
#define RANK 1
#endif
// How long the animation plays (ms) before the medal goes to sleep.
#ifndef SHOW_MS
#define SHOW_MS 12000UL
#endif
