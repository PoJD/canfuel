/* test_cylconfig.c -- 0x6B2's status into CylConfig, 0x607 b5-b6.
 *
 * The contract is aqyecu's docs/audit/engine-health/AQY-tel6-CylConfig.md
 * (the frames and the table below are its own); config.h, "the idle's four
 * bytes", is what the firmware makes of it. Everything here goes the way the
 * device does it: decode_frame(), decode_cyl_seen() with the pass's time,
 * decode_cyl_age() and txframes_knock() before 0x607 leaves, and the number
 * is read off the frame as mfd15's row reads it --
 *
 *   0607;0;5;2 CylConfig   big endian, unsigned, x 1, -1
 *
 * so "not known" is -1 here as on the display, never 0.
 *
 * WHAT IS NOT HERE, because a host cannot hold it: the receive boundary
 * (hal_can.c drops an extended frame, a remote one and a length code above
 * 8 before decode_frame() sees anything), the ninth hardware filter, and
 * what the display draws. test_scheduler.c drives the same path among a
 * recorded drive's frames.
 */

#include <string.h>

#include "config.h"
#include "compute.h"
#include "decode.h"
#include "txframes.h"
#include "tt.h"

/* --- the test's own arithmetic, written a second way --------------------- */

/* CRC-8/SMBUS a bit at a time: polynomial 0x07, from 0, not reflected, no
 * final XOR. decode.c does a byte in one step; this is what it has to equal. */
static uint8_t ref_crc8(const uint8_t *p, size_t n)
{
    uint8_t crc = 0u;
    size_t i;
    int bit;

    for (i = 0; i < n; i++) {
        crc ^= p[i];
        for (bit = 0; bit < 8; bit++) {
            crc = (crc & 0x80u) ? (uint8_t)((crc << 1) ^ 0x07u)
                                : (uint8_t)(crc << 1);
        }
    }
    return crc;
}

/* A byte's digit, its step from the image's own byte for that cylinder plus
 * 5: 1 to 9, 0 for none. From 9.1 a byte further than four steps reads 1 or
 * 9 where it is one the ECU takes, 124 to 140, and has none where not. */
static int ref_digit(uint8_t v, int b)
{
    int d = (int)v - b + 5;

    if (d >= 1 && d <= 9) {
        return d;
    }
    if (v < 124 || v > 140) {
        return 0;
    }
    return (d < 1) ? 1 : 9;
}

/* The number for four bytes in the wire's order, cylinders 1, 3, 4, 2; -1
 * when one has no digit. The own four are set B, 128 / 128 / 138 / 134 on
 * 1 / 2 / 3 / 4: what releases 4 to 10 have, and what fresh() says for the
 * later ones. */
static int ref_number(uint8_t c1, uint8_t c3, uint8_t c4, uint8_t c2)
{
    int d1 = ref_digit(c1, 128), d2 = ref_digit(c2, 128);
    int d3 = ref_digit(c3, 138), d4 = ref_digit(c4, 134);

    if (d1 == 0 || d2 == 0 || d3 == 0 || d4 == 0) {
        return -1;
    }
    return 1000 * d1 + 100 * d2 + 10 * d3 + d4;
}

/* A status as the ECU would send it. */
static void status(uint8_t *out, uint8_t b0, uint8_t release,
                   uint8_t c1, uint8_t c3, uint8_t c4, uint8_t c2,
                   uint8_t number)
{
    out[0] = b0;
    out[1] = release;
    out[2] = c1;
    out[3] = c3;
    out[4] = c4;
    out[5] = c2;
    out[6] = number;
    out[7] = ref_crc8(out, 7u);
}

/* --- the device's path ---------------------------------------------------- */

/* 0x6B6's page 9 (release 11 on): the image's own four, cylinders 1, 3, 4, 2
 * on the wire. */
static void own_page(decode_state_t *st, uint8_t c1, uint8_t c2, uint8_t c3,
                     uint8_t c4)
{
    uint8_t d[8] = { 0x93, 0, 0, 0, 0, 0x5C, 0, 0 };

    d[1] = c1;
    d[2] = c3;
    d[3] = c4;
    d[4] = c2;
    TT_TRUE(decode_frame(st, CAN_ID_TEL_REST, d, 8u));
}

/* A converter started, with an image whose own four are set B's: the
 * contract's frames below carry release 42, which says its own. */
static void fresh(decode_state_t *st)
{
    decode_init(st);
    own_page(st, 128, 128, 138, 134);
}

/* One 0x6B2 arriving at `now`, as main.c takes a frame in. */
static void take_dlc(decode_state_t *st, const uint8_t *d, uint8_t dlc,
                     uint32_t now)
{
    if (decode_frame(st, CAN_ID_CYL, d, dlc)) {
        decode_cyl_seen(st, now);
    }
}

static void take(decode_state_t *st, const uint8_t *d, uint32_t now)
{
    take_dlc(st, d, 8u, now);
}

/* What the display shows after the 0x607 that leaves at `now`: the word at
 * b5-b6 times 1, less 1. The knock figures are "not known" throughout, so
 * the frame's other bytes are checked for standing still as well. */
static int shown_at(decode_state_t *st, uint32_t now)
{
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];
    uint8_t i;

    memset(&v, 0, sizeof v);
    memset(v.knock, HEALTH_UNKNOWN, sizeof v.knock);
    decode_cyl_age(st, now);
    txframes_knock(&v, st, out);
    for (i = 0u; i < 5u; i++) {
        TT_EQ(out[i], 0u);
    }
    TT_EQ(out[7], (uint8_t)(HEALTH_LAYOUT_VERSION << HEALTH_VERSION_SHIFT));
    return (int)(((unsigned)out[5] << 8) | out[6]) - 1;
}

/* Two statuses the ECU's period apart, then the number. */
#define PERIOD  160u

static int after_two(const uint8_t *d)
{
    decode_state_t st;

    fresh(&st);
    take(&st, d, 1000u);
    take(&st, d, 1000u + PERIOD);
    return shown_at(&st, 1000u + PERIOD);
}

/* --- the contract's own frames and table ---------------------------------- */

static void test_the_reference_crc_is_the_contracts(void)
{
    TT_EQ(ref_crc8((const uint8_t *)"123456789", 9u), 0xF4u);
}

