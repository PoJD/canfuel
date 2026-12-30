/* decode.h -- parsing the powertrain bus into a state struct.
 *
 * PURE C. No <xc.h>, no hardware, no globals. It takes an identifier, a
 * payload and a length, and folds them into a struct. That is what makes the
 * whole brain of the device testable against real logs on a PC.
 *
 * The signal table this implements is docs/firmware/can-decoding.md.
 */
#ifndef DECODE_H
#define DECODE_H

#include <stdbool.h>
#include <stdint.h>

#include "config.h"

/* Returned by the temperature fields when the sensor reports 0xFF. It is
 * outside any physical range, so it can never collide with a reading. */
#define DECODE_TEMP_INVALID     ((int16_t)-32768)

typedef struct {
    /* Engine, from 0x280. rpm is kept in quarter-rpm because that is the raw
     * resolution and because the restart test needs an exact zero. */
    uint16_t rpm_q4;            /* 0.25 rpm                                 */
    uint16_t torque_ind_cnm;    /* 0.01 Nm, indicated, drag not yet removed */
    uint8_t  throttle;          /* raw, 38 = rest position                  */

    /* Road speed, from 0x1A0. The value is only updated while the gate in
     * byte 1 passes, so a stale reading survives the init ramp instead of
     * being replaced by garbage -- but speed_valid drops. */
    uint32_t speed_mmh;         /* 0.001 km/h                               */
    bool     speed_valid;

    /* The four wheels, from 0x4A0: front left, front right, rear left, rear
     * right, 0.01 km/h (tyre.c reads them; 10.0). */
    uint16_t wheel[4];

    /* Temperatures, DECODE_TEMP_INVALID when the sensor reports 0xFF. */
    int16_t  clt_c100;          /* 0.01 C, from 0x288 b1                    */
    int16_t  oil_c100;          /* 0.01 C, from 0x420 b3                    */

    /* The idle speed the ECU is holding the engine to, 10 rpm, from 0x288 b5
     * (docs/firmware/can-decoding.md; 78 warm on this car). IDLE_NO_TARGET
     * until the first 0x288: 2,550 rpm, which no idle hangs over. */
    uint8_t  idle_target;

    /* Tank, from 0x320 b2, seven bits of litres. The reserve lamp in bit 7
     * is deliberately not decoded -- see decode.c.
     *
     * tank_valid exists for the same reason fuel_counter_valid does, and it
     * is load-bearing in a way the others are not: zero is a PERFECTLY VALID
     * tank level, so there is no sentinel available the way there is for the
     * temperatures. Without the flag, a bus that has never sent 0x320 is
     * indistinguishable from an empty tank -- and compute.c latches the first
     * at-rest reading it sees into a baseline that is then written to the
     * EEPROM and restored on the next start. A fabricated zero does not stay
     * a display glitch; it becomes stored state. */
    uint8_t  tank_l;
    bool     tank_valid;        /* false until the first 0x320 arrives      */

    /* The fuel counter, from 0x480 b2-b3, already masked to 15 bits. */
    uint16_t fuel_counter;
    bool     fuel_counter_valid; /* false until the first 0x480 arrives     */

    /* The last of the ECU's own frames, 0x6B4, 0x6B5 or 0x6B6, as it came
     * (config.h, "the ECU's own frames"). Copied, not decoded:
     * compute_on_tel() reads it at once, and nothing else does. */
    uint8_t  tel[8];

    /* The cells of 0x6B4 and 0x6B6 that 0x60B carries, in 0x60B's
     * order and already with the wire's bias: the air's high and low byte,
     * the plate, the spark, the intake air >> 1, two bytes left 0 for the
     * fault code (txframes.c makes it of fault_bcd), the supply (config.h, "the cells of 0x60B").
     * 0, "not known", until the frame or the page came. */
    uint8_t  tel2[8];

    /* The fault code shown (config.h, "Fault"): which record of the fault
     * memory, from 0, and the fault pages since its code was taken
     * (FAULT_WAITING while it is waited for). */
    uint8_t  fault_want;
    uint8_t  fault_hold;
    /* Its P-code as the ECU sends it, BCD (P1240 is 0x1240); 0 with the
     * memory empty, FAULT_NOT_KNOWN until the fault page came. */
    uint16_t fault_bcd;

    /* 0x6B2, the idle's four bytes (config.h, "the idle's four bytes"). cyl
     * is the status two agreed on: CylConfig as 0x607 carries it (the number
     * one up, the high byte first), b0 without the lock and the refusal, the
     * release. cyl_new is the last good one in the same four, which the next
     * is compared with. cyl_n: 0 nothing, 1 cyl_new waits and cyl is not
     * known, CYL_AGREE the two are the same, CYL_WAITING cyl_new waits and
     * cyl still stands; from CYL_AGREE on, cyl is known. cyl_ms is the low
     * word of the time the last 0x6B2 came, by decode_cyl_seen(). */
    uint8_t  cyl[4];
    uint8_t  cyl_new[4];
    uint8_t  cyl_n;
    uint16_t cyl_ms;
    uint8_t  cyl_num;           /* b6, the request processed last (6.0)     */
    /* The image's own four, cylinders 1, 2, 3, 4, from 0x6B6's page 9
     * (7.3); 0 until it came, and for good before CYL_OWN_RELEASE. */
    uint8_t  cyl_own[4];

    uint8_t  brake;             /* 0x1A0 b1 & TRIM_BRAKE_BIT (6.0)          */

    /* The last tooth's law and its switch (config.h, "the last tooth's law
     * switched by the parking brake"; 9.0). */
    uint8_t  hand;              /* 0x320 b1 & LAW_HAND_BIT                  */
    uint8_t  trial;             /* 0x6B6 page 9 b6, the setting in force    */
    uint8_t  tune_num;          /* page 7 b2, the tuning's last request     */
} decode_state_t;

