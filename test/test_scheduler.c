/* test_scheduler.c -- the core driven the way main.c drives it, not the way
 * the other tests drive it.
 *
 * WHY THIS FILE EXISTS. Every other test here, and tools/replay.py with it,
 * feeds the core off the 0x480 frames: one compute_tick() per fuel frame,
 * ~38 ms apart. The firmware does not. It calls compute_tick() on every pass
 * of a scheduler that comes round every ~100 us, and that difference can
 * hide a 6.4 % under-reading of every distance
 * the device would have reported -- while the C and the Python agreed with
 * each other exactly, because they shared the fault.
 *
 * So the properties below are deliberately of a kind that CANNOT be checked
 * against the Python reference, because a shared oracle is exactly what let
 * that through:
 *
 *   - the answer must not depend on how often the core is called
 *   - total_ul must be the sum of the deltas, computed a second way
 *   - the EEPROM blindness must cost no fuel at all, which
 *     main.c asserts in a comment and nothing has ever tested
 *
 * sched.h is the harness. Only the timestamped fixtures can be used: a clock
 * synthesised from the frames would defeat the whole point.
 */

#include "compute.h"
#include "config.h"
#include "decode.h"
#include "persist.h"
#include "replay_core.h"
#include "sched.h"
#include "tt.h"

/* Six minutes of real driving with adapter timestamps -- the only fixture
 * long enough for the 1 s slot and the EEPROM interval to matter. */
#define DRIVE   "17_drive_property_z1.txt"

static sched_result_t run_opts(const char *log, sched_opts_t o)
{
    sched_result_t r;
    TT_TRUE(sched_run(log, o, &r));
    return r;
}

static sched_result_t run(const char *log, uint32_t tick_ms, bool eeprom)
{
    sched_opts_t o;
    memset(&o, 0, sizeof o);
    o.tick_ms = tick_ms;
    o.jitter_ms = 0;
    o.eeprom_writes = eeprom;
    return run_opts(log, o);
}

/* ===================================================================== *
 *  THE PROPERTY THAT WOULD HAVE CAUGHT IT.
 *
 *  The core is offered the clock at 1 ms, at 10 ms and at 100 ms over the
 *  same recording. The fuel total is absolute, so it must come out
 *  IDENTICAL; the distance is integrated, so it may differ only by how
 *  finely the speed was sampled -- never by the millimetre the division
 *  would throw away on every single call.
 *
 *  Before DIST_TICK_MS and the carried remainder, the 1 ms run reported
 *  about 6 % less distance than the 100 ms one on this fixture. Nothing in
 *  the suite could see it.
 * ===================================================================== */
static void test_answers_do_not_depend_on_the_tick_rate(void)
{
    sched_result_t fast = run(DRIVE, 1, false);
    sched_result_t mid  = run(DRIVE, 10, false);
    sched_result_t slow = run(DRIVE, 100, false);

    /* The counter is absolute: every pass reads the same 0x480 values in the
     * same order, so this is exact or something is wrong with the rule. */
    TT_EQ(mid.cp.total_ul, fast.cp.total_ul);
    TT_EQ(slow.cp.total_ul, fast.cp.total_ul);

    /* Distance: 0.5 % between the extremes. What is left is the sampling of
     * a changing speed -- a 100 ms step integrates the speed at the end of
     * the step over the whole step -- and NOT truncation, which is what the
     * carried remainder removed. */
    TT_TRUE(fast.cp.total_mm > 0);
    TT_NEAR(mid.cp.total_mm, fast.cp.total_mm, fast.cp.total_mm / 200u);
    TT_NEAR(slow.cp.total_mm, fast.cp.total_mm, fast.cp.total_mm / 200u);

    /* And the 1 ms run must not be the LOW one, which is the signature of the
     * fault: truncation always loses, so it can only ever bias downwards. */
    TT_TRUE(fast.cp.total_mm + fast.cp.total_mm / 500u >= mid.cp.total_mm);
}

/* The loop is not a timer, so neither is this. A pass of main.c takes between
 * 50 and 130 us depending on how many frames were waiting, and every hundredth
 * one carries the whole transmit slot -- an irregularity of a factor of thirty.
 * A property that holds on a regular grid and fails off it is not a property,
 * and an integrator that only works when its steps are equal is a bug waiting
 * for a busy bus. */
