/* test_compute.c -- the C twin of the Compute tests in tools/test_replay.py.
 * Same fixtures, same expected numbers.
 *
 * Where Python works in floats and this works in scaled integers, the
 * tolerance is stated and is always smaller than one step of the value that
 * ends up on the display.
 */

#include "compute.h"
#include "config.h"
#include "decode.h"
#include "persist.h"
#include "replay_core.h"
#include "tt.h"
#include "txframes.h"

/* A bus state that says: engine running, counter reads this. */
static decode_state_t running(uint16_t counter, uint16_t rpm)
{
    decode_state_t st;
    decode_init(&st);
    st.rpm_q4 = (uint16_t)(rpm * 4u);
    st.fuel_counter = counter;
    st.fuel_counter_valid = true;
    return st;
}

/* --- trap 2: the counter resets when the ignition goes off -------------- */

static void test_normal_delta(void)
{
    compute_t c;
    decode_state_t a = running(1000, 800), b = running(1050, 800);
    compute_init(&c);
    compute_on_fuel(&c, &a, 0);
    compute_on_fuel(&c, &b, 50);
    TT_EQ(c.total_ul, 50);
    TT_EQ(c.restarts, 0);
}

static void test_wrap_at_32768(void)
{
    compute_t c;
    decode_state_t a = running(32700, 800), b = running(9, 800);
    compute_init(&c);
    compute_on_fuel(&c, &a, 0);
    compute_on_fuel(&c, &b, 50);
    TT_EQ(c.total_ul, 77);
}

static void test_ignition_off_does_not_produce_a_jump(void)
{
    compute_t c;
    decode_state_t a = running(12000, 800), b = running(12100, 800);
    decode_state_t off = running(0, 0), back = running(30, 800);
    compute_init(&c);
    compute_on_fuel(&c, &a, 0);
    compute_on_fuel(&c, &b, 50);
    TT_EQ(c.total_ul, 100);

    compute_on_fuel(&c, &off, 99);      /* ignition off */
    compute_on_fuel(&c, &back, 149);    /* and back on  */

    /* Only the 30 ul actually burned after the restart is counted. Without
     * detection the delta would be (0 - 12100) mod 32768 = 20,668. */
    TT_EQ(c.total_ul, 130);
    TT_EQ(c.restarts, 1);
}

static void test_engine_stopped_resets_reference(void)
{
    compute_t c;
    decode_state_t a = running(5000, 800), stopped = running(5000, 0);
    decode_state_t b = running(5100, 800);
    compute_init(&c);
    compute_on_fuel(&c, &a, 0);
    compute_on_fuel(&c, &stopped, 50);
    compute_on_fuel(&c, &b, 100);
    TT_EQ(c.total_ul, 100);
}

/* Feed n frames of `ul` microlitres every `step_ms`, starting one step after
 * *now, and leave *now and the counter where they ended up. */
static void fuel_frames(compute_t *c, decode_state_t *st, uint32_t *now,
                        uint16_t ul, uint32_t step_ms, int n)
{
    int i;
    for (i = 0; i < n; i++) {
        *now += step_ms;
        st->fuel_counter = (uint16_t)((st->fuel_counter + ul) % COUNTER_MODULO);
        compute_on_fuel(c, st, *now);
    }
}

static void test_engine_stopped_zeroes_the_flow(void)
{
    compute_t c;
    decode_state_t st = running(1000, 800);
    decode_state_t stopped;
    uint32_t now = 0;

    compute_init(&c);
    compute_on_fuel(&c, &st, now);
    /* 50 ul every 50 ms is 1000 ul/s, and the first bucket closes at 250. */
    fuel_frames(&c, &st, &now, 50, 50, 6);
    TT_NEAR(c.flow_ul_s, 1000, 10);

    stopped = running(st.fuel_counter, 0);
    compute_on_fuel(&c, &stopped, now + 50u);
    /* Freezing at the last flow would show a plausible, wrong number on a
     * parked car. */
    TT_EQ(c.flow_ul_s, 0);
}

/* The window is four quarter-second buckets, not one slot per frame: nothing
 * is published until the open bucket has held FLOW_BUCKET_MS, and what is
 * published then is the average over all four. That is what buys the division
 * four times a second instead of twenty-six -- see config.h. */
static void test_the_flow_window_is_bucketed(void)
{
    compute_t c;
    decode_state_t st = running(1000, 800);
    uint32_t now = 0;

    compute_init(&c);
    compute_on_fuel(&c, &st, now);

    fuel_frames(&c, &st, &now, 50, 50, 4);      /* 200 ms of it */
    TT_EQ(c.flow_ul_s, 0);                      /* the bucket has not closed */
    fuel_frames(&c, &st, &now, 50, 50, 1);      /* 250 ms -- now it has */
    TT_NEAR(c.flow_ul_s, 1000, 10);

    /* Four times the flow for a whole second: the window has turned over
     * completely by the end of it and reads the new rate, not the average of
     * the two. */
    fuel_frames(&c, &st, &now, 200, 50, 20);
    TT_NEAR(c.flow_ul_s, 4000, 40);
}

/* --- FuelNow, the dual unit --------------------------------------------- */

static uint16_t fuel_now(uint32_t speed_mmh, uint32_t flow_ul_s, bool valid)
{
    compute_t c;
    decode_state_t st;
    compute_init(&c);
    decode_init(&st);
    st.speed_mmh = speed_mmh;
    st.speed_valid = valid;
    c.flow_ul_s = flow_ul_s;
    return compute_fuel_now_d(&c, &st);
}

static void test_below_threshold_is_litres_per_hour(void)
{
    /* 310 ul/s is the measured idle flow: 1.116 l/h, so 1.1 on the display. */
    TT_EQ(fuel_now(3900, 310, true), 11);
}

static void test_at_threshold_switches_unit(void)
{
    /* 310 ul/s at exactly 4.000 km/h is 27.9 l/100 km, not 1.1 l/h. */
    TT_EQ(fuel_now(4000, 310, true), 279);
}

static void test_no_hysteresis(void)
{
    /* A single threshold. The jump is deliberate -- it is the cue that the
     * unit switched. */
    TT_EQ(fuel_now(3999, 500, true), 18);       /* 1.8 l/h      */
    TT_EQ(fuel_now(4000, 500, true), 450);      /* 45.0 l/100km */
}

static void test_clamped_to_999(void)
{
    TT_EQ(fuel_now(4000, 100000, true), FUELNOW_CLAMP_D);
    TT_EQ(fuel_now(0, 10000000, true), FUELNOW_CLAMP_D);
}

static void test_invalid_speed_falls_back_to_flow(void)
{
    /* 50 km/h but the gate says the reading is not trustworthy. */
    TT_EQ(fuel_now(50000, 310, false), 11);     /* l/h, not l/100 km */
}

static void test_zero_flow(void)
{
    TT_EQ(fuel_now(0, 0, true), 0);
    TT_EQ(fuel_now(50000, 0, true), 0);
}

static void test_documented_table(void)
{
    /* The table from docs/firmware/frames.md, FuelNow. Flow is given
     * in l/h there, so it is converted to ul/s first: l/h * 1000 / 3.6. */
    struct { uint32_t kmh; uint32_t flow_lh_c; uint16_t expect; } cases[] = {
        {  4, 150, 375 }, {  6, 150, 250 }, { 10, 150, 150 },
        {  6, 300, 500 }, { 20, 300, 150 }, { 10, 600, 600 },
        {  4, 600, FUELNOW_CLAMP_D },       /* 150 l/100 km, clamped */
    };
    size_t i;
    for (i = 0; i < sizeof cases / sizeof cases[0]; i++) {
        uint32_t ul_s = (cases[i].flow_lh_c * 10000u + 1800u) / 3600u;
        TT_NEAR(fuel_now(cases[i].kmh * 1000u, ul_s, true), cases[i].expect, 1);
    }
}

/* --- FuelAvg ------------------------------------------------------------ */

static void test_average_below_minimum_distance_is_zero(void)
{
    /* Dividing by an almost-zero distance gave 21,395 l/100 km on
     * 06_trip_reset before the car had moved. */
    compute_t c;
    compute_init(&c);
    c.total_ul = 17544;
    c.total_mm = AVG_MIN_MM - 1u;
    TT_EQ(compute_avg_l100_d(&c), 0);
}

static void test_average_is_a_ratio_of_accumulators(void)
{
    compute_t c;
    compute_init(&c);
    c.total_ul = 700000;        /* 0.7 l  */
    c.total_mm = 10000000;      /* 10 km  */
    TT_EQ(compute_avg_l100_d(&c), 70);      /* 7.0 l/100 km */
}

static void test_idling_does_not_ruin_the_average(void)
{
    compute_t c;
    uint16_t before;
    compute_init(&c);
    c.total_ul = 700000;
    c.total_mm = 10000000;
    before = compute_avg_l100_d(&c);
    c.total_ul += 18652;        /* one minute of idling, measured */
    TT_TRUE(compute_avg_l100_d(&c) - before < 30);
}

/* --- distance integration ------------------------------------------------ *
 *
 * THE RATE-INVARIANCE PROPERTY LIVES IN test_scheduler.c, not here. A
 * synthetic version of it -- the same distance at a 1 ms tick and at a
 * 1000 ms one -- does not belong in this file, because
 * the scheduler harness checks the same thing on a real recording at three
 * rates and with jitter, which is strictly more. What stays here is the
 * arithmetic at the two speeds that matter: one below the old truncation
 * threshold, and one where the car is not moving at all.
 *
 * THE FAULT THESE EXIST FOR, because no fixture could ever show it. main.c
 * calls compute_tick() on every pass of the scheduler and a pass is about
 * 113 us on the real part, so the delta it sees in the car is ONE
 * MILLISECOND -- while replay_core.h ticks on the 0x480 frames, ~38 ms apart.
 * v * 1 ms / 3600 truncated to whole millimetres throws away 0.89 mm of every
 * 13.89 at 50 km/h (6.4 % of the trip, the average and the range) and
 * everything at all below 3.6 km/h.
 *
 * So the property under test is that the answer does not depend on how often
 * the core is asked -- which is what DIST_TICK_MS and the carried remainder
 * are for. */

static void distance_ticks(compute_t *c, decode_state_t *st, uint32_t *now,
                           uint32_t step_ms, uint32_t total_ms)
{
    uint32_t t;
    for (t = 0; t < total_ms; t += step_ms) {
        *now += step_ms;
        compute_tick(c, st, *now);
    }
}

static void test_walking_pace_still_covers_ground(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;

    compute_init(&c);
    decode_init(&st);
    st.speed_valid = true;
    st.speed_mmh = 3000u;                   /* 3 km/h, a car park */

    compute_tick(&c, &st, 0);
    distance_ticks(&c, &st, &now, 1u, 60000u);

    /* Under 3.6 km/h the old one-millisecond quotient was zero every single
     * time, so a minute of manoeuvring covered nothing whatsoever. It is
     * 50 m. */
    TT_NEAR(c.total_mm, 50000u, 20u);
}

static void test_a_standing_car_covers_no_distance(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;

    compute_init(&c);
    decode_init(&st);
    st.speed_valid = true;
    st.speed_mmh = 5u;                      /* raw 1 -- what standing sends */

    compute_tick(&c, &st, 0);
    distance_ticks(&c, &st, &now, 1u, 60000u);

    /* Integrated exactly, 0.005 km/h is 83 mm a minute of pure fiction.
     * DIST_MIN_MMH is what stops it; truncation would only do so by luck. */
    TT_EQ(c.total_mm, 0);
}

/* ===================================================================== *
 *  THE TRIP CANNOT RUN AWAY.
 *
 *  Nothing clears the accumulators except a detected refuelling, so a tank
 *  sender that fails, or reads plausibly and never rises, leaves them
 *  growing for ever -- and total_mm is millimetres in a uint32_t, which
 *  wraps at 4,295 km. Silently: the distance restarts near zero while the
 *  fuel total does not, and the average becomes whatever that ratio is.
 *
 *  TRIP_MAX_MM is 2,000 km, which is 47 % of where the arithmetic breaks.
 *  config.h argues the number and why the cap resets rather than saturates.
 * ===================================================================== */
static void test_the_trip_cannot_run_away(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;
    int i;

    compute_init(&c);
    decode_init(&st);
    st.speed_valid = true;
    st.speed_mmh = 100000u;                 /* 100 km/h */
    st.tank_l = 40;                         /* a sender that never rises */
    st.tank_valid = true;

    /* Ten kilometres short of the cap, driven at a hundred. */
    c.total_mm = TRIP_MAX_MM - 10000000ul;
    c.total_ul = 700000000ul / 1000ul;
    compute_tick(&c, &st, now);
    for (i = 0; i < 400; i++) {             /* 400 s = 11 km */
        now += 1000u;
        compute_tick(&c, &st, now);
    }

    /* It reset rather than wrapped: the distance is back near zero and the
     * fuel went with it, so the average stays a ratio of the same journey. */
    TT_TRUE(c.total_mm < 10000000ul);
    TT_EQ(c.total_ul, 0);
    /* And it is not recorded as a refuelling, because nobody refuelled. */
    TT_EQ(c.refuels, 0);
    /* THE ROLLING BASIS IS NOT PART OF WHAT A TRIP RESET CLEARS, and this
     * assertion used to read TT_EQ(c.basis_q4, 0). What a failed tank sender
     * invalidates is the accumulators, not how the car is being driven, so
     * Range keeps the figure it had rather than rebuilding it out of the next
     * kilometre. test_a_refuelling_keeps_the_rolling_basis states the same
     * property where it can be measured either side of the event. */
    TT_TRUE(c.basis_q4 > 0);
}

/* The litre cap is the other half: idling burns fuel and covers no ground, so
 * distance alone cannot bound the accumulators. */
static void test_the_trip_cap_also_watches_the_litres(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;

    compute_init(&c);
    decode_init(&st);
    c.total_ul = TRIP_MAX_UL;
    c.total_mm = 50000000ul;                /* 50 km, nowhere near the cap */

    compute_tick(&c, &st, now);
    now += 1000u;
    compute_tick(&c, &st, now);

    TT_EQ(c.total_ul, 0);
    TT_EQ(c.total_mm, 0);
}

/* --- range -------------------------------------------------------------- */

/* A device that has never driven still has to divide by something. This used
 * to be test_range_uses_the_default_until_five_km, and the difference is that
 * the default is now where the filter OPENS rather than a gate it hides
 * behind: there is no distance below which compute_range_km() ignores the
 * basis, so there is no step when the trip crosses five kilometres either. */
static void test_range_opens_at_the_conservative_default(void)
{
    compute_t c;
    compute_init(&c);
    c.tank_damped_ml = 40000;               /* 40 l */
    c.tank_damped_valid = true;
    c.total_mm = 1000000;                   /* 1 km */
    TT_EQ(compute_range_km(&c), 444);       /* 40 l at 9.0 l/100 km */
}

/* And it uses the basis whatever the distance says -- the second half of the
 * same removal. One kilometre on the trip, not five. */
static void test_range_uses_the_rolling_basis_whatever_the_distance(void)
{
    compute_t c;
    compute_init(&c);
    c.tank_damped_ml = 40000;
    c.tank_damped_valid = true;
    c.total_mm = 1000000;                   /* 1 km */
    c.basis_q4 = (uint16_t)(60u << RANGE_BASIS_Q4);     /* 6.0 l/100 km */
    TT_EQ(compute_range_km(&c), 666);       /* 40 l at 6.0 l/100 km */
}

/* A kilometre at 100 km/h is 36 seconds, and 2000 ul a second is 72,000 ul a
 * kilometre -- 7.2 l/100 km. Everything below goes through the real path:
 * fuel frames carry the microlitres, ticks integrate the distance, and the
 * basis is folded in wherever the kilometre happens to complete. */
static void drive_seconds(compute_t *c, decode_state_t *st, uint32_t *now,
                          uint16_t ul_per_s, int seconds)
{
    int i;
    st->speed_valid = true;
    st->speed_mmh = 100000u;                /* 100 km/h */
    st->tank_l = 40;                        /* so the damping has somewhere to sit */
    st->tank_valid = true;
    for (i = 0; i < seconds; i++) {
        *now += 1000u;
        st->fuel_counter = (uint16_t)((st->fuel_counter + ul_per_s) %
                                      COUNTER_MODULO);
        compute_on_fuel(c, st, *now);
        compute_tick(c, st, *now);
    }
}

/* The basis is built out of completed kilometres and it is a filter with no
 * special cases: it opens at the default and approaches the real consumption
 * over roughly RANGE_BASIS_SHIFT kilometres, from whichever side it starts.
 *
 * THE FIRST KILOMETRE IS NOT SPECIAL AND THAT IS THE POINT. It used to be --
 * `if (basis_q4 == 0) basis_q4 = km_q4` made it the entire estimate, so this
 * test could assert 7.2 l/100 km after six kilometres of driving at 7.2.
 * Now six kilometres only get 60 % of the way there, which is the same
 * damping that stops Range jumping after one hard pull, applied to the first
 * kilometre as well as the hundredth. config.h says what the exception cost
 * in the car. */
static void test_range_basis_is_built_from_kilometres_and_filtered(void)
{
    compute_t c;
    decode_state_t st = running(1000, 2500);
    uint32_t now = 0;

    compute_init(&c);
    c.tank_damped_ml = 40000;
    c.tank_damped_valid = true;
    compute_tick(&c, &st, now);
    /* The first frame only establishes the counter reference -- without this
     * the first kilometre would be short by one second of fuel and the filter
     * would move 2 % less than it should, which is real behaviour at every
     * engine start and simply not what this test is about. */
    compute_on_fuel(&c, &st, now);

    /* Six kilometres at 7.2 against a default of 9.0: (15/16)^6 of the gap is
     * still there, so 8.4 and not 7.2, and Range has walked from 444 km
     * towards 555 rather than arriving at it. */
    drive_seconds(&c, &st, &now, 2000, 36 * 6);         /* 6 km at 7.2 */
    TT_TRUE(c.total_mm > RANGE_MIN_MM);
    TT_NEAR(c.basis_q4 >> RANGE_BASIS_Q4, 84, 2);
    TT_RANGE(compute_range_km(&c), 445, 554);

    /* Thirty-two more of them -- two time constants -- and it has arrived. */
    drive_seconds(&c, &st, &now, 2000, 36 * 32);
    TT_NEAR(c.basis_q4 >> RANGE_BASIS_Q4, 74, 3);
    TT_NEAR(compute_range_km(&c), 545, 20);             /* 40 l at ~7.4 */

    /* Twice the consumption for sixteen kilometres: one time constant, so the
     * basis covers about 63 % of the way from 7.4 to 14.4 l/100 km and Range
     * follows it down without ever having jumped. */
    drive_seconds(&c, &st, &now, 4000, 36 * 16);
    TT_RANGE(c.basis_q4 >> RANGE_BASIS_Q4, 100, 130);
    TT_TRUE(compute_range_km(&c) < 400);
}

/* --- the basis across an ignition cycle and a refuelling ----------------- */

/* A RAM EEPROM, so the test below can cross the seam the fault lived in
 * rather than hand-building the record that crosses it. test_persist.c has
 * the same shape and uses it to count wear; here it exists only so that
 * "switch the ignition off and on" can be written down honestly. */
static uint8_t  ee_cell[PERSIST_SLOTS * PERSIST_RECORD_BYTES];

static uint8_t ee_read(uint16_t addr, void *ctx)
{
    (void)ctx;
    return addr < sizeof ee_cell ? ee_cell[addr] : 0xFFu;
}

static void ee_write(uint16_t addr, uint8_t value, void *ctx)
{
    (void)ctx;
    if (addr < sizeof ee_cell) {
        ee_cell[addr] = value;
    }
}

static const persist_backend_t ee_backend = { ee_read, ee_write, NULL };

/* Everything main.c does at an ignition-off and the following ignition-on:
 * build the record out of the accumulators, write it, then start from a
 * cleared compute_t and restore. */
static void ignition_cycle(compute_t *c)
{
    persist_t       ps;
    persist_record_t rec;

    rec.total_ul = c->total_ul;
    rec.total_mm = c->total_mm;
    rec.tank_stable_l = c->tank_stable_l;
    rec.tank_stable_valid = c->tank_stable_valid;

    memset(ee_cell, 0xFF, sizeof ee_cell);
    TT_TRUE(persist_load(&ps, &ee_backend, &rec) == false);
    rec.total_ul = c->total_ul;
    rec.total_mm = c->total_mm;
    rec.tank_stable_l = c->tank_stable_l;
    rec.tank_stable_valid = c->tank_stable_valid;
    TT_TRUE(persist_save_now(&ps, &rec));

    compute_init(c);
    {
        persist_t        ps2;
        persist_record_t back;
        TT_TRUE(persist_load(&ps2, &ee_backend, &back));
        compute_restore(c, back.total_ul, back.total_mm,
                        back.tank_stable_l, back.tank_stable_valid);
    }
}

/* THE ONE THE CAR REPORTED. Range read about 400 km on the road, and on
 * pulling away from a filling station it halved and then crawled back over
 * the next fifty kilometres.
 *
 * The cause was a seam and not a module: basis_q4 is not in
 * persist_record_t, total_mm is, so every ignition cycle restored a long trip
 * beside an empty filter -- and the empty filter took the next completed
 * kilometre as its whole value. That kilometre is the one leaving a
 * forecourt, and it is the worst kilometre there is: 17_drive_property_z1 is
 * 880 m of exactly that at 23.2 l/100 km, because fuel burned standing still
 * goes into seg_cur_ul while seg_cur_mm does not move.
 *
 * Which is why this test runs the real chain -- compute, persist, compute --
 * instead of checking compute_restore() against a record it built itself.
 * Every module was individually correct. */
static void test_the_range_basis_survives_an_ignition_cycle(void)
{
    compute_t c;
    decode_state_t st = running(1000, 2500);
    uint32_t now = 0;
    uint16_t on_the_road, after_the_stop;

    compute_init(&c);
    compute_tick(&c, &st, now);
    compute_on_fuel(&c, &st, now);

    /* Forty kilometres at 7.2 l/100 km: long enough for the filter to have
     * arrived and for the persisted average to mean something. drive_seconds
     * reports a 40 l tank, which the damping picks up on the first sample. */
    drive_seconds(&c, &st, &now, 2000, 36 * 40);
    on_the_road = compute_range_km(&c);
    TT_NEAR(on_the_road, 545, 30);          /* 40 l at about 7.3 */

    ignition_cycle(&c);

    /* The damped tank level is deliberately NOT restored -- 0x320 is periodic
     * and re-establishes it within a second of the ignition coming on, which
     * is this one tick. The basis is the thing that could not be rebuilt from
     * the bus, which is why it is the thing that had to be carried. */
    compute_tick(&c, &st, now);         /* establishes the clock, as main.c */
    now += TANK_SAMPLE_MS;
    compute_tick(&c, &st, now);         /* and the next pass samples 0x320   */

    /* The filter came back from the EEPROM by way of the trip average, so the
     * gauge reads what it read before the key turn rather than the 9.0
     * default. */
    TT_NEAR(compute_range_km(&c), on_the_road, 30);

    /* And now the kilometre off the forecourt, at three times the
     * consumption. It moves the basis by a sixteenth rather than becoming it:
     * Range gives up about a tenth. Before this change that one kilometre WAS
     * the basis, and 40 l at 21.6 l/100 km is 185 km -- a third of what the
     * gauge had been reading a minute earlier. */
    drive_seconds(&c, &st, &now, 6000, 36);             /* 1 km at 21.6 */
    after_the_stop = compute_range_km(&c);
    TT_TRUE(after_the_stop < on_the_road);
    TT_TRUE(after_the_stop > (uint16_t)((uint32_t)on_the_road * 4u / 5u));
}

