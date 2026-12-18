/* compute.h -- the arithmetic. PURE C, no hardware.
 *
 * Everything is scaled integers. The PIC18 has no floating point unit, the
 * accumulators have to be exact, and every quantity we transmit ends up as an
 * integer on the wire anyway -- so a float would only be a place for rounding
 * to hide.
 *
 * Three entry points drive it:
 *
 *   compute_on_fuel()  called for every 0x480, which is the heartbeat of the
 *                      whole device. 0x480 HAS NO FIXED PERIOD -- it arrives
 *                      on a 10 ms grid, 26/s at idle and 18/s at 2600 rpm, so
 *                      nothing here may assume a rate. See docs/firmware/can-decoding.md
 *                      question 1.
 *   compute_tick()     called on the scheduler tick: integrates distance and
 *                      samples the tank
 *   compute_on_engine() called for every 0x280: grades the idle and watches
 *                      the start, for the health frame 0x604, and reads the
 *                      knock control's retard through a pull
 *
 * Everything else is a getter that converts the accumulators into the unit a
 * frame wants. They are cheap and stateless, so main.c can call them straight
 * from the transmit slot.
 */
#ifndef COMPUTE_H
#define COMPUTE_H

#include <stdbool.h>
#include <stdint.h>

#include "config.h"
#include "decode.h"

/* One bucket of the flow window: everything burned in a quarter of a second,
 * and how long that quarter second really was. Both fit a uint16 because a
 * bucket closes at FLOW_BUCKET_MS and compute_on_fuel refuses to add a sample
 * more than FLOW_WINDOW_MS long. */
typedef struct {
    uint16_t ul;                /* fuel burned in this bucket */
    uint16_t ms;                /* over this long             */
} flow_bucket_t;

/* The camshaft's mark (config.h, 0x605): the spans of each slot summed
 * over rounds. A struct of its own so that it is cleared in one memset. */
typedef struct {
    uint16_t total[4];          /* ms, the rounds so far and the open one    */
    uint16_t need;              /* CYL_MARK_SLOPE_MS for each finished round */
    uint8_t  cnt[4];            /* spans in the open round, per slot         */
    uint8_t  full;              /* slots that have their CYL_MARK_ROUND      */
    uint8_t  rounds;
} cyl_mark_t;

/* The cylinders' running mean: a sub-block being summed and the sum of up
 * to CYL_ACC_SUBS of them. [4] of acc is engine speed's. */
typedef struct {
    uint32_t acc[5];
    uint32_t sub[5];            /* steps, offset by CYL_STEP_CLAMP_Q4; wider
                                 * than they need, so that one loop folds
                                 * the five                                  */
    uint8_t  sub_n;
    uint8_t  n;                 /* sub-blocks in acc, up to CYL_ACC_SUBS     */
} cyl_acc_t;

/* The engine-health state behind 0x604. None of it is persisted and none of
 * it is cleared by a refuelling: it describes the current engine start, and
 * compute_on_engine() clears it itself when the next one begins. Every field
 * mirrors a variable of roughness() or start_fields() in tools/idledips.py,
 * which are its oracles -- replay.py --host-build diffs the two exactly. */
