/* test_txframes.c -- the byte layout of 0x600 to 0x607.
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
 *   0603;0;0;1 CanRxErr  0603;0;1;1 CanTxErr    0603;0;2;1 ComStat
 *   0603;0;3;1 the six flag bits, shift = n and mask = 1 << n
 *   0603;0;4;1 ResetCause (mask 001F)           0603;0;5;1 TxRefused
 *   0603;0;6;2 Uptime
 *   0604;0;0;1 IdleHealth  0604;0;1;1 Misfires    0604;0;2;1 IdleSec
 *   0604;0;3;1 MisfAvg     0604;0;4;1 StartCrank  0604;0;5;1 StartDip
 *   0604;0;6;1 StartClt
 *   0604;0;7;1 IdleNow (mask 0001), StartSeen (shift 1, mask 0002),
 *              HealthLive (shift 2, mask 0004)
 *   0605;0;0;1 Cyl1  0605;0;1;1 Cyl2  0605;0;2;1 Cyl3  0605;0;3;1 Cyl4
 *              (x 0.5, offset -64)
 *   0605;0;4;1 CylWeak  0605;0;5;1 CylBlocks
 *   0605;0;6;1 PullRetard (mask 000F), DrvRetard (shift 4, mask 00F0)
 *   0605;0;7;1 CylNamed (mask 0001)
 *   0606;0;0;2 DrvIdleS  0606;0;2;1 DrvHealth  0606;0;3;1 DrvMisf
 *   0606;0;4;1 DrvWeak   0606;0;5;1 DrvWeakCyl 0606;0;6;1 DrvKnocks
 *   0607: the same six as Prv*, and 0607;0;7;1 PrvStored (mask 0001)
 *
 * 0x604 to 0x607 put a figure on the wire one up, "not known" as 0, and
 * the TRI takes the unit off again: initOffset -1 on every row, -1.0 on
 * the tenths (biased ten), -1.0 s on StartCrank (biased 31 units), -64.5 on
 * the deviations, -51 on StartClt (config.h, WIRE_BIAS).
 *
 * The third column is the format: 0 is big endian, and every one of our own
 * sensors carries a 0 while the car's carry a 1.
 *
 * ALL EIGHT FRAMES ARE READ BY THE DISPLAY NOW. 0x602 and 0x603 used to be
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
    v.health_idle   = 0x11u;
    v.health_misf   = 0x22u;
    v.health_misf_avg = 0x77u;
    v.health_idle_s = 0x33u;
    v.health_crank  = 0x44u;
    v.health_dip    = 0x55u;
    v.health_clt    = 0x66u;
    v.health_flags  = HEALTH_FLAG_IDLING | HEALTH_FLAG_START_SEEN |
                      HEALTH_FLAG_DATA_LIVE;
    txframes_health(&v, out);

    TT_EQ(out[0], 0x12u);               /* IdleHealth, one up      */
    TT_EQ(out[1], 0x23u);               /* Misfires                */
    TT_EQ(out[2], 0x34u);               /* IdleSec                 */
    TT_EQ(out[3], 0x81u);               /* MisfAvg, ten up         */
    TT_EQ(out[4], 0x63u);               /* StartCrank, 31 up       */
    TT_EQ(out[5], 0x56u);               /* StartDip                */
    TT_EQ(out[6], 0x67u);               /* StartClt                */

    /* The TRI rows read single bits as shift = n, mask = 1 << n. */
    TT_EQ(out[7] & 0x01u, HEALTH_FLAG_IDLING);
    TT_EQ((out[7] & 0x02u) >> 1, 1u);
    TT_EQ((out[7] & 0x04u) >> 2, 1u);
    TT_EQ(HEALTH_FLAG_IDLING, 0x01u);
    TT_EQ(HEALTH_FLAG_START_SEEN, 0x02u);
    TT_EQ(HEALTH_FLAG_DATA_LIVE, 0x04u);
    TT_EQ(out[7] >> HEALTH_VERSION_SHIFT, HEALTH_LAYOUT_VERSION);
    TT_EQ(HEALTH_LAYOUT_VERSION, 3u);
}

/* Every field to the value that cannot be mistaken for a reading: 0 on the
 * wire since version 3.0, a reading being one up (config.h, WIRE_BIAS), so
 * a quiet bus is zero in every byte of every frame, as 0x600-0x602 are. */