static void test_the_contracts_six_frames(void)
{
    static const struct { uint8_t d[8]; int number; } k[] = {
        { { 0x60, 0x2A, 0x82, 0x88, 0x86, 0x80, 0x00, 0xD0 }, 7535 },
        { { 0x62, 0x2A, 0x80, 0x88, 0x86, 0x82, 0x09, 0xB8 }, 5735 },
        { { 0x66, 0x2A, 0x80, 0x88, 0x86, 0x82, 0x09, 0xCD }, 5735 },
        { { 0x62, 0x2A, 0x80, 0x88, 0x86, 0x82, 0x00, 0x87 }, 5735 },
        { { 0x66, 0x2A, 0x80, 0x88, 0x86, 0x82, 0x00, 0xF2 }, 5735 },
        /* the contract's sixth had no number, and to 9.0 none here: 3 ten
         * under B and 4 four under read 1 from 9.1 */
        { { 0x61, 0x2A, 0x82, 0x80, 0x82, 0x80, 0x0A, 0x22 }, 7511 },
    };
    size_t i;

    for (i = 0; i < sizeof k / sizeof k[0]; i++) {
        decode_state_t st;

        TT_EQ(ref_crc8(k[i].d, 7u), k[i].d[7]);
        fresh(&st);
        TT_EQ(shown_at(&st, 0u), -1);
        take(&st, k[i].d, 1000u);
        TT_EQ(shown_at(&st, 1000u), -1);            /* one is not enough */
        take(&st, k[i].d, 1000u + PERIOD);
        TT_EQ(shown_at(&st, 1000u + PERIOD), k[i].number);
    }
}

static void test_the_contracts_table(void)
{
    /* the wire's four in the firing order, the number, 0x607 b5 and b6 */
    static const struct { uint8_t f[4]; int number; uint8_t b5, b6; } k[] = {
        { { 130, 136, 134, 128 },  7535, 0x1D, 0x70 },  /* release 2's own */
        { { 128, 136, 134, 130 },  5735, 0x16, 0x68 },
        { { 128, 138, 134, 128 },  5555, 0x15, 0xB4 },  /* set B */
        { { 129, 137, 133, 127 },  6444, 0x19, 0x2D },  /* a trim's odd bytes */
        { { 124, 136, 134, 128 },  1535, 0x06, 0x00 },  /* the word's carry */
        { { 124, 134, 130, 124 },  1111, 0x04, 0x58 },  /* B less the reach */
        { { 132, 140, 138, 132 },  9979, 0x26, 0xFC },  /* 3 at the range's end */
        { { 131, 135, 131, 129 },  8622, 0x21, 0xAF },
        { { 127, 139, 137, 125 },  4268, 0x10, 0xAD },
        /* further than the reach, 9.1: 1 or 9 for a byte the ECU takes */
        { { 130, 128, 130, 128 },  7511, 0x1D, 0x58 },  /* 3 ten under B */
        { { 140, 140, 140, 140 },  9979, 0x26, 0xFC },  /* 1, 2, 4 far over */
        { { 133, 138, 134, 128 },  9555, 0x25, 0x54 },  /* 1 five over */
        { { 128, 138, 134, 124 },  5155, 0x14, 0x24 },  /* 2 four under */
        { { 128, 138, 134, 123 },    -1, 0x00, 0x00 },  /* 2 five under: no byte of the ECU's */
        { { 141, 138, 134, 128 },    -1, 0x00, 0x00 },  /* 1 thirteen over: nor this */
    };
    size_t i;

    for (i = 0; i < sizeof k / sizeof k[0]; i++) {
        decode_state_t st;
        tx_values_t v;
        uint8_t d[8], out[TXFRAME_DLC];

        status(d, 0x60u, 0x2Au, k[i].f[0], k[i].f[1], k[i].f[2], k[i].f[3], 0u);
        TT_EQ(ref_number(k[i].f[0], k[i].f[1], k[i].f[2], k[i].f[3]),
              k[i].number);
        TT_EQ(after_two(d), k[i].number);

        fresh(&st);
        take(&st, d, 0u);
        take(&st, d, PERIOD);
        memset(&v, 0, sizeof v);
        txframes_knock(&v, &st, out);
        TT_EQ(out[5], k[i].b5);
        TT_EQ(out[6], k[i].b6);
    }
}

/* Every four of 124 to 140, the range the ECU takes: 17^4 of them, each
 * with a number from 9.1 -- to 9.0 5,103 had one (9 x 9 x 7 x 9: cylinder
 * 3's B is 138, two from the top) and 78,418 none -- each against the table
 * written a second way; 5,103 different numbers still, the others standing
 * at a 1 or a 9. */
static void test_every_four_from_124_to_140(void)
{
    unsigned c1, c3, c4, c2;
    unsigned long known = 0, unknown = 0, wrong = 0;
    uint8_t d[8];

    for (c1 = 124; c1 <= 140; c1++) {
        for (c3 = 124; c3 <= 140; c3++) {
            for (c4 = 124; c4 <= 140; c4++) {
                for (c2 = 124; c2 <= 140; c2++) {
                    int want = ref_number((uint8_t)c1, (uint8_t)c3,
                                          (uint8_t)c4, (uint8_t)c2);
                    int got;

                    status(d, 0x60u, 1u, (uint8_t)c1, (uint8_t)c3,
                           (uint8_t)c4, (uint8_t)c2, 0u);
                    got = after_two(d);
                    if (got != want) {
                        wrong++;
                    }
                    if (got < 0) {
                        unknown++;
                    } else {
                        known++;
                    }
                }
            }
        }
    }
    TT_EQ(wrong, 0);
    TT_EQ(known, 83521);
    TT_EQ(unknown, 0);
}

/* A byte anywhere in 0 to 255, in each of the four places, the others at
 * set B's: the nine within the reach have a digit, and of the others those
 * the ECU takes, 124 to 140 (9.1) -- seventeen a place, and two more for
 * cylinder 3, whose B is 138. */
static void test_every_byte_in_every_place(void)
{
    unsigned place, v;
    unsigned long wrong = 0, known = 0;

    for (place = 0; place < 4u; place++) {
        for (v = 0; v < 256u; v++) {
            uint8_t f[4] = { 128, 138, 134, 128 };
            uint8_t d[8];
            int want;

            f[place] = (uint8_t)v;
            status(d, 0x60u, 7u, f[0], f[1], f[2], f[3], 0u);
            want = ref_number(f[0], f[1], f[2], f[3]);
            if (after_two(d) != want) {
                wrong++;
            }
            if (want >= 0) {
                known++;
            }
        }
    }
    TT_EQ(wrong, 0);
    TT_EQ(known, 4u * 17u + 2u);    /* 3's 141 and 142: within B's reach */
}

/* One cylinder moved a step at a time, the others held: only its digit
 * moves, in its own place -- the wire's b2-b5 are cylinders 1, 3, 4, 2 and
 * the digits 1, 2, 3, 4. */
