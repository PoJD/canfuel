/* txframes.c -- see txframes.h. PURE C, no hardware. */

#include <string.h>

#include "txframes.h"

/* Big endian, high byte first. One place, so there is one thing to get wrong
 * and one place to check it. */
static void put_be16(uint8_t *p, uint16_t v)
{
    p[0] = (uint8_t)(v >> 8);
    p[1] = (uint8_t)(v & 0xFFu);
}

static void put_be32(uint8_t *p, uint32_t v)
{
    p[0] = (uint8_t)(v >> 24);
    p[1] = (uint8_t)(v >> 16);
    p[2] = (uint8_t)(v >> 8);
    p[3] = (uint8_t)(v & 0xFFu);
}

/* 0x604-0x607 onto the wire (config.h, WIRE_BIAS): every figure byte from
 * `p` on, `n` of them, one up. "Not known", 255, wraps to 0 and a reading
 * saturated at 254 becomes 255, so the increment needs no test of its own. */
static void wire_bias(uint8_t *p, uint8_t n)
{
    while (n != 0u) {
        (*p)++;
        p++;
        n--;
    }
}

/* A row in tenths or in 32 ms units, already one up: `more` up again,
 * saturating at 255, with "not known" left at 0. */
static uint8_t wire_more(uint8_t w, uint8_t more)
{
    if (w != 0u) {
        w = (w > (uint8_t)(255u - more)) ? 255u : (uint8_t)(w + more);
    }
    return w;
}

/* ! THE DEAREST GATHER, and once the dearest function in the firmware: it was
 * ! nine 32-bit divisions, now by constants (divconst.h; tools/cycles.py has
 * ! its cost). Read docs/firmware/optimisation.md before adding a getter here,
 * ! and prefer arranging the arithmetic so a division disappears over making
 * ! the division faster. */
void txframes_gather(tx_values_t *v, const compute_t *c,
                     const decode_state_t *st, uint16_t vdd_c, uint32_t now_ms)
{
    memset(v, 0, sizeof *v);

    /* The supply voltage is the one thing here that does not come off the
     * bus -- the PIC measures it on itself through the internal 1.024 V
     * reference. It stays live when the bus goes quiet, deliberately: a dead
     * bus is exactly the moment you want to know whether the converter is
     * still being fed. docs/firmware/frames.md says so too. */
    v->vdd_c = vdd_c;

    if (!compute_data_live(c, now_ms)) {
        /* Freezing the last reading would put a plausible, wrong number in
         * front of the driver. Zero is unmistakable. */
        return;
    }

    v->fuel_now_d  = compute_fuel_now_d(c, st);
    v->fuel_avg_d  = compute_avg_l100_d(c);
    v->fuel_tank_d = compute_tank_d(c);
    v->range_km    = compute_range_km(c);

    /* Torque, Power and the pedal are worked out on every 0x280
     * (compute_on_engine(), config.h's gate of 2/12/2026); here they are only
     * read. */
    v->torque_nm = compute_torque_nm(c);
    v->power_kw  = compute_power_kw(c);
    v->pedal_pct = compute_pedal_pct(c);
    v->flow_c    = compute_flow_lh_c(c);
}

/* The trip totals live here rather than in the gather because 0x602 is
 * transmitted once a second while the gather runs ten times a second: two
 * divisions by 1000, 686 cycles, were being computed nine times out of ten for
 * nobody to read.
 *
 * main.c calls this immediately before txframes_trip(), which is the only
 * arrangement that works -- txframes_gather() clears the whole struct, so a
 * value put here does not survive the next fast slot and is not meant to. */
void txframes_gather_trip(tx_values_t *v, const compute_t *c, uint32_t now_ms)
{
    if (!compute_data_live(c, now_ms)) {
        /* The same rule as the gather, for the same reason: a quiet bus
         * transmits zero rather than a stale number that looks plausible. */
        v->trip_ml = 0;
        v->trip_m = 0;
        return;
    }

    v->trip_ml = compute_trip_ml(c);
    v->trip_m  = compute_trip_m(c);
}