static void test_health_reads_unknown_on_a_quiet_bus(void)
{
    compute_t c;
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];
    size_t i;

    compute_init(&c);
    memset(&v, 0, sizeof v);
    txframes_gather_health(&v, &c, 10u * DATA_TIMEOUT_MS);
    txframes_health(&v, out);
    for (i = 0; i < 7u; i++) {
        TT_EQ(out[i], 0u);
    }
    TT_EQ(out[7] & 0x1Fu, 0u);          /* not even HealthLive       */
    TT_EQ(out[7] >> HEALTH_VERSION_SHIFT, HEALTH_LAYOUT_VERSION);
    TT_EQ(HEALTH_LAYOUT_VERSION, 3u);
}

/* 0x605, pinned against the TRI rows in the header above. */
static void test_cyl_frame_offsets(void)
{
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];

    memset(&v, 0, sizeof v);
    v.cyl_dev[0] = 0x11u;
    v.cyl_dev[1] = 0x22u;
    v.cyl_dev[2] = 0x33u;
    v.cyl_dev[3] = 0x44u;
    v.cyl_weak   = 3u;
    v.cyl_blocks = 0x55u;
    v.knock_retard = 0xA3u;
    v.cyl_flags  = CYL_FLAG_NAMED | CYL_FLAG_DATA_LIVE;
    txframes_cyl(&v, out);

    TT_EQ(out[0], 0x12u);               /* Cyl1, one up            */
    TT_EQ(out[1], 0x23u);               /* Cyl2                    */
    TT_EQ(out[2], 0x34u);               /* Cyl3                    */
    TT_EQ(out[3], 0x45u);               /* Cyl4                    */
    TT_EQ(out[4], 4u);                  /* CylWeak, 3              */
    TT_EQ(out[5], 0x56u);               /* CylBlocks               */
    TT_EQ(out[6] & 0x0Fu, 4u);          /* PullRetard 3, mask 000F */
    TT_EQ((out[6] & 0xF0u) >> 4, 11u);  /* DrvRetard 10, shift 4   */
    TT_EQ(out[7] & 0x01u, CYL_FLAG_NAMED);
    TT_EQ(CYL_FLAG_NAMED, 0x01u);
    TT_EQ((out[7] & 0x04u) >> 2, 1u);
    TT_EQ(out[7] >> HEALTH_VERSION_SHIFT, CYL_LAYOUT_VERSION);
    TT_EQ(CYL_LAYOUT_VERSION, 2u);
}

/* As 0x604: before anything is known, and on a quiet bus, 0 everywhere. */
static void test_cyl_reads_unknown_before_a_block_and_on_a_quiet_bus(void)
{
    compute_t c;
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];
    size_t i;

    compute_init(&c);
    memset(&v, 0, sizeof v);
    txframes_gather_cyl(&v, &c, 10u * DATA_TIMEOUT_MS);
    txframes_cyl(&v, out);
    for (i = 0; i < 7u; i++) {
        TT_EQ(out[i], 0u);
    }
    TT_EQ(out[7] & 0x1Fu, 0u);

    /* Live but no block yet, and no pull: the four, CylWeak and both
     * nibbles of the retard still unknown. */
    TT_EQ(compute_knock_retard(&c), HEALTH_UNKNOWN);
    TT_EQ(compute_cyl_dev(&c, 1u), HEALTH_UNKNOWN);
    TT_EQ(compute_cyl_dev(&c, 4u), HEALTH_UNKNOWN);
    TT_EQ(compute_cyl_dev(&c, 0u), HEALTH_UNKNOWN);
    TT_EQ(compute_cyl_dev(&c, 5u), HEALTH_UNKNOWN);
    TT_EQ(compute_cyl_weak(&c), HEALTH_UNKNOWN);
    TT_EQ(compute_cyl_blocks(&c), 0u);
}

/* End to end off the first drive on the new gasket, `54`: cylinder 3 the
 * weakest when the log ends, as aqyecu's tools/cylscan.py names it at every warm stop
 * of that drive (aqyecu's docs/engine-health/open.md S1). The log ends with
 * the engine stopped: the last idle's figure is held and no name is. */
