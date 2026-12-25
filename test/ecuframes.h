/* ecuframes.h -- the ECU's own three frames, 0x6B4 to 0x6B6, put together
 * the way an image whose recipe ends in -tel9 sends them (aqyecu's
 * ecu/frames.md; config.h, "the ECU's own frames"), from one state.
 *
 * Header only, as logread.h and tt.h are. logread.h makes a capture with the
 * older 0x6B0 into these with it, the tests feed the core with it.
 * tools/idledips.py, reframed(), is its twin.
 */
#ifndef ECUFRAMES_H
#define ECUFRAMES_H

#include <stdbool.h>
#include <stdint.h>
#include <string.h>

typedef struct {
    /* 0x6B4 */
    uint16_t maf;
    uint8_t  plate, spark, front;
    uint16_t lambda;            /* 0x8000 is nought                         */
    bool     nocount;
    /* 0x6B5, cylinders 1-4 */
    int16_t  rough[4];
    uint8_t  misf[4], retard[4];
    bool     band1;
    /* 0x6B6 page 0 */
    uint16_t load, cap;         /* the load the maps read: A6 a hundredth   */
    uint8_t  rear;
    /* page 1 */
    uint8_t  altitude, intake, supply, adapt1, adapt2;  /* adapt1 signed    */
    /* page 2: the idle regulator and its learnt air, 0x8000 nought; the
     * ECU's switch inputs, bit 0 the A/C asked for */
    uint16_t idle_reg, idle_word;
    uint8_t  inputs;
    /* page 6: the records, which and its part, the code (BCD) */
    uint8_t  faults, fault_rec;
    uint16_t fault_code;
} ecu_state_t;

static inline void ecu_w16(uint8_t *d, uint16_t v)
{
    d[0] = (uint8_t)v;
    d[1] = (uint8_t)(v >> 8);
}

/* n: the ECU's burst counter, 0-15. */
static inline void ecu_fast(const ecu_state_t *e, uint8_t n, uint8_t *d)
{
    d[0] = (uint8_t)((n & 0x0Fu) | (e->nocount ? 0x40u : 0u));
    ecu_w16(d + 1, e->maf);
    d[3] = e->plate;
    d[4] = e->spark;
    d[5] = e->front;
    ecu_w16(d + 6, e->lambda);
}

static inline void ecu_cyl(const ecu_state_t *e, uint8_t n, uint8_t *d)
{
    uint8_t i = n & 3u;

    memset(d, 0, 8u);
    d[0] = (uint8_t)((n & 0x0Fu) | (e->band1 ? 0x80u : 0u));
    ecu_w16(d + 1, (uint16_t)e->rough[i]);
    d[3] = e->misf[i];
    d[4] = e->retard[i];
}

static inline void ecu_rest(const ecu_state_t *e, uint8_t n, uint8_t page,
                            uint8_t *d)
{
    memset(d, 0, 8u);
    d[0] = (uint8_t)((n & 0x0Fu) | (page << 4));
    if (page == 0u) {
        ecu_w16(d + 1, e->load);
        ecu_w16(d + 3, e->cap);
        d[5] = e->rear;
    } else if (page == 1u) {
        d[1] = e->altitude;
        d[2] = e->intake;
        d[3] = e->supply;
        d[4] = e->adapt1;
        d[5] = e->adapt2;
    } else if (page == 2u) {
        ecu_w16(d + 1, e->idle_reg);
        ecu_w16(d + 3, e->idle_word);
        d[5] = e->inputs;
    } else if (page == 6u) {
        d[1] = e->faults;
        d[2] = (e->faults != 0u) ? e->fault_rec : 0xFFu;
        d[3] = (uint8_t)(e->fault_code >> 8);
        d[4] = (uint8_t)e->fault_code;
    }
}

#endif /* ECUFRAMES_H */