/* CRC-8 over n bytes: polynomial CYL_CRC_POLY, from 0, not reflected, no
 * final XOR -- 0x6B2's check and 0x6B8's request (config.h). */
uint8_t decode_crc8(const uint8_t *p, uint8_t n);

/* Zero state: no readings yet, speed invalid, temperatures invalid. */
void decode_init(decode_state_t *st);

/* Fold one frame in. Returns true when the identifier was one we care about
 * and the payload was long enough to use.
 *
 * dlc is honoured rather than assumed: 0x050 carries 4 bytes and 0x5D0 six,
 * so a parser hardcoding 8 would read past the end of those.
 */
bool decode_frame(decode_state_t *st, uint16_t can_id,
                  const uint8_t *data, uint8_t dlc);

/* The age of 0x6B2's status, measured where the contract asks for it: on
 * reception and at transmission (config.h, "the idle's four bytes").
 *
 * decode_cyl_seen(): after decode_frame() took a 0x6B2 in, with the pass's
 * time. A status that follows the one before by more than CYL_AGE_MS is the
 * first of a new run, whatever it agreed with.
 *
 * decode_cyl_age(): ten times a second, in 0x60B's slot, before the gestures
 * go by it (once a second, before 0x607, to 9.1: a gesture's condition could
 * hold on a status a second and a half old). A status older than
 * CYL_AGE_MS is "not known", and stays so until two fresh ones agree: this
 * runs so often that the sixteen bits of the time kept (65 s) never come
 * round to make an old status young.
 *
 * Macros and not functions, for the caller's sake: main.c's state is a
 * file-static, so here its fields are direct accesses, against a call and
 * the same fields behind a pointer (optimisation.md, section 13). `st` is
 * evaluated more than once: pass the address of an object and nothing with a
 * side effect. `now` is the free-running millisecond clock; only its low
 * word is used, and the difference is right across its wrap. */
#define decode_cyl_seen(st, now) \
    do { \
        if ((uint16_t)((uint16_t)(now) - (st)->cyl_ms) > (uint16_t)CYL_AGE_MS \
            && (st)->cyl_n > 1u) { \
            (st)->cyl_n = 1u; \
        } \
        (st)->cyl_ms = (uint16_t)(now); \
    } while (0)

#define decode_cyl_age(st, now) \
    do { \
        if ((uint16_t)((uint16_t)(now) - (st)->cyl_ms) > (uint16_t)CYL_AGE_MS) { \
            (st)->cyl_n = 0u; \
        } \
    } while (0)

/* Whole rpm, for the places that want a human number rather than quarters.
 *
 * This was a `static inline' in the header until the first XC8 build, which
 * emits an out-of-line copy of it into every translation unit that includes
 * decode.h and then warns (2053) about the copies nobody calls -- three
 * warnings on every build, which is exactly enough noise to hide a real one.
 * As an ordinary function it is one call for one shift, on a path that runs
 * twice per 0x480 frame, i.e. twice per 10 ms. */
uint16_t decode_rpm(const decode_state_t *st);

#endif /* DECODE_H */