/* The same property at the other event that used to zero the basis. A tankful
 * of fuel changes the tank, not how the car is being driven, so the rolling
 * figure is exactly as good a minute after a fill as a minute before. */
static void test_a_refuelling_keeps_the_rolling_basis(void)
{
    compute_t c;
    decode_state_t st = running(1000, 2500);
    uint32_t now = 0;
    uint16_t before;

    compute_init(&c);
    c.tank_damped_ml = 20000;
    c.tank_damped_valid = true;
    compute_tick(&c, &st, now);
    compute_on_fuel(&c, &st, now);
    drive_seconds(&c, &st, &now, 2000, 36 * 40);        /* 40 km at 7.2 */
    before = c.basis_q4;
    TT_TRUE(before > 0);

    compute_reset_trip(&c);

    /* The trip went, the basis stayed, and the segment in progress went with
     * the trip -- it is half a kilometre of a journey that no longer exists. */
    TT_EQ(c.basis_q4, before);
    TT_EQ(c.total_ul, 0);
    TT_EQ(c.total_mm, 0);
    TT_EQ(c.seg_cur_ul, 0);
    TT_EQ(c.seg_cur_mm, 0);
}

/* Restoring a trip too short to have a consumption figure must not seed the
 * filter from it: five city blocks are not a l/100 km. The conservative
 * default stands, which is what compute_init() already left there. */
static void test_a_short_trip_does_not_seed_the_basis(void)
{
    compute_t c;

    compute_init(&c);
    compute_restore(&c, 300000ul, RANGE_MIN_MM - 1ul, 40, true);
    TT_EQ(c.basis_q4, (uint16_t)(RANGE_DEFAULT_L100_D << RANGE_BASIS_Q4));

    /* One millimetre further and the average is worth having. 300,000 ul over
     * 5,000,000 mm is 6.0 l/100 km. */
    compute_init(&c);
    compute_restore(&c, 300000ul, RANGE_MIN_MM, 40, true);
    TT_EQ(c.basis_q4 >> RANGE_BASIS_Q4, 60);
}

/* Two more range tests live in the tank section below, where the helper that
 * drives the damping filter is defined: test_range_ignores_the_slosh and
 * test_range_falls_as_fuel_is_burnt. */

/* --- torque and power --------------------------------------------------- */

/* The target torque, before the filter: what compute_on_engine() steers the
 * shown value towards. Most tests below pin it directly, because the rule
 * lives there; the filter, the grid and the pedal are tested further down
 * through compute_on_engine(), the way main.c drives them. */
static int32_t target(const decode_state_t *st, bool at_rest)
{
    return compute_torque_target_cnm(st, at_rest);
}

/* Feeds 0x280 every 10 ms, as the car sends it, from *now for ms. */
static void feed_280(compute_t *c, const decode_state_t *st, uint32_t *now,
                     uint32_t ms)
{
    uint32_t end = *now + ms;
    for (; *now < end; *now += 10u) {
        compute_on_engine(c, st, *now);
    }
}

/* The drag line is fitted on the four warm free-revving holds, 13 to 16. All
 * four are stationary in neutral, so the crank drives nothing and the net
 * torque is zero at each -- which is what makes them a calibration and not
 * just data. The line is a least-squares fit rather than a two-point
 * interpolation, so the residuals are real: up to 1.8 counts of b7, about
 * 1.9 Nm, either way now that engine braking is shown below zero. */
static void test_drag_model_sits_on_the_warm_free_rev_holds(void)
{
    static const struct { uint16_t rpm; uint8_t b7, b5; } hold[] = {
        { 1536u, 19u, 48u },            /* 13_rev1500_z1, oil 101 C */
        { 1850u, 21u, 51u },            /* 14_rev1850_z1, oil 103 C */
        { 2372u, 26u, 56u },            /* 15_rev2372_z1, oil 104 C */
        { 2926u, 27u, 61u },            /* 16_rev2926_z1, oil 106 C */
    };
    decode_state_t st;
    uint8_t i;

    decode_init(&st);
    /* THE HOLDS ARE FED AS IF THE CAR WERE MOVING, and it was not: a standing
     * car is a hard zero, so replaying them at their real speed would make
     * every assertion pass on the rule and test nothing. The drag line is a
     * function of engine speed alone; only the speed here is fictional. */
    st.speed_mmh = 20000u;
    for (i = 0; i < (uint8_t)(sizeof hold / sizeof hold[0]); i++) {
        int32_t t;
        st.rpm_q4 = (uint16_t)(hold[i].rpm * 4u);
        st.torque_ind_cnm = (uint16_t)(hold[i].b7 * TORQUE_CNM_PER_BIT);
        st.throttle = hold[i].b5;
        t = target(&st, false);
        TT_TRUE(t <= (int32_t)(18u * TORQUE_CNM_PER_BIT / 10u));
        TT_TRUE(t >= -(int32_t)(18u * TORQUE_CNM_PER_BIT / 10u));
    }
}

/* ===================================================================== *
 *  THE RULE OF 2/12/2026 -- A FIXED REQUIREMENT, NOT A CALIBRATION.
 *
 *  A standing car is a hard zero whatever the pedal does; so is cranking.
 *  Moving with the pedal pressed shows the net torque. Moving with the
 *  pedal at rest shows only engine braking -- the net torque where it is
 *  below zero -- faded out between TORQUE_IDLE_LO_RPM and the fade's top,
 *  and never a positive number: the governor lifts b7 over the drag line
 *  near idle with nobody asking. These tests hold the rule; if one goes
 *  red, the fix is the code, NOT the test.
 * ===================================================================== */

static void test_the_rule_zero_at_a_standstill_warm(void)
{
    decode_state_t st;
    decode_init(&st);

    /* 11_idle_noac_z1: 798 rpm, b7 = 25, oil 101 C, A/C off, standing. */
    st.rpm_q4 = 798u * 4u;
    st.torque_ind_cnm = 25u * TORQUE_CNM_PER_BIT;
    st.speed_mmh = 5u;                  /* raw 1 -- what standing really sends */
    st.throttle = THROTTLE_REST;
    TT_TRUE(compute_torque_hard_zero(&st));
    TT_EQ(target(&st, true), 0);
    TT_EQ(target(&st, false), 0);
}

static void test_the_rule_zero_at_a_standstill_cold(void)
{
    decode_state_t st;
    decode_init(&st);

    /* 02_idle_60s: b7 = 29 on 85 C oil -- 10.9 Nm over the line, which is
     * why standing is a rule and not a tolerance on the drag fit. */
    st.rpm_q4 = 797u * 4u;
    st.torque_ind_cnm = 29u * TORQUE_CNM_PER_BIT;
    st.speed_mmh = 5u;
    st.throttle = THROTTLE_REST;
    TT_TRUE(compute_torque_hard_zero(&st));
    TT_EQ(target(&st, false), 0);
}

/* A cold engine idles fast: 06_trip_reset reaches 1310 rpm standing with the
 * pedal at rest, 17_drive_property_z1 1449 coming down off a blip. */
static void test_the_rule_covers_a_fast_cold_idle(void)
{
    decode_state_t st;
    decode_init(&st);
    st.speed_mmh = 5u;
    st.throttle = THROTTLE_REST;

    st.rpm_q4 = 1310u * 4u;
    st.torque_ind_cnm = 60u * TORQUE_CNM_PER_BIT;
    TT_EQ(target(&st, true), 0);

    st.rpm_q4 = 1449u * 4u;
    st.torque_ind_cnm = 47u * TORQUE_CNM_PER_BIT;
    TT_EQ(target(&st, true), 0);
}

/* STANDING STILL WITH THE PEDAL DOWN IS STILL ZERO. In neutral the crank
 * drives nothing, so a revving parked car has no net output to show. */
static void test_the_rule_holds_while_the_car_is_still_stationary(void)
{
    decode_state_t st;
    decode_init(&st);
    st.rpm_q4 = 1338u * 4u;             /* 03_drive, pulling away */
    st.torque_ind_cnm = 57u * TORQUE_CNM_PER_BIT;
    st.speed_mmh = 5u;                  /* still reading 1 on the bus */
    st.throttle = 48u;                  /* the pedal has moved, the car has not */
    TT_EQ(target(&st, false), 0);

    /* 16_rev2926_z1, a free-revving hold: parked, 2926 rpm, pedal well down. */
    st.rpm_q4 = 2926u * 4u;
    st.torque_ind_cnm = 27u * TORQUE_CNM_PER_BIT;
    st.throttle = 61u;
    TT_EQ(target(&st, false), 0);
}

/* A RELEASED PEDAL NEVER SHOWS A POSITIVE NUMBER. b7 does reach 133 at
 * throttle 38 in 17_drive_property_z1 -- at 4522 rpm, mid-gearchange, the
 * pedal and the load byte disagreeing for a few frames. */
static void test_a_released_pedal_shows_nothing_positive(void)
{
    decode_state_t st;
    decode_init(&st);
    st.speed_mmh = 40000u;
    st.throttle = THROTTLE_REST;

    st.rpm_q4 = 2500u * 4u;
    st.torque_ind_cnm = 120u * TORQUE_CNM_PER_BIT;
    TT_EQ(target(&st, true), 0);

    st.rpm_q4 = 4522u * 4u;
    st.torque_ind_cnm = 133u * TORQUE_CNM_PER_BIT;
    TT_EQ(target(&st, true), 0);
}

/* ENGINE BRAKING IS SHOWN BELOW ZERO. Off the pedal at 2500 rpm the ECU
 * cuts fuel and b7 falls far under the drag line; the difference is the
 * engine holding the car back, and the owner asked to see it. */
static void test_engine_braking_shows_below_zero(void)
{
    decode_state_t st;
    uint32_t drag;
    decode_init(&st);
    st.speed_mmh = 60000u;
    st.throttle = THROTTLE_REST;
    st.rpm_q4 = 2500u * 4u;
    st.torque_ind_cnm = 7u * TORQUE_CNM_PER_BIT;
    /* drag at 2500 rpm = 9.66 + 17.26 = 26.91 Nm, b7 7.42 Nm: -19.5 Nm */
    drag = DRAG_TORQUE_BASE_CNM + (2500u * DRAG_TORQUE_SLOPE_Q16 >> 16);
    TT_EQ(target(&st, true), (int32_t)(7u * TORQUE_CNM_PER_BIT) - (int32_t)drag);
    TT_NEAR(target(&st, true), -1949, 5);
    /* The same frame with the pedal pressed is the same number: the pedal
     * decides only whether a positive figure may show. */
    TT_EQ(target(&st, false), target(&st, true));
}

/* THE ROLL TO A STOP. Real frames out of one stop in 17_drive_property_z1,
 * pedal at rest throughout: fuel cut high up, then the governor lifts b7
 * 7 -> 27 near idle. The braking shows and fades; the governor's lift never
 * shows; standing is zero. */
static void test_rolling_to_a_stop_fades_to_zero(void)
{
    decode_state_t st;
    int32_t t;

    decode_init(&st);
    st.throttle = THROTTLE_REST;

    /* 1358 rpm, fuel cut: braking, inside the fade -- below zero but less
     * than the full net. */
    st.rpm_q4 = 1358u * 4u;
    st.torque_ind_cnm = 7u * TORQUE_CNM_PER_BIT;
    st.speed_mmh = 19550u;
    t = target(&st, true);
    TT_TRUE(t < 0);
    TT_TRUE(t > target(&st, false));

    /* Back on the governor, at and under TORQUE_IDLE_LO_RPM: zero. */
    st.rpm_q4 = 898u * 4u;
    st.torque_ind_cnm = 17u * TORQUE_CNM_PER_BIT;
    st.speed_mmh = 13530u;
    TT_EQ(target(&st, true), 0);
    st.rpm_q4 = 792u * 4u;
    st.torque_ind_cnm = 25u * TORQUE_CNM_PER_BIT;
    st.speed_mmh = 7970u;
    TT_EQ(target(&st, true), 0);
    st.rpm_q4 = 776u * 4u;
    st.torque_ind_cnm = 27u * TORQUE_CNM_PER_BIT;
    st.speed_mmh = 5u;
    TT_EQ(target(&st, true), 0);
}

/* The fade's two ends: nothing at TORQUE_IDLE_LO_RPM, all of it from the
 * top of the fade up. */
static void test_the_braking_fade_ends(void)
{
    decode_state_t st;
    decode_init(&st);
    st.throttle = THROTTLE_REST;
    st.speed_mmh = 30000u;
    st.torque_ind_cnm = 0u;

    st.rpm_q4 = (uint16_t)(TORQUE_IDLE_LO_RPM * 4u);
    TT_EQ(target(&st, true), 0);
    st.rpm_q4 = (uint16_t)((TORQUE_IDLE_LO_RPM + TORQUE_IDLE_FADE_RPM) * 4u);
    TT_EQ(target(&st, true), target(&st, false));
    st.rpm_q4 = (uint16_t)((TORQUE_IDLE_LO_RPM + TORQUE_IDLE_FADE_RPM / 2u) * 4u);
    TT_NEAR(target(&st, true), target(&st, false) / 2, 30);
}

/* ...and the rule does open. Moving with the pedal down shows a number, and
 * without this the tests above would all pass on a target of constant zero. */
static void test_the_rule_opens_when_moving_with_the_pedal_down(void)
{
    decode_state_t st;
    decode_init(&st);
    st.rpm_q4 = 2500u * 4u;
    st.torque_ind_cnm = 120u * TORQUE_CNM_PER_BIT;
    st.speed_mmh = 40000u;
    st.throttle = 90u;
    TT_TRUE(target(&st, false) > 0);
}

/* The speed threshold is not an equality: 0x1A0 sends raw 1 standing. */
static void test_the_standstill_threshold_is_not_an_equality(void)
{
    decode_state_t st;
    decode_init(&st);
    st.rpm_q4 = 1500u * 4u;
    st.torque_ind_cnm = 60u * TORQUE_CNM_PER_BIT;
    st.throttle = 90u;

    st.speed_mmh = 0u;
    TT_EQ(target(&st, false), 0);
    st.speed_mmh = 5u;
    TT_EQ(target(&st, false), 0);
    st.speed_mmh = STANDSTILL_MMH;      /* the boundary itself is standing */
    TT_EQ(target(&st, false), 0);
    st.speed_mmh = STANDSTILL_MMH + 1u;
    TT_TRUE(target(&st, false) > 0);
}

static void test_torque_above_drag(void)
{
    decode_state_t st;
    decode_init(&st);
    st.rpm_q4 = 3000u * 4u;
    st.torque_ind_cnm = 15000;              /* 150.00 Nm indicated */
    st.speed_mmh = 60000u;
    st.throttle = 90u;
    /* drag at 3000 rpm = 9.66 + 20.71 = 30.37 Nm, so 119.63 net */
    TT_NEAR(target(&st, false), 11963, 20);
}

/* Through compute_on_engine(), held: the filter settles on the target and
 * the display shows whole units near 119.6 Nm and 37.6 kW. Which whole unit
 * is the hysteresis's to say: approached from below, 119.63 sits 0.63 Nm over
 * a shown 119, inside TORQUE_HYST_CNM, and stays there. */
static void test_power(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0u;
    compute_init(&c);
    decode_init(&st);
    st.rpm_q4 = 3000u * 4u;
    st.torque_ind_cnm = 15000;
    st.speed_mmh = 60000u;
    st.throttle = 90u;
    feed_280(&c, &st, &now, 5000u);
    TT_NEAR(compute_torque_nm(&c), 120, 1);
    TT_NEAR(compute_power_kw(&c), 38, 1);
    TT_NEAR(c.tq.y_cnm, 11963, 20);     /* the filter itself has arrived */
}

static void test_engine_off_makes_no_torque(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0u;
    compute_init(&c);
    decode_init(&st);
    TT_EQ(target(&st, false), 0);
    feed_280(&c, &st, &now, 1000u);
    TT_EQ(compute_torque_nm(&c), 0);
    TT_EQ(compute_power_kw(&c), 0);
    TT_EQ(compute_pedal_pct(&c), 0);
}

/* THE RATINGS, FROM THE PLATEAU THE ENGINE ACTUALLY REACHES. Held
 * full-throttle pulls in 4th, 19_postfix_drive_z1: median b7 185 at 2400 rpm
 * and 191 at 5200. The AQY is rated 170 Nm at 2400 and 85 kW at 5200, so
 * those readings must reproduce those figures within 2 % -- the bracket the
 * two ratings leave the scale. See config.h. */
static void test_the_plateau_reproduces_the_rated_power(void)
{
    decode_state_t st;
    int32_t t;
    decode_init(&st);
    st.rpm_q4 = 5200u * 4u;
    st.torque_ind_cnm = 191u * TORQUE_CNM_PER_BIT;
    st.speed_mmh = 137000u;
    st.throttle = 211u;
    t = target(&st, false);
    TT_NEAR((t * 5200 + (int32_t)POWER_DIVISOR / 2) / (int32_t)POWER_DIVISOR,
            850, 17);                       /* 85.0 kW, +-2 % */
}

static void test_the_plateau_reproduces_the_rated_torque(void)
{
    decode_state_t st;
    decode_init(&st);
    st.rpm_q4 = 2400u * 4u;
    st.torque_ind_cnm = 185u * TORQUE_CNM_PER_BIT;
    st.speed_mmh = 63400u;
    st.throttle = 211u;
    TT_NEAR(target(&st, false), 17000, 340);   /* 170.0 Nm, +-2 % */
}

/* --- the filter, the grid and the hysteresis ----------------------------- */

/* THE SHOWN VALUE CHANGES AT MOST EVERY TORQUE_PUBLISH_MS. A ramp in b7 at
 * 0x280's own rate moves the target every 10 ms; the display may not. */
static void test_torque_is_published_on_its_grid(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0u, last_change = 0u;
    int16_t last = 0;
    uint16_t changes = 0u, i;

    compute_init(&c);
    decode_init(&st);
    st.rpm_q4 = 2500u * 4u;
    st.speed_mmh = 50000u;
    st.throttle = 120u;
    for (i = 0; i < 400u; i++, now += 10u) {
        st.torque_ind_cnm = (uint16_t)((40u + i / 4u) * TORQUE_CNM_PER_BIT);
        compute_on_engine(&c, &st, now);
        if (compute_torque_nm(&c) != last) {
            if (changes > 0u) {
                TT_TRUE(now - last_change >= TORQUE_PUBLISH_MS);
            }
            last = compute_torque_nm(&c);
            last_change = now;
            changes++;
        }
    }
    TT_TRUE(changes >= 10u);            /* it does move, four times a second */
}

/* The filter rises with TORQUE_TAU_UP_MS: after one time constant of a step
 * the filtered value is about 63 % of the way, after five it has arrived. */
static void test_the_filter_follows_a_step(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0u;
    int32_t goal;

    compute_init(&c);
    decode_init(&st);
    st.rpm_q4 = 2500u * 4u;
    st.speed_mmh = 50000u;
    st.throttle = 120u;
    st.torque_ind_cnm = 140u * TORQUE_CNM_PER_BIT;
    goal = target(&st, false);
    feed_280(&c, &st, &now, TORQUE_TAU_UP_MS);
    TT_NEAR(c.tq.y_cnm, goal * 63 / 100, goal / 20);
    feed_280(&c, &st, &now, 4u * TORQUE_TAU_UP_MS);
    TT_NEAR(c.tq.y_cnm, goal, goal / 100);
}

/* Hysteresis: a target that wanders by less than TORQUE_HYST_CNM around a
 * shown whole number does not flip it. */
static void test_torque_hysteresis_holds_a_wobble(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0u;
    int16_t held;
    uint16_t i;

    compute_init(&c);
    decode_init(&st);
    st.rpm_q4 = 2000u * 4u;
    st.speed_mmh = 50000u;
    st.throttle = 120u;
    st.torque_ind_cnm = 8000u;
    feed_280(&c, &st, &now, 5000u);
    held = compute_torque_nm(&c);
    for (i = 0; i < 300u; i++, now += 10u) {
        /* +-0.5 Nm around the settled value, every other frame */
        st.torque_ind_cnm = (uint16_t)((i & 1u) ? 8050u : 7950u);
        compute_on_engine(&c, &st, now);
        TT_EQ(compute_torque_nm(&c), held);
    }
}

/* STANDING IS A HARD ZERO THE MOMENT IT STARTS, not after the filter. */
static void test_a_stop_zeroes_the_shown_values_at_once(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0u;

    compute_init(&c);
    decode_init(&st);
    st.rpm_q4 = 2500u * 4u;
    st.speed_mmh = 50000u;
    st.throttle = 120u;
    st.torque_ind_cnm = 120u * TORQUE_CNM_PER_BIT;
    feed_280(&c, &st, &now, 3000u);
    TT_TRUE(compute_torque_nm(&c) > 50);
    st.speed_mmh = 5u;
    feed_280(&c, &st, &now, TORQUE_PUBLISH_MS + 10u);
    TT_EQ(compute_torque_nm(&c), 0);
    TT_EQ(compute_power_kw(&c), 0);
    TT_EQ(c.tq.y_cnm, 0);
}

/* The pedal must stay at rest PEDAL_REST_MS before a positive figure is
 * withdrawn: a foot lifted and set down again between two frames is not
 * a release. */
static void test_the_pedal_rest_is_debounced(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0u;
    int32_t before;

    compute_init(&c);
    decode_init(&st);
    st.rpm_q4 = 2000u * 4u;
    st.speed_mmh = 50000u;
    st.throttle = 60u;
    st.torque_ind_cnm = 60u * TORQUE_CNM_PER_BIT;
    feed_280(&c, &st, &now, 3000u);
    before = c.tq.y_cnm;
    TT_TRUE(before > 0);
    st.throttle = THROTTLE_REST;
    feed_280(&c, &st, &now, PEDAL_REST_MS - 50u);
    TT_NEAR(c.tq.y_cnm, before, 2);     /* still steering at the same target */
    feed_280(&c, &st, &now, 3000u);
    TT_EQ(compute_torque_nm(&c), 0);    /* released: towards zero */
}

