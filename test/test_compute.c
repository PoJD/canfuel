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
    TT_NEAR(compute_idle_rough(&a), 160u, 2u);
    TT_NEAR(compute_idle_rough(&b), 160u, 2u);
}

static void test_steps_inside_the_deadband_grade_zero(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now;

    fresh(&c, &st, &now);
    idle_for(&c, &st, &now, 60000u, 800u, ROUGH_DEADBAND_RPM, 3u);
    TT_EQ(compute_idle_rough(&c), 0u);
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
    TT_EQ(c.health.idle_ms, 0u);

    st.speed_mmh = STANDSTILL_MMH;
    st.throttle = THROTTLE_REST + 1u;               /* pedal: not idle */
    for (i = 0; i < 1000u; i++, now += 10u) {
        compute_on_engine(&c, &st, now);
    }
    TT_EQ(c.health.idle_ms, 0u);

    st.throttle = THROTTLE_REST;                    /* both at rest: idle */
    for (i = 0; i < 1000u; i++, now += 10u) {
        compute_on_engine(&c, &st, now);
    }
    TT_TRUE(c.health.idle_ms > 0u);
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
    TT_EQ(c.health.idle_ms, 0u);
}

/* A grade of too few steps is not published (the owner, 18/12: a figure in
 * about 5 s, not 30). The grade starts as a plain sum, so the first figure
 * it publishes, at IDLE_FIRST_STEPS steps, is already at the idle's level --
 * the old filter from zero read a third of it at one time constant and was
 * withheld for 30 s for that reason. */
static void test_the_grade_is_published_at_its_level_after_its_first_steps(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now;

    fresh(&c, &st, &now);
    TT_EQ(compute_idle_rough(&c), HEALTH_UNKNOWN);
    TT_EQ(compute_idle_health(&c), HEALTH_UNKNOWN);
    TT_EQ(compute_idle_s(&c), 0u);

    /* Settled, but a change every 30 ms gives under IDLE_FIRST_STEPS. */
    idle_for(&c, &st, &now, IDLE_SETTLE_MS + 3000u, 800u, 8u, 3u);
    TT_TRUE(c.health.rough_n > 0u && c.health.rough_n < IDLE_FIRST_STEPS);
    TT_EQ(compute_idle_rough(&c), HEALTH_UNKNOWN);
    TT_EQ(compute_idle_health(&c), HEALTH_UNKNOWN);

    /* A second more: known, and at once at the level of 8 rpm less the
     * 3 rpm deadband, 160 in 1/32 rpm -- the level the filter holds after
     * a minute (test_a_repeated_value_is_not_a_step). */
    idle_for(&c, &st, &now, 1000u, 800u, 8u, 3u);
    TT_TRUE(c.health.rough_n >= IDLE_FIRST_STEPS);
    TT_NEAR(compute_idle_rough(&c), 160u, 2u);
    TT_TRUE(compute_idle_health(&c) != HEALTH_UNKNOWN);
    TT_TRUE(compute_idle_s(&c) < 6u);

    /* Through the gear change at 2**ROUGH_SHIFT and on: the level holds. */
    idle_for(&c, &st, &now, 20000u, 800u, 8u, 3u);
    TT_EQ(c.health.rough_n, 1u << ROUGH_SHIFT);
    TT_NEAR(compute_idle_rough(&c), 160u, 2u);
}

static void test_the_index_puts_the_old_engine_at_a_hundred(void)
{
    compute_t c;

    compute_init(&c);
    c.health.idle_ms = 60000u;
    c.health.rough_n = 1u << ROUGH_SHIFT;
    c.health.rough_acc = (uint32_t)IDLE_ROUGH_100 << ROUGH_OUT_SHIFT;
    TT_EQ(compute_idle_health(&c), 100u);

    c.health.rough_acc = 0u;
    TT_EQ(compute_idle_health(&c), 0u);

    /* Worse than the old engine is allowed and clamps at IDLE_INDEX_MAX; the
     * raw byte saturates at 254 so that 255 keeps meaning "not known". */
    c.health.rough_acc = 0xFFFFFFu;
    TT_EQ(compute_idle_health(&c), IDLE_INDEX_MAX);
    TT_EQ(compute_idle_rough(&c), HEALTH_SAT);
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
    TT_EQ(compute_idle_rough(&c), HEALTH_UNKNOWN);
    TT_EQ(compute_idle_health(&c), HEALTH_UNKNOWN);
    TT_EQ(compute_idle_s(&c), 0u);
}

/* --- the start ------------------------------------------------------------ */

