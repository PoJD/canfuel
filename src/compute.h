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
 *                      whole device. The ECU sends it every 10 ms; a receiver
 *                      that loses frames sees any number of them (a capture 18
 *                      to 26 a second), so nothing here may assume a rate. See docs/firmware/can-decoding.md
 *                      question 1.
 *   compute_tick()     called on the scheduler tick: integrates distance and
 *                      samples the tank
 *   compute_on_engine() called for every 0x280: grades the idle for the
 *                      health frame 0x604, and watches the pedal for a pull
 *   compute_on_tel()   called for each of 0x6B4 to 0x6B6, the ECU's own: the
 *                      roughness, the misfires, the knock retard, lambda;
 *                      compute_tel_second() closes their second and
 *                      compute_tel_lambda() their tenth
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
/* One pedal gesture: presses so far (0 none), tenths of a second since the
 * first, and whether the pedal has not come back up. */
typedef struct {
    uint8_t n;
    uint8_t ticks;
    bool    down;
} gesture_t;

typedef struct {
    uint16_t ul;                /* fuel burned in this bucket */
    uint16_t ms;                /* over this long             */
} flow_bucket_t;

/* The engine-health state behind 0x604's IdleHealth and IdleSec, and the
 * drive's warm idle. None of it is persisted and none of it is cleared by a
 * refuelling. Every field mirrors one of IdleTrack in tools/idledips.py,
 * which is its oracle -- replay.py --host-build diffs the two exactly. The
 * times are the clock's low word: none of the spans they measure is as long
 * as the 65 s it turns in. */
typedef struct {
    /* --- the idle grade ------------------------------------------------- */
    uint32_t rough_acc;         /* quarter-rpm steps << ROUGH_SHIFT          */
    uint16_t rough_n;           /* steps graded this start, stops at 256     */
    uint32_t base;              /* idle baseline, quarter rpm << IDLE_BASE_SHIFT */
    uint32_t idle_ms;           /* settled idle this start                   */
    uint16_t gate_ms;           /* the car stood still, the pedal up         */
    uint16_t quiet_ms;          /* the settle delay runs from here           */
    uint16_t prev_ms;           /* previous gated frame, for the idle clock  */
    uint16_t tick_ms;           /* until the shown figure moves on           */
    uint16_t prev_rpm_q4;       /* the last gated frame's                    */
    uint8_t  shown;             /* IdleHealth, as 0x604 carries it           */
    uint8_t  next;              /* what it will be at the next tick          */
    bool     in_gate;           /* what stands above from base on is running */
    bool     idling;            /* settled                                   */
    bool     held;              /* a deep fall has put the next tick off     */
    bool     stopped;           /* engine speed was nought: the next start
                                 * clears the grade                         */

    /* --- the drive's warm idles, 0x609 ----------------------------------
     * Per power-up: an engine restart clears none of it. */
    uint32_t hist_warm_ms;      /* warm settled idle                         */
    uint32_t hist_health_sum;   /* IdleHealth, one a tick of it              */
    uint16_t hist_health_n;

    /* --- a pull, for 0x607 ----------------------------------------------- */
    uint8_t  pull_held;         /* 0x280 frames at full throttle, to
                                 * KNOCK_HOLD_FRAMES                        */
} health_t;

/* One drive, as 0x609 carries it (and 0x60A and the EEPROM did until
 * version 3.0); config.h, "the drive's summary", has the units. 255 = not
 * known. ⚠ health to weak_by are filled with one memset: keep them
 * together. */
typedef struct {
    uint16_t idle_s;
    uint8_t  health;
    uint8_t  misf;              /* a minute of warm idle, 0.1                 */
    uint8_t  misf_all;          /* the whole drive's, the four together       */
    uint8_t  weak_cyl;
    uint8_t  weak_by;
} hist_record_t;

/* The ECU's own frames, 0x6B4 to 0x6B6, and everything made of them
 * (config.h, "the ECU's own frames"). Per power-up. TelTrack in tools/idledips.py is the
 * oracle, field for field. Cylinders are indexed 0-3 for cylinders 1-4. */
