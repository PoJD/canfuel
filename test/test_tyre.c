/* test_tyre.c -- the soft tyre (src/tyre.c; config.h, "the tyres").
 *
 * The rule's numbers were measured in twenty unfiltered drives, which no
 * fixture here holds: 0x4A0 is filtered out of every one. So the wheels are
 * made up, a tenth of a second at a time, and what is held is the arithmetic:
 * which wheel a difference names, how long it takes, what is left out, and
 * that all of it outlives the ignition.
 */
#include <string.h>

#include "config.h"
#include "tyre.h"
#include "tt.h"

static uint8_t ee[1024];
static unsigned ee_writes;

static uint8_t rd(uint16_t addr, void *ctx)
{
    (void)ctx;
    return ee[addr & 1023u];
}

static void wr(uint16_t addr, uint8_t v, void *ctx)
{
    (void)ctx;
    ee[addr & 1023u] = v;
    ee_writes++;
}

static const persist_backend_t be = { rd, wr, NULL };

static void blank(void)
{
    memset(ee, 0xFF, sizeof ee);
    ee_writes = 0u;
    memset(&tyre, 0x5A, sizeof tyre);
    tyre_load(&be);
}

/* `m' metres at `kmh', each wheel by its own millionths; the EEPROM written
 * as main.c writes it. */
static void drive(double m, double kmh, const double ppm[4])
{
    decode_state_t st;
    double done = 0.0, frac[4] = { 0.0 };
    unsigned i;

    memset(&st, 0, sizeof st);
    while (done < m) {
        for (i = 0; i < 4u; i++) {
            double v = kmh * 100.0 * (1.0 + ppm[i] * 1e-6) + frac[i];

            st.wheel[i] = (uint16_t)v;
            frac[i] = v - st.wheel[i];
        }
        tyre_step(&st);
        if (tyre.dirty) {
            tyre_save(&be);
        }
        done += kmh / 36.0;
    }
}

/* This car's own (30/12/2026): the front ahead of the rear, and no two
 * wheels alike. In the order of 0x4A0: front left, front right, rear left,
 * rear right. */
static const double k_car[4] = { 4600.0, 3900.0, 0.0, 700.0 };

static void with(double out[4], unsigned wheel, double ppm)
{
    memcpy(out, k_car, sizeof k_car);
    out[wheel] += ppm;
}

#define WINDOW_M    4661.0          /* TYRE_WINDOW in metres */

static void taught(void)
{
    blank();
    drive(4.02 * WINDOW_M, 90.0, k_car);
    TT_EQ(tyre.k.n, TYRE_TEACH_N);
    TT_EQ(tyre_wire(), 1u);
}

static void test_it_is_not_known_until_it_is_taught(void)
{
    blank();
    TT_EQ(tyre_wire(), 0u);
    TT_FALSE(tyre.dirty);
    drive(3.9 * WINDOW_M, 90.0, k_car);
    TT_EQ(tyre.k.n, 3u);
    TT_EQ(tyre_wire(), 0u);
    drive(0.2 * WINDOW_M, 90.0, k_car);
    TT_EQ(tyre_wire(), 1u);
    TT_NEAR(tyre.k.base[0], 46, 4);     /* 700 millionths of 65536 */
    TT_NEAR(tyre.k.base[1], -46, 4);
    TT_EQ(ee_writes, 4u * sizeof(tyre_kept_t));
}

/* The owner's numbers: 1 the front driver's, 2 the front passenger's, 3 the
 * rear passenger's, 4 the rear driver's. After two windows, not one; and it
 * goes back to 0 the same way. */
static void test_a_soft_tyre_is_named_by_its_number(void)
{
    static const uint8_t number[4] = { 1u, 2u, 4u, 3u };
    unsigned w;

    for (w = 0; w < 4u; w++) {
        double soft[4];

        taught();
        with(soft, w, 3000.0);
        drive(1.2 * WINDOW_M, 90.0, soft);
        TT_EQ(tyre_wire(), 1u);
        drive(1.2 * WINDOW_M, 90.0, soft);
        TT_EQ(tyre_wire(), number[w] + WIRE_BIAS);
        drive(10.0 * WINDOW_M, 90.0, soft);
        TT_EQ(tyre_wire(), number[w] + WIRE_BIAS);
        drive(3.5 * WINDOW_M, 90.0, k_car);         /* pumped up again */
        TT_EQ(tyre_wire(), 1u);
    }
}

/* One blown too hard turns the slower, so the figure names its neighbour on
 * the axle: config.h says so, and so does the document. */
static void test_a_hard_tyre_names_its_neighbour(void)
{
    static const uint8_t neighbour[4] = { 2u, 1u, 3u, 4u };
    unsigned w;

    for (w = 0; w < 4u; w++) {
        double hard[4];

        taught();
        with(hard, w, -3000.0);
        drive(3.0 * WINDOW_M, 90.0, hard);
        TT_EQ(tyre_wire(), neighbour[w] + WIRE_BIAS);
    }
}

/* All four alike, a bend of the same kind on both axles, and a difference
 * under the limit are no soft tyre; one window alone is none either. */