/* Crank at 250 rpm for `crank_ms', fire at 450, fall to `low', recover. */
static void a_start(compute_t *c, decode_state_t *st, uint32_t *now,
                    uint32_t crank_ms, uint16_t low)
{
    uint32_t end = *now + crank_ms;

    st->speed_mmh = 5u;
    st->throttle = THROTTLE_REST;
    while (*now < end) {
        st->rpm_q4 = 250u * 4u;
        compute_on_engine(c, st, *now);
        *now += 10u;
    }
    st->rpm_q4 = 450u * 4u;
    compute_on_engine(c, st, *now);
    *now += 10u;
    st->rpm_q4 = (uint16_t)(low * 4u);
    compute_on_engine(c, st, *now);
    *now += 10u;
    idle_for(c, st, now, 3000u, 900u, 0u, 3u);
}

static void test_a_start_seen_from_rest_is_measured(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now;

    fresh(&c, &st, &now);
    st.clt_c100 = 1200;                             /* 12.00 C */
    a_start(&c, &st, &now, 832u, 331u);

    TT_EQ(c.health.start_crank, 832u >> START_CRANK_SHIFT);     /* 26 */
    TT_EQ(c.health.start_dip, 450u - 331u);
    TT_EQ(c.health.start_clt, 12u + 50u);
    TT_TRUE(c.health.start_seen);
}

/* The one wrong answer that would be believed: a converter that wakes with the
 * starter already turning would time a short crank. So a start is only
 * measured if the engine was seen stopped first. */
static void test_a_start_not_seen_from_rest_is_not_published(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 1000u;

    compute_init(&c);
    decode_init(&st);
    a_start(&c, &st, &now, 832u, 331u);             /* no zero before it */

    TT_EQ(c.health.start_crank, HEALTH_UNKNOWN);
    TT_EQ(c.health.start_dip, HEALTH_UNKNOWN);
    TT_EQ(c.health.start_clt, HEALTH_UNKNOWN);
    TT_TRUE(!c.health.start_seen);
}

/* Coolant that never arrived is not 0 C, and a stall inside the dip window is
 * the whole of the first-firing speed lost. */
static void test_a_stall_and_a_missing_coolant(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now, i;

    fresh(&c, &st, &now);                           /* clt_c100 invalid */
    for (i = 0; i < 50u; i++, now += 10u) {
        st.rpm_q4 = 250u * 4u;
        compute_on_engine(&c, &st, now);
    }
    st.rpm_q4 = 451u * 4u;
    compute_on_engine(&c, &st, now);
    now += 10u;
    TT_EQ(c.health.start_clt, HEALTH_UNKNOWN);
    TT_EQ(c.health.start_dip, HEALTH_UNKNOWN);      /* still measuring */

    engine_off(&c, &st, &now);                      /* died */
    TT_EQ(c.health.start_dip, HEALTH_SAT);          /* 451 lost, saturated */
}

/* --- the knock control's retard through a pull: 0x605 b6, 0x606 b6 ------ */

/* One 0x280 frame of a pull, through decode_frame() as the car sends it:
 * 5,000 rpm, the throttle byte, b1 = 150 and b4 = 150 + d. The twin is
 * tools/test_idledips.py, KnockControl: the same frames, the same numbers. */
static void knock_in(compute_t *c, decode_state_t *st, uint32_t *now,
                     uint8_t throttle, int d)
{
    uint8_t f[8] = { 0u, 150u, 0x20u, 0x4Eu, 0u, 0u, 0u, 0u };

    f[4] = (uint8_t)(150 + d);
    f[5] = throttle;
    (void)decode_frame(st, CAN_ID_ENGINE, f, 8u);
    compute_on_engine(c, st, *now);
    *now += 10u;
}

/* n frames with the pedal on the floor and b4 - b1 = d throughout. */
static void knock_flat(compute_t *c, decode_state_t *st, uint32_t *now,
                       unsigned n, int d)
{
    while (n--) {
        knock_in(c, st, now, 218u, d);
    }
}

/* n rounds of four frames, one of them `bits` over the other three: one
 * cylinder's spark behind the others', the shape a knock retard has on the
 * bus (docs/firmware/can-decoding.md, "The knock control's retard on
 * 0x280"). A last frame after the rounds closes the last spike. */
static void knock_rounds(compute_t *c, decode_state_t *st, uint32_t *now,
                         unsigned n, int bits)
{
    while (n--) {
        knock_flat(c, st, now, 3u, 0);
        knock_in(c, st, now, 218u, bits);
    }
    knock_in(c, st, now, 218u, 0);
}

