/* sched.h -- replay a fixture through the core THE WAY main.c DRIVES IT.
 *
 * Header only, like the rest of test/.
 *
 * WHY THIS EXISTS, AND IT IS NOT A SECOND replay_core.h. replay_core.h feeds
 * the core off the 0x480 frames: one call to compute_tick() per fuel frame,
 * about 38 ms apart. That is how tools/replay.py works and it is the right
 * shape for diffing the two implementations against each other.
 *
 * It is NOT how the firmware runs. main.c calls compute_tick() on every pass
 * of the scheduler, which on the real part is every ~100 us, and drains the
 * CAN FIFO on every pass as well. Everything that depends on HOW OFTEN the
 * core is called is therefore invisible to replay_core.h -- and that
 * exactly that hid a 6.4 % under-reading of every distance the device would
 * have reported, because v * 1 ms / 3600 truncates to whole millimetres.
 * The fixtures agreed with Python about a wrong number for weeks.
 *
 * So this harness runs a millisecond clock and reproduces main.c's structure:
 *
 *   every tick_ms      deliver whatever frames have arrived, compute_tick()
 *   every TX_SLOT_MS   one transmit slot, which sends at most one frame --
 *                      the gathers happen at their real rate inside it, and
 *                      the EEPROM write is simulated as a blocking gap that
 *                      loses frames
 *
 * The slots matter as much as the gathers. main.c may emit AT MOST ONE FRAME
 * PER PASS, because a receiver with two buffers loses whichever of ours lands
 * third on the wire -- measured, config.h has it. That is a property of the
 * schedule and of nothing else, so this is the only harness that can hold it:
 * every simulated send is recorded here and
 * sched_never_sends_two_frames_in_one_pass() is the assertion.
 *
 * The tick is a parameter on purpose: the property that matters is that the
 * answers do not depend on it. test_scheduler.c is where that is asserted.
 */
#ifndef SCHED_H
#define SCHED_H

#include <string.h>

#include "compute.h"
#include "config.h"
#include "decode.h"
#include "logread.h"
#include "persist.h"
#include "txframes.h"

/* The EEPROM write blocks for twelve bytes at the 4 ms typical of DS39977C
 * Table 31-1, D122. main.c's comment argues that the frames lost behind it
 * cost nothing; sched_eeprom_blindness_costs_nothing() is where that argument
 * is finally tested rather than asserted. */
#define SCHED_EEPROM_BLOCK_MS   48u

typedef struct {
    uint32_t tick_ms;           /* how often main.c is imagined to come round */
    uint32_t jitter_ms;         /* ... plus 0..jitter, because it is not a timer */
    bool     eeprom_writes;     /* simulate the blocking write and its losses */
    /* The status of 0x6B2 (config.h, "the idle's four bytes"), which no
     * fixture holds -- no capture had been made on a -tel6 image when the
     * converter learnt to read it. So the harness puts one on the bus among
     * the log's frames: cyl_frame as it stands, every cyl_period_ms (0: none)
     * from cyl_from_ms after the log's first frame until cyl_until_ms after
     * it (0: to the end), and cyl_other in its place every cyl_other_every-th
     * time (0: never). It goes the way a logged frame goes -- decode_frame(),
     * decode_cyl_seen(), and lost behind an EEPROM write like any other.
     * With each comes 0x6B6's page 9 saying set B, as an image of release 11
     * and later says its own four (7.3; the log's own 0x6B6 has no such
     * page). */
    uint32_t cyl_period_ms;
    uint32_t cyl_from_ms;
    uint32_t cyl_until_ms;
    uint8_t  cyl_frame[8];
    uint8_t  cyl_other[8];
    uint32_t cyl_other_every;
} sched_opts_t;

/* The real loop is not a timer. A pass takes 50-130 us depending on how many
 * frames were waiting, and every hundredth one carries the whole transmit slot
 * -- so the interval between two calls to compute_tick() is irregular by a
 * factor of thirty. A fixed tick is the easy case; jitter is the honest one,
 * and anything that only works on a regular grid fails here. */
static inline uint32_t sched_jitter(uint32_t *seed, uint32_t span)
{
    uint32_t x = *seed;
    x ^= x << 13; x ^= x >> 17; x ^= x << 5;
    *seed = x;
    return span == 0u ? 0u : x % (span + 1u);
}