typedef struct {
    /* --- the idle grade ------------------------------------------------- */
    uint32_t rough_acc;         /* quarter-rpm steps << ROUGH_SHIFT          */
    uint16_t rough_n;           /* steps graded this start, stops at 256     */
    uint32_t base;              /* idle baseline, quarter rpm << IDLE_BASE_SHIFT */
    uint32_t idle_since_ms;     /* the settle delay runs from here           */
    uint32_t prev_ms;           /* previous gated frame, for the idle clock  */
    uint32_t idle_ms;           /* settled idle graded this start            */
    uint16_t prev_rpm_q4;       /* the last VALUE of the field, not frame    */
    bool     in_gate;           /* base and idle_since_ms mean something     */
    bool     have_prev_ms;
    bool     have_prev_rpm;
    bool     idling;            /* settled on the last frame                 */

    /* --- the misfire estimate, misfires() in idledips.py ---------------- */
    uint8_t  misf_bucket[MISF_WINDOW_S]; /* events per second of idle      */
    uint32_t misf_next_ms;      /* idle_ms at which the window steps on      */
    uint16_t misf_sum;          /* the window's total                        */
    uint16_t misf_total;        /* this start, saturating at MISF_TOTAL_MAX  */
    uint8_t  misf_idx;          /* the bucket being filled                   */
    uint8_t  misf_filled;       /* buckets stepped into since the start      */
    bool     misf_armed;        /* the next dip may count                    */

    /* --- each cylinder's share, CylTrack in idledips.py, for 0x605 ------- */
    uint32_t cyl_ph;            /* crank phase, CYL_HALF_PH = on a stroke   */
    uint32_t cyl_prev_ms;       /* the 0x280 frame before this one          */
    uint16_t cyl_prev_rpm;
    bool     cyl_have_prev;
    uint16_t cyl_r_prev;        /* the stroke before the current one        */
    uint16_t cyl_r_cur;         /* the current stroke, not yet committed    */
    uint8_t  cyl_slot;          /* the current stroke's slot, 0-3           */
    uint8_t  cyl_lock;          /* 0 none, 1 one stroke, 2 a step to commit */
    uint8_t  cyl_quiet;         /* idling strokes in a row, saturating      */
    bool     cyl_warm;          /* the oil at the last idling stroke         */
    /* the camshaft's mark */
    uint16_t cyl_span_t0;       /* now_ms, low word, at the open span's start */
    uint8_t  cyl_span_frames;
    uint8_t  cyl_span_slot;
    bool     cyl_span_open;
    cyl_mark_t cyl_mark;
    uint8_t  cyl_name;          /* the late slot, cylinder 4's; CYL_NO_NAME */
    /* the running mean */
    cyl_acc_t cyl_acc;
    uint32_t cyl_done[5];       /* cyl_acc.acc as it was at a figure's      */
    uint8_t  cyl_done_n;        /* making, its sub-blocks and the name it   */
    uint8_t  cyl_done_late;     /* had, waiting for the 0x605 slot          */
    bool     cyl_pending;
    uint8_t  cyl_dev[4];        /* the last figure, cylinders 1-4; ⚠ one    */
                                /* memset clears these and cyl_weak         */
    uint8_t  cyl_weak;          /* 1-4, HEALTH_UNKNOWN before a figure      */
    uint8_t  cyl_blocks;        /* figures this start, saturating           */

    /* --- the drive's warm idles, 0x606 ----------------------------------
     * Per power-up: an engine restart clears none of it. */
    uint32_t hist_warm_ms;      /* warm settled idle                         */
    uint32_t hist_health_sum;   /* IdleHealth, a warm second once it is known */
    uint16_t hist_health_n;
    uint16_t hist_misf;         /* misfire-estimate events while warm        */
    uint32_t hist_weak_sum;     /* the weakest cylinder's byte, warm figures */
    uint16_t hist_weak_n;
    uint16_t hist_weak_count[4];
    bool     hist_warm;         /* this frame is warm                        */
    bool     cyl_done_warm;     /* the waiting figure was summed warm        */

    /* --- the start ------------------------------------------------------ */
    uint8_t  start_phase;       /* HEALTH_START_* in compute.c               */
    bool     start_seen;        /* the current start was watched from rest   */
    uint32_t start_ms;          /* first turn, then first firing             */
    uint16_t fire_rpm;
    uint16_t low_rpm;
    uint8_t  start_crank;       /* the three fields as they go on the wire,  */
    uint8_t  start_dip;         /* HEALTH_UNKNOWN until measured             */
    uint8_t  start_clt;
} health_t;

/* One drive's warm idles, as 0x606 and 0x607 carry them and as the EEPROM
 * keeps them (persist.h); config.h, 0x606, has the units. 255 = not known.
 * ⚠ health to knocks are filled with one memset: keep them together. */