static void test_one_cylinder_at_a_time(void)
{
    uint8_t d[8];
    unsigned step;

    for (step = 0; step < 9u; step++) {
        int digit = (int)step + 1;

        status(d, 0x60u, 1u, (uint8_t)(124u + step), 138, 134, 128, 0u);
        TT_EQ(after_two(d), 1000 * digit + 555);                /* 1 */
        status(d, 0x60u, 1u, 128, 138, 134, (uint8_t)(124u + step), 0u);
        TT_EQ(after_two(d), 5055 + 100 * digit);                /* 2 */
        status(d, 0x60u, 1u, 128, (uint8_t)(134u + step), 134, 128, 0u);
        TT_EQ(after_two(d), 5505 + 10 * digit);                 /* 3 */
        status(d, 0x60u, 1u, 128, 138, (uint8_t)(130u + step), 128, 0u);
        TT_EQ(after_two(d), 5550 + digit);                      /* 4 */
    }
}

/* From release 11 the digits count from what page 9 says, before it from
 * set B: the edge, each cylinder in its place, the reach, and nothing until
 * the page came (the owner, 24/12/2026: 5555 always the image's own). */
static void test_the_images_own_four_are_5555(void)
{
    decode_state_t st;
    uint8_t d[8];
    unsigned c, step;

    /* release 11's own, before its page and after; the number needs two
     * statuses from there on */
    status(d, 0x60u, 11u, 131, 136, 134, 127, 0u);
    decode_init(&st);
    take(&st, d, 0u);
    take(&st, d, PERIOD);
    TT_EQ(shown_at(&st, PERIOD), -1);
    own_page(&st, 131, 127, 136, 134);
    TT_EQ(shown_at(&st, PERIOD), -1);
    take(&st, d, 2u * PERIOD);
    TT_EQ(shown_at(&st, 2u * PERIOD), -1);
    take(&st, d, 3u * PERIOD);
    TT_EQ(shown_at(&st, 3u * PERIOD), 5555);
    own_page(&st, 131, 127, 136, 134);      /* again and again: no matter */
    TT_EQ(shown_at(&st, 3u * PERIOD), 5555);

    /* the same four from release 10 count from set B, page or none */
    status(d, 0x60u, 10u, 131, 136, 134, 127, 0u);
    for (c = 0; c < 2u; c++) {
        decode_init(&st);
        if (c != 0u) {
            own_page(&st, 131, 127, 136, 134);
        }
        take(&st, d, 0u);
        take(&st, d, PERIOD);
        TT_EQ(shown_at(&st, PERIOD), 8435);
    }

    /* each cylinder's byte from seven under its own to seven over: its own
     * digit to four steps, 1 or 9 further (9.1) -- and none where the byte
     * is not one the ECU takes: cylinder 2's 127 less four is 123, cylinder
     * 3's 136 and five 141 */
    for (c = 0; c < 4u; c++) {
        for (step = 0; step <= 14u; step++) {
            static const int k_weight[4] = { 1000, 100, 10, 1 };
            uint8_t f[4] = { 131, 127, 136, 134 };      /* 1, 2, 3, 4 */
            int by = (int)step - 7;
            int want;

            f[c] = (uint8_t)(f[c] + step - 7u);
            want = 5555 + ((by < -4) ? -4 : (by > 4) ? 4 : by) * k_weight[c];
            if ((by < -4 || by > 4) && (f[c] < 124u || f[c] > 140u)) {
                want = -1;
            }
            status(d, 0x60u, 11u, f[0], f[2], f[3], f[1], 0u);
            decode_init(&st);
            own_page(&st, 131, 127, 136, 134);
            take(&st, d, 0u);
            take(&st, d, PERIOD);
            TT_EQ(shown_at(&st, PERIOD), want);
        }
    }

    /* release 13's own four, 128 / 131 / 137 / 132, and its trim's reach of
     * six: a cylinder five and six steps out stands at its 1 or its 9, and
     * the digits no longer add to 20 by what is past them */
    {
        static const struct { uint8_t f[4]; int number; } k[] = {
            { { 128, 131, 137, 132 }, 5555 },
            { { 132, 131, 133, 132 }, 9515 },   /* +4 -4: 20              */
            { { 133, 131, 132, 132 }, 9515 },   /* +5 -5: the same number */
            { { 134, 131, 131, 132 }, 9515 },   /* +6 -6                  */
            { { 134, 128, 134, 132 }, 9225 },   /* +6 -3 -3: 18, 2 past   */
            { { 126, 125, 140, 137 }, 3189 },   /* -2 -6 +3 +5: 21        */
        };

        for (c = 0; c < sizeof k / sizeof k[0]; c++) {
            status(d, 0x60u, 13u, k[c].f[0], k[c].f[2], k[c].f[3], k[c].f[1],
                   0u);
            decode_init(&st);
            own_page(&st, 128, 131, 137, 132);
            take(&st, d, 0u);
            take(&st, d, PERIOD);
            TT_EQ(shown_at(&st, PERIOD), k[c].number);
        }
    }

    /* a page with a byte of 0 says nothing of that cylinder; the other
     * pages of 0x6B6 leave the four alone */
    for (c = 0; c < 4u; c++) {
        uint8_t f[4] = { 131, 127, 136, 134 };

        f[c] = 0u;
        status(d, 0x60u, 11u, 131, 136, 134, 127, 0u);
        decode_init(&st);
        own_page(&st, f[0], f[1], f[2], f[3]);
        take(&st, d, 0u);
        take(&st, d, PERIOD);
        TT_EQ(shown_at(&st, PERIOD), -1);
    }
    decode_init(&st);
    own_page(&st, 131, 127, 136, 134);
    for (c = 0; c < 16u; c++) {
        uint8_t other[8] = { 0, 1, 2, 3, 4, 5, 6, 7 };

        if (c != 9u) {
            other[0] = (uint8_t)(c << 4);
            TT_TRUE(decode_frame(&st, CAN_ID_TEL_REST, other, 8u));
        }
    }
    take(&st, d, 0u);
    take(&st, d, PERIOD);
    TT_EQ(shown_at(&st, PERIOD), 5555);
}

/* --- what is no status ----------------------------------------------------- */

/* The CRC a byte at a time against the bit loop: every value of every byte
 * with the right check byte is taken, and with any other check byte is not
 * (all 255 wrong ones for a handful of frames). */
static void test_the_crc_a_byte_at_a_time_is_the_bit_loop(void)
{
    unsigned place, v, bad;
    unsigned long taken = 0, refused = 0, total = 0, wrong_total = 0;

    for (place = 0; place < 7u; place++) {
        for (v = 0; v < 256u; v++) {
            decode_state_t st;
            uint8_t d[8] = { 0x60, 0x11, 128, 138, 134, 128, 0x00, 0x00 };

            d[place] = (uint8_t)v;
            d[7] = ref_crc8(d, 7u);
            fresh(&st);
            take(&st, d, 0u);
            total++;
            /* taken in as a first status exactly when the rest of it is
             * one to show: the format, the release, the four */
            if (((d[0] & 0xF0u) == 0x60u && d[1] != 0u &&
                 ref_number(d[2], d[3], d[4], d[5]) >= 0) == (st.cyl_n == 1u)) {
                taken++;
            }
            if (v % 37u == 0u) {
                uint8_t good = d[7];

                for (bad = 0; bad < 256u; bad++) {
                    if ((uint8_t)bad == good) {
                        continue;
                    }
                    d[7] = (uint8_t)bad;
                    fresh(&st);
                    take(&st, d, 0u);
                    wrong_total++;
                    if (st.cyl_n == 0u) {
                        refused++;
                    }
                }
            }
        }
    }
    TT_EQ(taken, total);
    TT_EQ(refused, wrong_total);
    TT_TRUE(wrong_total > 10000u);
}

