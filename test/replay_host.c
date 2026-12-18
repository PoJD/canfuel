/* replay_host.c -- run a log through the real C core and print the result.
 *
 * This is the other half of "tools/replay.py --host-build": Python decodes
 * the same log with the reference implementation, this decodes it with the
 * firmware's own decode.c and compute.c, and the two are compared. Any drift
 * between the reference and the thing that will actually be flashed shows up
 * as a failing diff instead of as a wrong number on the display.
 *
 *     ./build/replay_host test/fixtures/02_idle_60s.txt
 *
 * Output is one key=value per line, because it is meant to be parsed.
 */

/* Paths arrive on the command line already complete. */
#define FIXTURE_DIR ""

#include <stdio.h>
#include <string.h>

#include "compute.h"
#include "decode.h"
#include "replay_core.h"
#include "txframes.h"

int main(int argc, char **argv)
{
    int i;

    if (argc < 2) {
        fprintf(stderr, "usage: %s LOG [LOG ...]\n", argv[0]);
        return 2;
    }

    for (i = 1; i < argc; i++) {
        replay_result_t r;
        tx_values_t v;
        uint8_t f600[TXFRAME_DLC], f601[TXFRAME_DLC], f602[TXFRAME_DLC];
        int b;

        if (!replay_log(argv[i], &r)) {
            fprintf(stderr, "replay_host: cannot read %s\n", argv[i]);
            return 1;
        }

        txframes_gather(&v, &r.cp, &r.st, 500, r.cp.last_data_ms);
        txframes_fuel(&v, f600);
        txframes_engine(&v, f601);
        /* The trip totals are gathered separately, exactly as main.c does it
         * in the slow slot -- without this, 0x602 would come out as zeros. */
        txframes_gather_trip(&v, &r.cp, r.cp.last_data_ms);
        txframes_trip(&v, f602);

        printf("log=%s\n", argv[i]);
        printf("timestamped=%d\n", r.timestamped ? 1 : 0);
        printf("frames=%lu\n", (unsigned long)r.frames);
        printf("fuel_frames=%lu\n", (unsigned long)r.fuel_frames);
        printf("span_ms=%lu\n", (unsigned long)r.span_ms);
        /* The whole log, as replay.py counts it: the trip plus whatever a
         * detected refuelling cleared from it (replay_core.h). trip_* is what
         * the device would be showing at the end. */
        printf("total_ul=%lu\n", (unsigned long)(r.cp.total_ul + r.refuel_ul));
        printf("total_mm=%lu\n", (unsigned long)(r.cp.total_mm + r.refuel_mm));
        printf("trip_ul=%lu\n", (unsigned long)r.cp.total_ul);
        printf("trip_mm=%lu\n", (unsigned long)r.cp.total_mm);
        printf("refuels=%lu\n", (unsigned long)r.cp.refuels);
        printf("restarts=%lu\n", (unsigned long)r.cp.restarts);
        printf("flow_ul_s=%lu\n", (unsigned long)r.cp.flow_ul_s);
        printf("fuel_now_d=%u\n", v.fuel_now_d);
        printf("fuel_avg_d=%u\n", v.fuel_avg_d);
        printf("tank_d=%u\n", v.fuel_tank_d);
        printf("range_km=%u\n", v.range_km);
        printf("flow_c=%u\n", v.flow_c);
        printf("torque_nm=%d\n", v.torque_nm);
        printf("power_kw=%d\n", v.power_kw);
        printf("pedal_pct=%u\n", v.pedal_pct);
        if (r.timestamped) {
            printf("tq_hash=%lu\n", (unsigned long)r.tq_hash);
            printf("tq_moves=%lu\n", (unsigned long)r.tq_moves);
            printf("tq_min=%d\n", r.tq_min);
            printf("tq_max=%d\n", r.tq_max);
            printf("kw_min=%d\n", r.kw_min);
            printf("kw_max=%d\n", r.kw_max);
            printf("pedal_max=%u\n", r.pedal_max);
        }

        /* The health frame's inputs, unclamped where the oracle is: the
         * grade as the accumulator carries it, the idle clock in ms. Only a
         * timestamped log has them, as only such a log is graded. */
        if (r.timestamped) {
            printf("idle_rough=%lu\n", (unsigned long)(
                   ((r.cp.health.rough_n < (1u << ROUGH_SHIFT))
                    ? r.cp.health.rough_acc << 1 : r.cp.health.rough_acc)
                   >> ROUGH_OUT_SHIFT));
            printf("idle_steps=%u\n", r.cp.health.rough_n);
            printf("idle_ms=%lu\n", (unsigned long)r.cp.health.idle_ms);
            printf("misf_window=%u\n", r.cp.health.misf_sum);
            printf("misf_total=%u\n", r.cp.health.misf_total);
            printf("start_crank=%u\n", r.cp.health.start_crank);
            printf("start_dip=%u\n", r.cp.health.start_dip);
            printf("start_clt=%u\n", r.cp.health.start_clt);
            printf("cyl1=%u\n", compute_cyl_dev(&r.cp, 1u));
            printf("cyl2=%u\n", compute_cyl_dev(&r.cp, 2u));
            printf("cyl3=%u\n", compute_cyl_dev(&r.cp, 3u));
            printf("cyl4=%u\n", compute_cyl_dev(&r.cp, 4u));
            printf("cyl_weak=%u\n", compute_cyl_weak(&r.cp));
            printf("cyl_blocks=%u\n", compute_cyl_blocks(&r.cp));
            printf("cyl_named=%d\n", compute_cyl_named(&r.cp) ? 1 : 0);
            {
                hist_record_t h;
                compute_hist(&r.cp, &h);
                printf("drv_idle_s=%u\n", h.idle_s);
                printf("drv_health=%u\n", h.health);
                printf("drv_misf=%u\n", h.misf);
                printf("drv_weak=%u\n", h.weak);
                printf("drv_weak_cyl=%u\n", h.weak_cyl);
                printf("drv_knocks=%u\n", h.knocks);
                printf("knock_retard=%u\n", compute_knock_retard(&r.cp));
            }
        }

        /* The bytes as they would leave the transceiver, so a mismatch in the
         * layout is visible without a bus analyser. */
        printf("frame_600=");
        for (b = 0; b < TXFRAME_DLC; b++) { printf("%02x", f600[b]); }
        printf("\nframe_601=");
        for (b = 0; b < TXFRAME_DLC; b++) { printf("%02x", f601[b]); }
        printf("\nframe_602=");
        for (b = 0; b < TXFRAME_DLC; b++) { printf("%02x", f602[b]); }
        printf("\n");
    }
    return 0;
}