static void test_what_is_no_soft_tyre(void)
{
    double w[4];

    taught();
    with(w, 0u, 5000.0);
    w[1] += 5000.0;
    w[2] += 5000.0;
    w[3] += 5000.0;
    drive(4.0 * WINDOW_M, 90.0, w);
    TT_EQ(tyre_wire(), 1u);

    with(w, 0u, 4000.0);                /* a long bend: both left wheels */
    w[2] += 4000.0;
    drive(4.0 * WINDOW_M, 90.0, w);
    TT_EQ(tyre_wire(), 1u);

    with(w, 2u, 1700.0);                /* 0.17 % */
    drive(4.0 * WINDOW_M, 90.0, w);
    TT_EQ(tyre_wire(), 1u);

    taught();
    with(w, 2u, 3000.0);
    drive(1.1 * WINDOW_M, 90.0, w);
    TT_EQ(tyre.k.last, 4u);
    drive(2.0 * WINDOW_M, 90.0, k_car);
    TT_EQ(tyre.k.last, 0u);
    TT_EQ(tyre_wire(), 1u);
}

/* Under 50 km/h, over 130, and in a tight bend nothing is counted. */
static void test_what_is_left_out(void)
{
    double w[4];
    uint32_t sum;

    taught();
    sum = tyre.sum;
    drive(2000.0, 49.9, k_car);
    drive(2000.0, 130.5, k_car);
    with(w, 2u, 17500.0);               /* the rear pair 1/60 apart */
    drive(2000.0, 90.0, w);
    TT_EQ(tyre.sum, sum);
    drive(100.0, 50.1, k_car);
    drive(100.0, 129.0, k_car);
    TT_TRUE(tyre.sum > sum);
}

/* The key: what was taught, the verdict and the window before it stand; the
 * window running is lost. A board that was never taught, a torn write and
 * the ring's own bytes read as nothing taught. */
static void test_it_outlives_the_ignition(void)
{
    double soft[4];
    unsigned i;

    blank();
    for (i = 0; i < 4u; i++) {                      /* four short drives */
        drive(1.3 * WINDOW_M, 80.0, k_car);
        memset(&tyre, 0, sizeof tyre);
        tyre_load(&be);
        TT_EQ(tyre.k.n, i + 1u);
        TT_EQ(tyre.sum, 0u);
    }
    TT_EQ(tyre_wire(), 1u);
    with(soft, 1u, 3500.0);
    for (i = 0; i < 2u; i++) {
        TT_EQ(tyre_wire(), 1u);
        drive(1.1 * WINDOW_M, 80.0, soft);
        memset(&tyre, 0, sizeof tyre);
        tyre_load(&be);
    }
    TT_EQ(tyre_wire(), 2u + WIRE_BIAS);

    for (i = 0; i < sizeof(tyre_kept_t); i++) {
        uint8_t was = ee[TYRE_EE_ADDR + i];

        ee[TYRE_EE_ADDR + i] = (uint8_t)~was;
        tyre_load(&be);
        TT_EQ(tyre.k.n, 0u);
        TT_EQ(tyre_wire(), 0u);
        ee[TYRE_EE_ADDR + i] = was;
    }
    tyre_load(&be);
    TT_EQ(tyre_wire(), 2u + WIRE_BIAS);
    memset(ee, 0, sizeof ee);
    tyre_load(&be);
    TT_EQ(tyre.k.n, 0u);
}

/* The gesture forgets everything and says so in the EEPROM. */
static void test_teaching_anew(void)
{
    taught();
    tyre_teach();
    TT_TRUE(tyre.dirty);
    TT_EQ(tyre_wire(), 0u);
    tyre_save(&be);
    TT_FALSE(tyre.dirty);
    tyre.k.n = 3u;
    tyre_load(&be);
    TT_EQ(tyre.k.n, 0u);
    TT_EQ(tyre.k.base[0], 0);
}

/* Clear of the ring and of a pre-4.0 board's drive records, inside the
 * EEPROM; and the record without padding, the same bytes on both compilers. */
static void test_its_place_in_the_eeprom(void)
{
    TT_EQ(sizeof(tyre_kept_t), 8u);
    TT_TRUE(TYRE_EE_ADDR >= 800u);
    TT_TRUE(TYRE_EE_ADDR >= PERSIST_SLOTS * PERSIST_RECORD_BYTES);
    TT_TRUE(TYRE_EE_ADDR + sizeof(tyre_kept_t) <= 1024u);
}

int main(void)
{
    printf("test_tyre\n");
    TT_RUN(test_it_is_not_known_until_it_is_taught);
    TT_RUN(test_a_soft_tyre_is_named_by_its_number);
    TT_RUN(test_a_hard_tyre_names_its_neighbour);
    TT_RUN(test_what_is_no_soft_tyre);
    TT_RUN(test_what_is_left_out);
    TT_RUN(test_it_outlives_the_ignition);
    TT_RUN(test_teaching_anew);
    TT_RUN(test_its_place_in_the_eeprom);
    return TT_SUMMARY();
}