/* A bit turned over anywhere in a good status, and any two: the CRC finds
 * every one, and the number is "not known" at once -- not after the next. */
static void test_a_turned_bit_is_not_known_at_once(void)
{
    static const uint8_t good[8] =
        { 0x62, 0x2A, 0x80, 0x88, 0x86, 0x82, 0x09, 0xB8 };
    unsigned a, b;
    unsigned long kept = 0;

    for (a = 0; a < 64u; a++) {
        for (b = a; b < 64u; b++) {
            decode_state_t st;
            uint8_t d[8];

            fresh(&st);
            take(&st, good, 0u);
            take(&st, good, PERIOD);
            memcpy(d, good, sizeof d);
            d[a / 8u] ^= (uint8_t)(1u << (a % 8u));
            if (b != a) {
                d[b / 8u] ^= (uint8_t)(1u << (b % 8u));
            }
            take(&st, d, 2u * PERIOD);
            if (shown_at(&st, 2u * PERIOD) != -1) {
                kept++;
            }
        }
    }
    TT_EQ(kept, 0);
}

static void test_a_frame_of_another_length_is_no_status(void)
{
    static const uint8_t good[8] =
        { 0x60, 0x2A, 0x82, 0x88, 0x86, 0x80, 0x00, 0xD0 };
    uint8_t dlc;

    for (dlc = 0u; dlc < 8u; dlc++) {
        decode_state_t st;

        fresh(&st);
        take(&st, good, 0u);
        take(&st, good, PERIOD);
        TT_EQ(shown_at(&st, PERIOD), 7535);
        TT_FALSE(decode_frame(&st, CAN_ID_CYL, good, dlc));
        TT_EQ(shown_at(&st, PERIOD), -1);
        /* and it takes two whole ones to come back */
        take(&st, good, 2u * PERIOD);
        TT_EQ(shown_at(&st, 2u * PERIOD), -1);
        take(&st, good, 3u * PERIOD);
        TT_EQ(shown_at(&st, 3u * PERIOD), 7535);
    }
}

/* Another format in b0's high nibble -- -tel5's own status among them, which
 * a capture made before this image carries -- and a release of 0: whole by
 * the CRC and still no status. */
static void test_another_format_or_no_release_is_no_status(void)
{
    unsigned fmt;
    uint8_t d[8];
    decode_state_t st;

    for (fmt = 0; fmt < 16u; fmt++) {
        status(d, (uint8_t)(fmt << 4), 0x2Au, 130, 136, 134, 128, 0u);
        TT_EQ(after_two(d), fmt == 6u ? 7535 : -1);
        status(d, (uint8_t)((fmt << 4) | 0x0Fu), 0x2Au, 130, 136, 134, 128, 0u);
        TT_EQ(after_two(d), fmt == 6u ? 7535 : -1);
    }
    status(d, 0x60u, 0u, 130, 136, 134, 128, 0u);
    TT_EQ(after_two(d), -1);
    status(d, 0x60u, 255u, 130, 136, 134, 128, 0u);
    TT_EQ(after_two(d), 7535);

    /* A frame of noughts holds by the CRC, and is no status: the format
     * and the release refuse it. */
    memset(d, 0, sizeof d);
    TT_EQ(ref_crc8(d, 7u), d[7]);
    TT_EQ(after_two(d), -1);

    /* -tel5's own status on the same identifier (aqyecu's ecu/m59tel.py,
     * `state3`: b0 0x50 with its two flags, b1 and b6 its request numbers,
     * b7 0xFF less the four's sum), for every four that would have a
     * number: never one, whatever its last byte happens to be. */
    {
        unsigned a, b, c, e, flags;
        unsigned long shown = 0;

        for (a = 128; a <= 140; a += 2) {
            for (b = 128; b <= 140; b += 2) {
                for (c = 128; c <= 140; c += 2) {
                    for (e = 128; e <= 140; e += 2) {
                        for (flags = 0; flags < 4u; flags++) {
                            /* ACTIVE is bit 0, REJECTED bit 3 */
                            d[0] = (uint8_t)(0x50u | (flags & 1u) |
                                             ((flags & 2u) << 2));
                            d[1] = 1u;
                            d[2] = (uint8_t)a;
                            d[3] = (uint8_t)b;
                            d[4] = (uint8_t)c;
                            d[5] = (uint8_t)e;
                            d[6] = 1u;
                            d[7] = (uint8_t)(0xFFu - (a + b + c + e));
                            if (after_two(d) != -1) {
                                shown++;
                            }
                        }
                    }
                }
            }
        }
        TT_EQ(shown, 0);
    }

    /* one such among good ones unsettles the number */
    fresh(&st);
    status(d, 0x60u, 0x2Au, 130, 136, 134, 128, 0u);
    take(&st, d, 0u);
    take(&st, d, PERIOD);
    TT_EQ(shown_at(&st, PERIOD), 7535);
    status(d, 0x50u, 0x2Au, 130, 136, 134, 128, 0u);
    take(&st, d, 2u * PERIOD);
    TT_EQ(shown_at(&st, 2u * PERIOD), -1);
}

/* --- two in a row --------------------------------------------------------- */

/* What has to agree: the format, whose the four are, the release, the four.
 * What need not: the lock, the last request's outcome, its number. */