static void test_an_irregular_tick_changes_nothing(void)
{
    sched_opts_t o;
    sched_result_t even = run(DRIVE, 1, false);
    sched_result_t rough;

    memset(&o, 0, sizeof o);
    o.tick_ms = 1;
    o.jitter_ms = 30;                   /* 1 to 31 ms between passes */
    o.eeprom_writes = false;
    rough = run_opts(DRIVE, o);

    TT_EQ(rough.cp.total_ul, even.cp.total_ul);
    TT_NEAR(rough.cp.total_mm, even.cp.total_mm, even.cp.total_mm / 200u);
    TT_EQ(rough.cp.refuels, even.cp.refuels);
}

/* total_ul computed a second way, from the same frames, by code that repeats
 * the restart rule but not the arithmetic. If compute_on_fuel ever counted a
 * delta twice, dropped one, or applied the modulo differently, this diverges
 * and no fixture number has to be updated to notice. */
static void test_the_total_is_the_sum_of_the_deltas(void)
{
    sched_result_t r = run(DRIVE, 1, false);
    TT_EQ(r.cp.refuels, 0);             /* or the total would have been cleared */
    TT_EQ(r.cp.total_ul, r.counter_sum_ul);
    TT_TRUE(r.cp.total_ul > 0);
}

/* ===================================================================== *
 *  main.c claims the EEPROM write is free, and until now
 *  that claim was a comment:
 *
 *    "the counter delta is (new - old) mod 32768, so a gap in the frames
 *     costs nothing at all; the next 0x480 accounts for everything burned
 *     during the write"
 *
 *  Here the write really does block for 48 ms and the frames that arrive
 *  behind it really are thrown away, exactly as the module would. The fuel
 *  total has to come out to the microlitre.
 * ===================================================================== */
static void test_eeprom_blindness_costs_no_fuel(void)
{
    sched_result_t quiet   = run(DRIVE, 1, false);
    sched_result_t writing = run(DRIVE, 1, true);

    /* The simulation has to have actually lost something, or this proves
     * nothing. Six minutes is five writes, ~17 frames each. */
    TT_TRUE(writing.frames_lost > 50);
    TT_TRUE(writing.frames_seen < quiet.frames_seen);

    /* And yet: not one microlitre. */
    TT_EQ(writing.cp.total_ul, quiet.cp.total_ul);

    /* Distance is integrated against the clock rather than against frame
     * arrivals, and the clock keeps running through the write, so it survives
     * too -- but the speed it integrates is 48 ms stale, so this one is a
     * tolerance rather than an equality. */
    TT_NEAR(writing.cp.total_mm, quiet.cp.total_mm, quiet.cp.total_mm / 200u);
}

/* The refuelling rule under the real scheduler, where the tank is sampled by
 * elapsed time rather than by frame arrival and the EEPROM write puts a 48 ms
 * hole in the samples. A false positive wipes an average the driver has
 * watched for 600 km.
 *
 * ONE LOG, not five. The sweep over every fixture lives in
 * test_compute.c and is the broader check; what this adds is the driver, and
 * the driver does not become more convincing by being run five times. */
static void test_no_refuelling_under_the_scheduler(void)
{
    sched_result_t r = run(DRIVE, 1, true);
    TT_EQ(r.cp.refuels, 0);
}

/* Every value that reached a frame during six minutes of driving, checked
 * against the range its gauge can show. test_txframes.c does this for ONE
 * gather at the end of each log; this does it for all 3,600 of them, at the
 * rate the display really sees -- the harness carries the extremes so the
 * claim in the name is the claim the code makes. */
static void test_every_gather_stays_inside_the_gauges(void)
{
    /* A one millisecond tick rather than ten, because the transmit slot is
     * 20 ms (25 until version 4.0) and a missed slot is dropped rather than
     * caught up: a coarse tick lands the slot late and quietly costs
     * gathers. The device passes every ~100 us, so one is the honest
     * end of the range to check the gauges at. */
    sched_result_t r = run(DRIVE, 1, false);

    TT_TRUE(r.gathers > 3000);
    TT_TRUE(r.max_fuel_now_d <= FUELNOW_CLAMP_D);
    TT_TRUE(r.max_fuel_avg_d <= FUELNOW_CLAMP_D);
    /* Range is a uint16 on the wire and the tank is under 60 l, so anything
     * above a few thousand kilometres means the basis collapsed towards zero
     * rather than that the car became efficient. */
    TT_TRUE(r.max_range_km < 3000u);
    /* And the extremes were actually reached, or the three lines above are
     * checking that zero is small. */
    TT_TRUE(r.max_fuel_now_d > 0);
    TT_TRUE(r.max_range_km > 0);
}

