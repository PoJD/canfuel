/* test_decode.c -- the C twin of TestDecode and TestSpeedGate in
 * tools/test_replay.py. Same frames, same expected numbers, only in the
 * scaled integers the firmware actually uses.
 */

#include <string.h>

#include "config.h"
#include "decode.h"
#include "logread.h"
#include "tt.h"

/* Build a frame from a hex string, the way the Python tests do. */
static void feed(decode_state_t *st, uint16_t id, const char *hex)
{
    uint8_t data[8];
    size_t n = strlen(hex) / 2;
    size_t i;
    for (i = 0; i < n && i < sizeof data; i++) {
        data[i] = (uint8_t)lr_hex2(hex + 2 * i);
    }
    decode_frame(st, id, data, (uint8_t)n);
}

/* --- the signal table --------------------------------------------------- */

static void test_rpm(void)
{
    decode_state_t st;
    decode_init(&st);
    /* b2-b3 = 90 0c -> 0x0C90 = 3216 quarters -> 804 rpm */
    feed(&st, CAN_ID_ENGINE, "0123900c25261725");
    TT_EQ(st.rpm_q4, 3216);
    TT_EQ(decode_rpm(&st), 804);
}

static void test_torque_and_throttle(void)
{
    decode_state_t st;
    decode_init(&st);
    feed(&st, CAN_ID_ENGINE, "0123900c25261725");
    TT_EQ(st.throttle, 0x26);
    TT_EQ(st.torque_ind_cnm, 0x25 * TORQUE_CNM_PER_BIT);
}

/* The ECU's own frames: copied as they came, and refused short; its older
 * two are not ours after 7.0. */
static void test_the_ecu_frames_are_copied(void)
{
    static const uint16_t k_ids[3] = { CAN_ID_TEL_FAST, CAN_ID_TEL_CYL, CAN_ID_TEL_REST };
    decode_state_t st;
    uint8_t f[8] = { 0x80, 0x11, 0x50, 0x1B, 0xDF, 0xF7, 0x4F, 0xB8 };
    unsigned i;

    decode_init(&st);
    for (i = 0; i < 3u; i++) {
        f[7] = (uint8_t)(0xB8u + i);
        TT_TRUE(decode_frame(&st, k_ids[i], f, 8u));
        TT_EQ(st.tel[0], 0x80);
        TT_EQ(st.tel[7], 0xB8 + i);
        TT_FALSE(decode_frame(&st, k_ids[i], f, 7u));
    }
    TT_FALSE(decode_frame(&st, 0x6B0u, f, 8u));
    TT_FALSE(decode_frame(&st, 0x6B1u, f, 8u));
}

static void test_clt(void)
{
    decode_state_t st;
    decode_init(&st);
    feed(&st, CAN_ID_COOLANT, "8fbe3000004e2900");
    TT_EQ(st.clt_c100, 0xBE * 75 - 4800);       /* 94.50 C */
}

/* The ECU's own idle target, 0x288 b5: 78 is 780 rpm, this car warm. Before
 * the frame, and from one too short to hold it, there is none. */
static void test_the_idle_target(void)
{
    static const uint8_t f[8] = { 0x8F, 0xBE, 0x30, 0, 0, 0x4E, 0x29, 0 };
    decode_state_t st;

    decode_init(&st);
    TT_EQ(st.idle_target, IDLE_NO_TARGET);
    TT_FALSE(decode_frame(&st, CAN_ID_COOLANT, f, 5u));
    TT_EQ(st.idle_target, IDLE_NO_TARGET);
    TT_TRUE(decode_frame(&st, CAN_ID_COOLANT, f, 6u));
    TT_EQ(st.idle_target, 78u);
}

static void test_clt_error_value(void)
{
    decode_state_t st;
    decode_init(&st);
    feed(&st, CAN_ID_COOLANT, "8fff3000004e2900");
    TT_EQ(st.clt_c100, DECODE_TEMP_INVALID);
}

/* raw - 60 C, opendbc's Kombi_2 (docs/firmware/can-decoding.md question 10): a warm
 * idle's raw 160 is 100 C. */
static void test_oil_scale(void)
{
    decode_state_t st;
    decode_init(&st);
    feed(&st, CAN_ID_OIL, "010000a0b800ff00");
    TT_EQ(st.oil_c100, 10000);
    feed(&st, CAN_ID_OIL, "010000004e00ff00");
    TT_EQ(st.oil_c100, -6000);
}

static void test_oil_error_value(void)
{
    decode_state_t st;
    decode_init(&st);
    feed(&st, CAN_ID_OIL, "030000ffb800ff00");
    TT_EQ(st.oil_c100, DECODE_TEMP_INVALID);
}

/* Bit 7 of 0x320 b2 is the reserve lamp and is not decoded. What must still
 * hold is that it never leaks into the litres: 0x80 is an empty tank with the
 * lamp on, not 128 litres. */