static void test_cylinder_three_on_the_wire(void)
{
    replay_result_t r;
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];

    TT_TRUE(replay_log("54_8z_first_drive_z1.txt", &r));
    memset(&v, 0, sizeof v);
    txframes_gather_cyl(&v, &r.cp, r.cp.last_data_ms);
    txframes_cyl(&v, out);

    TT_EQ(unwire(out[4], WIRE_BIAS), 3u);   /* CylWeak             */
    TT_EQ(unwire(out[2], WIRE_BIAS), 101u); /* cylinder 3, -13.5 % */
    TT_EQ(unwire(out[0], WIRE_BIAS), 131u); /* cylinder 1, +1.5 %  */
    TT_EQ(unwire(out[1], WIRE_BIAS), 146u); /* cylinder 2, +9.0 %  */
    TT_EQ(unwire(out[3], WIRE_BIAS), 133u); /* cylinder 4, +2.5 %  */
    TT_EQ(out[5], 255u);                /* figures since the last start, saturated */
    TT_TRUE(!(out[7] & CYL_FLAG_NAMED));
    TT_TRUE(out[7] & CYL_FLAG_DATA_LIVE);
}

/* A log that ends at an idle, `20`: the camshaft's mark holds a name when it
 * does, and under that name cylinder 3 is the weakest and 2 the strongest
 * -- on the car before any image moved fuel between the cylinders, where
 * the strongest slot was cylinder 2 at every injector cut. The name comes
 * from the frames' timing alone. */
static void test_the_mark_names_the_cylinders_on_the_wire(void)
{
    replay_result_t r;
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];

    TT_TRUE(replay_log("20_postfix_final_z1.txt", &r));
    memset(&v, 0, sizeof v);
    txframes_gather_cyl(&v, &r.cp, r.cp.last_data_ms);
    txframes_cyl(&v, out);

    TT_TRUE(out[7] & CYL_FLAG_NAMED);
    TT_EQ(unwire(out[4], WIRE_BIAS), 3u);
    TT_EQ(unwire(out[0], WIRE_BIAS), 158u);
    TT_EQ(unwire(out[1], WIRE_BIAS), 159u);
    TT_EQ(unwire(out[2], WIRE_BIAS), 89u);
    TT_EQ(unwire(out[3], WIRE_BIAS), 107u);
    TT_EQ(unwire(out[5], WIRE_BIAS), 85u);
}

/* 0x606 and 0x607 share one layout, pinned against the TRI rows above. */
static void test_drive_frame_offsets(void)
{
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];

    memset(&v, 0, sizeof v);
    v.hist.idle_s = 0x1234u;
    v.hist.health = 0x43u;
    v.hist.misf = 0x47u;
    v.hist.weak = 0x68u;
    v.hist.weak_cyl = 3u;
    v.hist.knocks = 0x2Au;
    v.hist_flags = HIST_FLAG_DATA_LIVE | HIST_FLAG_STORED;
    txframes_hist(&v, out);

    TT_EQ(be16(out), 0x1234u);          /* IdleS, big endian       */
    TT_EQ(out[2], 0x44u);               /* Health, one up          */
    TT_EQ(out[3], 0x51u);               /* Misf, ten up            */
    TT_EQ(out[4], 0x69u);               /* Weak                    */
    TT_EQ(out[5], 4u);                  /* WeakCyl, 3              */
    TT_EQ(out[6], 0x2Bu);               /* Knocks                  */
    TT_EQ(out[7] & 0x01u, HIST_FLAG_STORED);
    TT_EQ(HIST_FLAG_STORED, 0x01u);
    TT_EQ(out[7] >> HEALTH_VERSION_SHIFT, HIST_LAYOUT_VERSION);
    TT_EQ(HIST_LAYOUT_VERSION, 2u);
}

static void test_drive_frames_read_unknown_on_a_quiet_bus(void)
{
    compute_t c;
    tx_values_t v;
    hist_record_t prev;
    uint8_t out[TXFRAME_DLC];

    compute_init(&c);
    prev.idle_s = 500u;
    prev.health = 60u;
    prev.misf = 50u;
    prev.weak = 100u;
    prev.weak_cyl = 3u;
    prev.knocks = 7u;
    memset(&v, 0, sizeof v);
    txframes_gather_drive(&v, &c, 10u * DATA_TIMEOUT_MS);
    txframes_hist(&v, out);
    TT_EQ(be16(out), 0u);
    TT_EQ(out[2], 0u);
    TT_EQ(out[3], 0u);
    TT_EQ(out[5], 0u);
    TT_EQ(out[6], 0u);
    txframes_gather_prev(&v, &c, &prev, true, 10u * DATA_TIMEOUT_MS);
    txframes_hist(&v, out);
    TT_EQ(out[2], 0u);
    TT_EQ(out[6], 0u);
    TT_EQ(out[7] & 0x1Fu, 0u);
}