/* --- the pedal ----------------------------------------------------------- */

/* b5 from rest 35 to plateau 218, as hundredths of a per cent. */
static void test_the_pedal_scale(void)
{
    TT_EQ(compute_pedal_raw_cp(0u), 0u);
    TT_EQ(compute_pedal_raw_cp(PEDAL_RAW_REST), 0u);
    TT_EQ(compute_pedal_raw_cp(THROTTLE_REST), 163u);   /* 38: 1.6 % */
    TT_NEAR(compute_pedal_raw_cp(90u), 3005u, 2u);      /* 30.05 % */
    TT_EQ(compute_pedal_raw_cp(PEDAL_RAW_FULL), PEDAL_FULL_CP);
    TT_EQ(compute_pedal_raw_cp(255u), PEDAL_FULL_CP);
}

/* THE FIRST STEP OFF REST CLIMBS SLOWLY. b5 jumps 35 -> 46 (6 %) in one
 * frame; the display walks there at PEDAL_SLOW_CP_PER_MS instead of
 * jumping, and does not jump back either. */
static void test_the_pedal_creeps_through_its_first_band(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0u;
    uint8_t prev = 0u;
    uint16_t i;

    compute_init(&c);
    decode_init(&st);
    st.rpm_q4 = 1500u * 4u;
    st.speed_mmh = 20000u;
    st.throttle = PEDAL_RAW_REST;
    feed_280(&c, &st, &now, 500u);
    TT_EQ(compute_pedal_pct(&c), 0u);
    st.throttle = 46u;
    for (i = 0; i < 100u; i++, now += 10u) {
        uint8_t p;
        compute_on_engine(&c, &st, now);
        p = compute_pedal_pct(&c);
        TT_TRUE(p >= prev && p - prev <= 1);   /* one per cent at a time */
        prev = p;
    }
    TT_EQ(compute_pedal_pct(&c), 6u);
    st.throttle = PEDAL_RAW_REST;
    for (i = 0; i < 100u; i++, now += 10u) {
        uint8_t p;
        compute_on_engine(&c, &st, now);
        p = compute_pedal_pct(&c);
        TT_TRUE(p <= prev && prev - p <= 1);
        prev = p;
    }
    TT_EQ(compute_pedal_pct(&c), 0u);
}

/* ...and above the band it follows fast: a stamp from rest to the floor
 * reads full within a second. */
static void test_the_pedal_follows_a_stamp_within_a_second(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0u;

    compute_init(&c);
    decode_init(&st);
    st.rpm_q4 = 1500u * 4u;
    st.speed_mmh = 20000u;
    st.throttle = PEDAL_RAW_REST;
    feed_280(&c, &st, &now, 500u);
    st.throttle = PEDAL_RAW_FULL;
    feed_280(&c, &st, &now, 1000u);
    TT_EQ(compute_pedal_pct(&c), 100u);
    st.throttle = 140u;
    feed_280(&c, &st, &now, 300u);
    TT_NEAR(compute_pedal_pct(&c), 57u, 1u);
}

/* The owner's optional gain on torque and power. These exist because
 * TORQUE_TRIM_PCT is a COMPILE-TIME constant: a test that could only observe
 * the value this build was compiled with would be no test of the arithmetic,
 * so compute_trim_apply() takes the trim as an argument and is driven here
 * with trims the firmware is not carrying. */
static void test_the_torque_trim_is_off_by_default(void)
{
    /* The shipped default must reproduce the factory figures and claim
     * nothing else. If somebody commits their own car's gain, this fails. */
    TT_EQ(TORQUE_TRIM_PCT, 0);
    TT_EQ(TORQUE_TRIM_Q8, 0);

    TT_EQ(compute_trim_apply(0u, 0), 0u);
    TT_EQ(compute_trim_apply(1u, 0), 1u);
    TT_EQ(compute_trim_apply(27030u, 0), 27030u);   /* b7 = 255 in cNm */
}

static void test_the_trim_percent_converts_to_256ths(void)
{
    /* Rounded to nearest, and the sign must not bias a negative trim toward
     * zero -- C truncates toward zero, which is why config.h carries the sign
     * into the rounding term. */
    TT_EQ(TORQUE_TRIM_Q8_OF(0), 0);
    TT_EQ(TORQUE_TRIM_Q8_OF(3), 8);       /* 3.13 % */
    TT_EQ(TORQUE_TRIM_Q8_OF(5), 13);      /* 5.08 % */
    TT_EQ(TORQUE_TRIM_Q8_OF(10), 26);     /* 10.16 % */
    TT_EQ(TORQUE_TRIM_Q8_OF(100), 256);

    /* The sign is asserted rather than the magnitude: -8 and not -7, which is
     * what C's truncation toward zero would give without the signed rounding
     * term, and which would make every negative trim shallower than asked. */
    TT_EQ(TORQUE_TRIM_Q8_OF(-3), -8);
    TT_EQ(TORQUE_TRIM_Q8_OF(-5), -13);
    TT_EQ(TORQUE_TRIM_Q8_OF(-50), -128);
}

static void test_the_trim_moves_the_value_both_ways(void)
{
    /* 10,000 x 8/256 = 312.5, truncated to 312 by the shift. */
    TT_EQ(compute_trim_apply(10000u, 8), 10312u);
    TT_EQ(compute_trim_apply(10000u, -8), 9688u);

    /* Symmetric about the input to within the truncation, which is what makes
     * a trim and its negative cancel to the eye on the display. */
    TT_EQ(compute_trim_apply(25600u, 26), 28200u);   /* +10.16 % */
    TT_EQ(compute_trim_apply(25600u, -26), 23000u);
}

static void test_the_trim_saturates_at_zero_rather_than_wrapping(void)
{
    /* config.h refuses a trim past -50 %, so this is unreachable in a real
     * build. It is here because an unsigned subtraction that CAN go negative
     * is the kind of thing a later edit reintroduces, and the failure mode is
     * a 4-billion-count torque rather than an obviously wrong small one. */
    TT_EQ(compute_trim_apply(100u, -256), 0u);
    TT_EQ(compute_trim_apply(0u, -26), 0u);
    TT_EQ(compute_trim_apply(0u, 26), 0u);
}

/* 06_trip_reset holds b7 = 191-192 through the whole start, while rpm climbs
 * from 187 to 881. Without the cranking gate that is ~125 Nm and ~9 kW on the
 * display at every start. Car rolling and pedal down, so that only cranking
 * can gate. */
static void test_cranking_is_not_torque(void)
{
    decode_state_t st;
    decode_init(&st);
    st.torque_ind_cnm = 192u * TORQUE_CNM_PER_BIT;
    st.speed_mmh = 20000u;
    st.throttle = 60u;

    st.rpm_q4 = 288u * 4u;                  /* starter turning it over */
    TT_TRUE(compute_torque_hard_zero(&st));
    TT_EQ(target(&st, false), 0);

    st.rpm_q4 = 797u * 4u;                  /* running -- the gate is clear */
    TT_TRUE(target(&st, false) > 0);
}

/* --- tank, median and the refuelling reset ------------------------------ */

/* A bus that has never mentioned the tank must not produce a tank reading.
 *
 * This is the shape of fault no fixture can show, in either language: every
 * recording is of a car whose gauge was talking, so a frame that is never
 * sent cannot appear in one. It has to be constructed on purpose.
 *
 * What made it expensive rather than cosmetic is that the tank is the only
 * decoded field feeding state that LATCHES and is then written to the EEPROM.
 * A fabricated zero is restored on the next start and read as a baseline. */
static void test_a_silent_bus_invents_no_tank_level(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;
    int i;

    compute_init(&c);
    decode_init(&st);           /* nothing has ever arrived: tank_valid false */

    /* A minute of ticks, standing still -- which is what the at-rest gate
     * wants, so the only thing left holding the baseline back is the flag. */
    for (i = 0; i < 60; i++) {
        now += TANK_SAMPLE_MS;
        compute_tick(&c, &st, now);
    }

    TT_FALSE(c.tank_stable_valid);
    TT_EQ(c.tank_stable_l, 0);
    TT_FALSE(c.tank_damped_valid);
    TT_EQ(c.refuels, 0);
}

/* And the flag must not be mistaken for "the tank is not empty": nought
 * litres from a real frame is a real reading, and the fixtures contain it --
 * 17_drive_property_z1 sloshes between 0 and 3. */
static void test_a_real_zero_is_still_a_reading(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;
    int i;

    compute_init(&c);
    decode_init(&st);
    st.tank_l = 0;
    st.tank_valid = true;       /* 0x320 arrived and said empty */

    for (i = 0; i < 5; i++) {
        now += TANK_SAMPLE_MS;
        compute_tick(&c, &st, now);
    }

    TT_TRUE(c.tank_stable_valid);
    TT_EQ(c.tank_stable_l, 0);
}

/* Feed n seconds of ticks with a fixed tank reading and speed. */
static void tank_seconds(compute_t *c, decode_state_t *st, uint32_t *now,
                         uint8_t litres, uint32_t speed_mmh, int seconds)
{
    int i;
    st->tank_l = litres;
    st->tank_valid = true;
    st->speed_mmh = speed_mmh;
    st->speed_valid = true;
    for (i = 0; i < seconds; i++) {
        *now += TANK_SAMPLE_MS;
        compute_tick(c, st, *now);
    }
}

/* The same, with an engine running. tank_seconds() covers ground without
 * burning anything, which is fine while standing and a physical impossibility
 * once the wheels turn: every completed kilometre would fold a true zero into
 * the Range basis and walk it towards nothing. */
static void tank_drive_seconds(compute_t *c, decode_state_t *st, uint32_t *now,
                               uint8_t litres, uint32_t speed_mmh,
                               uint16_t ul_per_s, int seconds)
{
    int i;
    st->tank_l = litres;
    st->tank_valid = true;
    st->speed_mmh = speed_mmh;
    st->speed_valid = true;
    st->rpm_q4 = 2500u * 4u;
    st->fuel_counter_valid = true;
    for (i = 0; i < seconds; i++) {
        *now += TANK_SAMPLE_MS;
        st->fuel_counter = (uint16_t)((st->fuel_counter + ul_per_s) %
                                      COUNTER_MODULO);
        compute_on_fuel(c, st, *now);
        compute_tick(c, st, *now);
    }
}

/* The bug this replaced: range read the raw float position, so on 07_accel it
 * swung over 111 km several times a second during a pull-away, while the level
 * gauge beside it -- damped all along -- sat still. */
static void test_range_ignores_the_slosh(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;
    uint16_t first, last;
    int i;

    compute_init(&c);
    decode_init(&st);
    c.total_mm = 1000000;                   /* 1 km, so the 9.0 default */

    tank_seconds(&c, &st, &now, 30, 0, 400);        /* settle at 30 l, standing */
    first = compute_range_km(&c);
    TT_EQ(first, 333);                              /* 30 l at 9.0 l/100 km */

    for (i = 0; i < 60; i++) {                      /* a minute of +/- 5 l */
        tank_seconds(&c, &st, &now, (uint8_t)(i & 1 ? 35 : 25), 50000, 1);
    }
    last = compute_range_km(&c);
    /* Reading st->tank_l would have alternated between 277 and 388 km. */
    TT_TRUE(last + 12u > first && last < first + 12u);
}

/* Range has to follow the tank down over a long drive. The stable median would
 * not -- it only updates at rest, so a motorway run would freeze it. */
static void test_range_falls_as_fuel_is_burnt(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;
    uint16_t before, after;

    compute_init(&c);
    decode_init(&st);
    c.total_mm = 1000000;

    tank_seconds(&c, &st, &now, 30, 0, 400);
    before = compute_range_km(&c);
    /* 16.7 km at 1000 ul/s is 16.7 km on 1.2 l, which is 7.2 l/100 km -- so
     * the basis moves from the 9.0 default towards 7.2 and the drop below is
     * the TANK falling, which is what this test is about. Driving it on no
     * fuel at all, as it used to, left the basis walking towards zero and the
     * range rising instead. */
    tank_drive_seconds(&c, &st, &now, 20, 50000, 1000, 1200);
    after = compute_range_km(&c);
    TT_TRUE(after < before);
    TT_NEAR(after, 240, 25);                        /* 20 l at about 8.4 */
}

static void test_first_stable_reading_only_initialises(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;
    compute_init(&c);
    decode_init(&st);
    c.total_ul = 500000;
    c.total_mm = 8000000;
    compute_tick(&c, &st, now);
    tank_seconds(&c, &st, &now, 40, 0, 10);
    TT_TRUE(c.tank_stable_valid);
    TT_EQ(c.tank_stable_l, 40);
    /* Resetting here would clear the average on every power-up. */
    TT_EQ(c.refuels, 0);
    TT_EQ(c.total_ul, 500000);
}

static void test_refuelling_clears_the_average(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;
    compute_init(&c);
    decode_init(&st);
    compute_tick(&c, &st, now);
    tank_seconds(&c, &st, &now, 10, 0, 30);
    c.total_ul = 500000;
    c.total_mm = 8000000;

    tank_seconds(&c, &st, &now, 45, 0, 30);     /* somebody filled up */
    TT_EQ(c.refuels, 1);
    TT_EQ(c.total_ul, 0);
    TT_EQ(c.total_mm, 0);
    TT_EQ(c.tank_stable_l, 45);
}

/* A refuelling is the one tank change that is both large and instantaneous,
 * and the one moment the driver certainly looks at the gauge. Crawling up to
 * it with a time constant of minutes would show a stale level and a stale
 * range for minutes after filling up. */
static void test_refuelling_snaps_the_damped_level(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;
    compute_init(&c);
    decode_init(&st);
    compute_tick(&c, &st, now);
    tank_seconds(&c, &st, &now, 10, 0, 30);
    TT_NEAR(compute_tank_d(&c), 100, 2);

    tank_seconds(&c, &st, &now, 45, 0, 15);     /* fill up, still standing */
    TT_EQ(c.refuels, 1);
    /* Not 10 l plus a fortnight of filter. */
    TT_NEAR(compute_tank_d(&c), 450, 20);
}

static void test_a_small_rise_is_not_refuelling(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;
    compute_init(&c);
    decode_init(&st);
    compute_tick(&c, &st, now);
    tank_seconds(&c, &st, &now, 10, 0, 30);
    c.total_ul = 500000;

    tank_seconds(&c, &st, &now, 13, 0, 30);     /* +3 L, at the threshold */
    TT_EQ(c.refuels, 0);
    TT_EQ(c.total_ul, 500000);
}

static void test_sloshing_while_driving_is_ignored(void)
{
    /* In 07_accel the level jumps between 1, 5, 7 and 9 litres during a short
     * pull-away. Tied to the instantaneous value, the reset would fire on
     * every one of them. */
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;
    compute_init(&c);
    decode_init(&st);
    compute_tick(&c, &st, now);
    tank_seconds(&c, &st, &now, 6, 0, 30);
    c.total_ul = 500000;

    tank_seconds(&c, &st, &now, 30, 40000, 60); /* 40 km/h, tank "jumps" */
    TT_EQ(c.refuels, 0);
    TT_EQ(c.tank_stable_l, 6);
    TT_EQ(c.total_ul, 500000);
}

/* The counter is what replaced the median's rejection of outliers, so this is
 * the test that says it actually rejects them: four seconds of a high reading
 * with one ordinary sample in the middle is not a refuelling, however high the
 * reading is. A median of 25 would have needed thirteen such samples; this
 * needs five in a row. */
static void test_a_single_high_reading_is_not_refuelling(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;
    int i;

    compute_init(&c);
    decode_init(&st);
    compute_tick(&c, &st, now);
    tank_seconds(&c, &st, &now, 10, 0, 30);
    c.total_ul = 500000;

    for (i = 0; i < 20; i++) {
        tank_seconds(&c, &st, &now, 40, 0, 4);      /* four high ...        */
        tank_seconds(&c, &st, &now, 10, 0, 1);      /* ... and one sane     */
    }
    TT_EQ(c.refuels, 0);
    TT_EQ(c.total_ul, 500000);

    /* And the baseline did not creep upwards while all that was going on --
     * it is frozen for as long as the counter is running. */
    TT_EQ(c.tank_stable_l, 10);
}

/* The normal case: refuelling happens with the ignition off, so the rise is
 * seen against what came out of the EEPROM on the next start. */
static void test_refuelling_is_detected_across_an_ignition_cycle(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;

    compute_init(&c);
    decode_init(&st);
    /* What persist.c read back: 8 l in the tank, half a trip driven. */
    compute_restore(&c, 500000, 8000000, 8, true);
    compute_tick(&c, &st, now);

    /* Ignition on at the pump, tank now full. The rule is not armed for the
     * first REFUEL_ARM_S of any stop, so five seconds is no longer enough --
     * and on this path the reference is deliberately NOT chased while it
     * waits, because the car has not been seen to move and the EEPROM figure
     * is the only record of what the tank held before the fill. */
    tank_seconds(&c, &st, &now, 45, 0, (int)REFUEL_CONFIRM_S);
    TT_EQ(c.refuels, 0);
    TT_EQ(c.tank_stable_l, 8);          /* frozen, not creeping towards 45 */

    tank_seconds(&c, &st, &now, 45, 0, (int)REFUEL_ARM_S);
    TT_EQ(c.refuels, 1);
    TT_EQ(c.total_ul, 0);
    TT_EQ(c.total_mm, 0);
    TT_EQ(c.tank_stable_l, 45);
}

/* THE ONE THE CAR REPORTED: a Beetle meet, parked on grass, and a 250 km trip
 * cleared on the way out. A car that arrives at a stop and reads persistently
 * higher there has not been refuelled -- it is standing at an angle, or its
 * float has not finished swinging from the ground it just crossed. The
 * reference takes that up during REFUEL_ARM_S, before the rule is armed
 * against it. */
static void test_a_level_found_on_arrival_is_not_a_refuelling(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;

    compute_init(&c);
    decode_init(&st);
    tank_seconds(&c, &st, &now, 10, 50000, 40);     /* driving, 10 l */
    tank_seconds(&c, &st, &now, 15, 0, 300);        /* parked on a slope */

    TT_EQ(c.refuels, 0);
    /* The forty seconds of driving are still on the trip -- which is the
     * point, and is what the real car lost 250 km of. */
    TT_TRUE(c.total_mm > 500000);
    /* The reference moved to the level found here, which is the mechanism. */
    TT_NEAR(c.tank_stable_l, 15, 1);
}

/* And the tilt does not cost the real thing: a rise that happens WHILE parked,
 * after the float has settled, still fires. That is the whole distinction --
 * an event rather than a state. */
static void test_a_rise_after_arriving_is_still_a_refuelling(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;

    compute_init(&c);
    decode_init(&st);
    tank_seconds(&c, &st, &now, 10, 50000, 40);     /* drive there        */
    tank_seconds(&c, &st, &now, 10, 0, 60);         /* stop, settle, arm  */
    TT_EQ(c.refuels, 0);

    tank_seconds(&c, &st, &now, 45, 0, (int)REFUEL_CONFIRM_S);  /* fill up */
    TT_EQ(c.refuels, 1);
    TT_EQ(c.total_mm, 0);
}

/* A car creeping across a field is not a car at rest, and the gate used to say
 * it was: 0.1 km/h and not the old 1 km/h. config.h has the 2,755 samples of
 * 17_drive_property_z1 that sat in the band between. */
static void test_a_creeping_car_is_not_at_rest(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;

    compute_init(&c);
    decode_init(&st);
    compute_restore(&c, 500000, 8000000, 8, true);
    compute_tick(&c, &st, now);

    /* 0.5 km/h, which the old gate called stationary, with the float thrown
     * well above the stored level. Minutes of it must do nothing at all. */
    tank_seconds(&c, &st, &now, 45, 500, 300);
    TT_EQ(c.refuels, 0);
    TT_EQ(c.tank_stable_l, 8);
}

/* None of these fixtures contains a refuelling -- the tank reads 0 l with the
 * reserve lamp on through most of them -- so none of them may produce one
 * either. 35_item5_drive_z1 does contain one and has its own test below. A false
 * positive silently destroys an average the driver has watched for 600 km,
 * which is the asymmetry docs/firmware/refuel-reset.md is built around, and the sender
 * jumping between 1, 5, 7 and 9 l during a pull-away is exactly the shape of
 * input that could cause one. */
static void test_no_fixture_triggers_a_refuelling(void)
{
    static const char *logs[] = {
        "01_ign_only.txt", "02_idle_60s.txt", "03_drive.txt",
        "05_rev3000.txt", "06_trip_reset.txt", "07_accel.txt",
        "08_ign_only_z1.txt", "09_idle_60s_z1.txt", "10_rev2600_z1.txt",
        "11_idle_noac_z1.txt", "12_idle_ac_z1.txt", "13_rev1500_z1.txt",
        "14_rev1850_z1.txt", "15_rev2372_z1.txt", "16_rev2926_z1.txt",
        "17_drive_property_z1.txt", "18_coldstart_z1.txt", "idle.txt" };
    size_t i;
    for (i = 0; i < sizeof logs / sizeof logs[0]; i++) {
        replay_result_t r;
        TT_TRUE(replay_log(logs[i], &r));
        TT_EQ(r.cp.refuels, 0);
    }
}

/* The one recorded refuelling: 35_item5_drive_z1 stops at a petrol station
 * with the tank reading 19-20 l, takes about 18 l with the engine off, and
 * comes back reading 36. The rule must fire exactly once, a few seconds after
 * the restart, and clear the trip as it stood at the pump -- every microlitre
 * and millimetre of it, which replay.py --host-build then adds back to agree
 * with the oracle over the whole log. */
static void test_the_pump_stop_in_35_is_one_refuelling(void)
{
    replay_result_t r;
    TT_TRUE(replay_log("35_item5_drive_z1.txt", &r));
    TT_EQ(r.cp.refuels, 1);
    TT_EQ(r.refuel_ul, 696182);
    TT_EQ(r.cp.total_ul + r.refuel_ul, 1785035);
}

static void test_tank_is_damped(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0;
    compute_init(&c);
    decode_init(&st);
    compute_tick(&c, &st, now);
    tank_seconds(&c, &st, &now, 40, 0, 5);
    TT_EQ(compute_tank_d(&c), 400);             /* first sample seeds it */

    tank_seconds(&c, &st, &now, 20, 0, 5);
    /* Five seconds into a TANK_DAMP_SAMPLES time constant it has barely
     * moved. A fall is not a refuelling, so nothing snaps it. */
    TT_RANGE(compute_tank_d(&c), 380, 400);
    tank_seconds(&c, &st, &now, 20, 0, 900);
    TT_NEAR(compute_tank_d(&c), 200, 2);
}

/* --- liveness ----------------------------------------------------------- */