typedef struct {
    decode_state_t st;
    compute_t      cp;
    tx_values_t    tx;          /* the last gather, i.e. what 0x600/0x601 held */
    uint32_t       span_ms;
    size_t         frames_seen;
    size_t         frames_lost; /* dropped behind an EEPROM write */
    size_t         gathers;
    /* The extremes over EVERY gather, not just the last one. A test that says
     * it checked three thousand frames and checked the one left in the struct
     * at the end is worse than no test: it reads as coverage and is not. */
    uint16_t       max_fuel_now_d;
    uint16_t       max_fuel_avg_d;
    uint16_t       max_range_km;
    uint32_t       counter_sum_ul;  /* every delta, added up independently */
    /* The transmit schedule, which is a correctness property of its own --
     * see the header comment and config.h. */
    size_t         sends;           /* frames the schedule would have sent   */
    size_t         sends_by[12];    /* 0x600 to 0x609, 0x60B, 0x6B8, by SCHED_TX_* */
    size_t         two_in_one_pass; /* MUST stay zero                        */
    uint32_t       min_send_gap_ms; /* the closest two frames ever came      */
    uint32_t       last_send_ms;
    /* Every 0x607 as txframes_knock() made it: how many carried CylConfig in
     * b5-b6 and how many "not known", the smallest and largest word among
     * those that did, when the first and the last of them left (after the
     * log's first frame), and the frame's other six bytes folded into a
     * hash, so two runs can be held to "nothing else moved". */
    size_t         cyl_known;
    size_t         cyl_unknown;
    uint16_t       cyl_word_min, cyl_word_max;
    uint32_t       cyl_first_ms, cyl_last_ms;
    uint32_t       knock_hash;
    size_t         cyl_sent;        /* statuses the harness put on the bus   */
    size_t         cyl_lost;        /* ... and lost behind an EEPROM write   */
} sched_result_t;

enum { SCHED_TX_FUEL = 0, SCHED_TX_ENGINE, SCHED_TX_TRIP, SCHED_TX_DIAG,
       SCHED_TX_HEALTH, SCHED_TX_ROUGH, SCHED_TX_MISF, SCHED_TX_KNOCK,
       SCHED_TX_LAMBDA, SCHED_TX_DRIVE, SCHED_TX_AIR, SCHED_TX_CLEAR };

/* One frame leaves the scheduler. `in_pass' counts the frames this pass has
 * already emitted, so the second one is the finding rather than the gap that
 * follows it. */
static inline void sched_sent(sched_result_t *r, int which, uint32_t now,
                              unsigned *in_pass)
{
    if (*in_pass != 0u) {
        r->two_in_one_pass++;
    }
    (*in_pass)++;

    if (r->sends != 0u) {
        uint32_t gap = (uint32_t)(now - r->last_send_ms);

        if (gap < r->min_send_gap_ms) {
            r->min_send_gap_ms = gap;
        }
    }
    r->last_send_ms = now;
    r->sends++;
    r->sends_by[which]++;
}

/* One 0x607 as it left, into the result. */
static inline void sched_knock_sent(sched_result_t *r, const uint8_t *out,
                                    uint32_t since_first)
{
    uint16_t word = (uint16_t)(((uint16_t)out[5] << 8) | out[6]);
    uint8_t i;

    for (i = 0u; i < 8u; i++) {
        if (i != 5u && i != 6u) {
            r->knock_hash = (r->knock_hash ^ out[i]) * 16777619u;
        }
    }
    if (word == 0u) {
        r->cyl_unknown++;
        return;
    }
    if (r->cyl_known == 0u) {
        r->cyl_first_ms = since_first;
        r->cyl_word_min = word;
        r->cyl_word_max = word;
    }
    if (word < r->cyl_word_min) { r->cyl_word_min = word; }
    if (word > r->cyl_word_max) { r->cyl_word_max = word; }
    r->cyl_last_ms = since_first;
    r->cyl_known++;
}

/* The independent fuel total. compute_on_fuel() has the restart rule inside
 * it, so this repeats the rule rather than the arithmetic: what it checks is
 * that total_ul is the sum of exactly the deltas the rule accepts. */
static inline void sched_shadow_counter(sched_result_t *r, uint16_t counter,
                                        uint16_t rpm_q4, bool *have,
                                        uint16_t *prev)
{
    if (counter == 0u || rpm_q4 == 0u) {
        *prev = counter;
        *have = true;
        return;
    }
    if (!*have) {
        *prev = counter;
        *have = true;
        return;
    }
    r->counter_sum_ul += (uint16_t)((counter - *prev) % COUNTER_MODULO);
    *prev = counter;
}