static void test_what_two_statuses_have_to_agree_in(void)
{
    decode_state_t st;
    uint8_t a[8], b[8];

    /* the lock comes on at the start, a request was refused, its number
     * moved: the same number throughout */
    fresh(&st);
    status(a, 0x62u, 0x2Au, 128, 136, 134, 130, 9u);
    take(&st, a, 0u);
    status(b, 0x66u, 0x2Au, 128, 136, 134, 130, 9u);        /* locked */
    take(&st, b, PERIOD);
    TT_EQ(shown_at(&st, PERIOD), 5735);
    status(b, 0x6Eu, 0x2Au, 128, 136, 134, 130, 10u);       /* refused */
    take(&st, b, 2u * PERIOD);
    TT_EQ(shown_at(&st, 2u * PERIOD), 5735);
    status(b, 0x62u, 0x2Au, 128, 136, 134, 130, 200u);
    take(&st, b, 3u * PERIOD);
    TT_EQ(shown_at(&st, 3u * PERIOD), 5735);

    /* whose they are: SAVED after TEMP with the same four is another
     * status: the number stands while it waits for its second */
    status(b, 0x61u, 0x2Au, 128, 136, 134, 130, 200u);
    take(&st, b, 4u * PERIOD);
    TT_EQ(shown_at(&st, 4u * PERIOD), 5735);
    TT_EQ(st.cyl_n, CYL_WAITING);
    TT_EQ(st.cyl[2], 0x62u);
    take(&st, b, 5u * PERIOD);
    TT_EQ(shown_at(&st, 5u * PERIOD), 5735);
    TT_EQ(st.cyl_n, CYL_AGREE);
    TT_EQ(st.cyl[2], 0x61u);

    /* the release */
    status(b, 0x61u, 0x2Bu, 128, 136, 134, 130, 200u);
    take(&st, b, 6u * PERIOD);
    TT_EQ(shown_at(&st, 6u * PERIOD), 5735);
    TT_EQ(st.cyl[3], 0x2Au);
    take(&st, b, 7u * PERIOD);
    TT_EQ(shown_at(&st, 7u * PERIOD), 5735);
    TT_EQ(st.cyl[3], 0x2Bu);

    /* the four: another number is never shown on one status, and the old
     * one stays until the second */
    status(b, 0x61u, 0x2Bu, 130, 138, 134, 130, 201u);
    take(&st, b, 8u * PERIOD);
    TT_EQ(shown_at(&st, 8u * PERIOD), 5735);
    take(&st, b, 9u * PERIOD);
    TT_EQ(shown_at(&st, 9u * PERIOD), 7755);
}

/* A step of the ECU's trim (aqyecu's docs/proposals.md E13): the number
 * before stays until the second status of the new four, and never a number
 * one status alone said. A second that differs again ends it: "not known"
 * until two agree. A status that does not hold ends the wait and the
 * number with it, and so does a gap over the age. */
static void test_a_step_of_the_trim_keeps_the_number(void)
{
    decode_state_t st, k;
    uint8_t a[8], b[8], c[8], torn[8];

    status(a, 0x60u, 4u, 128, 138, 134, 128, 0u);       /* 5555 */
    status(b, 0x60u, 4u, 129, 138, 134, 127, 0u);       /* 6455 */
    status(c, 0x60u, 4u, 130, 138, 134, 126, 0u);       /* 7355 */
    memcpy(torn, b, sizeof torn);
    torn[7] ^= 0x01u;

    fresh(&st);
    take(&st, a, 0u);
    take(&st, a, PERIOD);
    take(&st, b, 2u * PERIOD);
    TT_EQ(shown_at(&st, 2u * PERIOD), 5555);
    k = st;
    take(&st, b, 3u * PERIOD);
    TT_EQ(shown_at(&st, 3u * PERIOD), 6455);

    st = k;                                     /* back to the old four */
    take(&st, a, 3u * PERIOD);
    TT_EQ(shown_at(&st, 3u * PERIOD), -1);
    take(&st, a, 4u * PERIOD);
    TT_EQ(shown_at(&st, 4u * PERIOD), 5555);
    TT_EQ(st.cyl_n, CYL_AGREE);

    st = k;                                     /* on to a third */
    take(&st, c, 3u * PERIOD);
    TT_EQ(shown_at(&st, 3u * PERIOD), -1);
    take(&st, c, 4u * PERIOD);
    TT_EQ(shown_at(&st, 4u * PERIOD), 7355);

    st = k;                                     /* one that does not hold */
    take(&st, torn, 3u * PERIOD);
    TT_EQ(shown_at(&st, 3u * PERIOD), -1);
    take(&st, b, 4u * PERIOD);
    TT_EQ(shown_at(&st, 4u * PERIOD), -1);
    take(&st, b, 5u * PERIOD);
    TT_EQ(shown_at(&st, 5u * PERIOD), 6455);

    st = k;                                     /* the age, at sending */
    TT_EQ(shown_at(&st, 2u * PERIOD + CYL_AGE_MS), 5555);
    TT_EQ(shown_at(&st, 2u * PERIOD + CYL_AGE_MS + 1u), -1);

    st = k;                                     /* and on reception */
    take(&st, b, 2u * PERIOD + CYL_AGE_MS + 1u);
    TT_EQ(shown_at(&st, 2u * PERIOD + CYL_AGE_MS + 1u), -1);
    take(&st, b, 3u * PERIOD + CYL_AGE_MS + 1u);
    TT_EQ(shown_at(&st, 3u * PERIOD + CYL_AGE_MS + 1u), 6455);
}

/* Two fours taking turns from the start never agree twice in a row: never
 * a number. */
static void test_two_fours_in_turn_are_never_shown(void)
{
    decode_state_t st;
    uint8_t a[8], b[8];
    uint32_t t;

    fresh(&st);
    status(a, 0x60u, 1u, 130, 136, 134, 128, 0u);
    status(b, 0x60u, 1u, 128, 136, 134, 130, 0u);
    for (t = 0u; t < 100u; t++) {
        take(&st, (t & 1u) ? a : b, t * PERIOD);
        TT_EQ(shown_at(&st, t * PERIOD), -1);
    }
}

/* A four without a number between two good ones: gone at once, and the old
 * number needs two again though it matches what was kept. */
static void test_after_a_bad_one_it_takes_two_again(void)
{
    decode_state_t st;
    uint8_t good[8], odd[8], torn[8];

    status(good, 0x60u, 1u, 130, 136, 134, 128, 0u);
    status(odd, 0x60u, 1u, 141, 136, 134, 128, 0u);     /* no byte of the ECU's */
    memcpy(torn, good, sizeof torn);
    torn[7] ^= 0x01u;

    fresh(&st);
    take(&st, good, 0u);
    take(&st, good, PERIOD);
    TT_EQ(shown_at(&st, PERIOD), 7535);
    take(&st, odd, 2u * PERIOD);
    TT_EQ(shown_at(&st, 2u * PERIOD), -1);
    take(&st, good, 3u * PERIOD);
    TT_EQ(shown_at(&st, 3u * PERIOD), -1);
    take(&st, good, 4u * PERIOD);
    TT_EQ(shown_at(&st, 4u * PERIOD), 7535);
    take(&st, torn, 5u * PERIOD);
    TT_EQ(shown_at(&st, 5u * PERIOD), -1);
    take(&st, good, 6u * PERIOD);
    TT_EQ(shown_at(&st, 6u * PERIOD), -1);
    take(&st, good, 7u * PERIOD);
    TT_EQ(shown_at(&st, 7u * PERIOD), 7535);
}

/* --- its age -------------------------------------------------------------- */