static void test_reserve_lamp_does_not_leak_into_the_litres(void)
{
    decode_state_t st;
    decode_init(&st);
    feed(&st, CAN_ID_TANK, "0400800000000000");
    TT_EQ(st.tank_l, 0);
    feed(&st, CAN_ID_TANK, "04008a0000000000");
    TT_EQ(st.tank_l, 10);                       /* 0x8A = 10 l, lamp on */
}

/* Zero litres is a real reading -- 17_drive_property_z1 sloshes between 0 and
 * 3 on a nearly empty tank -- so there is no sentinel available and the flag
 * is the only thing separating "empty" from "never heard from". compute.c
 * latches the first at-rest reading into a baseline that reaches the EEPROM,
 * so getting this wrong stores a level nobody sent. */
static void test_the_tank_is_invalid_until_a_frame_carries_it(void)
{
    decode_state_t st;
    decode_init(&st);
    TT_FALSE(st.tank_valid);
    TT_EQ(st.tank_l, 0);

    feed(&st, CAN_ID_TANK, "0400800000000000");     /* empty, lamp on */
    TT_TRUE(st.tank_valid);
    TT_EQ(st.tank_l, 0);                            /* and still zero litres */
}

/* A frame too short to carry the level must not validate it either. */
static void test_a_short_tank_frame_validates_nothing(void)
{
    decode_state_t st;
    decode_init(&st);
    feed(&st, CAN_ID_TANK, "0400");                 /* dlc 2, needs 3 */
    TT_FALSE(st.tank_valid);
}

/* --- the fuel counter, traps 3 and the masking -------------------------- */

static void test_counter_masking(void)
{
    decode_state_t st;
    decode_init(&st);
    feed(&st, CAN_ID_FUEL, "f208ffff00000000");
    TT_EQ(st.fuel_counter, 0x7FFF);
    TT_TRUE(st.fuel_counter_valid);
}

/* TRAP 3. Bit 15 is not part of the number and it is not constant either: it
 * is zero from ignition on until the first wrap and permanently one after. It
 * is no longer decoded as a flag, so what has to be proved is that the mask
 * drops it -- the SAME counter value must come out whichever way that bit
 * sits. If this ever fails, every fuel total is out by up to 32,768 ul. */
static void test_bit_15_never_reaches_the_counter(void)
{
    decode_state_t st;
    decode_init(&st);

    feed(&st, CAN_ID_FUEL, "f2085c7c00000000");     /* bit 15 clear */
    TT_EQ(st.fuel_counter, 0x7C5C);

    feed(&st, CAN_ID_FUEL, "f2085cfc00000000");     /* bit 15 set   */
    TT_EQ(st.fuel_counter, 0x7C5C);
}

/* --- trap 1: the speed gate is a bit mask, not an equality -------------- */

static bool gate(uint8_t b1)
{
    decode_state_t st;
    uint8_t data[8] = { 0x00, 0x00, 0x5b, 0x13, 0xfe, 0xfe, 0x00, 0x13 };
    decode_init(&st);
    data[1] = b1;
    decode_frame(&st, CAN_ID_SPEED, data, 8);
    return st.speed_valid;
}

static void test_gate_accepted_states(void)
{
    TT_TRUE(gate(0x40));
    TT_TRUE(gate(0x48));        /* the majority state in 07_accel */
    TT_TRUE(gate(0x50));
    TT_TRUE(gate(0x58));
}

static void test_gate_rejected_states(void)
{
    TT_FALSE(gate(0x00));
    TT_FALSE(gate(0x42));       /* init ramp, two frames only */
    TT_FALSE(gate(0x43));       /* init ramp after ignition on */
    TT_FALSE(gate(0x03));
}

static void test_stale_speed_is_kept_but_flagged(void)
{
    decode_state_t st;
    decode_init(&st);
    feed(&st, CAN_ID_SPEED, "00405b13fefe0013");
    TT_TRUE(st.speed_valid);
    TT_EQ(st.speed_mmh, 24775);                 /* 24.775 km/h */

    /* The ramp must not overwrite the last good reading, only invalidate it. */
    feed(&st, CAN_ID_SPEED, "00430100fefe001d");
    TT_FALSE(st.speed_valid);
    TT_EQ(st.speed_mmh, 24775);
}

/* 0x4A0, the four wheels: a word each, low byte first, the lowest bit not the
 * speed's, 0.01 km/h -- front left, front right, rear left, rear right. A
 * short one changes nothing. */
static void test_the_four_wheels(void)
{
    decode_state_t st;
    const uint8_t d[8] = { 0x20, 0x4E, 0x23, 0x4E, 0x04, 0x4E, 0x00, 0xFF };

    decode_init(&st);
    TT_TRUE(decode_frame(&st, CAN_ID_WHEELS, d, 8));
    TT_EQ(st.wheel[0], 10000u);                 /* 100 km/h */
    TT_EQ(st.wheel[1], 10001u);
    TT_EQ(st.wheel[2], 9986u);
    TT_EQ(st.wheel[3], 0x7F80u);
    TT_FALSE(decode_frame(&st, CAN_ID_WHEELS, d + 1, 7));
    TT_EQ(st.wheel[0], 10000u);
}