typedef struct {
    uint16_t idle_s;
    uint8_t  health;
    uint8_t  misf;
    uint8_t  weak;
    uint8_t  weak_cyl;
    uint8_t  knocks;            /* the drive's knocks in its pulls (knock_t) */
} hist_record_t;

/* The knock control's retard through a full-throttle pull, for 0x605 b6 and
 * 0x606 b6 (config.h, "the knock control's retard"). Per power-up, like the
 * drive's warm idles: an engine restart clears none of it, and none of it is
 * persisted from here -- Knocks goes into the drive record with the rest.
 * KnockTrack in tools/idledips.py is the oracle, field for field. */
typedef struct {
    uint8_t  held;              /* frames of full throttle, to KNOCK_HOLD_FRAMES */
    uint8_t  n_hist;            /* differences held in d1, d2: 0-2            */
    uint8_t  d1;                /* b4 - b1 + KNOCK_D_BIAS, the frame before   */
    uint8_t  d2;                /* and the one before that                    */
    uint8_t  count;             /* the leaky count of spikes                  */
    uint8_t  held_bits;         /* the spike the last knock was counted at;
                                 * 0 = no retard present                      */
    uint8_t  pull_bits;         /* this pull's largest spike, to KNOCK_NIBBLE_MAX */
    uint8_t  drv_bits;          /* the drive's, the same                      */
    uint8_t  knocks;            /* the drive's knocks. All three are
                                 * HEALTH_UNKNOWN until a pull has been read  */
} knock_t;

/* Torque, Power and the pedal as 0x601 carries them (config.h, the gate of
 * 2/12/2026). Stepped on every 0x280 by compute_on_engine(); none of it is
 * persisted. tools/torquesim.py mirrors it exactly. */
typedef struct {
    int32_t  y_cnm;             /* the filtered torque, 0.01 Nm, signed       */
    int32_t  shown_cnm;         /* shown_nm x 100, for the hysteresis         */
    int16_t  shown_d;           /* shown_kw x 10, the same                    */
    int16_t  shown_nm;          /* whole Nm, what goes on the wire            */
    int16_t  shown_kw;          /* whole kW                                   */
    uint16_t pedal_cp;          /* the pedal shown, 0.01 %                    */
    uint32_t prev_ms;           /* the previous 0x280                         */
    uint32_t rest_ms;           /* the pedal at rest since                    */
    uint32_t pub_ms;            /* the last publication                       */
    bool     have_prev;
    bool     resting;           /* rest_ms means something                    */
    bool     have_pub;
} torque_t;

