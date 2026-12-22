#pragma once
#include <avr/io.h>
#include <stdint.h>

// Einsy RAMBo 1.0a pins matching Prusa-Firmware/Firmware/pins_Einsy_1_0.h & fastio.h
#define X_STEP_PIN  37
#define Y_STEP_PIN  36
#define Z_STEP_PIN  35
#define E0_STEP_PIN 34
#define X_DIR_PIN   49
#define Y_DIR_PIN   48
#define Z_DIR_PIN   47
#define E0_DIR_PIN  43

#define INVERT_X_DIR  1
#define INVERT_Y_DIR  0
#define INVERT_Z_DIR  1
#define INVERT_E0_DIR 0
#define Z_AXIS        2

// Match fastio.h _TOGGLE (PINx = _BV(bit)) and _WRITE_NC (PORTx bit set/clear)
#define _IS_RPORT_37 PINC
#define _IS_PIN_37   0
#define _IS_RPORT_36 PINC
#define _IS_PIN_36   1
#define _IS_RPORT_35 PINC
#define _IS_PIN_35   2
#define _IS_RPORT_34 PINC
#define _IS_PIN_34   3

#define _IS_WPORT_49 PORTL
#define _IS_PIN_49   0
#define _IS_WPORT_48 PORTL
#define _IS_PIN_48   1
#define _IS_WPORT_47 PORTL
#define _IS_PIN_47   2
#define _IS_WPORT_43 PORTL
#define _IS_PIN_43   6

#define _IS_TOGGLE(IO) do { _IS_RPORT_##IO = _BV(_IS_PIN_##IO); } while (0)
#define _IS_WRITE_NC(IO, v) do { if (v) { _IS_WPORT_##IO |= _BV(_IS_PIN_##IO); } else { _IS_WPORT_##IO &= ~_BV(_IS_PIN_##IO); } } while (0)
#define TOGGLE(IO) _IS_TOGGLE(IO)
#define WRITE_NC(IO, v) _IS_WRITE_NC(IO, v)

extern volatile int babystepsTodo[3];
