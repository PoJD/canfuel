/* test_txframes.c -- the byte layout of 0x600 to 0x60B.
 *
 * These offsets are not an internal detail: mfd15/tri/S-AQY.TRI has already
 * been uploaded to a real display and reads exactly these bytes. Getting one
 * wrong produces no error anywhere, only a plausible number that is not the
 * one it claims to be. The expected offsets below are copied from the TRI
 * file itself, which lists start byte and length per sensor:
 *
 *   0600;0;0;2 FuelNow   0600;0;2;2 FuelAvg
 *   0600;0;4;2 FuelTank  0600;0;6;2 Range
 *   0601;0;0;1 Power (offset -64)  0601;0;1;1 Pedal
 *   0601;0;2;2 Torque (signed)     0601;0;4;2 Flow
 *   0601;0;6;2 VddConv
 *   0602;0;0;4 TripFuel  0602;0;4;4 TripDist
 *   0603;0;0;1 CanRxErr  0603;0;1;1 CanTxErr    0603;0;2;1 RxLost
 *   0603;0;3;1 the six flag bits, shift = n and mask = 1 << n
 *   0603;0;4;1 ResetCause (mask 001F)           0603;0;5;1 TxRefused
 *   0603;0;6;2 Uptime (a row until 5.0; CylConfig has it since)
 *   0604;0;0;1 IdleHealth  0604;0;1;1 IdleSec  0604;0;2;1 MisfIdle
 *   0604;0;3;1 CylWeak     0604;0;4;1 WeakBy (x 0.02)  0604;0;5;1 Load
 *              (b6 free, 0; Learn's from 6.0 to 8.0)
 *   0604;0;7;1 IdleNow (mask 0001), Counting (shift 3, mask 0008),
 *              MisfValid (shift 4, mask 0010); bit 2, Band1, a row until 6.0
 *              (a digit of Learn since, its thousands from 9.0)
 *   0605;0;0;2 Rough1  0605;0;2;2 Rough2  0605;0;4;2 Rough3
 *   0605;0;6;2 Rough4  (signed, x 0.01)
 *   0606;0;0;1 .. 0606;0;3;1 Misf1-Misf4  0606;0;4;1 .. 0606;0;7;1 DrvMisf1-4
 *   0607;0;0;1 PullRetard (x 0.75)  0607;0;1;1 PullCyl
 *   0607;0;2;1 DrvRetard (x 0.75)   0607;0;3;1 DrvRetCyl  0607;0;4;1 Knocks
 *   0607;0;5;2 CylConfig (a word, x 1, -1; test_cylconfig.c holds it)
 *   0608;0;0;2 Lambda (signed)  0608;0;2;1 Front  0608;0;3;1 Rear
 *   0608;0;4;1 Adapt1  0608;0;5;1 Adapt2  0608;0;6;1 Altitude
 *   0609;0;0;1 DrvIdleMin  0609;0;1;1 DrvHealth  0609;0;2;1 DrvMisfIdle (x 0.1)
 *   0609;0;3;1 DrvMisf (7.0)  0609;0;4;1 DrvWeakBy
 *   0609;0;5;2 Learn (a word, x 1, -1: 1111 to 2222, four digits each 1 or 2,
 *              9.0; test_cylconfig.c holds them)
 *   0609;0;7;1 DrvWeakCyl (shift 2, mask 001C)
 *   060A: not sent since 4.0 (the previous drive, 0x609's layout)
 *   060B;0;0;2 Air  060B;0;2;1 Plate  060B;0;3;1 Spark (inverted)
 *   060B;0;4;1 IAT  060B;0;5;2 Fault (the P-code)  060B;0;7;1 EcuVolt
 *
 * 0x604 to 0x60A put an unsigned figure on the wire one up, "not known" as
 * 0, and the TRI takes the unit off again: initOffset -1 step on every row,
 * -1.0 on the tenths (biased ten); a signed 16-bit figure is not biased and
 * "not known" is 0x8000 (config.h, WIRE_BIAS). mfd15's
 * tools/test_validate_tri.py pins the same table from its side.
 *
 * The third column is the format: 0 is big endian, and every one of our own
 * sensors carries a 0 while the car's carry a 1.
 *
 * ALL ELEVEN FRAMES ARE READ BY THE DISPLAY NOW. 0x602 and 0x603 used to be
 * ours to change freely because nothing consumed them; they have rows in the
 * TRI file, so a layout change here is a change there in the same breath.
 */

#include <string.h>

#include "compute.h"
#include "config.h"
#include "decode.h"
#include "replay_core.h"
#include "txframes.h"
#include "tt.h"

static uint16_t be16(const uint8_t *p)
{
    return (uint16_t)(p[0] << 8 | p[1]);
}

static uint32_t be32(const uint8_t *p)
{
    return (uint32_t)p[0] << 24 | (uint32_t)p[1] << 16 |
           (uint32_t)p[2] << 8 | p[3];
}

/* A figure back off the wire (config.h, WIRE_BIAS): 0 is "not known". */
static unsigned unwire(uint8_t w, uint8_t bias)
{
    return (w == 0u) ? HEALTH_UNKNOWN : (unsigned)(w - bias);
}

static tx_values_t sample_values(void)
{
    tx_values_t v;
    memset(&v, 0, sizeof v);
    v.fuel_now_d  = 0x1234;
    v.fuel_avg_d  = 72;
    v.fuel_tank_d = 405;
    v.range_km    = 512;
    v.power_kw    = 39;
    v.pedal_pct   = 57;
    v.torque_nm   = 125;
    v.flow_c      = 112;
    v.vdd_c       = 503;
    v.trip_ml     = 51992u;
    v.trip_m      = 125u;
    return v;
}

/* --- 0x600 -------------------------------------------------------------- */

static void test_fuel_frame_offsets(void)
{
    tx_values_t v = sample_values();
    uint8_t f[TXFRAME_DLC];
    memset(f, 0xAA, sizeof f);
    txframes_fuel(&v, f);

    TT_EQ(be16(f + 0), v.fuel_now_d);
    TT_EQ(be16(f + 2), v.fuel_avg_d);
    TT_EQ(be16(f + 4), v.fuel_tank_d);
    TT_EQ(be16(f + 6), v.range_km);
}