typedef struct {
    /* --- the trip accumulators, cleared on refuelling and persisted ----- */
    uint32_t total_ul;          /* microlitres since the last reset         */
    uint32_t total_mm;          /* millimetres since the last reset         */

    /* --- fuel counter tracking ----------------------------------------- */
    uint16_t prev_counter;
    bool     have_prev;
    uint32_t last_fuel_ms;
    uint32_t restarts;          /* how often the engine-off rule fired      */

    /* --- sliding window the instantaneous flow is averaged over --------- */
    flow_bucket_t flow[FLOW_BUCKETS];
    uint8_t  flow_open;         /* the bucket still being filled            */
    uint32_t flow_ul_s;         /* the answer, microlitres per second       */

    /* --- distance ------------------------------------------------------- */
    uint32_t last_tick_ms;
    /* What the last division by 3600 left over, carried into the next step so
     * the integration has no bias at all. Always under 3600, i.e. under one
     * millimetre of distance. See DIST_TICK_MS in config.h. */
    uint16_t dist_rem;
    bool     have_tick;

    /* --- the rolling basis behind Range, updated once per kilometre ------ */
    uint32_t seg_cur_ul;        /* burned so far in the kilometre in progress */
    uint32_t seg_cur_mm;        /* and how far into it we are                 */
    /* Consumption in 0.1 l/100 km shifted up by RANGE_BASIS_Q4, so the filter
     * can move in steps smaller than a display digit. IT IS NEVER ZERO --
     * compute_init() opens it at the default, compute_restore() seeds it from
     * the persisted trip average and compute_reset_trip() leaves it alone.
     * config.h says what it cost when it could be. */
    uint16_t basis_q4;

    /* --- tank level, the settled baseline and the refuelling trigger ----- */
    /* The settled at-rest level in 1/256 litre, so the filter needs no
     * division: a uint16 holds 127 l comfortably. tank_stable_l is its whole
     * part and the only piece that reaches the EEPROM. */
    uint16_t tank_rest_q8;
    uint8_t  refuel_high;       /* consecutive at-rest samples above the rise */
    uint8_t  rest_s;            /* consecutive at-rest samples, saturating at
                                 * REFUEL_ARM_S. Below it the refuelling rule
                                 * is not armed: the float is still settling
                                 * from whatever the car was just doing.      */
    bool     have_moved;        /* the car has been seen moving since the
                                 * ignition came on. It separates ARRIVING at
                                 * a stop, where the reference may take up the
                                 * level found there, from STARTING at one,
                                 * where the EEPROM reference is the only
                                 * truth there is. config.h says why.         */
    uint8_t  tank_stable_l;     /* settled level at rest; survives in EEPROM */
    bool     tank_stable_valid;
    uint32_t tank_damped_ml;    /* 0.001 l, first order, TANK_DAMP_SAMPLES  */
    bool     tank_damped_valid;
    uint32_t last_tank_ms;
    uint32_t refuels;           /* how often the trip was cleared           */

    /* --- liveness ------------------------------------------------------- */
    uint32_t last_data_ms;
    bool     have_data;

    /* --- engine health, for 0x604 --------------------------------------- */
    health_t health;
    torque_t tq;
    knock_t  knock;
} compute_t;

/* Empty accumulators, nothing known yet. */
void compute_init(compute_t *c);

/* Clear only what the average is made of. The tank state, the flow window and
 * the rolling Range basis survive -- they describe the present, not the trip,
 * and a tankful of fuel does not change how the car is being driven. */
void compute_reset_trip(compute_t *c);

/* Restore what persist.c read back out of the EEPROM. Called once at start-up
 * and never again, AFTER compute_init(), whose defaults it overwrites where
 * the record has something better. It seeds both filters -- the tank baseline
 * and the Range basis -- rather than leaving either to be established by the
 * first sample or the first kilometre after the key turn. */
void compute_restore(compute_t *c, uint32_t total_ul, uint32_t total_mm,
                     uint8_t tank_stable_l, bool tank_stable_valid);

/* One 0x480 frame. This is where the counter delta, the restart rule and the
 * flow window live. now_ms is a free-running millisecond clock. */
void compute_on_fuel(compute_t *c, const decode_state_t *st, uint32_t now_ms);

/* Scheduler tick: integrates distance since the previous tick and samples the
 * tank once a second. Safe to call as often as you like. */
void compute_tick(compute_t *c, const decode_state_t *st, uint32_t now_ms);

/* One 0x280 frame, already folded into st. Steps the idle grade on a change of
 * the engine-speed field, runs the start detector and reads the knock
 * control's retard off the two torque bytes; see config.h, 0x604.
 * now_ms is the same free-running clock the other two take. No division and
 * no multiplication beyond a shift -- it runs 94 times a second; the one
 * loop is the copy of the knock state in and out (compute.c, knock_step()). */
void compute_on_engine(compute_t *c, const decode_state_t *st, uint32_t now_ms);

/* The health frame's bytes before the wire bias (txframes.c adds WIRE_BIAS),
 * HEALTH_UNKNOWN where not known.
 * Called once a second from the health slot, so the one division by 1000 in
 * the idle seconds costs nothing that matters. */
uint8_t compute_idle_rough(const compute_t *c);     /* 1/32 rpm            */
uint8_t compute_idle_health(const compute_t *c);    /* 0-200, 100 = before */
uint8_t compute_idle_s(const compute_t *c);         /* seconds, saturating */
uint8_t compute_misfires(const compute_t *c);       /* last minute of idle */
uint8_t compute_misf_avg(const compute_t *c);       /* 0.1 a minute        */

