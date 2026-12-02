/* replay_core.h -- run a whole fixture through decode.c and compute.c.
 *
 * The exact counterpart of the loop in tools/replay.py, so that the numbers
 * the two produce can be compared. Header only; shared by test_compute.c,
 * test_txframes.c and replay_host.c.
 *
 * The frame 0x480 is the clock of the device: it is the only periodic input
 * whose period we trust (49.5 ms, argued in docs/firmware/can-decoding.md). Logs in
 * the viewer format carry real timestamps and those are used instead.
 */
#ifndef REPLAY_CORE_H
#define REPLAY_CORE_H

#include "compute.h"
#include "decode.h"
#include "logread.h"

typedef struct {
    decode_state_t st;
    compute_t      cp;
    uint32_t       span_ms;     /* first to last 0x480 */
    size_t         frames;
    size_t         fuel_frames;
    bool           timestamped;
    /* What compute_tick()'s refuelling rule zeroed: the trip as it stood at
     * each detected refuelling. tools/replay.py has no refuelling rule -- it
     * is the counter's oracle, not the tank's -- so the comparison adds these
     * back and diffs the whole log. test_compute.c holds the rule itself. */
    uint32_t       refuel_ul;
    uint32_t       refuel_mm;
    /* What 0x601 would carry after every 0x280: Torque, Power and the pedal
     * as compute_torque_nm(), compute_power_kw() and compute_pedal_pct()
     * read them, folded into an FNV-1a hash over four bytes a frame (Torque
     * big-endian, Power and the pedal one byte each) plus the extremes.
     * tools/torquesim.py, torque_summary(), folds the same stream from its
     * integer twin, and replay.py --host-build holds the two to the bit. */
    uint32_t       tq_hash;
    uint32_t       tq_moves;
    int16_t        tq_min, tq_max, kw_min, kw_max, tq_last;
    uint8_t        pedal_max;
} replay_result_t;

static inline uint32_t replay_fnv(uint32_t h, uint8_t b)
{
    return (h ^ b) * 16777619u;
}

static inline void replay_torque(replay_result_t *r)
{
    int16_t nm = compute_torque_nm(&r->cp);
    int16_t kw = compute_power_kw(&r->cp);
    uint8_t pd = compute_pedal_pct(&r->cp);
    if (nm != r->tq_last) {
        r->tq_moves++;
        r->tq_last = nm;
    }
    r->tq_hash = replay_fnv(r->tq_hash, (uint8_t)((uint16_t)nm >> 8));
    r->tq_hash = replay_fnv(r->tq_hash, (uint8_t)nm);
    r->tq_hash = replay_fnv(r->tq_hash, (uint8_t)kw);
    r->tq_hash = replay_fnv(r->tq_hash, pd);
    if (nm < r->tq_min) { r->tq_min = nm; }
    if (nm > r->tq_max) { r->tq_max = nm; }
    if (kw < r->kw_min) { r->kw_min = kw; }
    if (kw > r->kw_max) { r->kw_max = kw; }
    if (pd > r->pedal_max) { r->pedal_max = pd; }
}

/* Synthetic clock for the five oldest fixtures, which carry no timestamps at
 * all: n * 49.5 ms, rounded to whole milliseconds because that is the
 * resolution the firmware's timer has.
 *
 * THE PERIOD IS FICTIONAL AND IS KNOWN TO BE. 0x480 has no fixed period --
 * measured with adapter timestamps it is 26.4 frames/s at idle and 18.0 at
 * 2586 rpm (docs/firmware/can-decoding.md question 1). This exists so the two
 * implementations can be diffed against each other on those five logs, which
 * needs *a* clock rather than a correct one; every duration, flow and distance
 * derived from them is invalid as a fact about the car. The fuel totals are
 * not, because the counter is absolute. Use a _z1 fixture for anything that
 * has to be true. */
static inline uint32_t replay_synthetic_ms(uint32_t n)
{
    return (n * 99u + 1u) / 2u;
}

static inline bool replay_log(const char *name, replay_result_t *r)
{
    log_file_t lf;
    size_t i;
    uint32_t n480 = 0;
    uint32_t first_ms = 0, last_ms = 0;

    if (!log_load(name, &lf, true)) {
        return false;
    }

    decode_init(&r->st);
    compute_init(&r->cp);
    r->frames = lf.count;
    r->fuel_frames = 0;
    r->timestamped = lf.timestamped;
    r->refuel_ul = 0;
    r->refuel_mm = 0;
    r->tq_hash = 2166136261u;
    r->tq_moves = 0;
    r->tq_min = r->tq_max = r->kw_min = r->kw_max = r->tq_last = 0;
    r->pedal_max = 0;

    for (i = 0; i < lf.count; i++) {
        const log_frame_t *f = &lf.frames[i];
        uint32_t now_ms;
        uint32_t trip_ul, trip_mm;
        uint32_t refuels;

        decode_frame(&r->st, f->can_id, f->data, f->dlc);

        /* The health frame's grade and start detector, on every 0x280, the
         * way main.c calls them. Only on a log with real time: the settle
         * delay and the crank clock are durations, and a synthesised clock
         * would grade the synthesis. tools/idledips.py skips the same logs. */
        if (f->can_id == CAN_ID_ENGINE && r->timestamped) {
            compute_on_engine(&r->cp, &r->st, (uint32_t)f->ts_ms);
            /* A filled block is finished at once here, where main.c does it
             * in the next 0x605 slot: the oracle finishes it at once, and
             * nothing else reads it in between. test_scheduler.c drives the
             * slot the way main.c does. */
            compute_cyl_update(&r->cp);
            replay_torque(r);
        }

        if (f->can_id != CAN_ID_FUEL) {
            continue;
        }
        now_ms = r->timestamped ? (uint32_t)f->ts_ms : replay_synthetic_ms(n480);
        if (n480 == 0) {
            first_ms = now_ms;
        }
        last_ms = now_ms;
        n480++;

        /* Distance first, then the counter -- the same order as replay.py.
         * A refuelling can only be confirmed standing, so the distance this
         * one tick integrated before the reset is nil. */
        trip_ul = r->cp.total_ul;
        trip_mm = r->cp.total_mm;
        refuels = r->cp.refuels;
        compute_tick(&r->cp, &r->st, now_ms);
        if (r->cp.refuels != refuels) {
            r->refuel_ul += trip_ul;
            r->refuel_mm += trip_mm;
        }
        compute_on_fuel(&r->cp, &r->st, now_ms);
    }

    r->fuel_frames = n480;
    r->span_ms = last_ms - first_ms;
    log_free(&lf);
    return true;
}

#endif /* REPLAY_CORE_H */