void txframes_fuel(const tx_values_t *v, uint8_t *out)
{
    put_be16(out + 0, v->fuel_now_d);
    put_be16(out + 2, v->fuel_avg_d);
    put_be16(out + 4, v->fuel_tank_d);
    put_be16(out + 6, v->range_km);
}

void txframes_engine(const tx_values_t *v, uint8_t *out)
{
    int16_t p = (int16_t)(v->power_kw + POWER_OFFSET_KW);

    /* Power in one byte, offset (config.h, POWER_OFFSET_KW): -64..191 kW. */
    out[0] = (uint8_t)((p < 0) ? 0 : (p > 255) ? 255 : p);
    out[1] = v->pedal_pct;
    put_be16(out + 2, (uint16_t)v->torque_nm);  /* two's complement */
    put_be16(out + 4, v->flow_c);
    put_be16(out + 6, v->vdd_c);
}

void txframes_gather_diag(tx_values_t *v, uint8_t rx_err, uint8_t tx_err,
                          uint8_t can_status, uint8_t flags,
                          uint8_t reset_cause, uint8_t tx_fail,
                          uint16_t uptime_s)
{
    /* No compute_data_live() gate here, deliberately -- see txframes.h. */
    v->diag_rx_err      = rx_err;
    v->diag_tx_err      = tx_err;
    v->diag_can_status  = can_status;
    v->diag_flags       = flags;
    v->diag_reset_cause = reset_cause;
    v->diag_tx_fail     = tx_fail;
    v->diag_uptime_s    = uptime_s;
}

void txframes_gather_health(tx_values_t *v, const compute_t *c, uint32_t now_ms)
{
    uint8_t flags = 0u;

    if (!compute_data_live(c, now_ms)) {
        memset(&v->health_idle, HEALTH_UNKNOWN, 7u);   /* idle to clt */
        v->health_flags  = 0u;
        return;
    }

    v->health_idle   = compute_idle_health(c);
    v->health_misf   = compute_misfires(c);
    v->health_misf_avg = compute_misf_avg(c);
    v->health_idle_s = compute_idle_s(c);
    v->health_crank  = c->health.start_crank;
    v->health_dip    = c->health.start_dip;
    v->health_clt    = c->health.start_clt;

    if (c->health.idling) {
        flags |= HEALTH_FLAG_IDLING;
    }
    if (c->health.start_seen) {
        flags |= HEALTH_FLAG_START_SEEN;
    }
    flags |= HEALTH_FLAG_DATA_LIVE;
    v->health_flags = flags;
}

void txframes_gather_cyl(tx_values_t *v, const compute_t *c, uint32_t now_ms)
{
    if (!compute_data_live(c, now_ms)) {
        memset(v->cyl_dev, HEALTH_UNKNOWN, 6u);       /* dev to blocks */
        v->knock_retard = HEALTH_UNKNOWN;
        v->cyl_flags  = 0u;
        return;
    }

    v->cyl_dev[0] = compute_cyl_dev(c, 1u);
    v->cyl_dev[1] = compute_cyl_dev(c, 2u);
    v->cyl_dev[2] = compute_cyl_dev(c, 3u);
    v->cyl_dev[3] = compute_cyl_dev(c, 4u);
    v->cyl_weak   = compute_cyl_weak(c);
    v->cyl_blocks = compute_cyl_blocks(c);
    v->knock_retard = compute_knock_retard(c);
    v->cyl_flags  = (uint8_t)(CYL_FLAG_DATA_LIVE |
                              (compute_cyl_named(c) ? CYL_FLAG_NAMED : 0u));
}

static void hist_quiet(tx_values_t *v)
{
    v->hist.idle_s   = 0u;
    memset(&v->hist.health, HEALTH_UNKNOWN, 5u);   /* health to knocks */
    v->hist_flags    = 0u;
}