/* Only fixtures that carry real timestamps can be run here: a synthetic clock
 * derived from the frames themselves would defeat the whole point, which is to
 * decouple the clock from the arrivals. Returns false for the others. */
static inline bool sched_run(const char *name, sched_opts_t o,
                             sched_result_t *r)
{
    log_file_t lf;
    size_t next = 0;
    uint32_t now, first, last;
    uint32_t last_slot, last_write;
    uint8_t  slot = 0u;
    uint8_t  sub = 0u;
    uint32_t blocked_until = 0;
    uint32_t jseed = 0x2545F491u;
    bool     shadow_have = false;
    uint16_t shadow_prev = 0;
    uint32_t cyl_next;

    if (!log_load(name, &lf, true)) {
        return false;
    }
    if (!lf.timestamped || lf.count == 0) {
        log_free(&lf);
        return false;
    }

    memset(r, 0, sizeof *r);
    decode_init(&r->st);
    compute_init(&r->cp);

    first = (uint32_t)lf.frames[0].ts_ms;
    last  = (uint32_t)lf.frames[lf.count - 1].ts_ms;
    now = first;
    last_slot = now;
    last_write = now;
    r->min_send_gap_ms = 0xFFFFFFFFu;
    r->knock_hash = 2166136261u;
    cyl_next = first + o.cyl_from_ms;

    for (;;) {
        /* The status of 0x6B2 the options ask for, due by now. */
        while (o.cyl_period_ms != 0u && cyl_next <= now &&
               (o.cyl_until_ms == 0u ||
                (uint32_t)(cyl_next - first) < o.cyl_until_ms)) {
            static const uint8_t k_own[8] = { 0x90, 128, 138, 134, 128, 0, 0, 0 };
            const uint8_t *d = o.cyl_frame;

            r->cyl_sent++;
            if (o.cyl_other_every != 0u &&
                r->cyl_sent % o.cyl_other_every == 0u) {
                d = o.cyl_other;
            }
            if (blocked_until != 0u && cyl_next < blocked_until) {
                r->cyl_lost++;
            } else {
                (void)decode_frame(&r->st, CAN_ID_TEL_REST, k_own, 8u);
                if (decode_frame(&r->st, CAN_ID_CYL, d, 8u)) {
                    decode_cyl_seen(&r->st, now);
                }
            }
            cyl_next += o.cyl_period_ms;
        }

        /* Deliver every frame that has arrived since the previous pass. The
         * module fills its FIFO whether or not the CPU is listening, so a
         * frame that arrives while the EEPROM write blocks is lost rather
         * than delayed -- that is the part worth simulating. */
        while (next < lf.count && (uint32_t)lf.frames[next].ts_ms <= now) {
            const log_frame_t *f = &lf.frames[next++];

            if (blocked_until != 0u && (uint32_t)f->ts_ms < blocked_until) {
                r->frames_lost++;
                continue;
            }
            r->frames_seen++;
            if (!decode_frame(&r->st, f->can_id, f->data, f->dlc)) {
                continue;
            }
            if (f->can_id == CAN_ID_FUEL) {
                sched_shadow_counter(r, r->st.fuel_counter, r->st.rpm_q4,
                                     &shadow_have, &shadow_prev);
                compute_on_fuel(&r->cp, &r->st, now);
            } else if (f->can_id == CAN_ID_ENGINE) {
                compute_on_engine(&r->cp, &r->st, now);
            } else if (f->can_id == CAN_ID_CYL) {
                decode_cyl_seen(&r->st, now);
            } else if (f->can_id >= CAN_ID_TEL_FAST) {
                compute_on_tel(&r->cp, &r->st, f->can_id, now);
            }
        }

        compute_tick(&r->cp, &r->st, now);

        if ((uint32_t)(now - last_slot) >= (uint32_t)TX_SLOT_MS) {
            unsigned in_pass = 0u;

            last_slot = now;

            if (sub == (uint8_t)TX_SUB_FUEL) {
                txframes_gather(&r->tx, &r->cp, &r->st, 503, now);
                r->gathers++;
                if (r->tx.fuel_now_d > r->max_fuel_now_d) {
                    r->max_fuel_now_d = r->tx.fuel_now_d;
                }
                if (r->tx.fuel_avg_d > r->max_fuel_avg_d) {
                    r->max_fuel_avg_d = r->tx.fuel_avg_d;
                }
                if (r->tx.range_km > r->max_range_km) {
                    r->max_range_km = r->tx.range_km;
                }
                sched_sent(r, SCHED_TX_FUEL, now, &in_pass);
            } else if (sub == (uint8_t)TX_SUB_ENGINE) {
                sched_sent(r, SCHED_TX_ENGINE, now, &in_pass);
            } else if (sub == (uint8_t)TX_SUB_AIR) {
                sched_sent(r, compute_clear_step(&r->cp, &r->st, now)
                              ? SCHED_TX_CLEAR : SCHED_TX_AIR, now, &in_pass);
            } else if (sub == (uint8_t)TX_SUB_LAMBDA) {
                compute_tel_lambda(&r->cp);
                txframes_gather_lambda(&r->tx, &r->cp, now);
                sched_sent(r, SCHED_TX_LAMBDA, now, &in_pass);
            } else if (slot == (uint8_t)TX_SLOT_TRIP) {
                txframes_gather_trip(&r->tx, &r->cp, now);
                sched_sent(r, SCHED_TX_TRIP, now, &in_pass);
            } else if (slot == (uint8_t)TX_SLOT_DIAG) {
                sched_sent(r, SCHED_TX_DIAG, now, &in_pass);
            } else if (slot == (uint8_t)TX_SLOT_HEALTH) {
                compute_tel_second(&r->cp, &r->st);
                txframes_gather_health(&r->tx, &r->cp, now);
                sched_sent(r, SCHED_TX_HEALTH, now, &in_pass);
            } else if (slot == (uint8_t)TX_SLOT_ROUGH) {
                compute_tel_weak(&r->cp);
                txframes_gather_rough(&r->tx, &r->cp, now);
                sched_sent(r, SCHED_TX_ROUGH, now, &in_pass);
            } else if (slot == (uint8_t)TX_SLOT_MISF) {
                txframes_gather_misf(&r->tx, &r->cp, now);
                sched_sent(r, SCHED_TX_MISF, now, &in_pass);
            } else if (slot == (uint8_t)TX_SLOT_KNOCK) {
                uint8_t out[TXFRAME_DLC];

                txframes_gather_knock(&r->tx, &r->cp, now);
                decode_cyl_age(&r->st, now);
                txframes_knock(&r->tx, &r->st, out);
                sched_knock_sent(r, out, (uint32_t)(now - first));
                sched_sent(r, SCHED_TX_KNOCK, now, &in_pass);
            } else if (slot == (uint8_t)TX_SLOT_DRIVE) {
                txframes_gather_drive(&r->tx, &r->cp, &r->st, now);
                sched_sent(r, SCHED_TX_DRIVE, now, &in_pass);
            }

            slot++;
            if (slot >= (uint8_t)TX_SLOTS_PER_SEC) {
                slot = 0u;
            }
            sub++;
            if (sub >= (uint8_t)TX_SUBS) {
                sub = 0u;
            }

            /* persist_save() decides for itself, every PERSIST_INTERVAL_MS.
             * Here only its
             * cost is modelled: the clock keeps running through the write --
             * hal_eeprom_write() restores GIE as soon as the unlock sequence
             * is over -- but nothing is received.
             *
             * NO WRITE IN THE LAST SECOND OF THE RECORDING, and the reason is
             * the property itself rather than convenience. "A gap costs
             * nothing" is exactly the statement "the next 0x480 after the gap
             * accounts for everything burned during it", because the counter
             * is absolute. A gap with no next frame is outside that claim: the
             * fuel really is unaccounted, and in a car it never happens
             * because the engine does not stop at the same instant the write
             * does. Without this guard the harness manufactures that case at
             * the end of every log and the test measures the fixture's
             * length rather than the firmware.
             *
             * And none while the pedal is on the floor, as main.c holds it
             * (PULL_RUNNING): the knock figures read neighbouring frames. */
            if (slot == (uint8_t)TX_SLOT_PERSIST + 1u && o.eeprom_writes &&
                r->st.throttle < (uint8_t)KNOCK_PULL_THROTTLE &&
                (uint32_t)(last - now) > (uint32_t)SCHED_EEPROM_BLOCK_MS + 1000u &&
                (uint32_t)(now - last_write) >= (uint32_t)PERSIST_INTERVAL_MS) {
                last_write = now;
                blocked_until = now + SCHED_EEPROM_BLOCK_MS;
                now = blocked_until;
            }
        }

        if (now >= last && next >= lf.count) {
            break;
        }
        now += o.tick_ms + sched_jitter(&jseed, o.jitter_ms);
    }

    r->span_ms = last - first;
    log_free(&lf);
    return true;
}

#endif /* SCHED_H */