/* A pass that does nothing must change nothing. main.c calls compute_tick()
 * thousands of times a second and the overwhelming majority of those calls
 * have to be pure no-ops -- if one of them moved an accumulator by a bit, the
 * error would scale with the loop rate rather than with the car. */
static void test_a_pass_with_no_time_in_it_changes_nothing(void)
{
    compute_t a, b;
    decode_state_t st;
    uint32_t now = 100000;
    int i;

    compute_init(&a);
    decode_init(&st);
    st.speed_valid = true;
    st.speed_mmh = 50000;
    st.tank_l = 30;
    st.tank_valid = true;

    compute_tick(&a, &st, now);         /* the first call only starts the clock */
    now += 1000;
    compute_tick(&a, &st, now);         /* and this one does the work */

    b = a;
    for (i = 0; i < 100; i++) {
        compute_tick(&b, &st, now);     /* same millisecond, a hundred times */
    }
    TT_EQ(memcmp(&a, &b, sizeof a), 0);
}

/* --- a bus that says nothing at all -------------------------------------- */

/* Loopback on a desk: the module receives only the frames it sent itself,
 * which match none of the six acceptance filters, so decode_frame() is never
 * called. Every accumulator must stay exactly where compute_init() left it,
 * and NOTHING may reach the EEPROM.
 *
 * The two halves of that are separately easy to get wrong and were: the core
 * latched a tank baseline out of decode_init()'s zeroes, which made the
 * record non-empty, which sent a fabricated level into the ring on a bench
 * where nobody had said anything about a tank. Neither the fixtures nor the
 * Python reference can express this -- both replay a car that was talking. */

#define SILENT_EEPROM_BYTES (PERSIST_SLOTS * PERSIST_RECORD_BYTES)
static uint8_t  silent_cell[SILENT_EEPROM_BYTES];
static unsigned silent_writes;

static uint8_t silent_read(uint16_t addr, void *ctx)
{
    (void)ctx;
    return addr < SILENT_EEPROM_BYTES ? silent_cell[addr] : 0xFFu;
}

static void silent_write(uint16_t addr, uint8_t value, void *ctx)
{
    (void)ctx;
    if (addr < SILENT_EEPROM_BYTES) {
        silent_cell[addr] = value;
        silent_writes++;
    }
}

static void test_a_silent_bus_reaches_the_eeprom_not_at_all(void)
{
    persist_backend_t be;
    persist_t      ps;
    persist_record_t rec;
    decode_state_t st;
    compute_t      cp;
    uint32_t now, last_slow = 0;

    memset(silent_cell, 0xFF, sizeof silent_cell);
    silent_writes = 0;
    be.read = silent_read;
    be.write = silent_write;
    be.ctx = NULL;

    decode_init(&st);
    compute_init(&cp);
    TT_FALSE(persist_load(&ps, &be, &rec));     /* virgin part */

    /* main.c's loop, with no frames ever delivered. Five minutes of it, which
     * is fifteen chances at PERSIST_INTERVAL_MS. */
    for (now = 0; now <= 300000u; now += 1u) {
        compute_tick(&cp, &st, now);

        if ((uint32_t)(now - last_slow) >= (uint32_t)TX_SLOW_MS) {
            last_slow = now;
            rec.total_ul          = cp.total_ul;
            rec.total_mm          = cp.total_mm;
            rec.tank_stable_l     = cp.tank_stable_l;
            rec.tank_stable_valid = cp.tank_stable_valid;
            TT_FALSE(persist_save(&ps, &rec, now));
        }
    }

    TT_EQ(cp.total_ul, 0);
    TT_EQ(cp.total_mm, 0);
    TT_FALSE(cp.tank_stable_valid);
    TT_EQ(silent_writes, 0u);
    TT_EQ(silent_cell[0], 0xFFu);               /* the ring is still erased */
    TT_FALSE(persist_load(&ps, &be, &rec));     /* and still reads as virgin */
}