static void test_big_endian_not_little(void)
{
    /* The single most likely mistake, and the one that produces numbers that
     * still look like numbers. 0x1234 must be 12 34, never 34 12. */
    tx_values_t v = sample_values();
    uint8_t f[TXFRAME_DLC];
    txframes_fuel(&v, f);
    TT_EQ(f[0], 0x12);
    TT_EQ(f[1], 0x34);
}

/* --- 0x601 -------------------------------------------------------------- */

static void test_engine_frame_offsets(void)
{
    tx_values_t v = sample_values();
    uint8_t f[TXFRAME_DLC];
    memset(f, 0xAA, sizeof f);
    txframes_engine(&v, f);

    TT_EQ(f[0], v.power_kw + POWER_OFFSET_KW);
    TT_EQ(f[1], v.pedal_pct);
    TT_EQ(be16(f + 2), v.torque_nm);
    TT_EQ(be16(f + 4), v.flow_c);
    TT_EQ(be16(f + 6), v.vdd_c);
}

/* Engine braking goes out below zero: Torque two's complement in two bytes,
 * Power offset in one, and both saturate rather than wrap. */
static void test_engine_frame_carries_engine_braking(void)
{
    tx_values_t v = sample_values();
    uint8_t f[TXFRAME_DLC];

    v.torque_nm = -13;
    v.power_kw = -3;
    txframes_engine(&v, f);
    TT_EQ(f[2], 0xFF);
    TT_EQ(f[3], 0xF3);
    TT_EQ(f[0], 61);
    v.power_kw = 0;
    txframes_engine(&v, f);
    TT_EQ(f[0], POWER_OFFSET_KW);       /* zero reads zero on the display */
    v.power_kw = -100;
    txframes_engine(&v, f);
    TT_EQ(f[0], 0);
    v.power_kw = 300;
    txframes_engine(&v, f);
    TT_EQ(f[0], 255);
}

/* --- 0x602 -------------------------------------------------------------- */

static void test_trip_frame_offsets(void)
{
    tx_values_t v = sample_values();
    uint8_t f[TXFRAME_DLC];
    memset(f, 0xAA, sizeof f);
    txframes_trip(&v, f);

    TT_EQ(be32(f + 0), v.trip_ml);
    TT_EQ(be32(f + 4), v.trip_m);
}

/* --- gathering ---------------------------------------------------------- */

static void test_gather_zeroes_when_the_bus_is_quiet(void)
{
    compute_t c;
    decode_state_t st = { 0 };
    tx_values_t v;

    compute_init(&c);
    decode_init(&st);
    st.rpm_q4 = 3000u * 4u;
    st.torque_ind_cnm = 15000;
    /* Moving with the throttle open, so the torque rule is not what this
     * test is measuring -- it is the bus-quiet timeout below. */
    st.speed_mmh = 60000u;
    st.throttle = 90u;
    st.tank_l = 40;
    st.tank_valid = true;
    st.fuel_counter_valid = true;
    st.fuel_counter = 1000;
    /* Range reads the damped level, which compute_tick fills in. */
    c.tank_damped_ml = 40000;
    c.tank_damped_valid = true;

    {
        uint32_t t;
        for (t = 0; t <= 1000u; t += 10u) {
            compute_on_engine(&c, &st, t);
        }
    }
    compute_on_fuel(&c, &st, 1000);
    txframes_gather(&v, &c, &st, 503, 1000);
    TT_TRUE(v.range_km > 0);
    TT_TRUE(v.torque_nm > 0);
    TT_TRUE(v.pedal_pct > 0);

    /* Half a second later there has been no frame, so every bus-derived
     * value goes to zero rather than freezing at a plausible reading. */
    txframes_gather(&v, &c, &st, 503, 1000 + DATA_TIMEOUT_MS + 1u);
    TT_EQ(v.range_km, 0);
    TT_EQ(v.torque_nm, 0);
    TT_EQ(v.power_kw, 0);
    TT_EQ(v.pedal_pct, 0);
    TT_EQ(v.fuel_now_d, 0);
    TT_EQ(v.trip_ml, 0);

    /* VddConv is ours, not the bus's, and a dead bus is exactly when you
     * want to know whether the converter is still being fed. */
    TT_EQ(v.vdd_c, 503);
}

/* The trip totals are gathered in the slow slot, not in the fast one -- 0x602
 * goes out once a second and computing them ten times a second was two
 * divisions by 1000 for nobody to read. They obey the same quiet-bus rule as
 * everything else, which is the half of it that is easy to lose in the move. */
static void test_trip_totals_are_gathered_for_the_slow_frame(void)
{
    compute_t c;
    decode_state_t st;
    tx_values_t v;

    compute_init(&c);
    decode_init(&st);
    st.fuel_counter_valid = true;
    st.fuel_counter = 1000;
    st.rpm_q4 = 800u * 4u;
    compute_on_fuel(&c, &st, 1000);
    c.total_ul = 7654321u;              /* 7654.321 ml */
    c.total_mm = 12345678u;             /* 12345.678 m */

    /* The fast gather does not touch them any more. */
    txframes_gather(&v, &c, &st, 503, 1000);
    TT_EQ(v.trip_ml, 0);
    TT_EQ(v.trip_m, 0);

    txframes_gather_trip(&v, &c, 1000);
    TT_EQ(v.trip_ml, 7654u);
    TT_EQ(v.trip_m, 12345u);

    /* And a bus that has gone quiet zeroes them, exactly as the gather does
     * with everything else derived from it. */
    txframes_gather_trip(&v, &c, 1000 + DATA_TIMEOUT_MS + 1u);
    TT_EQ(v.trip_ml, 0);
    TT_EQ(v.trip_m, 0);
}