/* --- lengths ------------------------------------------------------------ */

static void test_short_frame_is_rejected(void)
{
    decode_state_t st;
    uint8_t data[8] = { 0 };
    decode_init(&st);
    /* DLC is not uniform on this bus: 0x050 carries 4 bytes and 0x5D0 six.
     * A decoder assuming 8 would read past the end of those. */
    TT_FALSE(decode_frame(&st, CAN_ID_ENGINE, data, 4));
    TT_FALSE(decode_frame(&st, CAN_ID_SPEED, data, 2));
    TT_TRUE(decode_frame(&st, CAN_ID_SPEED, data, 4));
}

static void test_unknown_id_is_ignored(void)
{
    decode_state_t st;
    uint8_t data[8] = { 0 };
    decode_init(&st);
    TT_FALSE(decode_frame(&st, 0x5A0, data, 8));
    TT_FALSE(decode_frame(&st, 0x488, data, 8));
}

/* --- against the real logs ---------------------------------------------- */

static void test_ign_only_is_engine_off_and_counter_zero(void)
{
    log_file_t lf;
    decode_state_t st;
    size_t i;
    uint16_t max_counter = 0;
    uint16_t max_rpm = 0;

    TT_TRUE(log_load("01_ign_only.txt", &lf, true));
    decode_init(&st);
    for (i = 0; i < lf.count; i++) {
        decode_frame(&st, lf.frames[i].can_id, lf.frames[i].data, lf.frames[i].dlc);
        if (st.fuel_counter > max_counter) { max_counter = st.fuel_counter; }
        if (st.rpm_q4 > max_rpm) { max_rpm = st.rpm_q4; }
    }
    TT_EQ(max_counter, 0);
    TT_EQ(max_rpm, 0);
    TT_EQ(st.clt_c100, 10050);      /* 100.5 C, per fixtures/README.md */
    log_free(&lf);
}

static void test_accel_peak_speed_needs_the_corrected_gate(void)
{
    log_file_t lf;
    decode_state_t st;
    size_t i;
    uint32_t peak = 0;

    TT_TRUE(log_load("07_accel.txt", &lf, true));
    decode_init(&st);
    for (i = 0; i < lf.count; i++) {
        decode_frame(&st, lf.frames[i].can_id, lf.frames[i].data, lf.frames[i].dlc);
        if (st.speed_valid && st.speed_mmh > peak) { peak = st.speed_mmh; }
    }
    /* 24.78 km/h, and it is only reachable because 0x48 passes the gate. */
    TT_EQ(peak, 24775);
    log_free(&lf);
}

static void test_idle_is_797_rpm(void)
{
    log_file_t lf;
    decode_state_t st;
    size_t i, n = 0;
    uint32_t sum = 0;

    TT_TRUE(log_load("02_idle_60s.txt", &lf, true));
    decode_init(&st);
    for (i = 0; i < lf.count; i++) {
        if (lf.frames[i].can_id != CAN_ID_ENGINE) { continue; }
        decode_frame(&st, lf.frames[i].can_id, lf.frames[i].data, lf.frames[i].dlc);
        sum += decode_rpm(&st);
        n++;
    }
    TT_TRUE(n > 1000);
    TT_NEAR(sum / n, 797, 3);
    log_free(&lf);
}

int main(void)
{
    printf("test_decode\n");
    TT_RUN(test_rpm);
    TT_RUN(test_torque_and_throttle);
    TT_RUN(test_the_ecu_frames_are_copied);
    TT_RUN(test_clt);
    TT_RUN(test_the_idle_target);
    TT_RUN(test_clt_error_value);
    TT_RUN(test_oil_scale);
    TT_RUN(test_oil_error_value);
    TT_RUN(test_reserve_lamp_does_not_leak_into_the_litres);
    TT_RUN(test_the_tank_is_invalid_until_a_frame_carries_it);
    TT_RUN(test_a_short_tank_frame_validates_nothing);
    TT_RUN(test_counter_masking);
    TT_RUN(test_bit_15_never_reaches_the_counter);
    TT_RUN(test_gate_accepted_states);
    TT_RUN(test_gate_rejected_states);
    TT_RUN(test_stale_speed_is_kept_but_flagged);
    TT_RUN(test_the_four_wheels);
    TT_RUN(test_short_frame_is_rejected);
    TT_RUN(test_unknown_id_is_ignored);
    TT_RUN(test_ign_only_is_engine_off_and_counter_zero);
    TT_RUN(test_accel_peak_speed_needs_the_corrected_gate);
    TT_RUN(test_idle_is_797_rpm);
    return TT_SUMMARY();
}