static void test_data_timeout(void)
{
    compute_t c;
    decode_state_t st = running(1000, 800);
    compute_init(&c);
    TT_FALSE(compute_data_live(&c, 0));
    compute_on_fuel(&c, &st, 1000);
    TT_TRUE(compute_data_live(&c, 1000));
    TT_TRUE(compute_data_live(&c, 1000 + DATA_TIMEOUT_MS));
    TT_FALSE(compute_data_live(&c, 1001 + DATA_TIMEOUT_MS));
}

/* --- against the real logs ---------------------------------------------- */

static void test_idle_totals(void)
{
    replay_result_t r;
    TT_TRUE(replay_log("02_idle_60s.txt", &r));
    TT_EQ(r.cp.total_ul, 18652);
    TT_EQ(r.cp.total_mm, 0);
    TT_EQ(r.cp.restarts, 0);
    /* 18,652 ul over 60.1 s = 310 ul/s = 1.12 l/h */
    TT_NEAR(r.span_ms, 60100, 100);
    TT_NEAR(r.cp.total_ul * 1000u / r.span_ms, 310, 2);
}

static void test_idle_instantaneous_flow(void)
{
    replay_result_t r;
    TT_TRUE(replay_log("02_idle_60s.txt", &r));
    /* The window at the end of a minute of steady idling has to agree with the
     * average over the whole minute -- but only to the width of the window.
     * It is four quarter-second buckets and it is read wherever the last of
     * them happened to close, and idle is not perfectly steady: over the last
     * second and a half of this log the same window reads anywhere between 310
     * and 402 ul/s against an average of 310. So this checks that the number
     * is an idle flow, not that it is one particular value; the value itself
     * is pinned against the Python reference by replay.py --host-build. */
    TT_RANGE(r.cp.flow_ul_s, 250, 450);
    TT_RANGE(compute_flow_lh_c(&r.cp), 90, 162);    /* 0.90 to 1.62 l/h */
}

static void test_ign_only_burns_nothing_and_moves_nothing(void)
{
    replay_result_t r;
    TT_TRUE(replay_log("01_ign_only.txt", &r));
    TT_EQ(r.cp.total_ul, 0);
    TT_EQ(r.cp.total_mm, 0);
    TT_EQ(r.cp.flow_ul_s, 0);
}

static void test_rev3000_totals(void)
{
    replay_result_t r;
    TT_TRUE(replay_log("05_rev3000.txt", &r));
    TT_EQ(r.cp.total_ul, 1940);
    TT_NEAR(r.span_ms, 1930, 30);
    TT_NEAR(r.cp.total_ul * 1000u / r.span_ms, 1005, 20);
}

static void test_trip_reset_distance_matches_the_checklist(void)
{
    /* The checklist said "drive at least 0.1 km". It came out as 125 m. */
    replay_result_t r;
    TT_TRUE(replay_log("06_trip_reset.txt", &r));
    TT_EQ(r.cp.total_ul, 51992);
    TT_RANGE(r.cp.total_mm, 100000, 200000);
}

static void test_accel_distance_needs_the_corrected_gate(void)
{
    /* With b1 == 0x40 as an equality this would be 14 m instead of 27 m. */
    replay_result_t r;
    TT_TRUE(replay_log("07_accel.txt", &r));
    TT_EQ(r.cp.total_ul, 9752);
    TT_TRUE(r.cp.total_mm > 20000);
    TT_EQ(r.cp.restarts, 0);
}

static void test_restart_detection_covers_the_engine_off_prefix(void)
{
    /* 06 opens with the ignition on but the engine not running, so there are
     * many restarts -- and that is correct. They all fall in the opening
     * stretch, not in the middle of driving. */
    replay_result_t r;
    TT_TRUE(replay_log("06_trip_reset.txt", &r));
    TT_TRUE(r.cp.restarts > 300);
}

/* ===================================================================== *
 *  ENGINE HEALTH, 0x604 -- the idle grade and the start.
 *
 *  tools/idledips.py is the oracle, and `replay.py --host-build` diffs the
 *  two over every timestamped fixture, EXACTLY. What is here is the twin of
 *  test_idledips.py's fixture numbers, and the three traps the design names
 *  -- each of which a careless implementation passes the fixtures with.
 * ===================================================================== */

/* An idle, sampled the way 0x280 arrives: one frame every 10 ms, the speed
 * field changing only every `hold' frames. The value alternates between
 * `rpm' and `rpm + wobble', so each change is a step of `wobble'. */
static void idle_for(compute_t *c, decode_state_t *st, uint32_t *now,
                     uint32_t ms, uint16_t rpm, uint16_t wobble, uint8_t hold)
{
    uint32_t end = *now + ms;
    uint32_t n = 0;

    st->speed_mmh = 5u;                 /* what a standing car really sends */
    st->throttle = THROTTLE_REST;
    while (*now < end) {
        st->rpm_q4 = (uint16_t)((rpm + (((n / hold) & 1u) ? wobble : 0u)) * 4u);
        compute_on_engine(c, st, *now);
        *now += 10u;
        n++;
    }
}

static void engine_off(compute_t *c, decode_state_t *st, uint32_t *now)
{
    st->rpm_q4 = 0u;
    compute_on_engine(c, st, *now);
    *now += 10u;
}

/* The running grade in 1/32 rpm, as replay_host prints it. */
static uint32_t idle_rough(const compute_t *c)
{
    const health_t *h = &c->health;

    return ((h->rough_n < (1u << ROUGH_SHIFT)) ? h->rough_acc << 1
                                               : h->rough_acc) >> ROUGH_OUT_SHIFT;
}

/* A known idle from a standstill start, so the grade has been reset. */
static void fresh(compute_t *c, decode_state_t *st, uint32_t *now)
{
    compute_init(c);
    decode_init(st);
    *now = 1000u;
    engine_off(c, st, now);
}

/* TRAP 1: step on CHANGE, not on arrival. 0x280 holds its speed field for
 * three or four frames at idle; stepping per frame would count every repeat
 * as a step of zero and dilute the grade by the hold ratio -- which moves with
 * idle speed, so the answer would depend on the idle speed. */
static void test_a_repeated_value_is_not_a_step(void)
{
    compute_t a, b;
    decode_state_t sa, sb;
    uint32_t ta, tb;

    fresh(&a, &sa, &ta);
    fresh(&b, &sb, &tb);
    idle_for(&a, &sa, &ta, 60000u, 800u, 8u, 3u);
    idle_for(&b, &sb, &tb, 60000u, 800u, 8u, 5u);

    /* The same steps, held three frames or five: the same grade. 8 rpm less
     * the 3 rpm deadband is 5 rpm, 160 in 1/32 rpm, once the filter has run
     * for six of its time constants. */
    TT_NEAR(idle_rough(&a), 160u, 2u);
    TT_NEAR(idle_rough(&b), 160u, 2u);
}

static void test_steps_inside_the_deadband_grade_zero(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now;

    fresh(&c, &st, &now);
    idle_for(&c, &st, &now, 60000u, 800u, ROUGH_DEADBAND_RPM, 3u);
    TT_EQ(idle_rough(&c), 0u);
    TT_EQ(compute_idle_health(&c), 0u);
}

/* TRAP 2: the gate is the torque rule's, the same two constants. Either half
 * alone closes it. */
static void test_the_gate_is_the_torque_rules_gate(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now, i;

    fresh(&c, &st, &now);
    st.rpm_q4 = 800u * 4u;
    st.throttle = THROTTLE_REST;
    st.speed_mmh = STANDSTILL_MMH + 1u;             /* rolling: not idle */
    for (i = 0; i < 1000u; i++, now += 10u) {
        compute_on_engine(&c, &st, now);
    }
    TT_FALSE(c.health.idling);

    st.speed_mmh = STANDSTILL_MMH;
    st.throttle = THROTTLE_REST + 1u;               /* pedal: not idle */
    for (i = 0; i < 1000u; i++, now += 10u) {
        compute_on_engine(&c, &st, now);
    }
    TT_FALSE(c.health.idling);

    st.throttle = THROTTLE_REST;                    /* both at rest: idle */
    for (i = 0; i < 1000u; i++, now += 10u) {
        compute_on_engine(&c, &st, now);
    }
    TT_TRUE(c.health.idling);
}

/* TRAP 3: the settle delay restarts on an excursion; it does not merely
 * elapse. Coming to a stop, engine speed is still falling from driving speed
 * when a fixed delay would expire, and every step of that descent would be
 * graded as roughness. Here the gate opens at 1100 rpm and speed falls 6 rpm
 * every 100 ms for five seconds -- longer than IDLE_SETTLE_MS, so a delay that
 * merely elapsed would have expired half way down and graded every 6 rpm step
 * after it. The baseline lags the ramp by about 150 rpm, far past
 * IDLE_TRIP_RPM, so the delay keeps restarting and nothing is graded. */
static void test_the_settle_delay_restarts_on_an_excursion(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now;
    uint16_t rpm;

    fresh(&c, &st, &now);
    st.speed_mmh = 5u;
    st.throttle = THROTTLE_REST;
    for (rpm = 1100u; rpm > 800u; rpm = (uint16_t)(rpm - 6u)) {
        uint8_t k;
        for (k = 0; k < 10u; k++, now += 10u) {
            st.rpm_q4 = (uint16_t)(rpm * 4u);
            compute_on_engine(&c, &st, now);
        }
    }
    TT_TRUE(now - 1010u > IDLE_SETTLE_MS);         /* long enough to matter */
    TT_EQ(c.health.rough_acc, 0u);
    TT_FALSE(c.health.idling);
}

/* The settle rule's other half (version 7.5): a speed that hangs over the
 * ECU's own target is not settled however steady it is, and IDLE_STAND_MS of
 * standing is settled whatever it does. With no 0x288 the target asks for
 * nothing. */
static void test_a_speed_hanging_over_its_target_is_not_settled(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now, t0;

    fresh(&c, &st, &now);
    st.idle_target = 78u;
    t0 = now;
    idle_for(&c, &st, &now, IDLE_STAND_MS - 100u, 780u + IDLE_OVER_RPM, 0u, 3u);
    TT_FALSE(c.health.idling);
    idle_for(&c, &st, &now, 1000u, 780u + IDLE_OVER_RPM, 0u, 3u);
    TT_TRUE(c.health.idling);
    TT_TRUE(now - t0 > IDLE_STAND_MS);

    fresh(&c, &st, &now);                       /* 1 rpm under it: settled */
    st.idle_target = 78u;
    idle_for(&c, &st, &now, IDLE_SETTLE_MS + 100u, 779u + IDLE_OVER_RPM, 0u, 3u);
    TT_TRUE(c.health.idling);

    fresh(&c, &st, &now);
    TT_EQ(st.idle_target, IDLE_NO_TARGET);
    idle_for(&c, &st, &now, IDLE_SETTLE_MS + 100u, 1100u, 0u, 3u);
    TT_TRUE(c.health.idling);
}

/* An engine too sick ever to be quiet: a cylinder dead, the speed 30 rpm
 * under its baseline every second. Until 7.5 that read "not known" for as
 * long as it lasted (aqyecu's captures 80, 81, 85 and 92, pulled up with the
 * cylinder cut); now it is graded from IDLE_STAND_MS and reads what it is. */
static void test_a_sick_engine_is_graded_all_the_same(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now;
    uint8_t i;

    fresh(&c, &st, &now);
    for (i = 0; i < 19u; i++) {
        idle_for(&c, &st, &now, 800u, 800u, 0u, 3u);
        idle_for(&c, &st, &now, 200u, 770u, 0u, 3u);
    }
    TT_FALSE(c.health.idling);
    for (i = 0; i < 40u; i++) {
        idle_for(&c, &st, &now, 200u, 800u, 25u, 4u);
        idle_for(&c, &st, &now, 100u, 765u, 25u, 4u);
    }
    TT_EQ(compute_idle_health(&c), IDLE_INDEX_MAX);
}

/* A grade of too few steps is not published. The grade starts as a plain
 * sum, so the first figure it publishes is already at the idle's level -- the
 * old filter from zero read a third of it at one time constant and was
 * withheld for 30 s for that reason (the owner, 18/12). From version 7.5 the
 * figure shown is what the grade was a tick ago, so the first one of an engine
 * start comes at the second tick after IDLE_FIRST_STEPS steps. */
static void test_the_grade_is_published_at_its_level_after_its_first_steps(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now;

    fresh(&c, &st, &now);
    TT_EQ(compute_idle_health(&c), HEALTH_UNKNOWN);

    /* Settled, but a change every 30 ms gives under IDLE_FIRST_STEPS. */
    idle_for(&c, &st, &now, IDLE_SETTLE_MS + 3000u, 800u, 8u, 3u);
    TT_TRUE(c.health.rough_n > 0u && c.health.rough_n < IDLE_FIRST_STEPS);
    TT_EQ(compute_idle_health(&c), HEALTH_UNKNOWN);

    /* The second tick finds enough, the third shows it, at the level of
     * 8 rpm less the 3 rpm deadband, 160 in 1/32 rpm: the clamp's 200. */
    idle_for(&c, &st, &now, 2900u, 800u, 8u, 3u);
    TT_TRUE(c.health.rough_n >= IDLE_FIRST_STEPS);
    TT_NEAR(idle_rough(&c), 160u, 2u);
    TT_EQ(compute_idle_health(&c), HEALTH_UNKNOWN);
    idle_for(&c, &st, &now, 200u, 800u, 8u, 3u);
    TT_EQ(compute_idle_health(&c), IDLE_INDEX_MAX);

    /* Through the gear change at 2**ROUGH_SHIFT and on: the level holds. */
    idle_for(&c, &st, &now, 20000u, 800u, 8u, 3u);
    TT_EQ(c.health.rough_n, 1u << ROUGH_SHIFT);
    TT_NEAR(idle_rough(&c), 160u, 2u);
}

/* IdleHealth of an accumulator, by two ticks of a dead steady idle over it. */
static uint8_t figure_of(uint32_t acc)
{
    compute_t c;
    decode_state_t st;
    uint32_t now;

    fresh(&c, &st, &now);
    c.health.rough_n = 1u << ROUGH_SHIFT;
    c.health.rough_acc = acc;
    c.health.stopped = false;
    idle_for(&c, &st, &now, IDLE_SETTLE_MS + 2u * IDLE_TICK_MS + 100u, 800u, 0u, 3u);
    TT_EQ(c.health.rough_acc, acc);
    return compute_idle_health(&c);
}

static void test_the_index_puts_the_old_engine_at_a_hundred(void)
{
    uint32_t acc;

    TT_EQ(figure_of((uint32_t)IDLE_ROUGH_100 << ROUGH_OUT_SHIFT), 100u);
    TT_EQ(figure_of(0u), 0u);
    /* Worse than the old engine is allowed and clamps at IDLE_INDEX_MAX. */
    TT_EQ(figure_of(0xFFFFFFu), IDLE_INDEX_MAX);

    /* When the car leaves, the running grade begins again from the figure
     * shown: from an accumulator that reads the same figure, every one. */
    for (acc = 0; acc <= 4200u; acc += 7u) {
        compute_t c;
        decode_state_t st;
        uint32_t now;
        uint8_t shown;

        fresh(&c, &st, &now);
        c.health.rough_n = 1u << ROUGH_SHIFT;
        c.health.rough_acc = acc;
        c.health.stopped = false;
        idle_for(&c, &st, &now, IDLE_SETTLE_MS + 2u * IDLE_TICK_MS + 100u, 800u, 0u, 3u);
        shown = compute_idle_health(&c);
        st.speed_mmh = 20000u;
        compute_on_engine(&c, &st, now);
        TT_EQ(compute_idle_health(&c), shown);
        TT_NEAR(c.health.rough_acc, acc > 4096u ? 4096u : acc, 32u);
        now += 1000u;
        idle_for(&c, &st, &now, IDLE_SETTLE_MS + 3u * IDLE_TICK_MS + 100u, 800u, 0u, 3u);
        TT_EQ(compute_idle_health(&c), shown);
    }
}

/* THE CAR LEAVING IS NOT THE IDLE (the owner, 24/12/2026). The clutch taking
 * hold is graded while the car still stands -- on aqyecu's captures 50 points
 * over the idle's own level in the last half second and 18 in the one before
 * -- and until 7.5 it stood on the display through the drive and into the next
 * stop. Here the last second and a half are wild and the figure never sees
 * them, nor does the next stop. */
static void test_the_car_leaving_never_counts(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now, i, acc;
    uint8_t calm;

    fresh(&c, &st, &now);
    idle_for(&c, &st, &now, 60000u, 800u, 5u, 4u);
    calm = compute_idle_health(&c);
    TT_NEAR(calm, 100u, 3u);                    /* 5 rpm less 3: 2 rpm */

    idle_for(&c, &st, &now, 1500u, 760u, 60u, 4u);
    TT_EQ(compute_idle_health(&c), calm);
    TT_TRUE(idle_rough(&c) > 2u * IDLE_ROUGH_100);
    st.speed_mmh = 3000u;                       /* ... and it leaves */
    st.throttle = 80u;
    for (i = 0; i < 6000u; i++, now += 10u) {
        st.rpm_q4 = (uint16_t)((1000u + i % 2000u) * 4u);
        compute_on_engine(&c, &st, now);
        TT_EQ(compute_idle_health(&c), calm);
    }
    TT_NEAR(idle_rough(&c), IDLE_ROUGH_100, 2u);
    acc = c.health.rough_acc;

    /* The next stop: the figure stands until its own idle has been settled for
     * two ticks, and a stop shorter than that leaves it as it was. */
    idle_for(&c, &st, &now, IDLE_SETTLE_MS + 2u * IDLE_TICK_MS - 100u, 800u, 40u, 4u);
    TT_EQ(compute_idle_health(&c), calm);
    st.speed_mmh = 3000u;
    compute_on_engine(&c, &st, now);
    TT_NEAR(c.health.rough_acc, acc, 32u);
    now += 1000u;
    idle_for(&c, &st, &now, IDLE_SETTLE_MS + 2u * IDLE_TICK_MS + 100u, 800u, 40u, 4u);
    TT_TRUE(compute_idle_health(&c) > calm);
}

/* The clutch bitten while the car stands on: a deep fall, seconds of nothing,
 * then it leaves (aqyecu's 121 and 123, which put 40 and 60 points on the next
 * stop). The figure shown stands for IDLE_DROP_MS after such a fall; with the
 * car still there it goes on, and an engine that falls so all the time is
 * still followed. */
static void test_a_deep_fall_waits_to_see_whether_the_car_leaves(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now;
    uint8_t calm, i;

    fresh(&c, &st, &now);
    idle_for(&c, &st, &now, 60000u, 800u, 5u, 4u);
    calm = compute_idle_health(&c);
    idle_for(&c, &st, &now, 300u, 800u - IDLE_DROP_RPM - 5u, 0u, 4u);
    idle_for(&c, &st, &now, IDLE_DROP_MS - 500u, 800u, 9u, 4u);
    TT_EQ(compute_idle_health(&c), calm);
    st.speed_mmh = 3000u;
    compute_on_engine(&c, &st, now);
    TT_NEAR(idle_rough(&c), IDLE_ROUGH_100, 2u);   /* all of it thrown away */

    fresh(&c, &st, &now);
    idle_for(&c, &st, &now, 60000u, 800u, 5u, 4u);
    idle_for(&c, &st, &now, 300u, 800u - IDLE_DROP_RPM - 5u, 0u, 4u);
    idle_for(&c, &st, &now, IDLE_DROP_MS + IDLE_TICK_MS, 800u, 9u, 4u);
    TT_TRUE(compute_idle_health(&c) > calm + 20u);  /* it stood on: counted */

    fresh(&c, &st, &now);
    idle_for(&c, &st, &now, 60000u, 800u, 5u, 4u);
    for (i = 0; i < 40u; i++) {
        idle_for(&c, &st, &now, 700u, 800u, 9u, 4u);
        idle_for(&c, &st, &now, 300u, 800u - IDLE_DROP_RPM - 40u, 0u, 4u);
    }
    TT_TRUE(compute_idle_health(&c) > calm + 50u);
}

/* DrvHealth, 0x609: the figure shown, once a tick of warm settled idle, so
 * what the display never showed is not in it; IdleMin counts all of it. */
static void test_the_drives_mean_is_of_the_figure_shown(void)
{
    compute_t c;
    decode_state_t st;
    hist_record_t h;
    uint32_t now;
    uint8_t calm;

    fresh(&c, &st, &now);
    st.oil_c100 = HIST_WARM_OIL_C100 - 1;           /* cold: nothing */
    idle_for(&c, &st, &now, 60000u, 800u, 5u, 4u);
    compute_hist(&c, &h);
    TT_EQ(h.health, HEALTH_UNKNOWN);
    TT_EQ(h.idle_s, 0u);

    st.oil_c100 = HIST_WARM_OIL_C100;
    idle_for(&c, &st, &now, 60000u, 800u, 5u, 4u);
    calm = compute_idle_health(&c);
    idle_for(&c, &st, &now, 1500u, 760u, 60u, 4u);
    st.speed_mmh = 3000u;
    compute_on_engine(&c, &st, now);
    compute_hist(&c, &h);
    TT_NEAR(h.health, calm, 1u);
    TT_EQ(h.idle_s, 61u);
    TT_EQ(c.health.hist_health_n, 30u);
}

/* The grade belongs to one start. A drive between two idles is part of it; an
 * engine start is the end of it. */
static void test_a_new_start_clears_the_grade(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now;

    fresh(&c, &st, &now);
    idle_for(&c, &st, &now, 60000u, 800u, 8u, 3u);
    TT_TRUE(compute_idle_health(&c) != HEALTH_UNKNOWN);

    engine_off(&c, &st, &now);
    st.rpm_q4 = 250u * 4u;                          /* cranking again */
    compute_on_engine(&c, &st, now);
    TT_EQ(c.health.rough_n, 0u);
    TT_EQ(compute_idle_health(&c), HEALTH_UNKNOWN);
}

/* --- the ECU's own frames, 0x6B4 to 0x6B6 (version 3.0's figures; these
 * frames after 7.0) ---------------------------------------------------------
 *
 * The twin is tools/test_idledips.py, TheEcusFrames: the same frames, the
 * same numbers. replay.py --host-build holds the two to the bit over every
 * timestamped fixture; these hold the rules config.h names, one by one. */

/* One frame through decode_frame(), as main.c hands it on. */
static void tel_in(compute_t *c, decode_state_t *st, uint32_t now,
                   uint16_t id, const uint8_t *f)
{
    TT_TRUE(decode_frame(st, id, f, 8u));
    compute_on_tel(c, st, id, now);
}

/* One pass of the ECU: 0x6B4, a cylinder's 0x6B5, and every other pass a
 * page of 0x6B6 -- page 0 and page 1 in turn, which is page 1 oftener than
 * the car has it. */