typedef struct {
    /* --- the frames ------------------------------------------------------ */
    uint32_t last_ms;           /* the last 0x6B4                            */
    uint16_t lost;              /* steps of its counter other than one       */
    uint8_t  prev_b0;
    bool     seen;              /* a 0x6B4 since power-up                    */

    /* --- the second being made ------------------------------------------ */
    int32_t  rsum[4];           /* roughness words received                  */
    uint8_t  rn[4];
    uint32_t load_sum;          /* the load the maps read, its words         */
    uint8_t  load_n;
    bool     fast;              /* a 0x6B4 in it                             */
    bool     one;               /* a 0x6B5 in it                             */
    bool     not_idle;          /* a 0x6B4 outside the idle gate             */
    bool     not_count;         /* a 0x6B4 with the detection not counting   */
    bool     not_band;          /* a 0x6B5 with band 1 unlearnt              */
    uint8_t  pend[4];           /* misfires risen in it, saturating          */

    /* --- the last second ------------------------------------------------- */
    int16_t  rough[4];          /* 0.01, TEL_S16_UNKNOWN: the windows' input */
    uint16_t cap;               /* the cap on the load, the last; 0 stopped  */
    uint8_t  load;              /* HEALTH_UNKNOWN                            */
    uint8_t  sec_flags;         /* HEALTH_FLAG_BAND1, _COUNTING, _MISF_VALID */

    /* --- 0x605's window, the last TEL_SHOW_S seconds (version 5.1) ------- */
    int32_t  sw_sum[TEL_SHOW_S][4];  /* each second's rsum                  */
    uint8_t  sw_n[TEL_SHOW_S][4];    /* and its rn                          */
    uint8_t  sw_idx;

    /* --- the idle window, CylWeak and WeakBy ----------------------------- */
    int16_t  rwin[TEL_WINDOW_S][4];
    int32_t  rwsum[4];
    uint8_t  rw_idx, rw_n;
    /* --- the misfire window ---------------------------------------------- */
    uint8_t  mwin[TEL_WINDOW_S][4];
    uint16_t mwsum[4];
    uint8_t  mw_idx, mw_n;
    uint8_t  mprev[4];
    bool     mhave[4];          /* its counter was read once                 */

    /* --- the drive ------------------------------------------------------- */
    uint16_t drv_misf[4];
    uint8_t  drv_all;           /* the four together, saturating at HEALTH_SAT */
    bool     drv_counted;       /* a counting second this drive              */
    int32_t  dw_sum[4];         /* warm idle seconds' roughness              */
    uint16_t dw_n;
    uint16_t warm_cnt_s;        /* counting warm idle seconds                */
    uint16_t warm_misf;         /* their misfires, the four                  */

    /* --- knock -----------------------------------------------------------
     * ⚠ knocks to drv_cyl are filled with one memset (compute_init()): keep
     * them together. */
    uint8_t  rprev[4];
    uint8_t  load_on;           /* the last eight page 0s: at KNOCK_LOAD?    */
    uint8_t  knocks;            /* HEALTH_UNKNOWN before the first 0x6B5     */
    uint8_t  pull_ret, pull_cyl;/* HEALTH_UNKNOWN before the first pull      */
    uint8_t  drv_ret, drv_cyl;
    bool     pull_now;          /* a pull is being read                      */

    /* --- lambda ---------------------------------------------------------- */
    int32_t  lsum;
    uint8_t  ln;
    int16_t  lambda;            /* the controller less 0x8000, TEL_S16_UNKNOWN */
    uint8_t  front, rear;       /* the probes, raw; HEALTH_UNKNOWN            */
    uint8_t  altitude;          /* 006.4, 128 = 1.0                           */
    uint8_t  adapt1, adapt2;    /* 032.1 + 128, 032.2                         */
    uint8_t  weak_cyl, weak_by; /* the window's, compute_tel_weak()           */

    /* --- the idle's air (config.h, AIR_*) -------------------------------- */
    uint8_t  air_n;             /* page 2s of this idle to AIR_WAIT, over it
                                 * those in a row against the verdict         */
    bool     air_short;         /* not learnt; learnt until a page says so    */
} tel_t;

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
    tel_t    tel;

    /* --- the gestures (config.h, 0x6B8): the accelerator's, the fault
     * memory cleared; the brake's, the trim switched (6.0); the parking
     * brake's, the last tooth's law switched (9.0), and the tenths the bus
     * has been live with the engine stopped, to LAW_WAIT_TICKS ---------- */
    gesture_t clear;
    gesture_t trim;
    gesture_t law;
    uint8_t   law_live;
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