void txframes_gather_drive(tx_values_t *v, const compute_t *c, uint32_t now_ms)
{
    if (!compute_data_live(c, now_ms)) {
        hist_quiet(v);
        return;
    }
    compute_hist(c, &v->hist);
    v->hist_flags = HIST_FLAG_DATA_LIVE;
}

void txframes_gather_prev(tx_values_t *v, const compute_t *c,
                          const hist_record_t *prev, bool stored, uint32_t now_ms)
{
    if (!compute_data_live(c, now_ms)) {
        hist_quiet(v);
        return;
    }
    v->hist = *prev;
    v->hist_flags = (uint8_t)(HIST_FLAG_DATA_LIVE | (stored ? HIST_FLAG_STORED : 0u));
}

void txframes_trip(const tx_values_t *v, uint8_t *out)
{
    put_be32(out + 0, v->trip_ml);
    put_be32(out + 4, v->trip_m);
}

void txframes_diag(const tx_values_t *v, uint8_t *out)
{
    out[0] = v->diag_rx_err;
    out[1] = v->diag_tx_err;
    out[2] = v->diag_can_status;
    out[3] = v->diag_flags;
    out[4] = (uint8_t)((v->diag_reset_cause & DIAG_RESET_CAUSE_MASK) |
                       (DIAG_LAYOUT_VERSION << DIAG_VERSION_SHIFT));
    out[5] = v->diag_tx_fail;
    put_be16(out + 6, v->diag_uptime_s);
}

void txframes_health(const tx_values_t *v, uint8_t *out)
{
    out[0] = v->health_idle;
    out[1] = v->health_misf;
    out[2] = v->health_idle_s;
    out[3] = v->health_misf_avg;
    out[4] = v->health_crank;
    out[5] = v->health_dip;
    out[6] = v->health_clt;
    wire_bias(out, 7u);
    out[3] = wire_more(out[3], (uint8_t)(WIRE_BIAS_TENTHS - WIRE_BIAS));
    out[4] = wire_more(out[4], (uint8_t)(WIRE_BIAS_CRANK - WIRE_BIAS));
    out[7] = (uint8_t)((v->health_flags & 0x1Fu) |
                       (HEALTH_LAYOUT_VERSION << HEALTH_VERSION_SHIFT));
}

void txframes_cyl(const tx_values_t *v, uint8_t *out)
{
    out[0] = v->cyl_dev[0];
    out[1] = v->cyl_dev[1];
    out[2] = v->cyl_dev[2];
    out[3] = v->cyl_dev[3];
    out[4] = v->cyl_weak;
    out[5] = v->cyl_blocks;
    wire_bias(out, 6u);
    /* PullRetard, DrvRetard: one up in each nibble, 15 wrapping to 0. */
    out[6] = (uint8_t)(((v->knock_retard + 0x01u) & 0x0Fu) |
                       ((v->knock_retard + 0x10u) & 0xF0u));
    out[7] = (uint8_t)((v->cyl_flags & 0x1Fu) |
                       (CYL_LAYOUT_VERSION << HEALTH_VERSION_SHIFT));
}

void txframes_hist(const tx_values_t *v, uint8_t *out)
{
    out[0] = (uint8_t)(v->hist.idle_s >> 8);
    out[1] = (uint8_t)(v->hist.idle_s & 0xFFu);
    out[2] = v->hist.health;
    out[3] = v->hist.misf;
    out[4] = v->hist.weak;
    out[5] = v->hist.weak_cyl;
    out[6] = v->hist.knocks;
    wire_bias(out + 2, 5u);
    out[3] = wire_more(out[3], (uint8_t)(WIRE_BIAS_TENTHS - WIRE_BIAS));
    out[7] = (uint8_t)((v->hist_flags & 0x1Fu) |
                       (HIST_LAYOUT_VERSION << HEALTH_VERSION_SHIFT));
}