/* CYL_AGE_MS to the millisecond, at transmission: a status that old is
 * shown, one a millisecond older is not, and then not again until two
 * fresh ones came. From several places on the clock, its low word's wrap
 * and the whole clock's among them. */
static void test_a_status_older_than_the_limit_is_not_known(void)
{
    static const uint32_t k_from[] = {
        0u, 1000u, 0xFFFFu - 100u, 0x10000u - PERIOD, 0x12345678u,
        0xFFFFFFFFu - 300u, 0xFFFFFFFFu - PERIOD + 1u,
    };
    uint8_t d[8];
    size_t i;

    TT_EQ(CYL_AGE_MS, 500u);
    status(d, 0x60u, 1u, 130, 136, 134, 128, 0u);
    for (i = 0; i < sizeof k_from / sizeof k_from[0]; i++) {
        uint32_t t = k_from[i];
        decode_state_t st;

        fresh(&st);
        take(&st, d, t);
        take(&st, d, t + PERIOD);
        TT_EQ(shown_at(&st, t + PERIOD + CYL_AGE_MS), 7535);

        fresh(&st);
        take(&st, d, t);
        take(&st, d, t + PERIOD);
        TT_EQ(shown_at(&st, t + PERIOD + CYL_AGE_MS + 1u), -1);
        /* latched: an earlier clock reading does not bring it back */
        TT_EQ(shown_at(&st, t + PERIOD + 1u), -1);
        take(&st, d, t + PERIOD + CYL_AGE_MS + 2u);
        TT_EQ(shown_at(&st, t + PERIOD + CYL_AGE_MS + 2u), -1);
        take(&st, d, t + 2u * PERIOD + CYL_AGE_MS + 2u);
        TT_EQ(shown_at(&st, t + 2u * PERIOD + CYL_AGE_MS + 2u), 7535);
    }
}

/* The same on reception, with no 0x607 between to notice: the status after
 * a gap over the limit is the first of a new run though it matches. A gap
 * of exactly the limit is none. */
static void test_after_a_gap_it_takes_two_again(void)
{
    uint8_t d[8];
    decode_state_t st;
    uint32_t t = 0xFFFFFFFFu - 1000u;       /* the clock wraps on the way */

    status(d, 0x60u, 1u, 130, 136, 134, 128, 0u);

    fresh(&st);
    take(&st, d, t);
    take(&st, d, t + PERIOD);
    take(&st, d, t + PERIOD + CYL_AGE_MS);              /* at the limit */
    TT_EQ(shown_at(&st, t + PERIOD + CYL_AGE_MS), 7535);

    take(&st, d, t + PERIOD + 2u * CYL_AGE_MS + 1u);    /* a gap */
    TT_EQ(shown_at(&st, t + PERIOD + 2u * CYL_AGE_MS + 1u), -1);
    take(&st, d, t + 2u * PERIOD + 2u * CYL_AGE_MS + 1u);
    TT_EQ(shown_at(&st, t + 2u * PERIOD + 2u * CYL_AGE_MS + 1u), 7535);

    /* statuses 600 ms apart, each agreeing with the last: never a number */
    fresh(&st);
    for (t = 0u; t < 100u * 600u; t += 600u) {
        take(&st, d, t);
        TT_EQ(shown_at(&st, t), -1);
    }
}

/* Only the low word of the clock is kept, so 65.536 s on an old status
 * looks young again -- and must never be shown for it: 0x607 leaves every
 * second, finds it old and that holds. The status that comes then, 100 ms
 * "after" the old one by the low word, is the first of two. */
static void test_an_old_status_never_comes_round_young(void)
{
    uint8_t d[8];
    decode_state_t st;
    uint32_t t0 = 5000u, t;

    status(d, 0x60u, 1u, 130, 136, 134, 128, 0u);
    fresh(&st);
    take(&st, d, t0);
    take(&st, d, t0 + PERIOD);
    TT_EQ(shown_at(&st, t0 + PERIOD + 300u), 7535);
    for (t = t0 + PERIOD + 1300u; t < t0 + PERIOD + 200000u; t += 1000u) {
        TT_EQ(shown_at(&st, t), -1);
    }
    t = t0 + PERIOD + 65536u + 100u;
    take(&st, d, t);
    TT_EQ(shown_at(&st, t), -1);
    take(&st, d, t + PERIOD);
    TT_EQ(shown_at(&st, t + PERIOD), 7535);
}

/* The ECU's own jitter and one status lost: gaps of up to three periods
 * never unsettle the number. */
static void test_a_lost_status_does_not_unsettle_it(void)
{
    uint8_t d[8];
    decode_state_t st;
    uint32_t t = 0u;
    unsigned i;

    status(d, 0x66u, 3u, 128, 136, 134, 130, 0u);
    fresh(&st);
    take(&st, d, t);
    t += PERIOD;
    take(&st, d, t);
    for (i = 0; i < 300u; i++) {
        t += (i % 3u == 0u) ? 3u * PERIOD : (i % 3u == 1u) ? PERIOD : 2u * PERIOD;
        TT_EQ(shown_at(&st, t), 5735);              /* just before the next */
        take(&st, d, t);
        TT_EQ(shown_at(&st, t), 5735);
    }
}

/* --- beside the knock figures --------------------------------------------- */

/* The converter restarting with the engine running (decode_init()) starts
 * at "not known" and takes the ECU's two next statuses; nothing is kept
 * anywhere to revive. */
static void test_a_restart_starts_not_known(void)
{
    static const uint8_t locked[8] =
        { 0x66, 0x2A, 0x80, 0x88, 0x86, 0x82, 0x00, 0xF2 };
    decode_state_t st;

    fresh(&st);
    take(&st, locked, 0u);
    take(&st, locked, PERIOD);
    TT_EQ(shown_at(&st, PERIOD), 5735);
    fresh(&st);
    TT_EQ(shown_at(&st, PERIOD), -1);
    take(&st, locked, 2u * PERIOD);
    TT_EQ(shown_at(&st, 2u * PERIOD), -1);
    take(&st, locked, 3u * PERIOD);
    TT_EQ(shown_at(&st, 3u * PERIOD), 5735);
}

/* 0x607's knock figures and its flags are what they were with any
 * CylConfig beside them, and CylConfig is what it is with any of them. */