/* NO TWO OF OUR FRAMES MAY LEAVE IN ONE PASS, and this is the only place that
 * can hold it. The unit tests take one module and feed it inputs; this is a
 * property of the schedule itself, and it was bought with a bench measurement
 * rather than reasoning: a receiver with two buffers loses whichever of our
 * frames lands third on the wire, silently and on an empty bus. config.h
 * carries the measurement and DS39977C 27.6.3 carries why the wire order is
 * not the order of the send calls.
 *
 * Rates are checked alongside it because the cheap way to pass the first half
 * is to stop sending things. */
/* The ECU's frame the way main.c drives it: added on every pass, its second
 * closed in TX_SLOT_HEALTH on the device's clock and its tenth in every
 * TX_SUB_LAMBDA slot, and the EEPROM write blinding the receiver every
 * PERSIST_INTERVAL_MS -- except while the pedal is on the floor
 * (PULL_RUNNING), since the knocks read neighbouring pages. On `91`, the
 * first drive on an image that sends the frame running, the knocks and the
 * pulls' retard are the replay's to the bit, the weakest cylinder the same,
 * the drive's misfires within one of it, and each cylinder's within two.
 * Two because a second's misfires count only if the whole second counted,
 * so where the second closes moves a few across that edge: the replay's own
 * cylinder 1 reads 6, 4 or 4 as its second is started 0, 200 or 600 ms
 * later on the same log (measured 19/12/2026, version 4.0's 20 ms slots,
 * when the device's phase gave 4). It is the phase, not a frame lost: the
 * scheduler read the same with and without the EEPROM writes. */
static void test_the_ecu_frame_survives_the_scheduler(void)
{
    sched_result_t s = run("91_wot3tel2b_z1.txt", 1, true);
    replay_result_t r;
    hist_record_t hs_, hr;
    uint8_t cyl;

    TT_TRUE(replay_log("91_wot3tel2b_z1.txt", &r));
    TT_TRUE(s.frames_lost > 0u);
    TT_EQ(s.cp.tel.knocks, r.cp.tel.knocks);
    TT_EQ(s.cp.tel.drv_ret, r.cp.tel.drv_ret);
    TT_EQ(s.cp.tel.drv_cyl, r.cp.tel.drv_cyl);
    compute_hist(&s.cp, &hs_);
    compute_hist(&r.cp, &hr);
    TT_EQ(hs_.weak_cyl, hr.weak_cyl);
    TT_NEAR(hs_.misf, hr.misf, 1u);
    TT_NEAR(hs_.misf_all, hr.misf_all, 2u);
    for (cyl = 1u; cyl <= 4u; cyl++) {
        TT_NEAR(compute_tel_drv_misf(&s.cp, cyl),
                compute_tel_drv_misf(&r.cp, cyl), 2u);
    }
    TT_TRUE(s.sends_by[SCHED_TX_LAMBDA] > s.sends_by[SCHED_TX_FUEL] - 2u);
}

static void test_never_two_frames_in_one_pass(void)
{
    sched_result_t r = run(DRIVE, 1, true);
    uint32_t seconds = r.span_ms / 1000u;

    TT_EQ(r.two_in_one_pass, 0u);

    /* Every frame the schedule owes, within the slack a 20 ms slot and a
     * blocking EEPROM write leave. Ten a second for the four fast ones
     * (0x60B since version 4.0), one a second for the slow ones. */
    TT_TRUE(r.sends_by[SCHED_TX_FUEL]   > seconds * 9u);
    TT_TRUE(r.sends_by[SCHED_TX_ENGINE] > seconds * 9u);
    TT_TRUE(r.sends_by[SCHED_TX_AIR]    > seconds * 9u);
    TT_TRUE(r.sends_by[SCHED_TX_TRIP]   > seconds - 2u);
    TT_TRUE(r.sends_by[SCHED_TX_DIAG]   > seconds - 2u);
    TT_TRUE(r.sends_by[SCHED_TX_HEALTH] > seconds - 2u);
    TT_TRUE(r.sends_by[SCHED_TX_ROUGH]  > seconds - 2u);
    TT_TRUE(r.sends_by[SCHED_TX_MISF]   > seconds - 2u);
    TT_TRUE(r.sends_by[SCHED_TX_KNOCK]  > seconds - 2u);
    TT_TRUE(r.sends_by[SCHED_TX_LAMBDA] > seconds * 9u);
    TT_TRUE(r.sends_by[SCHED_TX_DRIVE]  > seconds - 2u);

    /* And the gap that the whole arrangement exists to create. One slot, less
     * whatever the tick quantises away. */
    TT_TRUE(r.min_send_gap_ms >= (uint32_t)TX_SLOT_MS - 1u);
}