/* One 0x280 frame, already folded into st. Steps the idle grade on a change
 * of the engine-speed field and watches the pedal for a pull; see config.h,
 * 0x604. now_ms is the same free-running clock the other two take. */
void compute_on_engine(compute_t *c, const decode_state_t *st, uint32_t now_ms);

/* One of 0x6B4 to 0x6B6, already copied into st->tel. Cheap: it only adds
 * into the second being made (config.h, "the ECU's own frames"). */
void compute_on_tel(compute_t *c, const decode_state_t *st, uint16_t can_id,
                    uint32_t now_ms);

/* The second being made closes: its means, its windows, the drive's sums.
 * Once a second, from the 0x604 slot; the oil comes from st. */
void compute_tel_second(compute_t *c, const decode_state_t *st);

/* The lambda controller's mean since the last call; from the 0x608 slot. */
void compute_tel_lambda(compute_t *c);

/* True while 0x6B4 arrives: none for TEL_TIMEOUT_MS makes every figure from
 * it "not known". */
bool compute_tel_live(const compute_t *c, uint32_t now_ms);

/* The three gestures, once every 100 ms, from 0x60B's slot: GESTURE_FAULT,
 * the trim's operation (TRIM_OP_FIX, TRIM_OP_RESTORE) or the law's
 * (LAW_OP_STAND), once, when the last press completes one, and the caller
 * sends 0x6B8 (txframes_clear(); config.h, "the fault memory cleared by the
 * pedal", "the ECU's trim switched by the brake" and "the last tooth's law
 * switched by the parking brake"); else GESTURE_NONE. */
#define GESTURE_NONE    0u
#define GESTURE_FAULT   1u
uint8_t compute_clear_step(compute_t *c, const decode_state_t *st, uint32_t now_ms);

/* The health frame's IdleHealth and IdleSec, before the wire bias
 * (txframes.c adds WIRE_BIAS), HEALTH_UNKNOWN where not known. */
uint8_t compute_idle_health(const compute_t *c);    /* 0-200, 100 = before */
uint8_t compute_idle_s(const compute_t *c);         /* seconds, saturating */

/* The figures of the ECU's frame, as the frames carry them before the wire
 * bias; HEALTH_UNKNOWN (TEL_S16_UNKNOWN on the signed ones) where not known.
 * cyl is 1-4. Read only while compute_tel_live(); txframes.c sees to it. */
int16_t compute_tel_rough(const compute_t *c, uint8_t cyl);   /* 0.01      */
void    compute_tel_weak(compute_t *c);       /* TX_SLOT_ROUGH, after the second */
uint8_t compute_tel_weak_cyl(const compute_t *c);             /* 1-4       */
uint8_t compute_tel_weak_by(const compute_t *c);              /* 0.02      */
uint8_t compute_tel_misf(const compute_t *c, uint8_t cyl);    /* last 60 s */
uint8_t compute_tel_misf_idle(const compute_t *c);            /* the four  */
uint8_t compute_tel_drv_misf(const compute_t *c, uint8_t cyl);

/* This drive so far, before the wire bias (txframes.c) -- the EEPROM
 * record's units. config.h, "the drive's summary". */
void compute_hist(const compute_t *c, hist_record_t *out);

/* IdleMin on 0x609: whole minutes of the record's seconds,
 * saturating at 255. */
uint8_t compute_idle_min(uint16_t idle_s);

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
