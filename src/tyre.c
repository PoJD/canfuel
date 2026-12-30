/* tyre.c -- a soft tyre from the four wheels' speeds. config.h, "the tyres",
 * has the rule and its reasons; tyre.h what each function is for. */

#include <string.h>

#include "config.h"
#include "tyre.h"

tyre_t tyre;

/* Neither an erased EEPROM (every byte FF) nor one of noughts passes. */
static uint8_t tyre_check(void)
{
    const uint8_t *p = (const uint8_t *)&tyre.k;
    uint8_t x = TYRE_EE_MARK;
    uint8_t i;

    for (i = 0u; i < (uint8_t)(sizeof tyre.k - 1u); i++) {
        x ^= *p++;
    }
    return x;
}

void tyre_teach(void)
{
    memset(&tyre, 0, sizeof tyre);
    tyre.dirty = true;
}

void tyre_load(const persist_backend_t *be)
{
    uint8_t *p = (uint8_t *)&tyre.k;
    uint8_t i;

    for (i = 0u; i < (uint8_t)sizeof tyre.k; i++) {
        p[i] = be->read((uint16_t)(TYRE_EE_ADDR + i), be->ctx);
    }
    if (tyre.k.check != tyre_check()) {
        tyre_teach();
    }
    tyre.dirty = false;
}

void tyre_save(const persist_backend_t *be)
{
    const uint8_t *p = (const uint8_t *)&tyre.k;
    uint8_t i;

    tyre.k.check = tyre_check();
    for (i = 0u; i < (uint8_t)sizeof tyre.k; i++) {
        be->write((uint16_t)(TYRE_EE_ADDR + i), p[i], be->ctx);
    }
    tyre.dirty = false;
}

uint8_t tyre_wire(void)
{
    return (tyre.k.n < (uint8_t)TYRE_TEACH_N) ? 0u
                                              : (uint8_t)(tyre.k.wheel + WIRE_BIAS);
}

static uint16_t size_of(int16_t v)
{
    return (v < 0) ? (uint16_t)(-v) : (uint16_t)v;
}

void tyre_step(const decode_state_t *st)
{
    uint16_t rl = st->wheel[2];
    int16_t a, b, e;
    uint8_t v = 0u;

    b = (int16_t)(rl - st->wheel[3]);
    if (rl < (uint16_t)TYRE_SPEED_MIN || rl > (uint16_t)TYRE_SPEED_MAX ||
        size_of(b) > (uint16_t)(rl >> TYRE_TURN_SHIFT)) {
        return;
    }
    tyre.rear += b;
    tyre.front += (int16_t)(st->wheel[0] - st->wheel[1]);
    tyre.sum += rl;
    if (tyre.sum < TYRE_WINDOW) {
        return;
    }
    /* The window's end: each axle's left wheel over its right, in 1/65536 of
     * the speed -- the window is 2**24, so by a shift of eight. */
    a = (int16_t)(tyre.front >> 8);
    b = (int16_t)(tyre.rear >> 8);
    tyre.front = 0;
    tyre.rear = 0;
    tyre.sum = 0u;

    if (tyre.k.n < (uint8_t)TYRE_TEACH_N) {
        tyre.k.base[0] = (int16_t)(tyre.k.base[0] + (a >> TYRE_TEACH_SHIFT));
        tyre.k.base[1] = (int16_t)(tyre.k.base[1] + (b >> TYRE_TEACH_SHIFT));
        tyre.k.n++;
        tyre.dirty = true;
        return;
    }
    a = (int16_t)(a - tyre.k.base[0]);
    b = (int16_t)(b - tyre.k.base[1]);
    e = (int16_t)(a - b);
    if (size_of(e) > (uint16_t)TYRE_LIMIT) {
        /* The axle that moved; on it, the wheel that turns the faster. */
        if (size_of(a) > size_of(b)) {
            v = (e > 0) ? 1u : 2u;
        } else {
            v = (e > 0) ? 3u : 4u;
        }
    }
    if (v != tyre.k.last) {
        tyre.k.last = v;                /* one window alone says nothing    */
        tyre.dirty = true;
    } else if (v != tyre.k.wheel) {
        tyre.k.wheel = v;
        tyre.dirty = true;
    }
}