static void test_gather_fills_a_full_frame(void)
{
    compute_t c;
    decode_state_t st;
    tx_values_t v;
    uint8_t f[TXFRAME_DLC];

    compute_init(&c);
    decode_init(&st);
    st.tank_l = 40;
    st.tank_valid = true;
    c.tank_damped_ml = 40000;           /* range reads the damped level */
    c.tank_damped_valid = true;
    st.speed_valid = true;
    st.speed_mmh = 50000;               /* 50 km/h */
    st.rpm_q4 = 3000u * 4u;
    st.torque_ind_cnm = 15000;
    st.throttle = 90u;                  /* moving AND asking: the gate is open */
    st.fuel_counter_valid = true;

    {
        /* Three seconds of 0x280 every 10 ms: the filter settles. */
        uint32_t t;
        for (t = 0; t <= 3000u; t += 10u) {
            compute_on_engine(&c, &st, t);
        }
    }
    st.fuel_counter = 1000;
    compute_on_fuel(&c, &st, 2950);
    st.fuel_counter = 1050;
    compute_on_fuel(&c, &st, 3000);
    c.total_ul = 700000;
    c.total_mm = 10000000;

    txframes_gather(&v, &c, &st, 503, 3000);
    txframes_fuel(&v, f);
    TT_EQ(be16(f + 2), 70);             /* 7.0 l/100 km average */
    TT_EQ(be16(f + 6), 444);            /* 40 l at the 9.0 default */

    txframes_engine(&v, f);
    /* 37.6 kW and 119.6 Nm, whole units; which one is the hysteresis's
     * (test_compute.c, test_power). */
    TT_NEAR(f[0], 38 + POWER_OFFSET_KW, 1);
    TT_EQ(f[1], 30);                    /* b5 90: (90 - 35) / 183, 30.1 % */
    TT_NEAR(be16(f + 2), 120, 1);
    TT_EQ(be16(f + 6), 503);            /* 5.03 V   */
}

/* --- against a real log -------------------------------------------------- */

static void test_idle_produces_sane_frames(void)
{
    replay_result_t r;
    tx_values_t v;
    uint8_t f[TXFRAME_DLC];
    uint32_t now;

    TT_TRUE(replay_log("02_idle_60s.txt", &r));
    now = r.cp.last_data_ms;
    txframes_gather(&v, &r.cp, &r.st, 500, now);
    txframes_fuel(&v, f);

    /* Standing still, so FuelNow is in l/h: an idle flow, never l/100 km.
     * The window is four quarter-second buckets read wherever the last one
     * closed, so the exact digit depends on where in the log that fell --
     * test_compute.c says the same thing at more length. */
    TT_RANGE(be16(f + 0), 9, 16);
    /* The car never moved, so the average must be exactly zero and not a
     * division by an almost-zero distance. */
    TT_EQ(be16(f + 2), 0);

    txframes_engine(&v, f);
    TT_RANGE(be16(f + 4), 90, 162);     /* 0.90 to 1.62 l/h at idle */

    /* IDLING PRODUCES NO NET TORQUE AND THE DISPLAY MUST SAY SO -- end to end,
     * off a real log, through decode, compute and the assembled frame. This is
     * the rule's hard zero standing (config.h) and it is a fixed requirement, not a
     * tolerance on the drag fit: 02_idle_60s is the worst case, b7 = 29 on 85 C
     * oil, which the drag line alone would show as 10.9 Nm. Zero here, and
     * zero at the two warm idle logs below.
     *
     * IF THIS GOES RED, FIX THE CODE, NOT THE TEST. */
    TT_EQ(be16(f + 2), 0);              /* torque */
    TT_EQ(f[0], POWER_OFFSET_KW);       /* power, zero  */
}

/* The same end to end on the two warm idle recordings, one with the air
 * conditioning running -- a real load on the engine that raises b7 from 25 to
 * 42 and still must not put a number on the display, because the car is not
 * going anywhere. */
static void test_warm_idle_logs_also_show_zero_torque(void)
{
    static const char *const logs[] = { "11_idle_noac_z1.txt",
                                        "12_idle_ac_z1.txt",
                                        "09_idle_60s_z1.txt" };
    size_t i;

    for (i = 0; i < sizeof logs / sizeof logs[0]; i++) {
        replay_result_t r;
        tx_values_t v;
        uint8_t f[TXFRAME_DLC];

        TT_TRUE(replay_log(logs[i], &r));
        txframes_gather(&v, &r.cp, &r.st, 500, r.cp.last_data_ms);
        txframes_engine(&v, f);
        TT_EQ(be16(f + 2), 0);          /* torque */
        TT_EQ(f[0], POWER_OFFSET_KW);   /* power, zero */
    }
}

static void test_every_log_stays_inside_the_gauges(void)
{
    /* The TRI gauges top out at 99.90 for FuelNow and FuelAvg. Anything
     * above behaves unpredictably on the display, so nothing may leave here
     * above the clamp.
     *
     * This is the only all-logs sweep of the clamp left. test_compute.c had a
     * second one that asserted the average alone over the same seven logs --
     * a strict subset of these two lines, so it does not belong here.
     * Trap 4 itself is pinned precisely by
     * test_average_below_minimum_distance_is_zero, and the clamp over a state
     * space no fixture reaches by test_props.c. */
    static const char *logs[] = { "01_ign_only.txt", "02_idle_60s.txt",
                                  "03_drive.txt", "05_rev3000.txt",
                                  "06_trip_reset.txt", "07_accel.txt",
                                  "idle.txt" };
    size_t i;
    for (i = 0; i < sizeof logs / sizeof logs[0]; i++) {
        replay_result_t r;
        tx_values_t v;
        TT_TRUE(replay_log(logs[i], &r));
        txframes_gather(&v, &r.cp, &r.st, 500, r.cp.last_data_ms);
        TT_TRUE(v.fuel_now_d <= FUELNOW_CLAMP_D);
        TT_TRUE(v.fuel_avg_d <= FUELNOW_CLAMP_D);
    }
}

/* 0x603 is ours alone -- S-AQY.TRI does not read it -- so these offsets are
 * pinned against docs/firmware/frames.md and against tools/bench_test.py, which decodes
 * them on the bench. Nothing on the display breaks if they move; the bench
 * test silently starts lying, which is worse. */
static void test_diag_frame_offsets(void)
{
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];

    memset(&v, 0, sizeof v);
    txframes_gather_diag(&v, 0x11u, 0x22u, 0x33u, 0x1Fu,
                         RESET_CAUSE_WATCHDOG, 0x44u, 0x5566u);
    txframes_diag(&v, out);

    TT_EQ(out[0], 0x11u);               /* rx error counter        */
    TT_EQ(out[1], 0x22u);               /* tx error counter        */
    TT_EQ(out[2], 0x33u);               /* COMSTAT                 */
    TT_EQ(out[3], 0x1Fu);               /* our flags               */
    TT_EQ(out[5], 0x44u);               /* send refusals           */
    TT_EQ(be16(out + 6), 0x5566u);      /* uptime, seconds         */

    /* b4 is shared: reset cause in the low five bits, layout version in the
     * top three. Both halves are checked, because a shift that moved would
     * still leave one of them looking right. */
    TT_EQ(out[4] & DIAG_RESET_CAUSE_MASK, RESET_CAUSE_WATCHDOG);
    TT_EQ(out[4] >> DIAG_VERSION_SHIFT, DIAG_LAYOUT_VERSION);
}