static void ecu_pass(compute_t *c, decode_state_t *st, uint32_t now,
                     uint8_t *n, const ecu_state_t *e)
{
    uint8_t f[8];

    ecu_fast(e, *n, f);
    tel_in(c, st, now, CAN_ID_TEL_FAST, f);
    ecu_cyl(e, *n, f);
    tel_in(c, st, now, CAN_ID_TEL_CYL, f);
    if ((*n & 1u) != 0u) {
        ecu_rest(e, *n, (*n & 3u) == 1u ? 0u : 1u, f);
        tel_in(c, st, now, CAN_ID_TEL_REST, f);
    }
    *n = (uint8_t)((*n + 1u) & 0x0Fu);
}

/* One second of a hundred passes at an idle: roughness words r and
 * misfire counters m and retards k of cylinders 1-4, whether the detection
 * counts and band 1 is learnt, the cap on the load. Then the second closed. */
typedef struct {
    int16_t  r[4];
    uint8_t  status;
    uint8_t  m[4];
    uint8_t  k[4];
    uint16_t cap;
} tel_sec_t;

#define TEL_OK       0x01u                      /* counting, band 1 learnt */
#define TEL_NOCOUNT  0x03u                      /* band 1, not counting    */

static void tel_second_of(compute_t *c, decode_state_t *st, uint32_t *now,
                          uint8_t *n, const tel_sec_t *s)
{
    ecu_state_t e;
    unsigned i;

    memset(&e, 0, sizeof e);
    memcpy(e.rough, s->r, sizeof e.rough);
    memcpy(e.misf, s->m, sizeof e.misf);
    memcpy(e.retard, s->k, sizeof e.retard);
    e.band1 = (s->status & 1u) != 0u;
    e.nocount = (s->status & 2u) != 0u;
    e.lambda = 0x8000u;
    e.load = 3000u;                             /* A6 30 */
    e.cap = s->cap;
    e.front = 90u;
    e.rear = 120u;
    e.altitude = 120u;
    e.adapt1 = 0xFAu;
    e.adapt2 = 135u;
    for (i = 0; i < 100u; i++) {
        ecu_pass(c, st, *now, n, &e);
        *now += 10u;
    }
    compute_tel_second(c, st);
}

/* A warm standing idle at 800 rpm, the pedal at rest. */
static void tel_idle_state(decode_state_t *st, bool warm)
{
    st->rpm_q4 = 800u * 4u;
    st->throttle = THROTTLE_REST;
    st->speed_mmh = 5u;
    st->oil_c100 = warm ? 9000 : 4000;
}

static void test_the_ecu_frame_is_not_known_before_it_comes(void)
{
    compute_t c;
    hist_record_t h;

    compute_init(&c);
    TT_FALSE(compute_tel_live(&c, 0u));
    TT_EQ(compute_tel_rough(&c, 1u), TEL_S16_UNKNOWN);
    TT_EQ(compute_tel_misf(&c, 3u), HEALTH_UNKNOWN);
    TT_EQ(compute_tel_drv_misf(&c, 2u), HEALTH_UNKNOWN);
    TT_EQ(c.tel.khave, 0u);
    TT_EQ(c.tel.pull_ret, HEALTH_UNKNOWN);
    TT_EQ(c.tel.lambda, TEL_S16_UNKNOWN);
    compute_hist(&c, &h);
    TT_EQ(h.misf, HEALTH_UNKNOWN);
    TT_EQ(h.weak_cyl, HEALTH_UNKNOWN);
    TT_EQ(h.misf_all, HEALTH_UNKNOWN);
}

/* Each cylinder's roughness is the second's mean, in hundredths of the
 * word / 256, by the cylinder the layout names -- not by position. */
static void test_the_roughness_is_the_seconds_mean_by_cylinder(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    uint8_t b0 = 0u;
    tel_sec_t s = { { 256, 512, -384, 1000 }, TEL_OK, { 0 }, { 0 }, 14894u };

    compute_init(&c);
    decode_init(&st);
    tel_idle_state(&st, true);
    tel_second_of(&c, &st, &now, &b0, &s);
    TT_EQ(compute_tel_rough(&c, 1u), 100);           /* 1.00 */
    TT_EQ(compute_tel_rough(&c, 2u), 200);
    TT_EQ(compute_tel_rough(&c, 3u), -150);          /* -1.50 */
    TT_EQ(compute_tel_rough(&c, 4u), 391);           /* 3.906 rounded */
    TT_TRUE(compute_tel_live(&c, now));
    TT_FALSE(compute_tel_live(&c, now + TEL_TIMEOUT_MS + 50u));
    TT_EQ(c.tel.lost, 0u);
    /* Load in VCDS's per cent: 3000 over aqyecu's 94's cap, 14894, is
     * 20.14 %, 20 -- beside VCDS's 20 % at A6 29 on that warm stop. */
    TT_EQ(c.tel.load, 20u);

    /* No cap -- the engine stopped: not known.
     * At or over the cap: 100, never more. */
    s.cap = 0u;
    tel_second_of(&c, &st, &now, &b0, &s);
    TT_EQ(c.tel.load, HEALTH_UNKNOWN);
    s.cap = 2999u;
    tel_second_of(&c, &st, &now, &b0, &s);
    TT_EQ(c.tel.load, 100u);
    s.cap = 14894u;

    /* A second with no frame at all: its own mean not known, not the last;
     * 0x605 shows the window's until TEL_SHOW_S seconds have none. */
    {
        uint8_t k;

        for (k = 0u; k < (uint8_t)TEL_SHOW_S; k++) {
            TT_EQ(compute_tel_rough(&c, 1u), 100);
            compute_tel_second(&c, &st);
            TT_EQ(c.tel.rough[0], TEL_S16_UNKNOWN);
        }
    }
    TT_EQ(compute_tel_rough(&c, 1u), TEL_S16_UNKNOWN);
    TT_EQ(compute_tel_rough(&c, 4u), TEL_S16_UNKNOWN);
}

/* 0x605 (version 5.1) is the mean of every word of the last TEL_SHOW_S
 * seconds: three seconds of one cylinder raised show at three fifths of
 * the rise, and are gone TEL_SHOW_S seconds after they ended. The drive's
 * weakest takes each second's own mean. */
static void test_the_shown_roughness_is_the_last_five_seconds(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    uint8_t b0 = 0u, k;
    tel_sec_t calm = { { 256, 256, 256, 256 }, TEL_OK, { 0 }, { 0 }, 0u };
    tel_sec_t weak = { { 256, 256, 768, 256 }, TEL_OK, { 0 }, { 0 }, 0u };

    compute_init(&c);
    decode_init(&st);
    tel_idle_state(&st, true);
    for (k = 0u; k < 20u; k++) {
        tel_second_of(&c, &st, &now, &b0, &calm);
    }
    TT_EQ(compute_tel_rough(&c, 3u), 100);
    TT_EQ(c.tel.dw_sum[2], 20L * 100L);
    for (k = 1u; k <= 3u; k++) {
        tel_second_of(&c, &st, &now, &b0, &weak);
        TT_EQ(c.tel.rough[2], 300);                     /* the second's own */
        TT_EQ(compute_tel_rough(&c, 3u), (int16_t)(100 + 200 * k / TEL_SHOW_S));
        TT_EQ(compute_tel_rough(&c, 1u), 100);
    }
    TT_EQ(compute_tel_rough(&c, 3u), 220);              /* 1.00 + 3/5 of 2.00 */
    TT_EQ(c.tel.dw_sum[2], 20L * 100L + 3L * 300L);    /* the seconds' means */
    for (k = 1u; k < (uint8_t)TEL_SHOW_S; k++) {
        tel_second_of(&c, &st, &now, &b0, &calm);
        TT_TRUE(compute_tel_rough(&c, 3u) > 100);
    }
    tel_second_of(&c, &st, &now, &b0, &calm);
    TT_EQ(compute_tel_rough(&c, 3u), 100);
}

/* A step of the counter other than one is a frame this receiver lost. */
static void test_a_lost_frame_is_counted(void)
{
    compute_t c;
    decode_state_t st;
    ecu_state_t e;
    uint32_t now = 1000u;
    uint8_t n = 14u;
    unsigned i;

    compute_init(&c);
    decode_init(&st);
    memset(&e, 0, sizeof e);
    for (i = 0; i < 40u; i++) {                       /* wraps: fine */
        ecu_pass(&c, &st, now, &n, &e);
    }
    TT_EQ(c.tel.lost, 0u);
    n = (uint8_t)((n + 1u) & 0x0Fu);                  /* one missed */
    ecu_pass(&c, &st, now, &n, &e);
    TT_EQ(c.tel.lost, 1u);
}

/* A rise is new - old; a fall is the ECU's clear and the rise is new; only
 * a counting second's rises count, and a second that does not count leaves
 * the live figures where they are (10.0; "not known" until then). */
static void test_misfires_count_only_while_the_ecu_counts(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    uint8_t b0 = 0u;
    tel_sec_t s = { { 256, 256, 256, 256 }, TEL_OK, { 10, 0, 200, 0 }, { 0 }, 0u };

    compute_init(&c);
    decode_init(&st);
    tel_idle_state(&st, true);
    tel_second_of(&c, &st, &now, &b0, &s);           /* the reference */
    TT_EQ(compute_tel_misf(&c, 1u), 0u);
    TT_EQ(compute_tel_drv_misf(&c, 1u), 0u);

    s.m[0] = 12u;                                     /* +2 */
    s.m[2] = 3u;                                      /* a clear: +3 */
    tel_second_of(&c, &st, &now, &b0, &s);
    TT_EQ(compute_tel_misf(&c, 1u), 2u);
    TT_EQ(compute_tel_misf(&c, 3u), 3u);
    TT_EQ(compute_tel_drv_misf(&c, 3u), 3u);

    /* Detection off: the rises are left out, and the live figures say so. */
    s.status = TEL_NOCOUNT;
    s.m[0] = 20u;
    tel_second_of(&c, &st, &now, &b0, &s);
    TT_EQ(compute_tel_misf(&c, 1u), 2u);
    TT_EQ(compute_tel_drv_misf(&c, 1u), 2u);
    TT_EQ(c.tel.sec_flags, HEALTH_FLAG_BAND1);

    /* Counting, band 1 unlearnt: counted in name only, left out too. */
    s.status = 0u;
    s.m[0] = 25u;
    tel_second_of(&c, &st, &now, &b0, &s);
    TT_EQ(compute_tel_misf(&c, 1u), 2u);
    TT_EQ(c.tel.sec_flags, HEALTH_FLAG_COUNTING);

    s.status = TEL_OK;
    tel_second_of(&c, &st, &now, &b0, &s);
    TT_EQ(compute_tel_misf(&c, 1u), 2u);
    TT_EQ(compute_tel_drv_misf(&c, 1u), 2u);
    TT_EQ(c.tel.sec_flags, HEALTH_FLAG_BAND1 | HEALTH_FLAG_COUNTING |
                           HEALTH_FLAG_MISF_VALID);

    /* From a power-up with nothing counted yet: not known. */
    compute_init(&c);
    s.status = TEL_NOCOUNT;
    tel_second_of(&c, &st, &now, &b0, &s);
    TT_EQ(compute_tel_misf(&c, 1u), HEALTH_UNKNOWN);
}

/* The window is the last TEL_WINDOW_S counting seconds, driving too (10.0;
 * of idle alone until then) -- while DrvMisfIdle stays the warm idle's. */
static void test_the_misfire_window_runs_on_the_road_too(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    uint8_t b0 = 0u;
    unsigned i;
    tel_sec_t s = { { 256, 256, 256, 256 }, TEL_OK, { 0 }, { 0 }, 0u };

    compute_init(&c);
    decode_init(&st);
    tel_idle_state(&st, true);
    tel_second_of(&c, &st, &now, &b0, &s);
    s.m[3] = 1u;
    tel_second_of(&c, &st, &now, &b0, &s);           /* one on cylinder 4 */
    TT_EQ(compute_tel_misf(&c, 4u), 1u);

    st.throttle = 60u;                                /* driving */
    s.m[3] = 4u;
    tel_second_of(&c, &st, &now, &b0, &s);
    TT_EQ(compute_tel_misf(&c, 4u), 4u);
    TT_EQ(compute_tel_drv_misf(&c, 4u), 4u);
    TT_EQ(c.tel.warm_misf, 1u);                      /* the idle's one alone */
    TT_EQ(c.tel.warm_cnt_s, 2u);

    tel_idle_state(&st, true);
    for (i = 0; i < TEL_WINDOW_S; i++) {
        tel_second_of(&c, &st, &now, &b0, &s);
    }
    TT_EQ(compute_tel_misf(&c, 4u), 0u);             /* the minute forgot them */
    TT_EQ(compute_tel_drv_misf(&c, 4u), 4u);
}

/* The drive's weakest: the highest mean over its warm idle, known from
 * TEL_WEAK_MIN_S seconds; WeakBy its mean less the four's in 0.02. */
static void test_the_weakest_cylinder_over_the_idle(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    uint8_t b0 = 0u;
    unsigned i;
    hist_record_t h;
    /* 1.00, 1.00, 3.00, 1.00: the mean 1.50, 3 by 1.50 = 75 steps */
    tel_sec_t s = { { 256, 256, 768, 256 }, TEL_OK, { 0 }, { 0 }, 0u };

    compute_init(&c);
    decode_init(&st);
    tel_idle_state(&st, false);                       /* cold: none of it */
    s.r[1] = 2560;
    tel_second_of(&c, &st, &now, &b0, &s);
    s.r[1] = 256;
    tel_idle_state(&st, true);
    for (i = 0; i + 1u < TEL_WEAK_MIN_S; i++) {
        tel_second_of(&c, &st, &now, &b0, &s);
    }
    compute_hist(&c, &h);
    TT_EQ(h.weak_cyl, HEALTH_UNKNOWN);
    tel_second_of(&c, &st, &now, &b0, &s);
    compute_hist(&c, &h);
    TT_EQ(h.weak_cyl, 3u);
    TT_EQ(h.weak_by, 75u);

    /* Not at an idle: it holds still. */
    st.rpm_q4 = 2000u * 4u;
    s.r[0] = 2560;
    tel_second_of(&c, &st, &now, &b0, &s);
    compute_hist(&c, &h);
    TT_EQ(h.weak_cyl, 3u);
    TT_EQ(h.weak_by, 75u);
}

/* 40 ms: four frames of 0x280 and four passes of the ECU, so each
 * cylinder's retard once and one page 0, with the load A6 as given
 * (tel_second_of's is 30, under the knock control's gate). */
static void tel_knock_round(compute_t *c, decode_state_t *st, uint32_t *now,
                            uint8_t *n, uint8_t load, const uint8_t *k)
{
    ecu_state_t e;
    unsigned i;

    memset(&e, 0, sizeof e);
    memcpy(e.retard, k, sizeof e.retard);
    e.band1 = true;
    e.load = (uint16_t)(load * 100u);
    for (i = 0; i < 4u; i++) {
        compute_on_engine(c, st, *now);
        ecu_pass(c, st, *now, n, &e);
        *now += 10u;
    }
}

/* A second and a round of them. */
static void tel_knock_second(compute_t *c, decode_state_t *st, uint32_t *now,
                             uint8_t *b0, uint8_t load, const uint8_t *k)
{
    unsigned n;

    for (n = 0; n < 26u; n++) {
        tel_knock_round(c, st, now, b0, load, k);
    }
}

/* PullRetard and DrvRetard only in a pull, read from KNOCK_HOLD_FRAMES of
 * full throttle. */
static void test_the_pulls_retard(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    uint8_t b0 = 0u;
    unsigned i;
    uint8_t k[4] = { 0u, 0u, 0u, 0u };

    compute_init(&c);
    decode_init(&st);
    tel_idle_state(&st, true);
    tel_knock_second(&c, &st, &now, &b0, 90u, k);
    TT_EQ(c.tel.pull_ret, HEALTH_UNKNOWN);
    k[1] = 4u;                                        /* cylinder 2, part load */
    tel_knock_second(&c, &st, &now, &b0, 90u, k);
    TT_EQ(c.tel.drv_ret, HEALTH_UNKNOWN);             /* not in a pull */

    /* A pull: the pedal floored for KNOCK_HOLD_FRAMES frames of 0x280. */
    st.throttle = 218u;
    for (i = 0; i < KNOCK_HOLD_FRAMES; i++) {
        compute_on_engine(&c, &st, now);
    }
    TT_TRUE(c.tel.pull_now);
    TT_EQ(c.tel.pull_ret, 0u);
    k[1] = 2u;                                        /* decaying */
    tel_knock_second(&c, &st, &now, &b0, 90u, k);
    TT_EQ(c.tel.pull_ret, 2u);
    TT_EQ(c.tel.pull_cyl, 2u);
    k[2] = 6u;                                        /* cylinder 3, 4.5 degCA */
    tel_knock_second(&c, &st, &now, &b0, 90u, k);
    TT_EQ(c.tel.pull_ret, 6u);
    TT_EQ(c.tel.pull_cyl, 3u);
    TT_EQ(c.tel.drv_ret, 6u);
    TT_EQ(c.tel.drv_cyl, 3u);
    k[2] = 12u;
    tel_knock_second(&c, &st, &now, &b0, 90u, k);

    st.throttle = THROTTLE_REST;                      /* the lift */
    compute_on_engine(&c, &st, now);
    TT_FALSE(c.tel.pull_now);
    TT_EQ(c.tel.pull_ret, 12u);                       /* the last pull's */
}

/* A round of 0x6B6's page 11, the four slots in the firing order as release
 * 19 sends them: by cylinder the knocks by the reference and by the level,
 * the byte the camshaft's edge shares, and noughts behind. */
static void knock_round(compute_t *c, decode_state_t *st, uint32_t *now,
                        const uint8_t *ref, const uint8_t *level)
{
    static const uint8_t cyl[4] = { 0u, 2u, 3u, 1u };
    uint8_t s;

    for (s = 0u; s < 4u; s++) {
        uint8_t p[8] = { TEL_PAGE_KNOCK, 0u, 0u, 0u, 9u, 7u, 0u, 0u };

        p[1] = (uint8_t)(s | 0x5Cu);
        p[2] = ref[cyl[s]];
        p[3] = level[cyl[s]];
        *now += 480u;
        tel_in(c, st, *now, CAN_ID_TEL_REST, p);
    }
}

static void pedal_for(compute_t *c, decode_state_t *st, uint32_t now,
                      uint8_t pedal)
{
    unsigned i;

    st->throttle = pedal;
    for (i = 0; i < KNOCK_HOLD_FRAMES; i++) {
        compute_on_engine(c, st, now);
    }
}

/* Knock1 to Knock4 and Knocks (10.0; config.h, "the knock frame"): the
 * ECU's counts, their first reading the reference, in the pulls alone, the
 * page behind a pull still its own. */
static void test_the_knocks_are_the_ecus_own_count(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    uint8_t r[4] = { 5u, 200u, 0u, 255u }, l[4] = { 0u, 100u, 0u, 3u };

    compute_init(&c);
    decode_init(&st);
    tel_idle_state(&st, true);
    knock_round(&c, &st, &now, r, l);                 /* what stood before */
    TT_EQ(c.tel.khave, 0x0Fu);
    TT_EQ(c.tel.knocks, 0u);
    r[1] = (uint8_t)(r[1] + 9u);                      /* 2 at pulling away */
    knock_round(&c, &st, &now, r, l);
    TT_EQ(c.tel.kn[1], 0u);
    TT_EQ(c.tel.knocks, 0u);

    pedal_for(&c, &st, now, 218u);
    TT_TRUE(c.tel.pull_now);
    r[1] = (uint8_t)(r[1] + 2u);
    l[1] = (uint8_t)(l[1] + 1u);
    r[2] = 1u;
    knock_round(&c, &st, &now, r, l);
    TT_EQ(c.tel.kn[0], 0u);
    TT_EQ(c.tel.kn[1], 3u);
    TT_EQ(c.tel.kn[2], 1u);
    TT_EQ(c.tel.kn[3], 0u);
    TT_EQ(c.tel.knocks, 4u);

    pedal_for(&c, &st, now, THROTTLE_REST);           /* the lift */
    r[3] = (uint8_t)(r[3] + 1u);                      /* over 255: its last */
    knock_round(&c, &st, &now, r, l);
    TT_EQ(c.tel.kn[3], 1u);
    TT_EQ(c.tel.knocks, 5u);
    TT_EQ(c.tel.kopen, 0u);
    r[1] = (uint8_t)(r[1] + 5u);                      /* and no more */
    knock_round(&c, &st, &now, r, l);
    TT_EQ(c.tel.kn[1], 3u);
    TT_EQ(c.tel.knocks, 5u);

    pedal_for(&c, &st, now, 218u);                    /* the next one */
    TT_EQ(c.tel.kn[1], 0u);
    TT_EQ(c.tel.knocks, 5u);
    r[0]++;
    knock_round(&c, &st, &now, r, l);
    TT_EQ(c.tel.kn[0], 1u);
    TT_EQ(c.tel.kn[1], 0u);
    TT_EQ(c.tel.knocks, 6u);
}

/* The two counts turn over at 256, each by itself, and a figure stops at
 * KNOCK_COUNT_MAX, short of "not known". A count first heard in a pull is
 * the reference all the same. */
static void test_the_knocks_saturate_and_turn_over(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    uint8_t r[4] = { 250u, 0u, 0u, 0u }, l[4] = { 250u, 0u, 0u, 0u };
    unsigned i;

    compute_init(&c);
    decode_init(&st);
    tel_idle_state(&st, true);
    pedal_for(&c, &st, now, 218u);
    knock_round(&c, &st, &now, r, l);
    TT_EQ(c.tel.knocks, 0u);
    for (i = 0; i < 40u; i++) {
        r[0] = (uint8_t)(r[0] + 3u);
        l[0] = (uint8_t)(l[0] + 4u);
        r[1] = (uint8_t)(r[1] + 1u);
        knock_round(&c, &st, &now, r, l);
        TT_EQ(c.tel.kn[0], (7u * (i + 1u) > 254u) ? 254u : 7u * (i + 1u));
        TT_EQ(c.tel.kn[1], i + 1u);
        TT_EQ(c.tel.knocks, (8u * (i + 1u) > 254u) ? 254u : 8u * (i + 1u));
    }
    TT_EQ(KNOCK_COUNT_MAX, HEALTH_SAT);
}

/* The lambda controller: the mean of the tenth, held over one with none;
 * the probes, 032 and the altitude as last received. */