static void test_the_rest_of_0x607_does_not_move(void)
{
    static const uint8_t a[8] =
        { 0x60, 0x2A, 0x82, 0x88, 0x86, 0x80, 0x00, 0xD0 };
    decode_state_t none, st;
    tx_values_t v;
    uint8_t plain[TXFRAME_DLC], with[TXFRAME_DLC];
    unsigned fill;

    decode_init(&none);
    fresh(&st);
    take(&st, a, 0u);
    take(&st, a, PERIOD);
    for (fill = 0; fill < 256u; fill++) {
        memset(&v, 0, sizeof v);
        memset(v.knock, (int)fill, sizeof v.knock);
        v.knock_flags = (uint8_t)(fill & 0x1Fu);
        txframes_knock(&v, &none, plain);
        txframes_knock(&v, &st, with);
        TT_EQ(plain[5], 0u);
        TT_EQ(plain[6], 0u);
        TT_EQ(with[5], 0x1Du);
        TT_EQ(with[6], 0x70u);
        plain[5] = with[5];
        plain[6] = with[6];
        TT_TRUE(memcmp(plain, with, sizeof plain) == 0);
        /* b0-b4 one up as ever, "not known" 0 */
        TT_EQ(with[0], (uint8_t)(fill + 1u));
        TT_EQ(with[4], (uint8_t)(fill + 1u));
    }
}

/* The status touches nothing else of the decoded state, and no other
 * frame touches it. */
static void test_the_status_and_the_other_frames_keep_apart(void)
{
    static const uint8_t a[8] =
        { 0x60, 0x2A, 0x82, 0x88, 0x86, 0x80, 0x00, 0xD0 };
    static const uint8_t engine[8] =
        { 0x01, 0x23, 0x90, 0x0C, 0x25, 0x26, 0x17, 0x25 };
    static const uint16_t k_ids[] = {
        CAN_ID_SPEED, CAN_ID_ENGINE, CAN_ID_COOLANT, CAN_ID_TANK, CAN_ID_OIL,
        CAN_ID_FUEL, CAN_ID_TEL_FAST, CAN_ID_TEL_CYL, CAN_ID_TEL_REST,
    };
    decode_state_t st, before;
    size_t i;

    fresh(&st);
    decode_frame(&st, CAN_ID_ENGINE, engine, 8u);
    before = st;
    take(&st, a, 0u);
    take(&st, a, PERIOD);
    TT_EQ(st.rpm_q4, before.rpm_q4);
    TT_EQ(st.throttle, before.throttle);
    TT_EQ(shown_at(&st, PERIOD), 7535);

    for (i = 0; i < sizeof k_ids / sizeof k_ids[0]; i++) {
        decode_frame(&st, k_ids[i], engine, 8u);
        decode_frame(&st, k_ids[i], a, 8u);
    }
    TT_EQ(shown_at(&st, PERIOD), 7535);
    TT_EQ(st.cyl_n, CYL_AGREE);
}

/* Learn as 0x609 sends it at `now`, the row's unit off: -1 not known. */
static int learn_at(const compute_t *c, const decode_state_t *st, uint32_t now)
{
    tx_values_t v;
    uint8_t out[TXFRAME_DLC];

    memset(&v, 0, sizeof v);
    txframes_gather_drive(&v, c, st, now);
    txframes_hist(&v, out);
    return ((out[5] << 8) | out[6]) - 1;
}

/* 0x6B6's page 9 with set B's four and a setting in force. */
static void law_page(decode_state_t *st, uint8_t trial)
{
    uint8_t d[8] = { 0x93, 128, 138, 134, 128, 0x5C, 0, 0 };

    d[6] = trial;
    TT_TRUE(decode_frame(st, CAN_ID_TEL_REST, d, 8u));
}

/* Learn, 0x609 b5-b6 (6.0 on 0x604 b6; three digits each 1 or 2 from 8.0,
 * four from 9.0): the thousands band 1 learnt, the hundreds the idle's air,
 * learnt until a page 2 of 0x6B6 says not (test_compute.c holds that rule),
 * the tens the trim -- the number known, a release that trims, the ECU's own
 * four --, the units the last tooth's law, a gain in the setting page 9 says
 * is in force. 0x6B4 arrives (its frame of noughts: band 1 not learnt), then
 * 0x6B2 twice. */
static void test_learn_is_four_digits(void)
{
    static const struct { uint8_t b0, release, f1; int trim; } k[] = {
        { 0x60, 4, 128, 1 },        /* release 4, the ECU's own: trims     */
        { 0x64, 4, 128, 1 },        /* locked, still its own               */
        { 0x6C, 9, 129, 1 },        /* refused, a later release, odd byte  */
        { 0x60, 3, 128, 0 },        /* release 3 does not trim             */
        { 0x61, 4, 128, 0 },        /* TEMP                                */
        { 0x62, 4, 128, 0 },        /* SAVED (a SAVE, a FIX)               */
        { 0x63, 4, 128, 0 },        /* FALLBACK                            */
        { 0x60, 4, 141, 0 },        /* no number, no trim                  */
    };
    size_t i;
    int band;

    for (band = 0; band < 2; band++) {
        for (i = 0; i < sizeof k / sizeof k[0]; i++) {
            decode_state_t st;
            compute_t c;
            uint8_t d[8], e[8] = {0};
            int base = 1211 + 1000 * band;

            fresh(&st);
            compute_init(&c);
            TT_TRUE(decode_frame(&st, CAN_ID_ENGINE, e, 8u));
            compute_on_engine(&c, &st, 100u);
            TT_TRUE(decode_frame(&st, CAN_ID_FUEL, e, 8u));
            compute_on_fuel(&c, &st, 100u);
            TT_TRUE(decode_frame(&st, CAN_ID_TEL_FAST, e, 8u));
            compute_on_tel(&c, &st, CAN_ID_TEL_FAST, 100u);
            if (band) {
                c.tel.sec_flags |= HEALTH_FLAG_BAND1;   /* the second's own */
            }
            status(d, k[i].b0, k[i].release, k[i].f1, 138, 134, 128, 7u);
            take(&st, d, 100u);
            TT_EQ(learn_at(&c, &st, 100u), base);   /* one status: no trim */
            take(&st, d, 100u + PERIOD);
            TT_EQ(learn_at(&c, &st, 100u + PERIOD), base + 10 * k[i].trim);
            TT_EQ(st.cyl_num, k[i].f1 != 141u ? 7u : 0u);

            /* A step of the trim: the tens stand through the wait. */
            status(d, k[i].b0, k[i].release, 127, 138, 134, 128, 7u);
            if (k[i].f1 != 141u) {
                take(&st, d, 100u + 2u * PERIOD);
                TT_EQ(learn_at(&c, &st, 100u + 2u * PERIOD),
                      base + 10 * k[i].trim);
            }
            /* The idle's air not learnt takes the hundreds to 1. */
            c.tel.air_short = true;
            TT_EQ(learn_at(&c, &st, 100u + 2u * PERIOD),
                  base - 100 + 10 * k[i].trim);
            c.tel.air_short = false;
            /* The law in force takes the units to 2. */
            law_page(&st, LAW_SETTING);
            TT_EQ(learn_at(&c, &st, 100u + 2u * PERIOD),
                  base + 10 * k[i].trim + 1);
        }
    }
}