/* Five causes have to survive the mask that shares their byte with the
 * version. RESET_CAUSE_STACK is bit 4 and is the one that would be silently
 * eaten if the split ever moved back to a nibble. */
static void test_every_reset_cause_survives_the_shared_byte(void)
{
    static const uint8_t causes[] = {
        RESET_CAUSE_POWER_ON, RESET_CAUSE_BROWN_OUT, RESET_CAUSE_WATCHDOG,
        RESET_CAUSE_RESET_INSTR, RESET_CAUSE_STACK
    };
    size_t i;

    for (i = 0; i < sizeof causes / sizeof causes[0]; i++) {
        tx_values_t v;
        uint8_t out[TXFRAME_DLC];

        memset(&v, 0, sizeof v);
        txframes_gather_diag(&v, 0u, 0u, 0u, 0u, causes[i], 0u, 0u);
        txframes_diag(&v, out);

        TT_EQ(out[4] & DIAG_RESET_CAUSE_MASK, causes[i]);
        TT_EQ(out[4] >> DIAG_VERSION_SHIFT, DIAG_LAYOUT_VERSION);
    }
}

/* The other two gathers zero everything when the bus goes quiet, so that a
 * driver never reads a stale number. The diagnostic frame must not: it is the
 * one frame whose whole job is to keep reporting when things have gone wrong,
 * and a quiet bus is one of the things that can be wrong. */
static void test_diag_does_not_zero_on_a_quiet_bus(void)
{
    compute_t c;
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];

    compute_init(&c);
    memset(&v, 0, sizeof v);

    /* Same call order main.c uses in the slow slot, with a clock far past
     * DATA_TIMEOUT_MS so compute_data_live() is false. */
    txframes_gather_trip(&v, &c, 10u * DATA_TIMEOUT_MS);
    txframes_gather_diag(&v, 7u, 9u, 0x20u, DIAG_FLAG_CAN_OK, 0u, 3u, 42u);
    txframes_diag(&v, out);

    TT_EQ(out[0], 7u);
    TT_EQ(out[1], 9u);
    TT_EQ(out[2], 0x20u);               /* COMSTAT TXBO, still reported  */
    TT_EQ(out[3], DIAG_FLAG_CAN_OK);
    TT_EQ(out[5], 3u);
    TT_EQ(be16(out + 6), 42u);
}

/* The six flags must stay one bit each and must not overlap: the whole point
 * of the byte is that a reader can test one bit without masking the rest.
 *
 * UNHEALTHY and UNHEALTHY_NOW are the same fault seen two ways -- ever, and
 * now -- and they are separate bits precisely so that a reader can have both
 * without arithmetic. */
static void test_diag_flags_are_distinct_bits(void)
{
    uint8_t all = (uint8_t)(DIAG_FLAG_CAN_OK | DIAG_FLAG_SILENT |
                            DIAG_FLAG_UNHEALTHY | DIAG_FLAG_DATA_LIVE |
                            DIAG_FLAG_PERSIST_OK | DIAG_FLAG_UNHEALTHY_NOW);
    unsigned bits = 0u;
    unsigned i;

    for (i = 0u; i < 8u; i++) {
        if (all & (1u << i)) {
            bits++;
        }
    }
    TT_EQ(bits, 6u);
}

/* 0x604, pinned against the TRI rows in the header above. */
static void test_health_frame_offsets(void)
{
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];

    memset(&v, 0, sizeof v);
    v.health_idle     = 0x11u;
    v.health_idle_s   = 0x22u;
    v.health_misf     = 0x33u;
    v.health_weak_cyl = 3u;
    v.health_weak_by  = 0x55u;
    v.health_load     = 0x66u;
    v.learn           = 2223u;          /* not this frame's */
    v.health_flags    = HEALTH_FLAG_IDLING | HEALTH_FLAG_DATA_LIVE |
                        HEALTH_FLAG_BAND1 | HEALTH_FLAG_COUNTING |
                        HEALTH_FLAG_MISF_VALID;
    txframes_health(&v, out);

    TT_EQ(out[0], 0x12u);               /* IdleHealth, one up      */
    TT_EQ(out[1], 0x23u);               /* IdleSec                 */
    TT_EQ(out[2], 0x34u);               /* MisfIdle                */
    TT_EQ(out[3], 4u);                  /* CylWeak 3               */
    TT_EQ(out[4], 0x56u);               /* WeakBy                  */
    TT_EQ(out[5], 0x67u);               /* Load                    */
    TT_EQ(out[6], 0u);                  /* free since 9.0          */

    /* The TRI rows read single bits as shift = n, mask = 1 << n. */
    TT_EQ(HEALTH_FLAG_IDLING, 0x01u);
    TT_EQ(HEALTH_FLAG_DATA_LIVE, 0x02u);
    TT_EQ(HEALTH_FLAG_BAND1, 0x04u);
    TT_EQ(HEALTH_FLAG_COUNTING, 0x08u);
    TT_EQ(HEALTH_FLAG_MISF_VALID, 0x10u);
    TT_EQ(out[7] & 0x1Fu, 0x1Fu);
    TT_EQ(out[7] >> HEALTH_VERSION_SHIFT, HEALTH_LAYOUT_VERSION);
    TT_EQ(HEALTH_LAYOUT_VERSION, 1u);
}

/* Every field to the value that cannot be mistaken for a reading on a quiet
 * bus: 0 on the unsigned bytes, 0x8000 on the signed words. */