static void test_lambda_is_the_tenths_mean(void)
{
    compute_t c;
    decode_state_t st;
    ecu_state_t e;
    uint8_t n = 0u;

    compute_init(&c);
    decode_init(&st);
    memset(&e, 0, sizeof e);
    e.rear = 91u;
    e.altitude = 128u;
    e.adapt1 = 0xFAu;                                 /* -6 */
    e.adapt2 = 135u;
    e.lambda = 0x8100u; e.front = 90u;                /* +256 */
    ecu_pass(&c, &st, 0u, &n, &e);
    e.lambda = 0x7F00u; e.front = 91u;                /* -256 */
    ecu_pass(&c, &st, 10u, &n, &e);
    e.lambda = 0x8003u; e.front = 92u;                /* +3 */
    ecu_pass(&c, &st, 20u, &n, &e);
    compute_tel_lambda(&c);
    TT_EQ(c.tel.lambda, 1);
    TT_EQ(c.tel.front, 92u);
    TT_EQ(c.tel.rear, 91u);
    TT_EQ(c.tel.altitude, HEALTH_UNKNOWN);            /* page 1 not yet in */
    compute_tel_lambda(&c);
    TT_EQ(c.tel.lambda, 1);
    e.lambda = 0u;                                    /* -32768 */
    ecu_pass(&c, &st, 30u, &n, &e);
    compute_tel_lambda(&c);
    TT_EQ(c.tel.lambda, TEL_S16_MIN);                 /* never "not known" */
    TT_EQ(c.tel.altitude, 128u);
    TT_EQ(c.tel.adapt1, 0x7Au);                       /* -6 + 128 */
    TT_EQ(c.tel.adapt2, 135u);
}

/* --- the idle's air, a digit of Learn (config.h, AIR_*) --------------------- */

#define AIR_WARM_RAW    178u            /* 0x288 b1: 85.5 C, AIR_WARM_C100  */
#define AIR_FIRST       (AIR_WAIT + 1u) /* an idle's first page read        */
#define AIR_C5_OFF      0x26u           /* the ECU's inputs, the A/C off    */
#define AIR_C5_AC       0x67u           /* and asked for                    */

typedef struct {
    compute_t      c;
    decode_state_t st;
    uint32_t       now;
    uint16_t       rpm_q4;              /* 0x280                            */
    uint8_t        pedal;
    uint16_t       speed;               /* 0x1A0's word, 0.005 km/h         */
    uint8_t        clt;                 /* 0x288 b1                         */
    uint8_t        c5;                  /* page 2 b5                        */
} air_t;

static void air_init(air_t *a)
{
    compute_init(&a->c);
    decode_init(&a->st);
    a->now = 1000u;
    a->rpm_q4 = 3200u;
    a->pedal = THROTTLE_REST;
    a->speed = 1u;                      /* a standing car sends raw 1       */
    a->clt = AIR_WARM_RAW;
    a->c5 = AIR_C5_OFF;
}

/* `n' page 2s of 0x6B6 a period apart, the regulator `reg' and the learnt
 * word `word' counts off nought, each after the car's own frames: through
 * decode_frame() and compute_on_engine(), as main.c runs them. */
static void air_pages(air_t *a, unsigned n, int16_t reg, int16_t word)
{
    uint8_t e[8] = {0}, v[8] = {0}, t[8] = {0}, p[8] = {0};

    e[2] = (uint8_t)a->rpm_q4;
    e[3] = (uint8_t)(a->rpm_q4 >> 8);
    e[5] = a->pedal;
    v[1] = 0x40u;
    v[2] = (uint8_t)a->speed;
    v[3] = (uint8_t)(a->speed >> 8);
    t[1] = a->clt;
    p[0] = TEL_PAGE_IDLE;
    ecu_w16(p + 1, (uint16_t)(AIR_ZERO + (uint16_t)reg));
    ecu_w16(p + 3, (uint16_t)(AIR_ZERO + (uint16_t)word));
    p[5] = a->c5;
    while (n-- > 0u) {
        a->now += 480u;
        TT_TRUE(decode_frame(&a->st, CAN_ID_SPEED, v, 8u));
        TT_TRUE(decode_frame(&a->st, CAN_ID_COOLANT, t, 8u));
        TT_TRUE(decode_frame(&a->st, CAN_ID_ENGINE, e, 8u));
        compute_on_engine(&a->c, &a->st, a->now);
        tel_in(&a->c, &a->st, a->now, CAN_ID_TEL_REST, p);
    }
}

/* Learnt from the power-up on, and through everything that is no warm
 * standing idle with the A/C off -- whatever the page carries there. */
static void test_the_idles_air_is_learnt_until_an_idle_says_not(void)
{
    air_t a;

    air_init(&a);
    TT_FALSE(a.c.tel.air_short);
    a.rpm_q4 = 0u;                              /* the engine stopped   */
    air_pages(&a, 300u, -3000, 0);
    a.rpm_q4 = 3200u;
    a.speed = 400u;                             /* 2 km/h               */
    air_pages(&a, 300u, -3000, 0);
    a.speed = 1u;
    a.pedal = (uint8_t)(THROTTLE_REST + 1u);    /* the pedal held       */
    air_pages(&a, 300u, -3000, 0);
    a.pedal = THROTTLE_REST;
    a.c5 = AIR_C5_AC;                           /* the A/C asked for    */
    air_pages(&a, 300u, -3000, 0);
    a.c5 = AIR_C5_OFF;
    a.clt = (uint8_t)(AIR_WARM_RAW - 1u);       /* 84.75 C              */
    air_pages(&a, 300u, -3000, -512);
    TT_FALSE(a.c.tel.air_short);
    a.clt = AIR_WARM_RAW;                       /* the idle 300 old     */
    air_pages(&a, AIR_OUT_PAGES - 1u, -3000, -512);
    TT_FALSE(a.c.tel.air_short);
    air_pages(&a, 1u, -3000, -512);
    TT_TRUE(a.c.tel.air_short);
}

/* The learnt word at its reset value: not learnt at the idle's second page,
 * cold or warm -- and not at its first, which may be another word's. */
static void test_a_word_never_learnt_is_not_learnt_at_once(void)
{
    air_t a;
    unsigned i;

    air_init(&a);
    a.clt = 60u;
    for (i = 0; i < 50u; i++) {                 /* an idle of one page  */
        air_pages(&a, 1u, 0, 0);
        a.c5 = AIR_C5_AC;
        air_pages(&a, 1u, 0, 0);
        a.c5 = AIR_C5_OFF;
    }
    TT_FALSE(a.c.tel.air_short);
    air_pages(&a, 1u, 0, 0);
    TT_FALSE(a.c.tel.air_short);
    air_pages(&a, 1u, 0, 0);
    TT_TRUE(a.c.tel.air_short);
    air_pages(&a, 600u, 0, 0);                  /* at nought, but cold  */
    TT_TRUE(a.c.tel.air_short);
}

/* The word a write of release 18 or later leaves, 0x7800 (10.0): not learnt
 * from the idle's second page like the reset value's -- and, right as it may
 * stand, learnt once a warm idle has borne it out, the word never moved. From
 * then on this key's idles take it for what it is. */
static void test_a_word_of_a_writes_own_is_borne_out_by_an_idle(void)
{
    static const int16_t k_word[] = { 0, (int16_t)(AIR_OWN - AIR_ZERO) };
    air_t a;
    unsigned i;

    for (i = 0; i < 2u; i++) {
        air_init(&a);
        air_pages(&a, 1u, 0, k_word[i]);
        TT_FALSE(a.c.tel.air_short);
        air_pages(&a, 1u, 0, k_word[i]);
        TT_TRUE(a.c.tel.air_short);
        air_pages(&a, AIR_FIRST + AIR_IN_PAGES - 4u, 0, k_word[i]);
        TT_TRUE(a.c.tel.air_short);
        air_pages(&a, 1u, 0, k_word[i]);
        TT_FALSE(a.c.tel.air_short);

        a.speed = 6000u;                        /* a drive, the next stop */
        air_pages(&a, 5u, 0, k_word[i]);
        a.speed = 1u;
        air_pages(&a, 5u, 0, k_word[i]);
        TT_FALSE(a.c.tel.air_short);
        /* ... which can still find it wrong */
        air_pages(&a, AIR_WAIT + AIR_OUT_PAGES, -3000, k_word[i]);
        TT_TRUE(a.c.tel.air_short);
    }
    /* A count beside it is a word the ECU learnt. */
    air_init(&a);
    air_pages(&a, 5u, 0, (int16_t)(AIR_OWN - AIR_ZERO + 1));
    TT_FALSE(a.c.tel.air_short);
}

/* Learnt: AIR_IN_PAGES pages in a row within AIR_IN of nought, the idle's
 * first AIR_WAIT pages left out, the engine warm. */
static void test_the_air_is_learnt_after_ten_seconds_at_nought(void)
{
    static const int16_t k_in[] = { 0, (int16_t)AIR_IN, -(int16_t)AIR_IN };
    static const int16_t k_out[] = { (int16_t)AIR_IN + 1, -(int16_t)AIR_IN - 1,
                                     3000, -3000, 32767, -32768 };
    air_t a;
    unsigned i;

    for (i = 0; i < sizeof k_in / sizeof k_in[0]; i++) {
        air_init(&a);
        a.c.tel.air_short = true;
        air_pages(&a, AIR_FIRST + AIR_IN_PAGES - 2u, k_in[i], -1024);
        TT_TRUE(a.c.tel.air_short);
        air_pages(&a, 1u, k_in[i], -1024);
        TT_FALSE(a.c.tel.air_short);
    }
    for (i = 0; i < sizeof k_out / sizeof k_out[0]; i++) {
        air_init(&a);
        a.c.tel.air_short = true;
        air_pages(&a, 600u, k_out[i], -1024);
        TT_TRUE(a.c.tel.air_short);
    }
    /* One page outside starts the ten seconds anew; so does a cold one, and
     * the idle left for one page starts its twenty. */
    air_init(&a);
    a.c.tel.air_short = true;
    air_pages(&a, AIR_FIRST + AIR_IN_PAGES - 2u, 100, -1024);
    air_pages(&a, 1u, 371, -1024);
    air_pages(&a, AIR_IN_PAGES - 1u, 100, -1024);
    TT_TRUE(a.c.tel.air_short);
    a.clt = (uint8_t)(AIR_WARM_RAW - 1u);
    air_pages(&a, 1u, 100, -1024);
    a.clt = AIR_WARM_RAW;
    air_pages(&a, AIR_IN_PAGES - 1u, 100, -1024);
    TT_TRUE(a.c.tel.air_short);
    a.pedal = 60u;
    air_pages(&a, 1u, 100, -1024);
    a.pedal = THROTTLE_REST;
    air_pages(&a, AIR_FIRST + AIR_IN_PAGES - 2u, 100, -1024);
    TT_TRUE(a.c.tel.air_short);
    air_pages(&a, 1u, 100, -1024);
    TT_FALSE(a.c.tel.air_short);
}

/* Not learnt again: AIR_OUT_PAGES pages in a row more than AIR_OUT under
 * nought -- never over it, where a load takes the regulator. */
static void test_the_air_is_not_learnt_after_a_minute_far_under(void)
{
    air_t a;

    air_init(&a);
    air_pages(&a, AIR_FIRST + AIR_OUT_PAGES - 2u, -(int16_t)AIR_OUT - 1, -1024);
    TT_FALSE(a.c.tel.air_short);
    air_pages(&a, 1u, -(int16_t)AIR_OUT - 1, -1024);
    TT_TRUE(a.c.tel.air_short);

    air_init(&a);
    air_pages(&a, 1000u, -(int16_t)AIR_OUT, -1024);     /* at it: no    */
    air_pages(&a, 1000u, 6000, -1024);                  /* a load       */
    air_pages(&a, 1000u, 32767, -1024);
    TT_FALSE(a.c.tel.air_short);
    /* A page back inside starts the minute anew. */
    air_pages(&a, AIR_OUT_PAGES - 1u, -2000, -1024);
    air_pages(&a, 1u, -900, -1024);
    air_pages(&a, AIR_OUT_PAGES - 1u, -2000, -1024);
    TT_FALSE(a.c.tel.air_short);
    air_pages(&a, 1u, -2000, -1024);
    TT_TRUE(a.c.tel.air_short);
    /* And it does not flicker: the same regulator, not learnt for good. */
    air_pages(&a, 1000u, -2000, -1024);
    TT_TRUE(a.c.tel.air_short);
}

/* After a write of the ECU, as its captures have it: the word a step of 512
 * a warm stop, the regulator what is left of 2,400. Not learnt from the
 * first stop's second page, learnt in the stop that leaves it under AIR_IN. */
static void test_the_air_after_a_write_stop_by_stop(void)
{
    air_t a;
    int16_t word = 0;
    unsigned stop;

    air_init(&a);
    for (stop = 0; stop < 6u; stop++) {
        a.speed = 1u;
        air_pages(&a, 2u, (int16_t)(-2400 - word), word);
        TT_EQ(a.c.tel.air_short, stop <= 4u);
        air_pages(&a, 150u, (int16_t)(-2400 - word), word);     /* 72 s */
        TT_EQ(a.c.tel.air_short, stop <= 3u);       /* 2,560: 160 left */
        word = (int16_t)(word - 512);
        a.speed = 6000u;                            /* 30 km/h         */
        air_pages(&a, 100u, -200, word);
    }
}

/* A misfire counter that does not start at nought is no misfire. */
static void test_what_stood_before_the_first_frame_is_not_counted(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    uint8_t b0 = 0u;
    tel_sec_t s = { { 256, 256, 256, 256 }, TEL_OK, { 9, 8, 7, 6 }, { 4, 4, 4, 4 }, 0u };
    uint8_t i;

    compute_init(&c);
    decode_init(&st);
    tel_idle_state(&st, true);
    tel_second_of(&c, &st, &now, &b0, &s);
    for (i = 1u; i <= 4u; i++) {
        TT_EQ(compute_tel_misf(&c, i), 0u);
    }
}

/* A second needs both frames: with one kind alone it is no idle, counts
 * nothing and says so. */
static void test_a_second_needs_both_frames(void)
{
    compute_t c;
    decode_state_t st;
    ecu_state_t e;
    uint8_t f[8], n;

    compute_init(&c);
    decode_init(&st);
    tel_idle_state(&st, true);
    memset(&e, 0, sizeof e);
    e.band1 = true;
    for (n = 0; n < 16u; n++) {
        ecu_fast(&e, n, f);
        tel_in(&c, &st, 1000u, CAN_ID_TEL_FAST, f);
    }
    compute_tel_second(&c, &st);
    TT_EQ(c.tel.sec_flags, HEALTH_FLAG_COUNTING);
    TT_EQ(c.tel.dw_n, 0u);
    for (n = 0; n < 16u; n++) {
        ecu_cyl(&e, n, f);
        tel_in(&c, &st, 1000u, CAN_ID_TEL_CYL, f);
    }
    compute_tel_second(&c, &st);
    TT_EQ(c.tel.sec_flags, HEALTH_FLAG_BAND1);
    TT_EQ(c.tel.dw_n, 0u);
    TT_FALSE(c.tel.drv_counted);
}

/* 0x609's Misf (7.0): the whole drive's, the four together -- cold, at an
 * idle and under load, in counting seconds alone; saturating. */
static void test_the_whole_drives_misfires(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    uint8_t b0 = 0u;
    unsigned i;
    hist_record_t h;
    tel_sec_t s = { { 256, 256, 256, 256 }, TEL_NOCOUNT,
                    { 0 }, { 0 }, 0u };

    compute_init(&c);
    decode_init(&st);
    tel_idle_state(&st, false);                       /* cold */
    tel_second_of(&c, &st, &now, &b0, &s);
    compute_hist(&c, &h);
    TT_EQ(h.misf_all, HEALTH_UNKNOWN);                /* nothing counted yet */

    s.status = TEL_OK;
    tel_second_of(&c, &st, &now, &b0, &s);
    compute_hist(&c, &h);
    TT_EQ(h.misf_all, 0u);                            /* a reading of nought */
    s.m[0] = 1u;
    s.m[2] = 2u;
    tel_second_of(&c, &st, &now, &b0, &s);            /* three at a cold idle */

    st.throttle = 60u;                                /* driving */
    st.rpm_q4 = 3000u * 4u;
    s.m[1] = 4u;
    tel_second_of(&c, &st, &now, &b0, &s);
    compute_hist(&c, &h);
    TT_EQ(h.misf_all, 7u);
    TT_EQ(h.misf, HEALTH_UNKNOWN);                    /* no warm idle at all */

    s.status = TEL_NOCOUNT;
    s.m[3] = 9u;
    tel_second_of(&c, &st, &now, &b0, &s);            /* not counting */
    compute_hist(&c, &h);
    TT_EQ(h.misf_all, 7u);

    s.status = TEL_OK;
    for (i = 0; i < 4u; i++) {
        s.m[0] = (uint8_t)(s.m[0] + 100u);
        tel_second_of(&c, &st, &now, &b0, &s);
        compute_hist(&c, &h);
    }
    TT_EQ(h.misf_all, HEALTH_SAT);                    /* never 255, unknown */
}

/* The drive's misfires a minute of counting warm idle, from a minute. */
static void test_the_drives_misfires_a_minute(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    uint8_t b0 = 0u;
    unsigned i;
    hist_record_t h;
    tel_sec_t s = { { 256, 256, 256, 256 }, TEL_OK, { 0 }, { 0 }, 0u };

    compute_init(&c);
    decode_init(&st);
    tel_idle_state(&st, false);                       /* cold: not the record's */
    s.m[2] = 3u;
    tel_second_of(&c, &st, &now, &b0, &s);
    s.m[2] = 6u;
    tel_second_of(&c, &st, &now, &b0, &s);
    tel_idle_state(&st, true);
    for (i = 0; i < HIST_MIN_IDLE_S; i++) {
        s.m[2] = (uint8_t)(s.m[2] + ((i % 20u == 0u) ? 1u : 0u));
        tel_second_of(&c, &st, &now, &b0, &s);
        compute_hist(&c, &h);
        if (i + 1u < HIST_MIN_IDLE_S) {
            TT_EQ(h.misf, HEALTH_UNKNOWN);
        }
    }
    compute_hist(&c, &h);
    TT_EQ(h.misf, 30u);                               /* 3 a minute */
}

/* aqyecu's 91, the first drive on ...-wot3-tel2, against what its VCDS
 * logs and the oracle say (the host diff holds every figure to the bit). */
static void test_the_first_drive_with_the_frame(void)
{
    replay_result_t r;
    hist_record_t h;

    TT_TRUE(replay_log("91_wot3tel2b_z1.txt", &r));
    compute_hist(&r.cp, &h);
    TT_EQ(r.cp.tel.khave, 0u);                /* no page 11 on that image */
    TT_EQ(r.cp.tel.drv_ret, 6u);              /* 4.5 degCA */
    TT_EQ(r.cp.tel.drv_cyl, 2u);
    TT_EQ(h.misf, 9u);
    TT_EQ(h.weak_cyl, 4u);
    TT_EQ(h.misf_all, compute_tel_drv_misf(&r.cp, 1u) +
                      compute_tel_drv_misf(&r.cp, 2u) +
                      compute_tel_drv_misf(&r.cp, 3u) +
                      compute_tel_drv_misf(&r.cp, 4u));
}

/* The fixtures, against the oracle: the running grade and the figure shown at
 * the log's end. The same numbers as tools/test_idledips.py's
 * HealthAgainstTheFixtures, which is the twin; the host diff checks every
 * other timestamped log. 18 is the start that nearly died, 19 the one after
 * the repair, and 09/11/12 the pre-repair idles the scale is anchored on; 17
 * left before its first figure. */
static void test_the_fixtures_grade_exactly_as_the_oracle(void)
{
    static const struct {
        const char *name;
        uint32_t rough;
        uint8_t health;
    } want[] = {
        { "09_idle_60s_z1.txt",       72u, 110u },
        { "11_idle_noac_z1.txt",      35u, 51u },
        { "12_idle_ac_z1.txt",        23u, 32u },
        { "17_drive_property_z1.txt",  0u, HEALTH_UNKNOWN },
        { "18_coldstart_z1.txt",      85u, 126u },
        { "19_postfix_drive_z1.txt",  94u, 137u },
        { "24_mafswap_drive_z1.txt",  54u, 79u },
    };
    size_t i;

    for (i = 0; i < sizeof want / sizeof want[0]; i++) {
        replay_result_t r;

        TT_TRUE(replay_log(want[i].name, &r));
        TT_EQ(idle_rough(&r.cp), want[i].rough);
        TT_EQ(compute_idle_health(&r.cp), want[i].health);
    }
}

/* The clearing gesture (config.h, 0x6B8), driven by frames as the car sends
 * them: 0x280 with b5 the pedal, 0x480, 0x6B4 and 0x6B6's fault page, for
 * `tenths' of a second. Returns how often it asked for the frame. */
static unsigned clear_hold(compute_t *c, decode_state_t *st, uint32_t *now,
                           uint8_t pedal, uint16_t rpm_q4, uint8_t records,
                           bool tel, unsigned tenths)
{
    unsigned fired = 0u;

    while (tenths-- != 0u) {
        uint8_t e[8] = {0u}, f[8] = {0u}, t[8] = {0u}, p[8] = {TEL_PAGE_FAULT};

        e[2] = (uint8_t)rpm_q4;
        e[3] = (uint8_t)(rpm_q4 >> 8);
        e[5] = pedal;
        p[1] = records;
        p[3] = records ? 0x12u : 0u;
        p[4] = records ? 0x40u : 0u;
        *now += 100u;
        TT_TRUE(decode_frame(st, CAN_ID_ENGINE, e, 8u));
        compute_on_engine(c, st, *now);
        TT_TRUE(decode_frame(st, CAN_ID_FUEL, f, 8u));
        compute_on_fuel(c, st, *now);
        if (tel) {
            tel_in(c, st, *now, CAN_ID_TEL_FAST, t);
            tel_in(c, st, *now, CAN_ID_TEL_REST, p);
        }
        fired += compute_clear_step(c, st, *now) ? 1u : 0u;
    }
    return fired;
}

/* `n' presses, `down' tenths at `peak' and `up' at rest. */
static unsigned clear_presses(unsigned n, uint8_t peak, unsigned down,
                              unsigned up, uint16_t rpm_q4, uint8_t records,
                              bool tel)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    unsigned fired;

    compute_init(&c);
    decode_init(&st);
    fired = clear_hold(&c, &st, &now, 35u, rpm_q4, records, tel, 10u);
    while (n-- != 0u) {
        fired += clear_hold(&c, &st, &now, peak, rpm_q4, records, tel, down);
        fired += clear_hold(&c, &st, &now, 35u, rpm_q4, records, tel, up);
    }
    return fired;
}