/* The units are bits 1-0 of the setting in force and nothing else of it: the
 * laptop's other settings (0-63) show as what they do to the last tooth, and
 * an order running, bit 7, changes nothing. No page 9, or a release before
 * 12, whose page has a 0 there: 1. */
static void test_learns_units_are_the_law_in_force(void)
{
    decode_state_t st;
    compute_t c;
    uint8_t e[8] = {0}, d[8];
    unsigned trial;

    decode_init(&st);
    compute_init(&c);
    TT_TRUE(decode_frame(&st, CAN_ID_ENGINE, e, 8u));
    compute_on_engine(&c, &st, 100u);
    TT_TRUE(decode_frame(&st, CAN_ID_FUEL, e, 8u));
    compute_on_fuel(&c, &st, 100u);
    TT_TRUE(decode_frame(&st, CAN_ID_TEL_FAST, e, 8u));
    compute_on_tel(&c, &st, CAN_ID_TEL_FAST, 100u);
    TT_EQ(learn_at(&c, &st, 100u), 1211);           /* no page 9 yet */

    fresh(&st);
    status(d, 0x60u, LAW_RELEASE, 128, 138, 134, 128, 7u);
    take(&st, d, 100u);
    take(&st, d, 100u + PERIOD);
    for (trial = 0u; trial < 256u; trial++) {
        law_page(&st, (uint8_t)trial);
        TT_EQ(learn_at(&c, &st, 100u + PERIOD), (trial & 3u) ? 1222 : 1221);
    }
}

/* All sixteen, and the two bytes as they stand on the wire. */
static void test_learn_runs_from_1111_to_2222(void)
{
    unsigned i;

    for (i = 0u; i < 16u; i++) {
        decode_state_t st;
        compute_t c;
        tx_values_t v;
        uint8_t d[8], e[8] = {0}, out[TXFRAME_DLC];
        int want = 1111 + (i & 8u ? 1000 : 0) + (i & 4u ? 100 : 0) +
                   (i & 2u ? 10 : 0) + (i & 1u ? 1 : 0);

        fresh(&st);
        compute_init(&c);
        TT_TRUE(decode_frame(&st, CAN_ID_ENGINE, e, 8u));
        compute_on_engine(&c, &st, 100u);
        TT_TRUE(decode_frame(&st, CAN_ID_FUEL, e, 8u));
        compute_on_fuel(&c, &st, 100u);
        TT_TRUE(decode_frame(&st, CAN_ID_TEL_FAST, e, 8u));
        compute_on_tel(&c, &st, CAN_ID_TEL_FAST, 100u);
        c.tel.sec_flags = (i & 8u) ? HEALTH_FLAG_BAND1 : 0u;
        c.tel.air_short = (i & 4u) == 0u;
        status(d, (i & 2u) ? 0x60u : 0x62u, LAW_RELEASE, 128, 138, 134, 128, 7u);
        take(&st, d, 100u);
        take(&st, d, 100u + PERIOD);
        law_page(&st, (i & 1u) ? LAW_SETTING : 0u);
        TT_EQ(learn_at(&c, &st, 100u + PERIOD), want);

        memset(&v, 0xA5, sizeof v);
        txframes_gather_drive(&v, &c, &st, 100u + PERIOD);
        txframes_hist(&v, out);
        TT_EQ(out[5], (uint8_t)((want + 1) >> 8));
        TT_EQ(out[6], (uint8_t)(want + 1));
        /* 0x604 b6, its place until 8.0, is a nought whatever it is */
        txframes_gather_health(&v, &c, 100u + PERIOD);
        txframes_health(&v, out);
        TT_EQ(out[6], 0u);
    }
}

/* Without 0x6B4 Learn is not known, whatever 0x6B2 and page 9 say, nor on a
 * quiet bus. */
static void test_learn_needs_the_ecus_frame(void)
{
    decode_state_t st;
    compute_t c;
    uint8_t d[8], e[8] = {0};

    fresh(&st);
    compute_init(&c);
    TT_TRUE(decode_frame(&st, CAN_ID_ENGINE, e, 8u));
    compute_on_engine(&c, &st, 100u);
    TT_TRUE(decode_frame(&st, CAN_ID_FUEL, e, 8u));
    compute_on_fuel(&c, &st, 100u);
    status(d, 0x60u, LAW_RELEASE, 128, 138, 134, 128, 7u);
    take(&st, d, 100u);
    take(&st, d, 100u + PERIOD);
    law_page(&st, LAW_SETTING);
    TT_EQ(learn_at(&c, &st, 100u + PERIOD), -1);

    TT_TRUE(decode_frame(&st, CAN_ID_TEL_FAST, e, 8u));
    compute_on_tel(&c, &st, CAN_ID_TEL_FAST, 100u + PERIOD);
    TT_EQ(learn_at(&c, &st, 100u + PERIOD), 1222);
    TT_EQ(learn_at(&c, &st, 100u + PERIOD + DATA_TIMEOUT_MS + 1u), -1);
}

int main(void)
{
    printf("test_cylconfig\n");
    TT_RUN(test_the_reference_crc_is_the_contracts);
    TT_RUN(test_learn_is_four_digits);
    TT_RUN(test_learns_units_are_the_law_in_force);
    TT_RUN(test_learn_runs_from_1111_to_2222);
    TT_RUN(test_learn_needs_the_ecus_frame);
    TT_RUN(test_the_contracts_six_frames);
    TT_RUN(test_the_contracts_table);
    TT_RUN(test_every_four_from_124_to_140);
    TT_RUN(test_every_byte_in_every_place);
    TT_RUN(test_one_cylinder_at_a_time);
    TT_RUN(test_the_images_own_four_are_5555);
    TT_RUN(test_the_crc_a_byte_at_a_time_is_the_bit_loop);
    TT_RUN(test_a_turned_bit_is_not_known_at_once);
    TT_RUN(test_a_frame_of_another_length_is_no_status);
    TT_RUN(test_another_format_or_no_release_is_no_status);
    TT_RUN(test_what_two_statuses_have_to_agree_in);
    TT_RUN(test_a_step_of_the_trim_keeps_the_number);
    TT_RUN(test_two_fours_in_turn_are_never_shown);
    TT_RUN(test_after_a_bad_one_it_takes_two_again);
    TT_RUN(test_a_status_older_than_the_limit_is_not_known);
    TT_RUN(test_after_a_gap_it_takes_two_again);
    TT_RUN(test_an_old_status_never_comes_round_young);
    TT_RUN(test_a_lost_status_does_not_unsettle_it);
    TT_RUN(test_a_restart_starts_not_known);
    TT_RUN(test_the_rest_of_0x607_does_not_move);
    TT_RUN(test_the_status_and_the_other_frames_keep_apart);
    return TT_SUMMARY();
}