static void test_the_ecu_frames_read_unknown_on_a_quiet_bus(void)
{
    compute_t c;
    decode_state_t st;
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];
    size_t i;
    uint32_t late = 10u * DATA_TIMEOUT_MS;

    compute_init(&c);
    memset(&v, 0, sizeof v);
    txframes_gather_health(&v, &c, late);
    txframes_health(&v, out);
    for (i = 0; i < 7u; i++) {
        TT_EQ(out[i], 0u);
    }
    TT_EQ(out[7] & 0x1Fu, 0u);
    TT_EQ(out[7] >> HEALTH_VERSION_SHIFT, HEALTH_LAYOUT_VERSION);

    txframes_gather_rough(&v, &c, late);
    txframes_rough(&v, out);
    for (i = 0; i < 8u; i += 2u) {
        TT_EQ(be16(out + i), 0x8000u);
    }
    txframes_gather_misf(&v, &c, late);
    txframes_misf(&v, out);
    for (i = 0; i < 8u; i++) {
        TT_EQ(out[i], 0u);
    }
    txframes_gather_knock(&v, &c, late);
    decode_init(&st);
    txframes_knock(&v, &st, out);
    for (i = 0; i < 7u; i++) {
        TT_EQ(out[i], 0u);
    }
    TT_EQ(out[7] & 0x1Fu, 0u);
    txframes_gather_lambda(&v, &c, late);
    txframes_lambda(&v, out);
    TT_EQ(be16(out), 0x8000u);
    for (i = 2; i < 7u; i++) {
        TT_EQ(out[i], 0u);
    }
    TT_EQ(out[7] & 0x1Fu, 0u);
}

/* Live 0x280 and no ECU frame -- every image but a -tel2 one: IdleHealth
 * and IdleSec read, everything 0x6B0 feeds reads "not known". */
static void test_no_ecu_frame_is_not_known_not_zero(void)
{
    replay_result_t r;
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];

    TT_TRUE(replay_log("54_8z_first_drive_z1.txt", &r));
    memset(&v, 0, sizeof v);
    txframes_gather_health(&v, &r.cp, r.cp.last_data_ms);
    txframes_health(&v, out);
    TT_TRUE(out[0] != 0u);
    TT_TRUE(out[1] != 0u);
    TT_EQ(out[2], 0u);
    TT_EQ(out[3], 0u);
    TT_EQ(out[4], 0u);
    TT_EQ(out[5], 0u);
    TT_EQ(out[7] & 0x1Fu, HEALTH_FLAG_DATA_LIVE | (out[7] & HEALTH_FLAG_IDLING));
    txframes_gather_knock(&v, &r.cp, r.cp.last_data_ms);
    txframes_knock(&v, &r.st, out);
    TT_EQ(out[4], 0u);
    TT_EQ(out[5], 0u);                  /* CylConfig from 0x6B2    */
    TT_EQ(out[6], 0u);
    txframes_gather_drive(&v, &r.cp, &r.st, r.cp.last_data_ms);
    txframes_hist(&v, out);
    TT_TRUE(out[1] != 0u);              /* DrvHealth from 0x280    */
    TT_EQ(out[2], 0u);                  /* DrvMisf from 0x6B0      */
    TT_EQ(out[3], 0u);
    TT_EQ((out[7] >> HIST_WEAKCYL_SHIFT) & 7u, 0u);
}

/* 0x605: signed hundredths, big endian, in the order 1, 2, 3, 4; a figure
 * under -327.67 is clamped there, never sent as "not known". */
static void test_rough_frame_offsets(void)
{
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];

    memset(&v, 0, sizeof v);
    v.rough[0] = 391;
    v.rough[1] = -150;
    v.rough[2] = 0x1234;
    v.rough[3] = (int16_t)TEL_S16_MIN;
    txframes_rough(&v, out);
    TT_EQ(be16(out + 0), 391u);
    TT_EQ(be16(out + 2), (uint16_t)(int16_t)-150);
    TT_EQ(be16(out + 4), 0x1234u);
    TT_EQ(be16(out + 6), 0x8001u);
}

/* 0x606 and 0x607, pinned against the TRI rows in the header above. */
static void test_misf_and_knock_frame_offsets(void)
{
    decode_state_t st;
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];
    uint8_t i;

    memset(&v, 0, sizeof v);
    for (i = 0; i < 4u; i++) {
        v.misf[i] = (uint8_t)(0x10u + i);
        v.drv_misf[i] = (uint8_t)(0x20u + i);
    }
    txframes_misf(&v, out);
    for (i = 0; i < 4u; i++) {
        TT_EQ(out[i], 0x11u + i);
        TT_EQ(out[4u + i], 0x21u + i);
    }

    v.knock[0] = 6u;                    /* PullRetard              */
    v.knock[1] = 2u;                    /* PullCyl                 */
    v.knock[2] = 8u;                    /* DrvRetard               */
    v.knock[3] = 4u;                    /* DrvRetCyl               */
    v.knock[4] = 13u;                   /* Knocks                  */
    v.knock_flags = KNOCK_FLAG_PULL | KNOCK_FLAG_LIVE;
    decode_init(&st);
    txframes_knock(&v, &st, out);
    TT_EQ(out[0], 7u);
    TT_EQ(out[1], 3u);
    TT_EQ(out[2], 9u);
    TT_EQ(out[3], 5u);
    TT_EQ(out[4], 14u);
    TT_EQ(out[5], 0u);                  /* CylConfig: no status    */
    TT_EQ(out[6], 0u);
    TT_EQ(out[7] & 0x1Fu, 0x03u);
    TT_EQ(out[7] >> HEALTH_VERSION_SHIFT, 1u);

    /* CylConfig, 0607;0;5;2: the word decode.c keeps, the number one up
     * and the high byte first, once CYL_AGREE statuses agreed -- and not
     * one sooner. The other six bytes do not move. 0x04E7 is 1254 + 1. */
    st.cyl[0] = 0x04u;
    st.cyl[1] = 0xE7u;
    st.cyl_n = (uint8_t)(CYL_AGREE - 1u);
    txframes_knock(&v, &st, out);
    TT_EQ(out[5], 0u);
    TT_EQ(out[6], 0u);
    st.cyl_n = (uint8_t)CYL_AGREE;
    txframes_knock(&v, &st, out);
    TT_EQ(out[0], 7u);
    TT_EQ(out[1], 3u);
    TT_EQ(out[2], 9u);
    TT_EQ(out[3], 5u);
    TT_EQ(out[4], 14u);
    TT_EQ(be16(out + 5), 1254u + WIRE_BIAS);
    TT_EQ(out[7] & 0x1Fu, 0x03u);
    TT_EQ(out[7] >> HEALTH_VERSION_SHIFT, 1u);
}

