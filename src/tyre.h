/* tyre.h -- a soft tyre from the four wheels' speeds (version 10.0).
 *
 * No hardware in here, like the rest of the core: the EEPROM is reached
 * through persist.h's backend. The rule, its numbers and what was measured
 * for them are in config.h, "the tyres"; this file is only its arithmetic.
 */
#ifndef TYRE_H
#define TYRE_H

#include <stdbool.h>
#include <stdint.h>

#include "decode.h"
#include "persist.h"

/* What outlives the ignition, as it stands in the EEPROM from TYRE_EE_ADDR.
 * Eight bytes with no padding on either compiler (test_tyre.c). */
typedef struct {
    int16_t  base[2];           /* front, rear as taught, 1/65536            */
    uint8_t  n;                 /* windows taught, to TYRE_TEACH_N           */
    uint8_t  wheel;             /* the verdict: 0, or 1-4                    */
    uint8_t  last;              /* what the last window alone said           */
    uint8_t  check;             /* the seven before it, tyre_check()         */
} tyre_kept_t;

typedef struct {
    tyre_kept_t k;
    int32_t  front;             /* the window's sums, 0.01 km/h: left - right */
    int32_t  rear;
    uint32_t sum;               /* ... and the rear left wheel's own         */
    bool     dirty;             /* k is not in the EEPROM yet                */
} tyre_t;

/* The one there is. File scope and not a pointer in every call: the converter
 * has four wheels, and every field behind a pointer is an indirect access on
 * this part (docs/firmware/optimisation.md, section 12). */
extern tyre_t tyre;

/* What the EEPROM holds, or nothing taught where it does not hold. */
void tyre_load(const persist_backend_t *be);

/* Writes k, eight bytes, about 32 ms of blocking; from the EEPROM's slot, with
 * tyre.dirty set. */
void tyre_save(const persist_backend_t *be);

/* Once every TX_FAST_MS while the bus is live. */
void tyre_step(const decode_state_t *st);

/* The gesture's: everything forgotten, taught anew from here. */
void tyre_teach(void);

/* Tire as 0x604 carries it, one up already: 0 not known (not taught yet),
 * 1 no tyre soft, 2 to 5 the wheel. */
uint8_t tyre_wire(void);

#endif /* TYRE_H */