static void test_three_presses_ask_for_the_clearing_once(void)
{
    decode_state_t st;
    uint8_t out[8];

    /* the car's own rhythm, 19/12/2026: 0.8 s at 221, 0.8 s off it */
    TT_EQ(clear_presses(3u, 221u, 8u, 8u, 0u, 1u, true), 1u);
    TT_EQ(clear_presses(3u, 200u, 1u, 1u, 0u, 3u, true), 1u);
    TT_EQ(clear_presses(5u, 221u, 8u, 8u, 0u, 1u, true), 1u);
    TT_EQ(clear_presses(6u, 221u, 4u, 4u, 0u, 1u, true), 2u);
    /* the memory empty: asked for all the same (7.1) */
    TT_EQ(clear_presses(3u, 221u, 8u, 8u, 0u, 0u, true), 1u);

    decode_init(&st);
    txframes_clear(GESTURE_FAULT, &st, out);
    TT_TRUE(memcmp(out, "CLRFAULT", 8u) == 0);
}

static void test_nothing_else_asks_for_the_clearing(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    unsigned fired = 0u;

    TT_EQ(clear_presses(2u, 221u, 8u, 8u, 0u, 1u, true), 0u);
    TT_EQ(clear_presses(9u, 199u, 4u, 4u, 0u, 1u, true), 0u);  /* not the floor */
    TT_EQ(clear_presses(9u, 221u, 20u, 20u, 0u, 1u, true), 0u); /* too slow     */
    TT_EQ(clear_presses(9u, 221u, 4u, 4u, 4u, 1u, true), 0u);  /* 1 rpm         */
    TT_EQ(clear_presses(9u, 221u, 4u, 4u, 0u, 1u, false), 0u); /* no ECU frame  */

    /* The edge of the window: the third press on the seventieth tenth after
     * the first asks, on the seventy-first starts afresh. */
    compute_init(&c);
    decode_init(&st);
    fired += clear_hold(&c, &st, &now, 35u, 0u, 1u, true, 2u);
    fired += clear_hold(&c, &st, &now, 221u, 0u, 1u, true, 1u);
    fired += clear_hold(&c, &st, &now, 35u, 0u, 1u, true, 1u);
    fired += clear_hold(&c, &st, &now, 221u, 0u, 1u, true, 1u);
    fired += clear_hold(&c, &st, &now, 35u, 0u, 1u, true, 67u);
    TT_EQ(fired, 0u);
    TT_EQ(clear_hold(&c, &st, &now, 221u, 0u, 1u, true, 1u), 1u);
    compute_init(&c);
    decode_init(&st);
    fired += clear_hold(&c, &st, &now, 35u, 0u, 1u, true, 2u);
    fired += clear_hold(&c, &st, &now, 221u, 0u, 1u, true, 1u);
    fired += clear_hold(&c, &st, &now, 35u, 0u, 1u, true, 1u);
    fired += clear_hold(&c, &st, &now, 221u, 0u, 1u, true, 1u);
    fired += clear_hold(&c, &st, &now, 35u, 0u, 1u, true, 68u);
    fired += clear_hold(&c, &st, &now, 221u, 0u, 1u, true, 1u);
    TT_EQ(fired, 0u);

    /* A pedal hovering between the two thresholds is one press, and one held
     * down as the gate opens is none. */
    compute_init(&c);
    decode_init(&st);
    fired += clear_hold(&c, &st, &now, 221u, 0u, 1u, false, 3u);
    fired += clear_hold(&c, &st, &now, 221u, 0u, 1u, true, 3u);
    fired += clear_hold(&c, &st, &now, 35u, 0u, 1u, true, 1u);
    fired += clear_hold(&c, &st, &now, 221u, 0u, 1u, true, 1u);
    fired += clear_hold(&c, &st, &now, 46u, 0u, 1u, true, 1u);
    fired += clear_hold(&c, &st, &now, 221u, 0u, 1u, true, 1u);
    fired += clear_hold(&c, &st, &now, 35u, 0u, 1u, true, 1u);
    fired += clear_hold(&c, &st, &now, 221u, 0u, 1u, true, 1u);
    TT_EQ(fired, 0u);
}

/* The trim's gesture (config.h, "the ECU's trim switched by the brake"):
 * 0x280, 0x480, 0x1A0 with b1's brake bit and 0x6B2's status `cyl' for
 * `tenths' of a second. Returns how often it asked, the operation in *op. */
static unsigned trim_hold(compute_t *c, decode_state_t *st, uint32_t *now,
                          bool brake, uint16_t rpm_q4, const uint8_t *cyl,
                          unsigned tenths, uint8_t *op)
{
    unsigned fired = 0u;

    while (tenths-- != 0u) {
        uint8_t e[8] = {0u}, f[8] = {0u}, v[8] = {0u};
        uint8_t g;

        e[2] = (uint8_t)rpm_q4;
        e[3] = (uint8_t)(rpm_q4 >> 8);
        e[5] = 35u;                                 /* the accelerator up */
        v[1] = (uint8_t)(0x40u | (brake ? TRIM_BRAKE_BIT : 0u));
        *now += 100u;
        TT_TRUE(decode_frame(st, CAN_ID_ENGINE, e, 8u));
        compute_on_engine(c, st, *now);
        TT_TRUE(decode_frame(st, CAN_ID_FUEL, f, 8u));
        compute_on_fuel(c, st, *now);
        TT_TRUE(decode_frame(st, CAN_ID_SPEED, v, 8u));
        if (cyl != NULL) {
            TT_TRUE(decode_frame(st, CAN_ID_CYL, cyl, 8u));
            decode_cyl_seen(st, *now);
        }
        decode_cyl_age(st, *now);
        g = compute_clear_step(c, st, *now);
        if (g != GESTURE_NONE) {
            fired++;
            *op = g;
        }
    }
    return fired;
}

/* A status of 0x6B2: b0, the release, set B, the number processed last. */
static void trim_status(uint8_t *d, uint8_t b0, uint8_t release, uint8_t num)
{
    d[0] = b0;
    d[1] = release;
    d[2] = 128u;
    d[3] = 138u;
    d[4] = 134u;
    d[5] = 128u;
    d[6] = num;
    d[7] = decode_crc8(d, 7u);
}

/* `n' presses of the brake, `down' tenths pressed and `up' released. */
static unsigned trim_presses(unsigned n, unsigned down, unsigned up,
                             uint16_t rpm_q4, const uint8_t *cyl, uint8_t *op)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    unsigned fired;

    compute_init(&c);
    decode_init(&st);
    *op = GESTURE_NONE;
    fired = trim_hold(&c, &st, &now, false, rpm_q4, cyl, 10u, op);
    while (n-- != 0u) {
        fired += trim_hold(&c, &st, &now, true, rpm_q4, cyl, down, op);
        fired += trim_hold(&c, &st, &now, false, rpm_q4, cyl, up, op);
    }
    return fired;
}

static void test_three_brakes_switch_the_trim_once(void)
{
    decode_state_t st;
    uint8_t d[8], out[8], op;

    /* the trim running: FIX */
    trim_status(d, 0x60u, 4u, 7u);
    TT_EQ(trim_presses(3u, 5u, 5u, 0u, d, &op), 1u);
    TT_EQ(op, TRIM_OP_FIX);
    trim_status(d, 0x64u, 9u, 7u);                  /* locked, release 9 */
    TT_EQ(trim_presses(3u, 1u, 1u, 0u, d, &op), 1u);
    TT_EQ(op, TRIM_OP_FIX);
    /* saved off (a SAVE, a FIX): RESTORE */
    trim_status(d, 0x62u, 4u, 7u);
    TT_EQ(trim_presses(3u, 5u, 5u, 0u, d, &op), 1u);
    TT_EQ(op, TRIM_OP_RESTORE);
    TT_EQ(trim_presses(6u, 3u, 3u, 0u, d, &op), 2u);

    /* The request, against aqyecu's m59tel.request6(): the number after
     * the one processed last, 1 after 255. The law's own number is not it. */
    decode_init(&st);
    st.tune_num = 77u;
    st.cyl_num = 0u;
    txframes_clear(TRIM_OP_FIX, &st, out);
    TT_TRUE(memcmp(out, "\x46\x64\0\0\0\0\x01\x67", 8u) == 0);
    st.cyl_num = 7u;
    txframes_clear(TRIM_OP_FIX, &st, out);
    TT_TRUE(memcmp(out, "\x46\x64\0\0\0\0\x08\x58", 8u) == 0);
    st.cyl_num = 7u;
    txframes_clear(TRIM_OP_RESTORE, &st, out);
    TT_TRUE(memcmp(out, "\x46\x63\0\0\0\0\x08\x87", 8u) == 0);
    st.cyl_num = 254u;
    txframes_clear(TRIM_OP_RESTORE, &st, out);
    TT_TRUE(memcmp(out, "\x46\x63\0\0\0\0\xFF\x4C", 8u) == 0);
    st.cyl_num = 255u;
    txframes_clear(TRIM_OP_FIX, &st, out);
    TT_TRUE(memcmp(out, "\x46\x64\0\0\0\0\x01\x67", 8u) == 0);
}

static void test_nothing_else_switches_the_trim(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    uint8_t d[8], op;
    unsigned fired = 0u;

    trim_status(d, 0x60u, 4u, 7u);
    TT_EQ(trim_presses(2u, 5u, 5u, 0u, d, &op), 0u);
    TT_EQ(trim_presses(9u, 20u, 20u, 0u, d, &op), 0u);     /* too slow    */
    TT_EQ(trim_presses(9u, 4u, 4u, 4u, d, &op), 0u);       /* 1 rpm       */
    TT_EQ(trim_presses(9u, 4u, 4u, 0u, NULL, &op), 0u);    /* no status   */
    trim_status(d, 0x60u, 3u, 7u);                         /* no trim     */
    TT_EQ(trim_presses(9u, 4u, 4u, 0u, d, &op), 0u);
    trim_status(d, 0x61u, 4u, 7u);                         /* TEMP        */
    TT_EQ(trim_presses(9u, 4u, 4u, 0u, d, &op), 0u);
    trim_status(d, 0x63u, 4u, 7u);                         /* FALLBACK    */
    TT_EQ(trim_presses(9u, 4u, 4u, 0u, d, &op), 0u);
    trim_status(d, 0x60u, 4u, 7u);
    d[7] ^= 1u;                                            /* its CRC     */
    TT_EQ(trim_presses(9u, 4u, 4u, 0u, d, &op), 0u);

    /* A number held while another status waits for its second is shown, and
     * is no ground for a request: with the last two not agreeing the third
     * press sends nothing. */
    compute_init(&c);
    decode_init(&st);
    trim_status(d, 0x60u, 4u, 7u);
    fired += trim_hold(&c, &st, &now, false, 0u, d, 3u, &op);
    fired += trim_hold(&c, &st, &now, true, 0u, d, 1u, &op);
    fired += trim_hold(&c, &st, &now, false, 0u, d, 1u, &op);
    fired += trim_hold(&c, &st, &now, true, 0u, d, 1u, &op);
    fired += trim_hold(&c, &st, &now, false, 0u, d, 1u, &op);
    trim_status(d, 0x62u, 4u, 8u);
    fired += trim_hold(&c, &st, &now, true, 0u, d, 1u, &op);
    TT_EQ(st.cyl_n, CYL_WAITING);
    TT_EQ(fired, 0u);

    /* The accelerator is not the brake, and a brake held as the gate
     * opens is no press. */
    trim_status(d, 0x60u, 4u, 7u);
    compute_init(&c);
    decode_init(&st);
    fired += trim_hold(&c, &st, &now, true, 0u, NULL, 5u, &op);
    fired += trim_hold(&c, &st, &now, true, 0u, d, 5u, &op);
    fired += trim_hold(&c, &st, &now, false, 0u, d, 1u, &op);
    fired += trim_hold(&c, &st, &now, true, 0u, d, 1u, &op);
    fired += trim_hold(&c, &st, &now, false, 0u, d, 1u, &op);
    fired += trim_hold(&c, &st, &now, true, 0u, d, 1u, &op);
    TT_EQ(fired, 0u);
    fired += trim_hold(&c, &st, &now, false, 0u, d, 1u, &op);
    fired += trim_hold(&c, &st, &now, true, 0u, d, 1u, &op);
    TT_EQ(fired, 1u);
    /* With the same status known, three of the accelerator's ask for the
     * clearing and no more, and leave the brake's count at nought: two
     * presses of it are still two. */
    fired = trim_hold(&c, &st, &now, false, 0u, d, 1u, &op);
    fired += clear_hold(&c, &st, &now, 35u, 0u, 0u, true, 2u);
    for (unsigned i = 0u; i < 3u; i++) {
        fired += clear_hold(&c, &st, &now, 221u, 0u, 0u, true, 2u);
        TT_EQ(fired, i == 2u ? 1u : 0u);
        fired += clear_hold(&c, &st, &now, 35u, 0u, 0u, true, 2u);
    }
    fired += trim_hold(&c, &st, &now, true, 0u, d, 1u, &op);
    fired += trim_hold(&c, &st, &now, false, 0u, d, 1u, &op);
    fired += trim_hold(&c, &st, &now, true, 0u, d, 1u, &op);
    TT_EQ(fired, 1u);
}

/* The law's gesture (config.h, "the last tooth's law switched by the parking
 * brake"), driven by the car's frames: 0x280, 0x480, 0x320 with b1's parking
 * brake, 0x6B2 and 0x6B6's pages 9 and 7. What stands on the bus: */
typedef struct {
    const uint8_t *cyl;         /* 0x6B2's status, NULL none                 */
    uint8_t  trial;             /* page 9 b6: the setting in force           */
    uint8_t  num;               /* page 7 b2: the tuning's last request      */
    uint16_t rpm_q4;
    bool     quiet;             /* the car's own frames not arriving         */
} law_bus_t;

/* `tenths' of a second of it. Returns how often it asked, the last answer in
 * *op. */
static unsigned law_hold(compute_t *c, decode_state_t *st, uint32_t *now,
                         bool hand, const law_bus_t *b, unsigned tenths,
                         uint8_t *op)
{
    unsigned fired = 0u;

    while (tenths-- != 0u) {
        uint8_t e[8] = {0u}, f[8] = {0u}, k[8] = {0u};
        uint8_t own[8] = {0x93u, 128u, 138u, 134u, 128u, 0x5Cu, 0u, 0u};
        uint8_t tune[8] = {0x73u};
        uint8_t g;

        e[2] = (uint8_t)b->rpm_q4;
        e[3] = (uint8_t)(b->rpm_q4 >> 8);
        e[5] = 35u;                                 /* the accelerator up */
        k[1] = (uint8_t)(0x40u | (hand ? LAW_HAND_BIT : 0u));
        own[6] = b->trial;
        tune[2] = b->num;
        *now += 100u;
        if (!b->quiet) {
            TT_TRUE(decode_frame(st, CAN_ID_ENGINE, e, 8u));
            compute_on_engine(c, st, *now);
            TT_TRUE(decode_frame(st, CAN_ID_FUEL, f, 8u));
            compute_on_fuel(c, st, *now);
            TT_TRUE(decode_frame(st, CAN_ID_TANK, k, 8u));
        }
        tel_in(c, st, *now, CAN_ID_TEL_FAST, f);
        tel_in(c, st, *now, CAN_ID_TEL_REST, own);
        tel_in(c, st, *now, CAN_ID_TEL_REST, tune);
        if (b->cyl != NULL) {
            TT_TRUE(decode_frame(st, CAN_ID_CYL, b->cyl, 8u));
            decode_cyl_seen(st, *now);
        }
        decode_cyl_age(st, *now);
        g = compute_clear_step(c, st, *now);
        if (g != GESTURE_NONE) {
            fired++;
            *op = g;
        }
    }
    return fired;
}

/* The car as it stands parked, its brake on: the key at nought, the brake's
 * bit off for the cluster's first 2.7 s and then on (measured; config.h),
 * then after `wait' tenths `n' pulls, `up' tenths released before each and
 * `down' held. */
static unsigned law_pulls(unsigned wait, unsigned n, unsigned up,
                          unsigned down, const law_bus_t *b, uint8_t *op)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    unsigned fired;

    compute_init(&c);
    decode_init(&st);
    *op = GESTURE_NONE;
    fired = law_hold(&c, &st, &now, false, b, 27u, op);
    fired += law_hold(&c, &st, &now, true, b, wait, op);
    while (n-- != 0u) {
        fired += law_hold(&c, &st, &now, false, b, up, op);
        fired += law_hold(&c, &st, &now, true, b, down, op);
    }
    return fired;
}

static void test_three_pulls_switch_the_law_once(void)
{
    uint8_t d[8], out[8], op;
    law_bus_t b = {0};
    decode_state_t st;

    trim_status(d, 0x60u, LAW_RELEASE, 7u);
    b.cyl = d;
    b.trial = LAW_SETTING;
    TT_EQ(law_pulls(13u, 3u, 5u, 5u, &b, &op), 1u);
    TT_EQ(op, LAW_OP_STAND);
    b.trial = 0u;
    TT_EQ(law_pulls(13u, 3u, 5u, 5u, &b, &op), 1u);
    TT_EQ(op, LAW_OP_STAND);
    TT_EQ(law_pulls(13u, 3u, 1u, 1u, &b, &op), 1u);     /* as quick as it goes */
    TT_EQ(law_pulls(13u, 5u, 5u, 5u, &b, &op), 1u);
    TT_EQ(law_pulls(13u, 6u, 3u, 3u, &b, &op), 2u);
    /* whatever the trim does: running, temporary, saved off, locked */
    trim_status(d, 0x61u, LAW_RELEASE, 7u);
    TT_EQ(law_pulls(13u, 3u, 5u, 5u, &b, &op), 1u);
    trim_status(d, 0x62u, 13u, 7u);
    TT_EQ(law_pulls(13u, 3u, 5u, 5u, &b, &op), 1u);
    TT_EQ(op, LAW_OP_STAND);

    /* The request, against aqyecu's m59tune.request(): the setting the
     * other way from the one in force, the number after the tuning's own
     * last, 1 after 255; 0x6B2's is not it. */
    decode_init(&st);
    st.cyl_num = 99u;
    st.trial = LAW_SETTING;
    txframes_clear(LAW_OP_STAND, &st, out);
    TT_TRUE(memcmp(out, "\x54\x75\0\0\0\0\x01\xBA", 8u) == 0);
    st.tune_num = 7u;
    txframes_clear(LAW_OP_STAND, &st, out);
    TT_TRUE(memcmp(out, "\x54\x75\0\0\0\0\x08\x85", 8u) == 0);
    st.tune_num = 254u;
    txframes_clear(LAW_OP_STAND, &st, out);
    TT_TRUE(memcmp(out, "\x54\x75\0\0\0\0\xFF\x4E", 8u) == 0);
    st.trial = 0u;
    txframes_clear(LAW_OP_STAND, &st, out);
    TT_TRUE(memcmp(out, "\x54\x75\x01\0\0\0\xFF\x2C", 8u) == 0);
    st.tune_num = 255u;
    txframes_clear(LAW_OP_STAND, &st, out);
    TT_TRUE(memcmp(out, "\x54\x75\x01\0\0\0\x01\xD8", 8u) == 0);
    /* a setting of the laptop's with no gain on the last tooth is off, one
     * with any gain on: 0x3C and 0x02 */
    st.tune_num = 7u;
    st.trial = 0x3Cu;
    txframes_clear(LAW_OP_STAND, &st, out);
    TT_TRUE(memcmp(out, "\x54\x75\x01\0\0\0\x08\xE7", 8u) == 0);
    st.trial = 0x02u;
    txframes_clear(LAW_OP_STAND, &st, out);
    TT_TRUE(memcmp(out, "\x54\x75\0\0\0\0\x08\x85", 8u) == 0);

    /* THE IMAGE'S OWN, NOT NAMED (9.1). From release 13 the ECU takes a
     * RESTORE: the kept setting dropped, its own in force, whatever that
     * is -- so "on" is that request there, noughts behind it, and no
     * setting of an image stands in this firmware but release 12's. "Off"
     * is a STAND of 0 on every release. The release is the status's, which
     * the gesture asks for known before it fires. Against aqyecu's
     * m59tune.request(m59try.OP_RESTORE, n). */
    st.cyl[3] = LAW_RESTORE_RELEASE;
    st.trial = 0u;
    txframes_clear(LAW_OP_STAND, &st, out);
    TT_TRUE(memcmp(out, "\x54\x76\0\0\0\0\x08\xFE", 8u) == 0);
    st.tune_num = 255u;
    txframes_clear(LAW_OP_STAND, &st, out);
    TT_TRUE(memcmp(out, "\x54\x76\0\0\0\0\x01\xC1", 8u) == 0);
    st.tune_num = 7u;
    st.trial = 0x30u;               /* the laptop's early30 alone: no gain */
    txframes_clear(LAW_OP_STAND, &st, out);
    TT_TRUE(memcmp(out, "\x54\x76\0\0\0\0\x08\xFE", 8u) == 0);
    st.trial = 49u;                 /* release 13's own, tooth48+early30 */
    txframes_clear(LAW_OP_STAND, &st, out);
    TT_TRUE(memcmp(out, "\x54\x75\0\0\0\0\x08\x85", 8u) == 0);
    st.trial = LAW_SETTING;         /* tooth48 kept from release 12's days */
    txframes_clear(LAW_OP_STAND, &st, out);
    TT_TRUE(memcmp(out, "\x54\x75\0\0\0\0\x08\x85", 8u) == 0);
    st.cyl[3] = 200u;               /* any later release: the same request */
    st.trial = 0u;
    txframes_clear(LAW_OP_STAND, &st, out);
    TT_TRUE(memcmp(out, "\x54\x76\0\0\0\0\x08\xFE", 8u) == 0);
    st.cyl[3] = LAW_RELEASE;                        /* and 12 as it was */
    txframes_clear(LAW_OP_STAND, &st, out);
    TT_TRUE(memcmp(out, "\x54\x75\x01\0\0\0\x08\xE7", 8u) == 0);
}

/* The whole way: a pull's request as the bytes, the ECU's answer on page 9
 * and page 7, the next three pulls the other way with the next number. */
static void test_the_law_goes_off_and_on_again(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    uint8_t d[8], out[8], op = GESTURE_NONE;
    law_bus_t b = {0};
    unsigned i;

    trim_status(d, 0x60u, LAW_RELEASE, 7u);
    b.cyl = d;
    b.trial = LAW_SETTING;
    b.num = 7u;
    compute_init(&c);
    decode_init(&st);
    TT_EQ(law_hold(&c, &st, &now, true, &b, 40u, &op), 0u);
    for (i = 0u; i < 2u; i++) {
        TT_EQ(law_hold(&c, &st, &now, false, &b, 4u, &op), 0u);
        TT_EQ(law_hold(&c, &st, &now, true, &b, 4u, &op), 0u);
    }
    TT_EQ(law_hold(&c, &st, &now, false, &b, 4u, &op), 0u);
    TT_EQ(law_hold(&c, &st, &now, true, &b, 1u, &op), 1u);
    txframes_clear(op, &st, out);
    TT_TRUE(memcmp(out, "\x54\x75\0\0\0\0\x08\x85", 8u) == 0);
    b.trial = 0u;                                   /* the ECU took it */
    b.num = 8u;
    TT_EQ(law_hold(&c, &st, &now, true, &b, 30u, &op), 0u);
    for (i = 0u; i < 2u; i++) {
        TT_EQ(law_hold(&c, &st, &now, false, &b, 4u, &op), 0u);
        TT_EQ(law_hold(&c, &st, &now, true, &b, 4u, &op), 0u);
    }
    TT_EQ(law_hold(&c, &st, &now, false, &b, 4u, &op), 0u);
    TT_EQ(law_hold(&c, &st, &now, true, &b, 1u, &op), 1u);
    txframes_clear(op, &st, out);
    TT_EQ(out[2], LAW_SETTING);
    TT_EQ(out[6], 9u);
    TT_EQ(decode_crc8(out, 8u), 0u);
}