/* End to end off `54`: the whole drive's warm idles, the oracle's numbers. */
static void test_the_drive_on_the_wire(void)
{
    replay_result_t r;
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];

    TT_TRUE(replay_log("54_8z_first_drive_z1.txt", &r));
    memset(&v, 0, sizeof v);
    txframes_gather_drive(&v, &r.cp, r.cp.last_data_ms);
    txframes_hist(&v, out);
    TT_EQ(be16(out), 1356u);            /* 22.6 min of warm idle   */
    TT_EQ(unwire(out[2], WIRE_BIAS), 67u);         /* IdleHealth, the mean */
    TT_EQ(unwire(out[3], WIRE_BIAS_TENTHS), 71u);  /* 7.1 a minute       */
    TT_EQ(unwire(out[4], WIRE_BIAS), 103u);        /* weakest -12.5 %    */
    TT_EQ(unwire(out[5], WIRE_BIAS), 3u);
    TT_TRUE(out[7] & HIST_FLAG_DATA_LIVE);
}

/* End to end off `24`, a drive with full-throttle pulls: the knock control
 * took spark away twice, its largest step seven bits of b4 - b1, and the
 * last pull of the drive was clean. The oracle's numbers
 * (tools/idledips.py, knock_summary()), in the bytes the display reads: the
 * drive's count on 0x606, the two nibbles on 0x605. And `31`, a drive whose
 * pulls were all clean: zero in all three, which is not "not known". */
static void test_the_knock_control_on_the_wire(void)
{
    replay_result_t r;
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];

    TT_TRUE(replay_log("24_mafswap_drive_z1.txt", &r));
    memset(&v, 0, sizeof v);
    txframes_gather_cyl(&v, &r.cp, r.cp.last_data_ms);
    txframes_cyl(&v, out);
    TT_EQ(out[6] & 0x0Fu, 1u);          /* PullRetard 0: the last pull clean */
    TT_EQ((out[6] & 0xF0u) >> 4, 8u);   /* DrvRetard 7             */
    txframes_gather_drive(&v, &r.cp, r.cp.last_data_ms);
    txframes_hist(&v, out);
    TT_EQ(unwire(out[6], WIRE_BIAS), 2u);   /* DrvKnocks           */

    TT_TRUE(replay_log("31_step4_drive_z1.txt", &r));
    memset(&v, 0, sizeof v);
    txframes_gather_cyl(&v, &r.cp, r.cp.last_data_ms);
    txframes_cyl(&v, out);
    TT_EQ(out[6], 0x11u);               /* 0 and 0, each one up    */
    txframes_gather_drive(&v, &r.cp, r.cp.last_data_ms);
    txframes_hist(&v, out);
    TT_EQ(out[6], 1u);                  /* DrvKnocks 0             */
}

/* The wire's bias at its edges (config.h, WIRE_BIAS): "not known" to 0 in
 * every figure byte and nibble, a saturated reading to 255 (15), and the
 * rows in tenths and in 32 ms units carried far enough that the TRI's -1
 * lands on 0 -- reading as the display does, raw x scale + offset. */