/* 0x608. */
static void test_lambda_frame_offsets(void)
{
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];

    memset(&v, 0, sizeof v);
    v.lambda = -1234;
    v.lam[0] = 0x40u;                   /* Front                   */
    v.lam[1] = 0x41u;                   /* Rear                    */
    v.lam[2] = 122u;                    /* Adapt1, -6 + 128        */
    v.lam[3] = 135u;                    /* Adapt2, +7 + 128        */
    v.lam[4] = 128u;                    /* Altitude 1.0            */
    v.lambda_flags = LAMBDA_FLAG_LIVE;
    txframes_lambda(&v, out);
    TT_EQ(be16(out), (uint16_t)(int16_t)-1234);
    TT_EQ(out[2], 0x41u);
    TT_EQ(out[3], 0x42u);
    TT_EQ(out[4], 123u);
    TT_EQ(out[5], 136u);
    TT_EQ(out[6], 129u);
    TT_EQ(out[7] & 0x1Fu, LAMBDA_FLAG_LIVE);
    TT_EQ(LAMBDA_FLAG_LIVE, 0x02u);
}

/* 0x609, pinned against the TRI rows above (0x60A, the previous drive in
 * the same layout, is sent no more since 4.0). */
static void test_drive_frame_offsets(void)
{
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];

    memset(&v, 0, sizeof v);
    v.hist.idle_s = 1356u;              /* 22.6 min                */
    v.hist.health = 0x43u;
    v.hist.misf = 0x47u;
    v.hist.misf_all = 0x2Au;
    v.hist.weak_by = 0x12u;
    v.hist.weak_cyl = 3u;
    v.hist_flags = HIST_FLAG_DATA_LIVE;
    v.learn = 2223u;                    /* one up already, as gathered */
    txframes_hist(&v, out);

    TT_EQ(out[0], 22u);                 /* IdleMin, whole minutes  */
    TT_EQ(out[1], 0x44u);               /* Health, one up          */
    TT_EQ(out[2], 0x51u);               /* MisfIdle, ten up        */
    TT_EQ(out[3], 0x2Bu);               /* Misf, the whole drive's */
    TT_EQ(out[4], 0x13u);               /* WeakBy                  */
    TT_EQ(be16(out + 5), 2223u);        /* Learn 2222 (9.0)        */
    TT_EQ(out[7] & 0x03u, HIST_FLAG_DATA_LIVE);
    TT_EQ((out[7] & 0x1Cu) >> 2, 3u);   /* WeakCyl, not biased     */
    TT_EQ(HIST_WEAKCYL_SHIFT, 2u);
    TT_EQ(out[7] >> HEALTH_VERSION_SHIFT, HIST_LAYOUT_VERSION);
    TT_EQ(HIST_LAYOUT_VERSION, 1u);

    v.hist.weak_cyl = HEALTH_UNKNOWN;
    txframes_hist(&v, out);
    TT_EQ(out[7] & 0x1Cu, 0u);
}

static void test_drive_frames_read_unknown_on_a_quiet_bus(void)
{
    compute_t c;
    decode_state_t st;
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];
    size_t i;

    compute_init(&c);
    decode_init(&st);
    memset(&v, 0, sizeof v);
    txframes_gather_drive(&v, &c, &st, 10u * DATA_TIMEOUT_MS);
    txframes_hist(&v, out);
    for (i = 0; i < 7u; i++) {
        TT_EQ(out[i], 0u);
    }
    TT_EQ(out[7] & 0x1Fu, 0u);
}

/* --- 0x60B, the ECU's cells as they are (version 4.0; from 0x6B4 and
 * 0x6B6 after 7.0) -------------------------------------------------------- */

/* A frame of the ECU's through decode_frame(), as main.c hands it on. */
static void feed_fast(decode_state_t *st, uint16_t maf, uint8_t plate,
                      uint8_t spark)
{
    uint8_t d[8];
    ecu_state_t e;

    memset(&e, 0, sizeof e);
    e.maf = maf; e.plate = plate; e.spark = spark;
    ecu_fast(&e, 3u, d);
    TT_TRUE(decode_frame(st, CAN_ID_TEL_FAST, d, 8u));
}

static void feed_slow(decode_state_t *st, uint8_t intake, uint8_t supply)
{
    uint8_t d[8];
    ecu_state_t e;

    memset(&e, 0, sizeof e);
    e.intake = intake; e.supply = supply;
    ecu_rest(&e, 3u, 1u, d);
    TT_TRUE(decode_frame(st, CAN_ID_TEL_REST, d, 8u));
}

/* A fault page: n records, the record and part, the code. */
static void feed_fault(decode_state_t *st, uint8_t n, uint8_t rec,
                       uint8_t hi, uint8_t lo)
{
    uint8_t d[8];
    ecu_state_t e;

    memset(&e, 0, sizeof e);
    e.faults = n; e.fault_rec = rec;
    e.fault_code = (uint16_t)(((uint16_t)hi << 8) | lo);
    ecu_rest(&e, 3u, 6u, d);
    TT_TRUE(decode_frame(st, CAN_ID_TEL_REST, d, 8u));
}

/* Live: a 0x480 and a 0x6B4 through the core, at t -- its cells nought. */
static void live_at(compute_t *c, decode_state_t *st, uint32_t t)
{
    static const uint8_t fuel[4] = { 0x00, 0x00, 0x10, 0x00 };

    TT_TRUE(decode_frame(st, CAN_ID_FUEL, fuel, 4u));
    compute_on_fuel(c, st, t);
    feed_fast(st, 0u, 0u, 0u);
    compute_on_tel(c, st, CAN_ID_TEL_FAST, t);
}

/* mfd15's rows of 0x60B: Air 060B;0;0;2 (x 0.06938, -0.06938), Plate
 * 060B;0;2;1 (x 0.434, -0.434), Spark 060B;0;3;1 (x 0.75, -119.25: the byte
 * inverted), IAT 060B;0;4;1 (x 1.5, -49.5), Fault 060B;0;5;2 (-1),
 * EcuVolt 060B;0;7;1 (x 0.07, -0.07).
 * The values are a standing idle's and a full-throttle pull's as VCDS 003
 * and 004 show them: 3.12 g/s is 45 counts, 100 g/s 1441. */