/* ===================================================================== *
 *  CylConfig, 0x607 b5-b6, from the status of 0x6B2 (version 5.0).
 *
 *  No capture holds a -tel6 image's status, so sched.h puts the contract's
 *  own frames (aqyecu's docs/audit/engine-health/AQY-tel6-CylConfig.md)
 *  among a recorded drive's, every 160 ms as the ECU sends them, and they
 *  go the device's whole way: decode_frame(), the age on reception, the
 *  EEPROM write's blindness, the age again before 0x607, txframes_knock().
 *  test_cylconfig.c holds the rule frame by frame; here it is the schedule
 *  it has to live in.
 * ===================================================================== */
#define TEL_DRIVE   "91_wot3tel2b_z1.txt"

static const uint8_t k_cyl_a[8] =       /* SAVED, locked: 5735 */
    { 0x66, 0x2A, 0x80, 0x88, 0x86, 0x82, 0x09, 0xCD };
static const uint8_t k_cyl_image[8] =   /* release 2's own: 7535 */
    { 0x60, 0x2A, 0x82, 0x88, 0x86, 0x80, 0x00, 0xD0 };

static sched_opts_t cyl_opts(uint32_t tick_ms, bool eeprom,
                             const uint8_t *frame)
{
    sched_opts_t o;

    memset(&o, 0, sizeof o);
    o.tick_ms = tick_ms;
    o.eeprom_writes = eeprom;
    o.cyl_period_ms = 160u;
    memcpy(o.cyl_frame, frame, 8u);
    return o;
}

/* Every 0x607 of the drive carries the number, from the first one on -- two
 * statuses are in by the time slot 22 comes -- through every EEPROM write
 * and at any tick; and the frame's other six bytes are, 0x607 for 0x607,
 * what they are with no status on the bus at all. */
static void test_cylconfig_rides_every_0x607(void)
{
    sched_result_t plain = run(TEL_DRIVE, 1, true);
    sched_result_t s;
    sched_opts_t o;

    TT_EQ(plain.cyl_known, 0u);
    TT_TRUE(plain.cyl_unknown > 100u);
    TT_EQ(plain.cyl_unknown, plain.sends_by[SCHED_TX_KNOCK]);

    s = run_opts(TEL_DRIVE, cyl_opts(1, true, k_cyl_a));
    TT_TRUE(s.frames_lost > 0u);        /* the writes did happen ...      */
    TT_TRUE(s.cyl_lost > 0u);           /* ... and took statuses with them */
    TT_EQ(s.cyl_unknown, 0u);
    TT_EQ(s.cyl_known, s.sends_by[SCHED_TX_KNOCK]);
    TT_EQ(s.cyl_word_min, 5735u + WIRE_BIAS);
    TT_EQ(s.cyl_word_max, 5735u + WIRE_BIAS);
    TT_EQ(s.knock_hash, plain.knock_hash);
    TT_EQ(s.sends, plain.sends);
    TT_EQ(s.two_in_one_pass, 0u);
    TT_EQ(s.cp.total_ul, plain.cp.total_ul);
    TT_EQ(s.cp.tel.knocks, plain.cp.tel.knocks);

    s = run_opts(TEL_DRIVE, cyl_opts(10, false, k_cyl_image));
    TT_EQ(s.cyl_unknown, 0u);
    TT_EQ(s.cyl_word_min, 7535u + WIRE_BIAS);
    TT_EQ(s.cyl_word_max, 7535u + WIRE_BIAS);

    o = cyl_opts(1, true, k_cyl_image);
    o.jitter_ms = 30;                   /* 1 to 31 ms between passes */
    s = run_opts(TEL_DRIVE, o);
    TT_EQ(s.cyl_unknown, 0u);
    TT_EQ(s.cyl_word_min, 7535u + WIRE_BIAS);
    TT_EQ(s.cyl_word_max, 7535u + WIRE_BIAS);
}

/* The ECU stops reporting while the converter goes on sending: the last
 * 0x607 with the number left no later than CYL_AGE_MS after the last
 * status, and every one after it reads "not known". And one that starts
 * late -- the converter up before the ECU -- reads "not known" until then,
 * the number from the next 0x607 on. */