static uint8_t knocks_of(const compute_t *c)
{
    hist_record_t h;
    compute_hist(c, &h);
    return h.knocks;
}

/* "Not known" until the first pull of the drive has been read, which is a
 * second of full throttle; from then a clean drive reads zero, and zero is
 * what the owner reads as clean. */
static void test_the_knock_figures_are_unknown_until_a_pull_is_read(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0u;

    compute_init(&c);
    decode_init(&st);
    TT_EQ(compute_knock_retard(&c), HEALTH_UNKNOWN);
    TT_EQ(knocks_of(&c), HEALTH_UNKNOWN);

    /* Part throttle never starts a pull. */
    while (now < 5000u) {
        knock_in(&c, &st, &now, KNOCK_PULL_THROTTLE - 1u, 0);
    }
    TT_EQ(compute_knock_retard(&c), HEALTH_UNKNOWN);

    knock_flat(&c, &st, &now, KNOCK_HOLD_FRAMES - 1u, 0);
    TT_EQ(compute_knock_retard(&c), HEALTH_UNKNOWN);
    TT_EQ(knocks_of(&c), HEALTH_UNKNOWN);
    knock_flat(&c, &st, &now, 1u, 0);
    TT_EQ(compute_knock_retard(&c), 0u);
    TT_EQ(knocks_of(&c), 0u);

    knock_flat(&c, &st, &now, 2000u, 0);
    TT_EQ(compute_knock_retard(&c), 0u);
    TT_EQ(knocks_of(&c), 0u);
}

/* A retard is present once its spikes have come often enough -- the fifth
 * of five rounds of four in a row -- and is one knock however long it then
 * lasts and decays; after it has run out, the next is another. */
static void test_a_knock_in_a_pull_is_counted_once_with_its_size(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0u;

    compute_init(&c);
    decode_init(&st);
    knock_flat(&c, &st, &now, KNOCK_HOLD_FRAMES, 0);

    knock_rounds(&c, &st, &now, 4u, 5);
    TT_EQ(compute_knock_retard(&c), 0u);        /* four spikes: not yet */
    TT_EQ(knocks_of(&c), 0u);
    knock_rounds(&c, &st, &now, 2u, 5);
    TT_EQ(compute_knock_retard(&c), 0x55u);
    TT_EQ(knocks_of(&c), 1u);

    /* It stays, then decays a bit at a time: still the one knock. */
    knock_rounds(&c, &st, &now, 50u, 5);
    knock_rounds(&c, &st, &now, 10u, 4);
    knock_rounds(&c, &st, &now, 10u, 3);
    knock_rounds(&c, &st, &now, 10u, 2);
    TT_EQ(compute_knock_retard(&c), 0x55u);
    TT_EQ(knocks_of(&c), 1u);

    /* Gone for longer than the count holds, then a second, smaller one. */
    knock_flat(&c, &st, &now, KNOCK_CEIL, 0);
    knock_rounds(&c, &st, &now, 5u, 3);
    TT_EQ(compute_knock_retard(&c), 0x55u);     /* the largest stays    */
    TT_EQ(knocks_of(&c), 2u);
}

/* A knock on top of a retard still decaying shows as the spike growing:
 * KNOCK_STEP bits over the size the last was counted at is another knock,
 * one bit is the same one. */
static void test_a_larger_retard_on_top_is_another_knock(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0u;

    compute_init(&c);
    decode_init(&st);
    knock_flat(&c, &st, &now, KNOCK_HOLD_FRAMES, 0);
    knock_rounds(&c, &st, &now, 6u, 3);
    TT_EQ(knocks_of(&c), 1u);
    knock_rounds(&c, &st, &now, 3u, 4);
    TT_EQ(knocks_of(&c), 1u);
    TT_EQ(compute_knock_retard(&c), 0x44u);
    knock_rounds(&c, &st, &now, 3u, 5);
    TT_EQ(knocks_of(&c), 2u);
    knock_rounds(&c, &st, &now, 3u, 6);
    TT_EQ(knocks_of(&c), 2u);                   /* 6 < 5 + KNOCK_STEP   */
    knock_rounds(&c, &st, &now, 3u, 7);
    TT_EQ(knocks_of(&c), 3u);
    TT_EQ(compute_knock_retard(&c), 0x77u);
}

/* What is not a knock: a spike or two alone, a difference that stands on
 * every frame (the four's mean retard against the spark of all four alike),
 * one bit of ripple, and a difference outside what a retard can be -- which
 * also takes its neighbours out. */