static void test_air_frame_offsets(void)
{
    decode_state_t st;
    compute_t c;
    uint8_t out[TXFRAME_DLC];

    decode_init(&st);
    compute_init(&c);
    live_at(&c, &st, 1000u);
    feed_fast(&st, 1441u, 0xC4u, 0x42u);
    feed_slow(&st, 0x77u, 0xB1u);
    feed_fault(&st, 2u, 0x00u, 0x12u, 0x40u);  /* P1240, record 0 */
    txframes_air(&c, &st, 1000u, out);

    TT_EQ(be16(out + 0), 1441u + 1u);      /* Air: the meter's word, one up */
    TT_EQ(out[2], 0xC4u + 1u);             /* Plate                         */
    TT_EQ(out[3], 255u - 0x42u);           /* Spark inverted: 0x42 is 22.5  */
    TT_EQ(0.75 * out[3] - 119.25, 0.75 * (96 - 0x42));
    TT_EQ(out[4], (0x77u >> 1) + 1u);      /* IAT, the ECU's own step       */
    TT_EQ(be16(out + 5), 1240u + 1u);      /* Fault P1240, one up           */
    TT_EQ(out[7], 0xB1u + 1u);             /* EcuVolt: 177 counts, 12.39 V  */

    /* The next pass; 0x6B5 and every page of 0x6B6 but 1 and 6 leave every
     * cell. */
    feed_fast(&st, 45u, 0x0Bu, 0x60u);
    {
        uint8_t d[8] = { 0, 0xEE, 0xEE, 0xEE, 0xEE, 0xEE, 0xEE, 0xEE };
        uint8_t page;

        TT_TRUE(decode_frame(&st, CAN_ID_TEL_CYL, d, 8u));
        for (page = 0u; page < 16u; page++) {
            if (page != 1u && page != 6u) {
                d[0] = (uint8_t)(page << 4 | 3u);
                TT_TRUE(decode_frame(&st, CAN_ID_TEL_REST, d, 8u));
            }
        }
    }
    txframes_air(&c, &st, 1000u, out);
    TT_EQ(be16(out + 0), 45u + 1u);
    TT_EQ(out[2], 0x0Bu + 1u);
    TT_EQ(out[3], 255u - 0x60u);
    TT_EQ(out[4], (0x77u >> 1) + 1u);
    TT_EQ(be16(out + 5), 1241u);
    TT_EQ(out[7], 0xB2u);                  /* the supply stands too        */

    /* A short frame is refused and changes nothing. */
    {
        uint8_t d[8] = { 0x03, 0x99, 0x99, 0x99, 0x99, 0x99, 0x99, 0 };
        TT_FALSE(decode_frame(&st, CAN_ID_TEL_FAST, d, 7u));
        txframes_air(&c, &st, 1000u, out);
        TT_EQ(be16(out + 0), 46u);
    }
}

/* Not known: before a frame or a page came, every cell of it; and every byte
 * once 0x6B4 is quiet, though the cells stand. */
static void test_air_frame_reads_not_known(void)
{
    decode_state_t st;
    compute_t c;
    uint8_t out[TXFRAME_DLC];
    size_t i;

    decode_init(&st);
    compute_init(&c);
    txframes_air(&c, &st, 1000u, out);
    for (i = 0; i < TXFRAME_DLC; i++) {
        TT_EQ(out[i], 0u);
    }

    live_at(&c, &st, 1000u);
    txframes_air(&c, &st, 1000u, out);         /* 0x6B4 alone              */
    TT_EQ(be16(out + 0), 1u);
    TT_EQ(out[2], 1u);
    TT_EQ(out[3], 255u);
    for (i = 4; i < TXFRAME_DLC; i++) {
        TT_EQ(out[i], 0u);
    }

    feed_slow(&st, 0x77u, 0xB1u);              /* page 1, no fault page    */
    txframes_air(&c, &st, 1000u, out);
    TT_TRUE(out[4] != 0u);
    TT_EQ(be16(out + 5), 0u);
    TT_TRUE(out[7] != 0u);

    txframes_air(&c, &st, 1000u + TEL_TIMEOUT_MS + 1u, out);
    for (i = 0; i < TXFRAME_DLC; i++) {
        TT_EQ(out[i], 0u);
    }
}

/* The fault code (config.h, "Fault"): 0 with the memory empty; with three
 * records each code stands FAULT_HOLD_PAGES pages from the frame that
 * brought it, then the next record's is waited for, and round again -- in
 * the order and the parts aqyecu's 92 has them (P1240, P0300, P0304). A
 * record's other parts, and another record's code, change nothing. */
static void test_air_frame_walks_the_faults(void)
{
    decode_state_t st;
    compute_t c;
    uint8_t out[TXFRAME_DLC];
    static const uint8_t code[3][2] = { { 0x12, 0x40 }, { 0x03, 0x00 }, { 0x03, 0x04 } };
    static const uint16_t shown[3] = { 1240u, 300u, 304u };
    uint16_t page = 0u, since = 0u, changes = 0u, last = 0u;
    uint8_t rec, part;

    decode_init(&st);
    compute_init(&c);
    live_at(&c, &st, 1000u);
    feed_fault(&st, 0u, 0xFFu, 0x00u, 0x00u);  /* empty: 0, one up */
    txframes_air(&c, &st, 1000u, out);
    TT_EQ(be16(out + 5), 1u);

    /* Three records, three parts each, round and round, as the ECU sends. */
    for (page = 0u; page < 600u; page++) {
        rec = (uint8_t)((page / 3u) % 3u);
        part = (uint8_t)(page % 3u);
        if (part == 0u) {
            feed_fault(&st, 3u, rec, code[rec][0], code[rec][1]);
        } else {
            feed_fault(&st, 3u, (uint8_t)(rec | (part << 6)), 0xFEu, 0xFEu);
        }
        txframes_air(&c, &st, 1000u, out);
        if (be16(out + 5) != last) {
            if (last != 0u) {
                TT_TRUE(since >= FAULT_HOLD_PAGES);
                TT_TRUE(since <= FAULT_HOLD_PAGES + 9u);
                /* the next record's, in turn */
                TT_EQ(be16(out + 5) - 1u, shown[(changes) % 3u]);
            } else {
                TT_EQ(be16(out + 5) - 1u, shown[0]);
            }
            last = be16(out + 5);
            changes++;
            since = 0u;
        }
        since++;
    }
    TT_TRUE(changes >= 12u);

    /* Cleared: 0 at once. */
    feed_fault(&st, 0u, 0xFFu, 0x01u, 0x00u);
    txframes_air(&c, &st, 1000u, out);
    TT_EQ(be16(out + 5), 1u);
}