static void test_cylconfig_goes_with_the_status(void)
{
    sched_opts_t o = cyl_opts(1, true, k_cyl_a);
    sched_result_t s;
    size_t all;

    o.cyl_until_ms = 60000u;
    s = run_opts(TEL_DRIVE, o);
    all = s.sends_by[SCHED_TX_KNOCK];
    TT_TRUE(s.cyl_known >= 59u && s.cyl_known <= 61u);
    TT_EQ(s.cyl_known + s.cyl_unknown, all);
    TT_TRUE(s.cyl_last_ms < 60000u + CYL_AGE_MS);
    TT_TRUE(s.cyl_last_ms > 60000u - 1100u);
    TT_EQ(s.cyl_word_max, 5735u + WIRE_BIAS);

    o = cyl_opts(1, true, k_cyl_a);
    o.cyl_from_ms = 60000u;
    s = run_opts(TEL_DRIVE, o);
    TT_EQ(s.cyl_known + s.cyl_unknown, all);
    TT_TRUE(s.cyl_unknown >= 59u && s.cyl_unknown <= 61u);
    TT_TRUE(s.cyl_first_ms >= 60000u + 160u);
    TT_TRUE(s.cyl_first_ms < 60000u + 160u + 1100u);
    TT_EQ(s.cyl_word_min, 5735u + WIRE_BIAS);
}

/* What must never put a number on the display, however long it goes on:
 * statuses further apart than CYL_AGE_MS, two fours taking turns, a status
 * that does not hold. And one bad status in ten costs the 0x607 that falls
 * right behind it and no other. */
static void test_cylconfig_is_not_known_without_two_fresh_ones(void)
{
    sched_opts_t o;
    sched_result_t s;
    size_t all;

    o = cyl_opts(1, true, k_cyl_a);
    o.cyl_period_ms = 600u;
    s = run_opts(TEL_DRIVE, o);
    all = s.sends_by[SCHED_TX_KNOCK];
    TT_TRUE(s.cyl_sent > 100u);
    TT_EQ(s.cyl_known, 0u);

    o = cyl_opts(1, true, k_cyl_a);
    memcpy(o.cyl_other, k_cyl_image, 8u);
    o.cyl_other_every = 2u;
    s = run_opts(TEL_DRIVE, o);
    TT_EQ(s.cyl_known, 0u);

    o = cyl_opts(1, true, k_cyl_a);
    o.cyl_frame[7] ^= 0x80u;
    s = run_opts(TEL_DRIVE, o);
    TT_EQ(s.cyl_known, 0u);

    o = cyl_opts(1, true, k_cyl_a);
    memcpy(o.cyl_other, k_cyl_a, 8u);
    o.cyl_other[3] ^= 0x01u;            /* a bit on the way, the CRC's to find */
    o.cyl_other_every = 10u;
    s = run_opts(TEL_DRIVE, o);
    TT_EQ(s.cyl_known + s.cyl_unknown, all);
    TT_TRUE(s.cyl_known > all / 2u);
    TT_TRUE(s.cyl_unknown > 0u);
    TT_TRUE(s.cyl_unknown < all / 3u);
    TT_EQ(s.cyl_word_min, 5735u + WIRE_BIAS);
    TT_EQ(s.cyl_word_max, 5735u + WIRE_BIAS);
}

int main(void)
{
    printf("test_scheduler\n");
    TT_RUN(test_answers_do_not_depend_on_the_tick_rate);
    TT_RUN(test_an_irregular_tick_changes_nothing);
    TT_RUN(test_the_total_is_the_sum_of_the_deltas);
    TT_RUN(test_eeprom_blindness_costs_no_fuel);
    TT_RUN(test_no_refuelling_under_the_scheduler);
    TT_RUN(test_every_gather_stays_inside_the_gauges);
    TT_RUN(test_a_pass_with_no_time_in_it_changes_nothing);
    TT_RUN(test_never_two_frames_in_one_pass);
    TT_RUN(test_the_ecu_frame_survives_the_scheduler);
    TT_RUN(test_a_silent_bus_reaches_the_eeprom_not_at_all);
    TT_RUN(test_cylconfig_rides_every_0x607);
    TT_RUN(test_cylconfig_goes_with_the_status);
    TT_RUN(test_cylconfig_is_not_known_without_two_fresh_ones);
    return TT_SUMMARY();
}