/* The whole way on release 13, from the car's frames, with two own settings
 * an image might run by itself: three pulls for 0, three more for a RESTORE
 * -- the same bytes whichever the own one is. */
static void test_the_law_on_is_the_images_own(void)
{
    static const uint8_t k_own[2] = { 49u, 0x4Du };
    unsigned i, turn, which;

    for (which = 0u; which < 2u; which++) {
        compute_t c;
        decode_state_t st;
        uint32_t now = 1000u;
        uint8_t d[8], out[8], op = GESTURE_NONE;
        law_bus_t b = {0};

        trim_status(d, 0x60u, LAW_RESTORE_RELEASE, 7u);
        b.cyl = d;
        b.trial = k_own[which];
        b.num = 7u;
        compute_init(&c);
        decode_init(&st);
        TT_EQ(law_hold(&c, &st, &now, true, &b, 40u, &op), 0u);
        for (turn = 0u; turn < 2u; turn++) {
            for (i = 0u; i < 2u; i++) {
                TT_EQ(law_hold(&c, &st, &now, false, &b, 4u, &op), 0u);
                TT_EQ(law_hold(&c, &st, &now, true, &b, 4u, &op), 0u);
            }
            TT_EQ(law_hold(&c, &st, &now, false, &b, 4u, &op), 0u);
            TT_EQ(law_hold(&c, &st, &now, true, &b, 1u, &op), 1u);
            TT_EQ(op, LAW_OP_STAND);
            txframes_clear(op, &st, out);
            TT_EQ(out[0], LAW_REQUEST);
            TT_EQ(out[1], (turn == 0u) ? LAW_OP_STAND : LAW_OP_RESTORE);
            TT_EQ(out[2] | out[3] | out[4] | out[5], 0u);
            TT_EQ(out[6], 8u + turn);
            TT_EQ(decode_crc8(out, 8u), 0u);
            b.trial = (turn == 0u) ? 0u : k_own[which];     /* the ECU took it */
            b.num = out[6];
            TT_EQ(law_hold(&c, &st, &now, true, &b, 30u, &op), 0u);
        }
    }
}

static void test_nothing_else_switches_the_law(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    uint8_t d[8], op;
    law_bus_t b = {0};
    unsigned fired = 0u, i;

    trim_status(d, 0x60u, LAW_RELEASE, 7u);
    b.cyl = d;
    b.trial = LAW_SETTING;
    TT_EQ(law_pulls(13u, 2u, 5u, 5u, &b, &op), 0u);
    TT_EQ(law_pulls(13u, 9u, 20u, 20u, &b, &op), 0u);       /* too slow    */
    b.rpm_q4 = 4u;                                          /* 1 rpm       */
    TT_EQ(law_pulls(13u, 9u, 4u, 4u, &b, &op), 0u);
    b.rpm_q4 = 840u * 4u;                                   /* the idle    */
    TT_EQ(law_pulls(13u, 9u, 4u, 4u, &b, &op), 0u);
    b.rpm_q4 = 0u;
    b.trial = LAW_ORDER | LAW_SETTING;                      /* an order    */
    TT_EQ(law_pulls(13u, 9u, 4u, 4u, &b, &op), 0u);
    b.trial = LAW_ORDER;
    TT_EQ(law_pulls(13u, 9u, 4u, 4u, &b, &op), 0u);
    b.trial = LAW_SETTING;
    b.quiet = true;                                         /* a quiet bus */
    TT_EQ(law_pulls(13u, 9u, 4u, 4u, &b, &op), 0u);
    b.quiet = false;
    b.cyl = NULL;                                           /* no status   */
    TT_EQ(law_pulls(13u, 9u, 4u, 4u, &b, &op), 0u);
    b.cyl = d;
    trim_status(d, 0x60u, LAW_RELEASE - 1u, 7u);            /* release 11  */
    TT_EQ(law_pulls(13u, 9u, 4u, 4u, &b, &op), 0u);
    trim_status(d, 0x60u, LAW_RELEASE, 7u);
    d[7] ^= 1u;                                             /* its CRC     */
    TT_EQ(law_pulls(13u, 9u, 4u, 4u, &b, &op), 0u);
    d[7] ^= 1u;

    /* THE KEY WITH THE BRAKE ON (config.h, LAW_WAIT_TICKS): the cluster's
     * bit off for its first 2.7 s, then on, is no pull: two real ones behind
     * it, at once and as quick as they go, are two. The measured latest,
     * 2.83 s, alike. */
    for (i = 27u; i <= 29u; i++) {
        compute_init(&c);
        decode_init(&st);
        fired += law_hold(&c, &st, &now, false, &b, i, &op);
        fired += law_hold(&c, &st, &now, true, &b, 2u, &op);
        fired += law_hold(&c, &st, &now, false, &b, 1u, &op);
        fired += law_hold(&c, &st, &now, true, &b, 1u, &op);
        fired += law_hold(&c, &st, &now, false, &b, 1u, &op);
        fired += law_hold(&c, &st, &now, true, &b, 9u, &op);
        TT_EQ(fired, 0u);
    }
    /* A brake pulled for the first time as the gate opens, off till then,
     * is a pull like any other: three from there. */
    compute_init(&c);
    decode_init(&st);
    fired += law_hold(&c, &st, &now, false, &b, 40u, &op);
    fired += law_hold(&c, &st, &now, true, &b, 2u, &op);
    fired += law_hold(&c, &st, &now, false, &b, 2u, &op);
    fired += law_hold(&c, &st, &now, true, &b, 2u, &op);
    fired += law_hold(&c, &st, &now, false, &b, 2u, &op);
    TT_EQ(fired, 0u);
    TT_EQ(law_hold(&c, &st, &now, true, &b, 2u, &op), 1u);

    /* The engine turning, or the bus quiet, in the middle: the wait starts
     * again and the pulls before it are forgotten. */
    for (i = 0u; i < 2u; i++) {
        law_bus_t gap = b;

        gap.quiet = i != 0u;
        gap.rpm_q4 = i != 0u ? 0u : 1000u;
        compute_init(&c);
        decode_init(&st);
        fired = law_hold(&c, &st, &now, true, &b, 40u, &op);
        fired += law_hold(&c, &st, &now, false, &b, 2u, &op);
        fired += law_hold(&c, &st, &now, true, &b, 2u, &op);
        fired += law_hold(&c, &st, &now, false, &b, 2u, &op);
        fired += law_hold(&c, &st, &now, true, &b, 2u, &op);
        fired += law_hold(&c, &st, &now, false, &gap, 6u, &op);
        TT_EQ(c.law_live, 0u);
        fired += law_hold(&c, &st, &now, true, &b, 2u, &op);
        TT_EQ(fired, 0u);
        fired += law_hold(&c, &st, &now, true, &b, 33u, &op);
        for (unsigned j = 0u; j < 2u; j++) {
            fired += law_hold(&c, &st, &now, false, &b, 2u, &op);
            fired += law_hold(&c, &st, &now, true, &b, 2u, &op);
        }
        TT_EQ(fired, 0u);
        fired += law_hold(&c, &st, &now, false, &b, 2u, &op);
        fired += law_hold(&c, &st, &now, true, &b, 2u, &op);
        TT_EQ(fired, 1u);
    }

    /* A number held while another status waits for its second is no ground
     * for a request. */
    compute_init(&c);
    decode_init(&st);
    fired = law_hold(&c, &st, &now, true, &b, 40u, &op);
    for (i = 0u; i < 2u; i++) {
        fired += law_hold(&c, &st, &now, false, &b, 2u, &op);
        fired += law_hold(&c, &st, &now, true, &b, 2u, &op);
    }
    fired += law_hold(&c, &st, &now, false, &b, 2u, &op);
    trim_status(d, 0x62u, LAW_RELEASE, 8u);
    fired += law_hold(&c, &st, &now, true, &b, 1u, &op);
    TT_EQ(st.cyl_n, CYL_WAITING);
    TT_EQ(fired, 0u);
}

/* Each of the three gestures is its own: the brake's presses and the
 * accelerator's do not count towards the parking brake's, nor its towards
 * theirs. */
static void test_the_three_gestures_keep_apart(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;
    uint8_t d[8], op = GESTURE_NONE;
    law_bus_t b = {0};
    unsigned fired, i;

    trim_status(d, 0x60u, LAW_RELEASE, 7u);
    b.cyl = d;
    b.trial = LAW_SETTING;
    compute_init(&c);
    decode_init(&st);
    fired = law_hold(&c, &st, &now, true, &b, 40u, &op);
    for (i = 0u; i < 2u; i++) {
        fired += law_hold(&c, &st, &now, false, &b, 1u, &op);
        fired += law_hold(&c, &st, &now, true, &b, 1u, &op);
        fired += trim_hold(&c, &st, &now, true, 0u, d, 1u, &op);
        fired += trim_hold(&c, &st, &now, false, 0u, d, 1u, &op);
        fired += clear_hold(&c, &st, &now, 221u, 0u, 0u, true, 1u);
        fired += clear_hold(&c, &st, &now, 35u, 0u, 0u, true, 1u);
    }
    TT_EQ(fired, 0u);                       /* two of each, six in all */
    fired += trim_hold(&c, &st, &now, true, 0u, d, 1u, &op);
    TT_EQ(fired, 1u);
    TT_EQ(op, TRIM_OP_FIX);
    fired += law_hold(&c, &st, &now, false, &b, 1u, &op);
    fired += law_hold(&c, &st, &now, true, &b, 1u, &op);
    TT_EQ(fired, 2u);
    TT_EQ(op, LAW_OP_STAND);
    fired += clear_hold(&c, &st, &now, 221u, 0u, 0u, true, 1u);
    TT_EQ(fired, 3u);
}

/* The tyres' gesture (10.0): the brake three times with the accelerator held
 * to the floor, the ignition on and the engine stopped. No image of the ECU's
 * is needed; the trim's own three presses are the same with the pedal up, and
 * the two never share a press. `pedal' and `brake' for `tenths'. */
static unsigned tyre_hold(compute_t *c, decode_state_t *st, uint32_t *now,
                          uint8_t pedal, bool brake, uint16_t rpm_q4,
                          const uint8_t *cyl, unsigned tenths, uint8_t *op)
{
    unsigned fired = 0u;

    while (tenths-- != 0u) {
        uint8_t e[8] = {0u}, f[8] = {0u}, v[8] = {0u};
        uint8_t g;

        e[2] = (uint8_t)rpm_q4;
        e[5] = pedal;
        v[1] = (uint8_t)(0x40u | (brake ? TRIM_BRAKE_BIT : 0u));
        *now += 100u;
        TT_TRUE(decode_frame(st, CAN_ID_ENGINE, e, 8u));
        compute_on_engine(c, st, *now);
        TT_TRUE(decode_frame(st, CAN_ID_FUEL, f, 8u));
        compute_on_fuel(c, st, *now);
        TT_TRUE(decode_frame(st, CAN_ID_SPEED, v, 8u));
        if (cyl != NULL) {
            TT_TRUE(decode_frame(st, CAN_ID_CYL, cyl, 8u));
            decode_cyl_seen(st, *now);
        }
        decode_cyl_age(st, *now);
        g = compute_clear_step(c, st, *now);
        if (g != GESTURE_NONE) {
            fired++;
            *op = g;
        }
    }
    return fired;
}

static void test_the_brake_with_the_accelerator_down_is_the_tyres(void)
{
    uint8_t d[8], op = GESTURE_NONE;
    const uint8_t *seen[2] = { NULL, d };
    unsigned i, n, fired;

    trim_status(d, 0x60u, 19u, 7u);
    for (i = 0; i < 2u; i++) {
        compute_t c;
        decode_state_t st;
        uint32_t now = 1000u;

        compute_init(&c);
        decode_init(&st);
        fired = tyre_hold(&c, &st, &now, 35u, false, 0u, seen[i], 10u, &op);
        fired += tyre_hold(&c, &st, &now, 221u, false, 0u, seen[i], 5u, &op);
        for (n = 0; n < 3u; n++) {
            TT_EQ(fired, 0u);
            fired += tyre_hold(&c, &st, &now, 221u, true, 0u, seen[i], 4u, &op);
            fired += tyre_hold(&c, &st, &now, 221u, false, 0u, seen[i], 4u, &op);
        }
        TT_EQ(fired, 1u);
        TT_EQ(op, GESTURE_TYRES);
        fired += tyre_hold(&c, &st, &now, 35u, false, 0u, seen[i], 20u, &op);
        TT_EQ(fired, 1u);
    }
    /* Two with the pedal down and one with it up: neither. */
    {
        compute_t c;
        decode_state_t st;
        uint32_t now = 1000u;

        compute_init(&c);
        decode_init(&st);
        fired = tyre_hold(&c, &st, &now, 221u, false, 0u, d, 5u, &op);
        for (n = 0; n < 2u; n++) {
            fired += tyre_hold(&c, &st, &now, 221u, true, 0u, d, 3u, &op);
            fired += tyre_hold(&c, &st, &now, 221u, false, 0u, d, 3u, &op);
        }
        fired += tyre_hold(&c, &st, &now, 35u, false, 0u, d, 3u, &op);
        fired += tyre_hold(&c, &st, &now, 35u, true, 0u, d, 3u, &op);
        fired += tyre_hold(&c, &st, &now, 35u, false, 0u, d, 3u, &op);
        TT_EQ(fired, 0u);
        /* the engine running, the pedal floored: nothing */
        for (n = 0; n < 5u; n++) {
            fired += tyre_hold(&c, &st, &now, 221u, true, 200u, d, 3u, &op);
            fired += tyre_hold(&c, &st, &now, 221u, false, 200u, d, 3u, &op);
        }
        TT_EQ(fired, 0u);
    }
}

int main(void)
{
    printf("test_compute\n");
    TT_RUN(test_normal_delta);
    TT_RUN(test_wrap_at_32768);
    TT_RUN(test_ignition_off_does_not_produce_a_jump);
    TT_RUN(test_engine_stopped_resets_reference);
    TT_RUN(test_engine_stopped_zeroes_the_flow);
    TT_RUN(test_the_flow_window_is_bucketed);

    TT_RUN(test_below_threshold_is_litres_per_hour);
    TT_RUN(test_at_threshold_switches_unit);
    TT_RUN(test_no_hysteresis);
    TT_RUN(test_clamped_to_999);
    TT_RUN(test_invalid_speed_falls_back_to_flow);
    TT_RUN(test_zero_flow);
    TT_RUN(test_documented_table);

    TT_RUN(test_average_below_minimum_distance_is_zero);
    TT_RUN(test_average_is_a_ratio_of_accumulators);
    TT_RUN(test_idling_does_not_ruin_the_average);

    TT_RUN(test_walking_pace_still_covers_ground);
    TT_RUN(test_a_standing_car_covers_no_distance);

    TT_RUN(test_range_opens_at_the_conservative_default);
    TT_RUN(test_the_trip_cannot_run_away);
    TT_RUN(test_the_trip_cap_also_watches_the_litres);

    TT_RUN(test_range_uses_the_rolling_basis_whatever_the_distance);
    TT_RUN(test_range_basis_is_built_from_kilometres_and_filtered);
    TT_RUN(test_the_range_basis_survives_an_ignition_cycle);
    TT_RUN(test_a_refuelling_keeps_the_rolling_basis);
    TT_RUN(test_a_short_trip_does_not_seed_the_basis);

    TT_RUN(test_drag_model_sits_on_the_warm_free_rev_holds);
    TT_RUN(test_the_rule_zero_at_a_standstill_warm);
    TT_RUN(test_the_rule_zero_at_a_standstill_cold);
    TT_RUN(test_the_rule_covers_a_fast_cold_idle);
    TT_RUN(test_the_rule_holds_while_the_car_is_still_stationary);
    TT_RUN(test_a_released_pedal_shows_nothing_positive);
    TT_RUN(test_engine_braking_shows_below_zero);
    TT_RUN(test_rolling_to_a_stop_fades_to_zero);
    TT_RUN(test_the_braking_fade_ends);
    TT_RUN(test_the_rule_opens_when_moving_with_the_pedal_down);
    TT_RUN(test_the_standstill_threshold_is_not_an_equality);
    TT_RUN(test_torque_above_drag);
    TT_RUN(test_power);
    TT_RUN(test_engine_off_makes_no_torque);
    TT_RUN(test_the_plateau_reproduces_the_rated_power);
    TT_RUN(test_the_plateau_reproduces_the_rated_torque);
    TT_RUN(test_torque_is_published_on_its_grid);
    TT_RUN(test_the_filter_follows_a_step);
    TT_RUN(test_torque_hysteresis_holds_a_wobble);
    TT_RUN(test_a_stop_zeroes_the_shown_values_at_once);
    TT_RUN(test_the_pedal_rest_is_debounced);
    TT_RUN(test_the_pedal_scale);
    TT_RUN(test_the_pedal_creeps_through_its_first_band);
    TT_RUN(test_the_pedal_follows_a_stamp_within_a_second);
    TT_RUN(test_a_repeated_value_is_not_a_step);
    TT_RUN(test_steps_inside_the_deadband_grade_zero);
    TT_RUN(test_the_gate_is_the_torque_rules_gate);
    TT_RUN(test_the_settle_delay_restarts_on_an_excursion);
    TT_RUN(test_a_speed_hanging_over_its_target_is_not_settled);
    TT_RUN(test_a_sick_engine_is_graded_all_the_same);
    TT_RUN(test_the_grade_is_published_at_its_level_after_its_first_steps);
    TT_RUN(test_the_index_puts_the_old_engine_at_a_hundred);
    TT_RUN(test_the_car_leaving_never_counts);
    TT_RUN(test_a_deep_fall_waits_to_see_whether_the_car_leaves);
    TT_RUN(test_the_drives_mean_is_of_the_figure_shown);
    TT_RUN(test_a_new_start_clears_the_grade);
    TT_RUN(test_the_fixtures_grade_exactly_as_the_oracle);
    TT_RUN(test_the_ecu_frame_is_not_known_before_it_comes);
    TT_RUN(test_the_roughness_is_the_seconds_mean_by_cylinder);
    TT_RUN(test_the_shown_roughness_is_the_last_five_seconds);
    TT_RUN(test_a_lost_frame_is_counted);
    TT_RUN(test_misfires_count_only_while_the_ecu_counts);
    TT_RUN(test_the_misfire_window_runs_on_the_road_too);
    TT_RUN(test_the_weakest_cylinder_over_the_idle);
    TT_RUN(test_the_pulls_retard);
    TT_RUN(test_the_knocks_are_the_ecus_own_count);
    TT_RUN(test_the_knocks_saturate_and_turn_over);
    TT_RUN(test_lambda_is_the_tenths_mean);
    TT_RUN(test_the_idles_air_is_learnt_until_an_idle_says_not);
    TT_RUN(test_a_word_never_learnt_is_not_learnt_at_once);
    TT_RUN(test_a_word_of_a_writes_own_is_borne_out_by_an_idle);
    TT_RUN(test_the_air_is_learnt_after_ten_seconds_at_nought);
    TT_RUN(test_the_air_is_not_learnt_after_a_minute_far_under);
    TT_RUN(test_the_air_after_a_write_stop_by_stop);
    TT_RUN(test_what_stood_before_the_first_frame_is_not_counted);
    TT_RUN(test_a_second_needs_both_frames);
    TT_RUN(test_the_whole_drives_misfires);
    TT_RUN(test_the_drives_misfires_a_minute);
    TT_RUN(test_the_first_drive_with_the_frame);
    TT_RUN(test_three_presses_ask_for_the_clearing_once);
    TT_RUN(test_nothing_else_asks_for_the_clearing);
    TT_RUN(test_three_brakes_switch_the_trim_once);
    TT_RUN(test_nothing_else_switches_the_trim);
    TT_RUN(test_three_pulls_switch_the_law_once);
    TT_RUN(test_the_law_goes_off_and_on_again);
    TT_RUN(test_the_law_on_is_the_images_own);
    TT_RUN(test_nothing_else_switches_the_law);
    TT_RUN(test_the_three_gestures_keep_apart);
    TT_RUN(test_the_brake_with_the_accelerator_down_is_the_tyres);
    TT_RUN(test_cranking_is_not_torque);
    TT_RUN(test_the_torque_trim_is_off_by_default);
    TT_RUN(test_the_trim_percent_converts_to_256ths);
    TT_RUN(test_the_trim_moves_the_value_both_ways);
    TT_RUN(test_the_trim_saturates_at_zero_rather_than_wrapping);

    TT_RUN(test_range_ignores_the_slosh);
    TT_RUN(test_range_falls_as_fuel_is_burnt);

    TT_RUN(test_a_silent_bus_invents_no_tank_level);
    TT_RUN(test_a_real_zero_is_still_a_reading);
    TT_RUN(test_first_stable_reading_only_initialises);
    TT_RUN(test_refuelling_clears_the_average);
    TT_RUN(test_refuelling_snaps_the_damped_level);
    TT_RUN(test_a_small_rise_is_not_refuelling);
    TT_RUN(test_sloshing_while_driving_is_ignored);
    TT_RUN(test_a_single_high_reading_is_not_refuelling);
    TT_RUN(test_refuelling_is_detected_across_an_ignition_cycle);
    TT_RUN(test_a_level_found_on_arrival_is_not_a_refuelling);
    TT_RUN(test_a_rise_after_arriving_is_still_a_refuelling);
    TT_RUN(test_a_creeping_car_is_not_at_rest);
    TT_RUN(test_no_fixture_triggers_a_refuelling);
    TT_RUN(test_the_pump_stop_in_35_is_one_refuelling);
    TT_RUN(test_tank_is_damped);

    TT_RUN(test_data_timeout);

    TT_RUN(test_idle_totals);
    TT_RUN(test_idle_instantaneous_flow);
    TT_RUN(test_ign_only_burns_nothing_and_moves_nothing);
    TT_RUN(test_rev3000_totals);
    TT_RUN(test_trip_reset_distance_matches_the_checklist);
    TT_RUN(test_accel_distance_needs_the_corrected_gate);
    TT_RUN(test_restart_detection_covers_the_engine_off_prefix);
    return TT_SUMMARY();
}