/* End to end off `91`, the first drive on an image that sends the ECU's
 * frame running, in the bytes the display reads -- the oracle's numbers
 * (tools/idledips.py, tel_summary(); replay.py --host-build holds the two
 * together): thirteen knocks, the drive's largest retard six steps, 4.5
 * degCA, on cylinder 2 as VCDS 020 had it; cylinder 4 the roughest over the
 * warm idle; 032 at -4.69 % and +5.47 %. */
static void test_the_drive_on_the_wire(void)
{
    uint32_t at;
    replay_result_t r;
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];

    TT_TRUE(replay_log("91_wot3tel2b_z1.txt", &r));
    /* The capture ends on an ECU frame, after the last 0x480: read there. */
    at = r.cp.tel.last_ms;
    TT_TRUE((uint32_t)(at - r.cp.last_data_ms) <= (uint32_t)DATA_TIMEOUT_MS);
    memset(&v, 0, sizeof v);
    txframes_gather_knock(&v, &r.cp, at);
    txframes_knock(&v, &r.st, out);
    TT_EQ(unwire(out[2], WIRE_BIAS), 6u);       /* DrvRetard, 4.5 degCA */
    TT_EQ(unwire(out[3], WIRE_BIAS), 2u);       /* on cylinder 2        */
    TT_EQ(unwire(out[4], WIRE_BIAS), 13u);      /* Knocks               */
    TT_TRUE(out[7] & KNOCK_FLAG_LIVE);

    txframes_gather_drive(&v, &r.cp, &r.st, at);
    txframes_hist(&v, out);
    {
        hist_record_t h;

        compute_hist(&r.cp, &h);
        TT_EQ(out[0], compute_idle_min(h.idle_s));
        TT_TRUE(h.idle_s >= 60u);
        TT_EQ(unwire(out[3], WIRE_BIAS), h.misf_all);
    }
    TT_EQ(unwire(out[1], WIRE_BIAS), 52u);      /* Health               */
    TT_EQ(unwire(out[2], WIRE_BIAS_TENTHS), 9u);/* 0.9 a minute         */
    TT_EQ(be16(out + 5) - WIRE_BIAS, 2211u);    /* Learn: band 1 and the
                                                 * idle's air; no 0x6B2, no
                                                 * page 9 in it           */
    TT_EQ((out[7] >> HIST_WEAKCYL_SHIFT) & 7u, 4u);
    TT_TRUE(out[7] & HIST_FLAG_DATA_LIVE);

    txframes_gather_lambda(&v, &r.cp, at);
    txframes_lambda(&v, out);
    TT_EQ(out[4], 123u);
    TT_EQ(out[5], 136u);
    TT_TRUE(out[6] != 0u);              /* the altitude factor     */
    TT_TRUE(out[7] & LAMBDA_FLAG_LIVE);
}

/* The wire's bias at its edges (config.h, WIRE_BIAS): "not known" to 0 in
 * every figure byte, a saturated reading to 255, the tenths carried far
 * enough that the TRI's -1 lands on 0 -- reading as the display does, raw
 * x scale + offset. */
static void test_the_wire_bias_at_its_edges(void)
{
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];

    memset(&v, 0, sizeof v);
    v.health_idle = HEALTH_UNKNOWN;
    v.health_idle_s = 0u;
    v.health_misf = HEALTH_SAT;
    txframes_health(&v, out);
    TT_EQ(out[0], 0u);
    TT_EQ(out[1], 1u);                  /* IdleSec 0 is a reading  */
    TT_EQ(out[2], 255u);

    memset(&v.hist, 0, sizeof v.hist);
    v.hist.misf = 0u;
    v.hist.misf_all = HEALTH_SAT;
    txframes_hist(&v, out);
    TT_EQ(out[2], 10u);                 /* 10 x 0.1 - 1 = 0.0      */
    TT_EQ(out[3], 255u);
    v.hist.misf = 245u;
    txframes_hist(&v, out);
    TT_EQ(out[2], 255u);                /* 24.5 a minute           */
    v.hist.misf = HEALTH_SAT;
    txframes_hist(&v, out);
    TT_EQ(out[2], 255u);                /* saturates, not wraps    */
    v.hist.misf = HEALTH_UNKNOWN;
    txframes_hist(&v, out);
    TT_EQ(out[2], 0u);
}


int main(void)
{
    printf("test_txframes\n");
    TT_RUN(test_fuel_frame_offsets);
    TT_RUN(test_big_endian_not_little);
    TT_RUN(test_engine_frame_offsets);
    TT_RUN(test_engine_frame_carries_engine_braking);
    TT_RUN(test_trip_frame_offsets);
    TT_RUN(test_gather_zeroes_when_the_bus_is_quiet);
    TT_RUN(test_trip_totals_are_gathered_for_the_slow_frame);
    TT_RUN(test_gather_fills_a_full_frame);
    TT_RUN(test_idle_produces_sane_frames);
    TT_RUN(test_warm_idle_logs_also_show_zero_torque);
    TT_RUN(test_every_log_stays_inside_the_gauges);
    TT_RUN(test_diag_frame_offsets);
    TT_RUN(test_every_reset_cause_survives_the_shared_byte);
    TT_RUN(test_diag_does_not_zero_on_a_quiet_bus);
    TT_RUN(test_diag_flags_are_distinct_bits);
    TT_RUN(test_health_frame_offsets);
    TT_RUN(test_the_ecu_frames_read_unknown_on_a_quiet_bus);
    TT_RUN(test_no_ecu_frame_is_not_known_not_zero);
    TT_RUN(test_rough_frame_offsets);
    TT_RUN(test_misf_and_knock_frame_offsets);
    TT_RUN(test_lambda_frame_offsets);
    TT_RUN(test_drive_frame_offsets);
    TT_RUN(test_drive_frames_read_unknown_on_a_quiet_bus);
    TT_RUN(test_air_frame_offsets);
    TT_RUN(test_air_frame_reads_not_known);
    TT_RUN(test_air_frame_walks_the_faults);
    TT_RUN(test_the_drive_on_the_wire);
    TT_RUN(test_the_wire_bias_at_its_edges);
    return TT_SUMMARY();
}
