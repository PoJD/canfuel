/* tyre_scan.c -- the tyres' rule (src/tyre.c) over recorded drives.
 *
 * Not a test: a tool for measuring, built with
 *
 *     make -C test build/tyre_scan
 *     test/build/tyre_scan [-w WHEEL -p PERCENT] CAPTURE...
 *
 * Each capture has to carry 0x4A0, so one recorded WITHOUT the adapter's
 * filter (aqyecu's release raw-captures, gunzipped into a scratch directory):
 * a fixture has none. The captures are read in the order given, as one car
 * driven on, the EEPROM kept between them; the first TYRE_TEACH_N windows are
 * the reference. A line a window: each axle's left wheel over its right, how
 * far the one less the other stands from the reference (the figure held to
 * TYRE_LIMIT), what the window said and what Tire shows, 1 front left, 2 front
 * right, 3 rear right, 4 rear left. -w and -p turn one wheel PERCENT faster once
 * the reference stands, a soft tyre put into the numbers.
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "config.h"
#include "decode.h"
#include "tyre.h"

#define ID_WHEELS 0x4A0u

static uint8_t ee[1024];
static uint8_t ee_read(uint16_t a, void *c) { (void)c; return ee[a]; }
static void ee_write(uint16_t a, uint8_t v, void *c) { (void)c; ee[a] = v; }

/* Tire's number to the frame's word: front left, front right, rear left,
 * rear right. */
static const int WORD[5] = { -1, 0, 1, 3, 2 };

static double pct(long v) { return 100.0 * (double)v / 65536.0; }

static int windows, held;
static double sum2, furthest;

static void one_file(const char *name, int word, double factor, const persist_backend_t *be)
{
    char l[256];
    decode_state_t st;
    long next = 0, wrap = 0, last = -1;
    FILE *h = fopen(name, "r");

    if (h == NULL) {
        perror(name);
        exit(2);
    }
    memset(&st, 0, sizeof st);
    tyre_load(be);
    printf("%s\n", name);
    while (fgets(l, sizeof l, h) != NULL) {
        unsigned b, ts;
        uint8_t d[8];
        long t, a, r, e;
        uint32_t before;
        bool ref;
        int k;

        if (strncmp(l, "t4A08", 5) != 0 || strcspn(l, "\r\n") < 25u ||
            sscanf(l + 21, "%4x", &ts) != 1) {
            continue;
        }
        for (k = 0; k < 8 && sscanf(l + 5 + 2 * k, "%2x", &b) == 1; k++) {
            d[k] = (uint8_t)b;
        }
        if (k < 8) {
            continue;
        }
        if (last >= 0 && (long)ts < last - 30000) {
            wrap += 60000;                  /* the adapter's clock, a minute */
        }
        last = (long)ts;
        t = wrap + last;
        decode_frame(&st, ID_WHEELS, d, 8);
        if (word >= 0 && tyre.k.n >= TYRE_TEACH_N) {
            st.wheel[word] = (uint16_t)lround(st.wheel[word] * factor);
        }
        if (t < next) {
            continue;
        }
        next = t + TX_FAST_MS;
        before = tyre.sum;
        a = tyre.front + (st.wheel[0] - st.wheel[1]);
        r = tyre.rear + (st.wheel[2] - st.wheel[3]);
        ref = tyre.k.n < TYRE_TEACH_N;
        tyre_step(&st);
        if (tyre.sum < before) {
            a /= 256;
            r /= 256;
            windows++;
            printf("  %3d  %6.0f s  front %+.3f %%  rear %+.3f %%  ", windows, t / 1000.0,
                   pct(a), pct(r));
            if (ref) {
                printf("reference %d of %u\n", tyre.k.n, TYRE_TEACH_N);
            } else {
                e = (a - tyre.k.base[0]) - (r - tyre.k.base[1]);
                held++;
                sum2 += pct(e) * pct(e);
                furthest = fmax(furthest, fabs(pct(e)));
                printf("off %+.3f %%  said %d  Tire %d\n", pct(e), tyre.k.last, tyre.k.wheel);
            }
        }
        if (tyre.dirty) {
            tyre_save(be);
        }
    }
    fclose(h);
}

int main(int argc, char **argv)
{
    persist_backend_t be = { ee_read, ee_write, NULL };
    int wheel = 0, i = 1;
    double percent = 0.0;

    for (; i + 1 < argc && argv[i][0] == '-'; i += 2) {
        if (argv[i][1] == 'w') {
            wheel = atoi(argv[i + 1]);
        } else if (argv[i][1] == 'p') {
            percent = atof(argv[i + 1]);
        } else {
            break;
        }
    }
    if (i >= argc || argv[i][0] == '-' || wheel < 0 || wheel > 4) {
        fprintf(stderr, "usage: tyre_scan [-w WHEEL(1-4) -p PERCENT] CAPTURE...\n");
        return 2;
    }
    memset(ee, 0xFF, sizeof ee);
    for (; i < argc; i++) {
        one_file(argv[i], WORD[wheel], 1.0 + percent / 100.0, &be);
    }
    if (held == 0) {
        printf("no window behind the reference (%d of %u): not measured\n", windows, TYRE_TEACH_N);
        return 1;
    }
    printf("%d windows, %d behind the reference: %.3f %% rms, the furthest %.3f %%, the limit "
           "%.3f %%; Tire %d\n", windows, held, sqrt(sum2 / held), furthest,
           pct(TYRE_LIMIT), tyre.k.wheel);
    return 0;
}