static void test_what_is_not_a_knock(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0u;
    unsigned i;

    compute_init(&c);
    decode_init(&st);
    knock_flat(&c, &st, &now, KNOCK_HOLD_FRAMES, 0);

    knock_rounds(&c, &st, &now, 2u, 9);         /* two spikes            */
    knock_flat(&c, &st, &now, 200u, 0);
    knock_flat(&c, &st, &now, 500u, 6);         /* a standing difference */
    knock_flat(&c, &st, &now, 500u, -4);
    knock_rounds(&c, &st, &now, 100u, 1);       /* one bit of ripple     */
    for (i = 0; i < 100u; i++) {                /* out of range above    */
        knock_flat(&c, &st, &now, 3u, 0);
        knock_in(&c, &st, &now, 218u, (int)(KNOCK_D_SPAN - KNOCK_D_BIAS) + 1);
    }
    for (i = 0; i < 100u; i++) {                /* and below             */
        knock_flat(&c, &st, &now, 3u, 0);
        knock_in(&c, &st, &now, 218u, -(int)KNOCK_D_BIAS - 1);
    }
    TT_EQ(compute_knock_retard(&c), 0u);
    TT_EQ(knocks_of(&c), 0u);

    /* The edges of the range are read. */
    knock_rounds(&c, &st, &now, 5u, (int)(KNOCK_D_SPAN - KNOCK_D_BIAS));
    TT_EQ(knocks_of(&c), 1u);
    TT_EQ(compute_knock_retard(&c), 0xEEu);     /* 30 bits: saturated    */
}

/* The first second of a pull is not read -- the tip-in, where the stored
 * retard is put back -- and lifting the pedal ends the pull: the next one
 * waits its second again and starts its count from nothing. */
static void test_the_first_second_and_a_lift_are_not_read(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0u;

    compute_init(&c);
    decode_init(&st);
    knock_rounds(&c, &st, &now, 24u, 8);        /* 97 frames, all in the hold */
    knock_flat(&c, &st, &now, 3u, 0);
    TT_EQ(compute_knock_retard(&c), 0u);
    TT_EQ(knocks_of(&c), 0u);

    /* Four rounds, a lift of one frame, four rounds: eight spikes that are
     * not five in one pull. */
    knock_rounds(&c, &st, &now, 4u, 8);
    knock_in(&c, &st, &now, KNOCK_PULL_THROTTLE - 1u, 0);
    knock_flat(&c, &st, &now, KNOCK_HOLD_FRAMES, 0);
    knock_rounds(&c, &st, &now, 4u, 8);
    TT_EQ(compute_knock_retard(&c), 0u);
    TT_EQ(knocks_of(&c), 0u);
}

/* PullRetard is the pull now running or last finished and starts from zero
 * when the next is read; DrvRetard and Knocks are the drive's. */
static void test_pull_retard_is_the_pull_and_drv_retard_the_drive(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0u;

    compute_init(&c);
    decode_init(&st);
    knock_flat(&c, &st, &now, KNOCK_HOLD_FRAMES, 0);
    knock_rounds(&c, &st, &now, 5u, 6);
    TT_EQ(compute_knock_retard(&c), 0x66u);

    /* Off the pedal: the last pull's figure is held ... */
    while (now < 60000u) {
        knock_in(&c, &st, &now, 60u, 0);
    }
    TT_EQ(compute_knock_retard(&c), 0x66u);

    /* ... through the next pull's first second, and cleared when it is read. */
    knock_flat(&c, &st, &now, KNOCK_HOLD_FRAMES - 1u, 0);
    TT_EQ(compute_knock_retard(&c), 0x66u);
    knock_flat(&c, &st, &now, 1u, 0);
    TT_EQ(compute_knock_retard(&c), 0x60u);
    knock_rounds(&c, &st, &now, 5u, 2);
    TT_EQ(compute_knock_retard(&c), 0x62u);
    TT_EQ(knocks_of(&c), 2u);
}

/* Knocks stops at KNOCK_COUNT_MAX and never wraps into "not known". */
static void test_the_knock_count_saturates_short_of_unknown(void)
{
    compute_t c;
    decode_state_t st;
    uint32_t now = 0u;
    unsigned i;

    compute_init(&c);
    decode_init(&st);
    for (i = 0; i < KNOCK_COUNT_MAX + 20u; i++) {
        knock_flat(&c, &st, &now, KNOCK_HOLD_FRAMES, 0);
        knock_rounds(&c, &st, &now, 5u, 3);
        knock_in(&c, &st, &now, 60u, 0);
        if (i == 99u) {
            TT_EQ(knocks_of(&c), 100u);
        }
    }
    TT_EQ(knocks_of(&c), KNOCK_COUNT_MAX);
    TT_EQ(compute_knock_retard(&c), 0x33u);
}