static void test_the_wire_bias_at_its_edges(void)
{
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];

    memset(&v, 0, sizeof v);
    v.health_idle = HEALTH_UNKNOWN;
    v.health_misf = HEALTH_SAT;
    v.health_idle_s = 0u;
    v.health_misf_avg = 0u;
    v.health_crank = 0u;
    v.health_dip = HEALTH_UNKNOWN;
    v.health_clt = 0u;
    txframes_health(&v, out);
    TT_EQ(out[0], 0u);
    TT_EQ(out[1], 255u);
    TT_EQ(out[2], 1u);                  /* IdleSec 0 is a reading  */
    TT_EQ(out[3], 10u);                 /* 10 x 0.1 - 1 = 0.0      */
    TT_EQ(out[4], 31u);                 /* 31 x 0.032 - 1 = -0.008 */
    TT_EQ(out[5], 0u);
    TT_EQ(out[6], 1u);                  /* -50 C, under -51        */

    v.health_misf_avg = 245u;
    v.health_crank = 224u;
    txframes_health(&v, out);
    TT_EQ(out[3], 255u);                /* 24.5 a minute           */
    TT_EQ(out[4], 255u);                /* 7.17 s                  */
    v.health_misf_avg = HEALTH_SAT;
    v.health_crank = HEALTH_SAT;
    txframes_health(&v, out);
    TT_EQ(out[3], 255u);                /* saturates, not wraps    */
    TT_EQ(out[4], 255u);
    v.health_misf_avg = HEALTH_UNKNOWN;
    v.health_crank = HEALTH_UNKNOWN;
    txframes_health(&v, out);
    TT_EQ(out[3], 0u);
    TT_EQ(out[4], 0u);

    v.knock_retard = HEALTH_UNKNOWN;
    txframes_cyl(&v, out);
    TT_EQ(out[6], 0u);                  /* both nibbles "not known" */
    v.knock_retard = (uint8_t)(KNOCK_NIBBLE_MAX << 4 | KNOCK_NIBBLE_MAX);
    txframes_cyl(&v, out);
    TT_EQ(out[6], 0xFFu);               /* 14 and 14, one up       */
    v.knock_retard = (uint8_t)(0xF0u | KNOCK_NIBBLE_MAX);
    txframes_cyl(&v, out);
    TT_EQ(out[6], 0x0Fu);               /* no pull in the drive is impossible
                                         * with one in the pull, but each
                                         * nibble stands alone */

    v.hist.misf = 0u;
    v.hist.knocks = HEALTH_SAT;
    txframes_hist(&v, out);
    TT_EQ(out[3], 10u);
    TT_EQ(out[6], 255u);
}

/* End to end off the real cold start, as main.c would transmit it at the end
 * of the log: the start the owner remembers as nearly dying, in the bytes the
 * display will show. The oracle's numbers, through txframes. */
static void test_the_cold_start_on_the_wire(void)
{
    replay_result_t r;
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];

    TT_TRUE(replay_log("18_coldstart_z1.txt", &r));
    memset(&v, 0, sizeof v);
    txframes_gather_health(&v, &r.cp, r.cp.last_data_ms);
    txframes_health(&v, out);

    TT_EQ(compute_idle_rough(&r.cp), 85u); /* 2.66 rpm             */
    TT_EQ(unwire(out[0], WIRE_BIAS), (85u * 25u) >> 4); /* 132, the index */
    TT_EQ(unwire(out[1], WIRE_BIAS), 14u);         /* the last idle minute */
    TT_EQ(unwire(out[3], WIRE_BIAS_TENTHS), 112u); /* 59 in 315 s: 11.2/min */
    TT_EQ(unwire(out[4], WIRE_BIAS_CRANK), 38u);   /* 1.22 s of cranking */
    TT_EQ(unwire(out[5], WIRE_BIAS), 141u);        /* 451 -> 310 rpm     */
    TT_EQ(unwire(out[6], WIRE_BIAS), 66u);         /* 16 C               */
    TT_TRUE(out[7] & HEALTH_FLAG_START_SEEN);
    TT_TRUE(out[7] & HEALTH_FLAG_DATA_LIVE);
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
    TT_RUN(test_health_reads_unknown_on_a_quiet_bus);
    TT_RUN(test_the_cold_start_on_the_wire);
    TT_RUN(test_cyl_frame_offsets);
    TT_RUN(test_cyl_reads_unknown_before_a_block_and_on_a_quiet_bus);
    TT_RUN(test_cylinder_three_on_the_wire);
    TT_RUN(test_the_mark_names_the_cylinders_on_the_wire);
    TT_RUN(test_drive_frame_offsets);
    TT_RUN(test_drive_frames_read_unknown_on_a_quiet_bus);
    TT_RUN(test_the_drive_on_the_wire);
    TT_RUN(test_the_knock_control_on_the_wire);
    TT_RUN(test_the_wire_bias_at_its_edges);
    return TT_SUMMARY();
}