/* A sub-block waiting since the last call becomes the four deviations.
 * Called from the 0x605 slot, once a second, and NOT from the receive path:
 * it is the one piece of the cylinder frame that costs milliseconds, and a
 * figure waits about every 2.5 s of idling (CYL_SUB_STROKES). A no-op when
 * nothing is waiting. */
void compute_cyl_update(compute_t *c);

/* This drive's warm idles so far, and its knocks, before the wire bias
 * (txframes.c) -- the EEPROM record's units. config.h, 0x606. */
void compute_hist(const compute_t *c, hist_record_t *out);

/* 0x605 b6: PullRetard in the low nibble, DrvRetard in the high, each
 * saturating at KNOCK_NIBBLE_MAX; HEALTH_UNKNOWN before the drive's first
 * pull has been read. config.h, "the knock control's retard". */
uint8_t compute_knock_retard(const compute_t *c);

/* The cylinder frame's bytes, held from the last finished block of this
 * start; HEALTH_UNKNOWN before the first. cyl is 1-4. config.h, 0x605. */
uint8_t compute_cyl_dev(const compute_t *c, uint8_t cyl); /* 0.5 %, 128 = mean */
uint8_t compute_cyl_weak(const compute_t *c);       /* 1-4                 */
uint8_t compute_cyl_blocks(const compute_t *c);     /* figures this start  */
bool    compute_cyl_named(const compute_t *c);

/* False once the bus has gone quiet for longer than DATA_TIMEOUT_MS. The
 * transmitted frames then go to zero rather than freezing at their last
 * reading, which would look plausible and be wrong. */
bool compute_data_live(const compute_t *c, uint32_t now_ms);

/* --- derived quantities, in the units the frames use --------------------- */

uint16_t compute_flow_lh_c(const compute_t *c);     /* 0.01 l/h            */
uint16_t compute_fuel_now_d(const compute_t *c,
                            const decode_state_t *st); /* 0.1, dual unit   */
uint16_t compute_avg_l100_d(const compute_t *c);    /* 0.1 l/100 km        */
uint16_t compute_tank_d(const compute_t *c);        /* 0.1 l, damped       */
/* Range from the damped tank level, never the instantaneous one -- see the
 * comment on the definition. Takes no decode_state_t for that reason. */
uint16_t compute_range_km(const compute_t *c);

/* Trip totals for the slow diagnostic frame. */
uint32_t compute_trip_ml(const compute_t *c);       /* 0.001 l             */
uint32_t compute_trip_m(const compute_t *c);        /* metres              */

/* Torque, Power and the pedal (config.h, the gate of 2/12/2026).
 *
 * compute_torque_target_cnm() is the instantaneous figure the filter is
 * driven towards: the net torque, signed, with the pedal at rest only its
 * negative part, faded out towards idle; zero standing or cranking, where
 * compute_torque_hard_zero() also says the filter is cleared. Public so the
 * tests can hold the rule state by state. The three getters are what 0x601
 * carries: whole Nm and kW, signed, published at most every
 * TORQUE_PUBLISH_MS, and the pedal shown, 0-100 %. */
bool     compute_torque_hard_zero(const decode_state_t *st);
int32_t  compute_torque_target_cnm(const decode_state_t *st, bool pedal_at_rest);
uint16_t compute_pedal_raw_cp(uint8_t b5);          /* 0.01 %, unfiltered */
int16_t  compute_torque_nm(const compute_t *c);
int16_t  compute_power_kw(const compute_t *c);
uint8_t  compute_pedal_pct(const compute_t *c);

/* Apply TORQUE_TRIM_PCT, carried as 1/256, to a scaled value. Public only so
 * that a test can drive it with trims this build was not compiled with: the
 * constant is a compile-time one, so a test that could only see the default
 * would be no test of the arithmetic at all. Saturates at zero rather than
 * wrapping, which only a trim past -100 % could ask for and the range check in
 * config.h already refuses. */
uint32_t compute_trim_apply(uint32_t value, int16_t trim_q8);

#endif /* COMPUTE_H */