/* The fixtures with pulls, against the oracle: tools/idledips.py's
 * knock_summary(), whose twin test is KnockControl in tools/test_idledips.py;
 * the host diff checks every other timestamped log. `19` and `54` are drives
 * on the 2018 remap with knocks in most pulls, `24` has one pull with a
 * retard and `31` three clean ones, `50` a single retard of over 14 bits
 * that stayed after a gear change, and `18` never saw the pedal on the
 * floor. */
static void test_the_fixtures_knock_exactly_as_the_oracle(void)
{
    static const struct {
        const char *name;
        uint8_t retard, knocks;
    } want[] = {
        { "18_coldstart_z1.txt",      0xFFu, 255u },
        { "19_postfix_drive_z1.txt",  0xE4u,  15u },
        { "24_mafswap_drive_z1.txt",  0x70u,   2u },
        { "31_step4_drive_z1.txt",    0x00u,   0u },
        { "50_queue_drive_z1.txt",    0xEEu,   1u },
        { "54_8z_first_drive_z1.txt", 0xEEu,  33u },
    };
    size_t i;

    for (i = 0; i < sizeof want / sizeof want[0]; i++) {
        replay_result_t r;

        TT_TRUE(replay_log(want[i].name, &r));
        TT_EQ(compute_knock_retard(&r.cp), want[i].retard);
        TT_EQ(knocks_of(&r.cp), want[i].knocks);
    }
}

/* The fixtures, against the oracle. The same numbers as
 * tools/test_idledips.py's HealthAgainstTheFixtures, which is the twin; the
 * host diff checks every other timestamped log. 18 is the start that nearly
 * died, 19 the one after the repair, and 09/11/12 the pre-repair idles the
 * scale is anchored on. */
static void test_the_fixtures_grade_exactly_as_the_oracle(void)
{
    static const struct {
        const char *name;
        uint32_t rough, crank, dip, clt;
    } want[] = {
        { "09_idle_60s_z1.txt",       72u, 255u, 255u, 255u },
        { "11_idle_noac_z1.txt",      35u, 255u, 255u, 255u },
        { "12_idle_ac_z1.txt",        23u, 255u, 255u, 255u },
        { "17_drive_property_z1.txt", 44u, 255u, 255u, 255u },
        { "18_coldstart_z1.txt",      85u,  38u, 141u,  66u },
        { "19_postfix_drive_z1.txt",  94u,  26u, 118u,  62u },
        { "24_mafswap_drive_z1.txt",  54u,  27u,   0u,  77u },
    };
    size_t i;

    for (i = 0; i < sizeof want / sizeof want[0]; i++) {
        replay_result_t r;

        TT_TRUE(replay_log(want[i].name, &r));
        TT_EQ(((r.cp.health.rough_n < (1u << ROUGH_SHIFT))
               ? r.cp.health.rough_acc << 1 : r.cp.health.rough_acc)
              >> ROUGH_OUT_SHIFT, want[i].rough);
        TT_EQ(r.cp.health.start_crank, want[i].crank);
        TT_EQ(r.cp.health.start_dip, want[i].dip);
        TT_EQ(r.cp.health.start_clt, want[i].clt);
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
    TT_RUN(test_the_grade_is_published_at_its_level_after_its_first_steps);
    TT_RUN(test_the_index_puts_the_old_engine_at_a_hundred);
    TT_RUN(test_a_new_start_clears_the_grade);
    TT_RUN(test_a_start_seen_from_rest_is_measured);
    TT_RUN(test_a_start_not_seen_from_rest_is_not_published);
    TT_RUN(test_a_stall_and_a_missing_coolant);
    TT_RUN(test_the_fixtures_grade_exactly_as_the_oracle);
    TT_RUN(test_the_knock_figures_are_unknown_until_a_pull_is_read);
    TT_RUN(test_a_knock_in_a_pull_is_counted_once_with_its_size);
    TT_RUN(test_a_larger_retard_on_top_is_another_knock);
    TT_RUN(test_what_is_not_a_knock);
    TT_RUN(test_the_first_second_and_a_lift_are_not_read);
    TT_RUN(test_pull_retard_is_the_pull_and_drv_retard_the_drive);
    TT_RUN(test_the_knock_count_saturates_short_of_unknown);
    TT_RUN(test_the_fixtures_knock_exactly_as_the_oracle);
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
