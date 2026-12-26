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

/* 0x604-0x60A onto the wire (config.h, WIRE_BIAS): every figure byte from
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

/* A row in tenths, already one up: `more` up again, saturating at 255,
 * with "not known" left at 0. */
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
                          uint8_t rx_lost, uint8_t flags,
                          uint8_t reset_cause, uint8_t tx_fail,
                          uint16_t uptime_s)
{
    /* No compute_data_live() gate here, deliberately -- see txframes.h. */
    v->diag_rx_err      = rx_err;
    v->diag_tx_err      = tx_err;
    v->diag_rx_lost     = rx_lost;
    v->diag_flags       = flags;
    v->diag_reset_cause = reset_cause;
    v->diag_tx_fail     = tx_fail;
    v->diag_uptime_s    = uptime_s;
}

void txframes_gather_health(tx_values_t *v, const compute_t *c, uint32_t now_ms)
{
    memset(&v->health_idle, HEALTH_UNKNOWN, 6u);    /* idle to load */
    v->health_flags = 0u;
    if (!compute_data_live(c, now_ms)) {
        return;
    }
    v->health_idle   = compute_idle_health(c);
    v->health_idle_s = compute_idle_s(c);
    v->health_flags  = (uint8_t)(HEALTH_FLAG_DATA_LIVE |
                                 (c->health.idling ? HEALTH_FLAG_IDLING : 0u));
    if (!compute_tel_live(c, now_ms)) {
        return;
    }
    v->health_misf     = compute_tel_misf_idle(c);
    v->health_weak_cyl = compute_tel_weak_cyl(c);
    v->health_weak_by  = compute_tel_weak_by(c);
    v->health_load     = c->tel.load;
    v->health_flags   |= c->tel.sec_flags;
}

void txframes_gather_rough(tx_values_t *v, const compute_t *c, uint32_t now_ms)
{
    uint8_t i;
    bool live = compute_data_live(c, now_ms) && compute_tel_live(c, now_ms);

    for (i = 0u; i < 4u; i++) {
        v->rough[i] = live ? compute_tel_rough(c, (uint8_t)(i + 1u))
                           : (int16_t)TEL_S16_UNKNOWN;
    }
}

void txframes_gather_misf(tx_values_t *v, const compute_t *c, uint32_t now_ms)
{
    uint8_t i;
    bool live = compute_data_live(c, now_ms) && compute_tel_live(c, now_ms);

    for (i = 0u; i < 4u; i++) {
        v->misf[i] = live ? compute_tel_misf(c, (uint8_t)(i + 1u)) : (uint8_t)HEALTH_UNKNOWN;
        v->drv_misf[i] = live ? compute_tel_drv_misf(c, (uint8_t)(i + 1u))
                              : (uint8_t)HEALTH_UNKNOWN;
    }
}

void txframes_gather_knock(tx_values_t *v, const compute_t *c, uint32_t now_ms)
{
    const tel_t *t = &c->tel;

    memset(v->knock, HEALTH_UNKNOWN, 5u);
    v->knock_flags = 0u;
    if (!compute_data_live(c, now_ms) || !compute_tel_live(c, now_ms)) {
        return;
    }
    v->knock[0] = t->pull_ret;
    v->knock[1] = t->pull_cyl;
    v->knock[2] = t->drv_ret;
    v->knock[3] = t->drv_cyl;
    v->knock[4] = t->knocks;
    v->knock_flags = (uint8_t)(KNOCK_FLAG_LIVE | (t->pull_now ? KNOCK_FLAG_PULL : 0u));
}

void txframes_gather_lambda(tx_values_t *v, const compute_t *c, uint32_t now_ms)
{
    const tel_t *t = &c->tel;

    v->lambda = (int16_t)TEL_S16_UNKNOWN;
    memset(v->lam, HEALTH_UNKNOWN, 5u);
    v->lambda_flags = 0u;
    if (!compute_data_live(c, now_ms) || !compute_tel_live(c, now_ms)) {
        return;
    }
    v->lambda = t->lambda;
    v->lam[0] = t->front;
    v->lam[1] = t->rear;
    v->lam[2] = t->adapt1;
    v->lam[3] = t->adapt2;
    v->lam[4] = t->altitude;
    v->lambda_flags = LAMBDA_FLAG_LIVE;
}

static void hist_quiet(tx_values_t *v)
{
    v->hist.idle_s   = 0u;
    memset(&v->hist.health, HEALTH_UNKNOWN, 5u);   /* health to weak_by */
    v->hist_flags    = 0u;
    v->learn         = 0u;
}

void txframes_gather_drive(tx_values_t *v, const compute_t *c,
                           const decode_state_t *st, uint32_t now_ms)
{
    uint16_t learn = 0u;

    if (!compute_data_live(c, now_ms)) {
        hist_quiet(v);
        return;
    }
    compute_hist(c, &v->hist);
    v->hist_flags = HIST_FLAG_DATA_LIVE;
    /* Learn (config.h, LEARN_*): four digits, each 1 or 2, one up. */
    if (compute_tel_live(c, now_ms)) {
        learn = LEARN_NONE + WIRE_BIAS;
        if ((c->tel.sec_flags & HEALTH_FLAG_BAND1) != 0u) {
            learn += LEARN_BAND1;
        }
        if (!c->tel.air_short) {
            learn += LEARN_AIR;
        }
        if (st->cyl_n >= (uint8_t)CYL_AGREE &&
            st->cyl[3] >= (uint8_t)CYL_TRIM_RELEASE &&
            (st->cyl[2] & CYL_SOURCE_MASK) == (uint8_t)CYL_SOURCE_OWN) {
            learn += LEARN_TRIM;
        }
        if ((st->trial & LAW_TOOTH_MASK) != 0u) {
            learn += LEARN_LAW;
        }
    }
    v->learn = learn;
}

void txframes_trip(const tx_values_t *v, uint8_t *out)
{
    put_be32(out + 0, v->trip_ml);
    put_be32(out + 4, v->trip_m);
}

void txframes_diag(const tx_values_t *v, uint8_t *out)
{
    memcpy(out, &v->diag_rx_err, 4u);               /* rx_err to flags */
    out[4] = (uint8_t)((v->diag_reset_cause & DIAG_RESET_CAUSE_MASK) |
                       (DIAG_LAYOUT_VERSION << DIAG_VERSION_SHIFT));
    out[5] = v->diag_tx_fail;
    put_be16(out + 6, v->diag_uptime_s);
}

static uint8_t layout(uint8_t flags)
{
    return (uint8_t)((flags & 0x1Fu) | (HEALTH_LAYOUT_VERSION << HEALTH_VERSION_SHIFT));
}

void txframes_health(const tx_values_t *v, uint8_t *out)
{
    memcpy(out, &v->health_idle, 6u);               /* idle to load */
    wire_bias(out, 6u);
    out[6] = 0u;                /* free: Learn's from 6.0 to 8.0 */
    out[7] = layout(v->health_flags);
}

/* Signed 16-bit figures are not biased: "not known" is 0x8000 itself. */
void txframes_rough(const tx_values_t *v, uint8_t *out)
{
    put_be16(out + 0, (uint16_t)v->rough[0]);
    put_be16(out + 2, (uint16_t)v->rough[1]);
    put_be16(out + 4, (uint16_t)v->rough[2]);
    put_be16(out + 6, (uint16_t)v->rough[3]);
}

void txframes_misf(const tx_values_t *v, uint8_t *out)
{
    memcpy(out, v->misf, 4u);
    memcpy(out + 4, v->drv_misf, 4u);
    wire_bias(out, 8u);
}

void txframes_knock(const tx_values_t *v, const decode_state_t *st,
                    uint8_t *out)
{
    memcpy(out, v->knock, 5u);
    wire_bias(out, 5u);
    /* CylConfig, a word: decode.c keeps it as the wire wants it, one up
     * already; 0, "not known", until CYL_AGREE statuses agreed, and the
     * number they agreed on while another waits (CYL_WAITING). */
    out[5] = 0u;
    out[6] = 0u;
    if (st->cyl_n >= (uint8_t)CYL_AGREE) {
        out[5] = st->cyl[0];
        out[6] = st->cyl[1];
    }
    out[7] = layout(v->knock_flags);
}

void txframes_lambda(const tx_values_t *v, uint8_t *out)
{
    put_be16(out, (uint16_t)v->lambda);
    memcpy(out + 2, v->lam, 5u);
    wire_bias(out + 2, 5u);
    out[7] = layout(v->lambda_flags);
}

void txframes_hist(const tx_values_t *v, uint8_t *out)
{
    /* IdleMin: whole minutes, sent as they are -- a duration is always
     * known. */
    out[0] = compute_idle_min(v->hist.idle_s);
    memcpy(out + 1, &v->hist.health, 3u);           /* health to misf_all */
    out[4] = v->hist.weak_by;
    put_be16(out + 5, v->learn);
    wire_bias(out + 1, 4u);
    out[2] = wire_more(out[2], (uint8_t)(WIRE_BIAS_TENTHS - WIRE_BIAS));
    /* WeakCyl 1-4 in bits 4-2, 0 when not known. */
    out[7] = layout((uint8_t)((v->hist_flags & 0x03u) |
                              ((v->hist.weak_cyl <= 4u) ? (uint8_t)(v->hist.weak_cyl << HIST_WEAKCYL_SHIFT)
                                                        : 0u)));
}

/* 0x60B (config.h, "the cells of 0x60B"): decode.c keeps the cells as
 * the wire wants them but the fault code, so this makes that and says
 * whether they are live -- 0,
 * "not known", in every byte unless 0x6B4 is. */
void txframes_air(const compute_t *c, const decode_state_t *st,
                  uint32_t now_ms, uint8_t *out)
{
    memset(out, 0, TXFRAME_DLC);
    if (compute_data_live(c, now_ms) && compute_tel_live(c, now_ms)) {
        memcpy(out, st->tel2, sizeof st->tel2);
        if (st->fault_bcd != FAULT_NOT_KNOWN) {
            /* The BCD code as a number, digit by digit, x 10 by shifts;
             * here and not in decode_frame(), off the receive path. */
            uint16_t v = 0u, b = st->fault_bcd;
            uint8_t i;

            for (i = 0u; i < 4u; i++) {
                v = (uint16_t)((v << 3) + (v << 1) + (b >> 12));
                b = (uint16_t)(b << 4);
            }
            v = (uint16_t)(v + WIRE_BIAS);
            out[5] = (uint8_t)(v >> 8);
            out[6] = (uint8_t)v;
        }
    }
}

/* 0x6B8 (config.h, "the fault memory cleared by the pedal", "the ECU's
 * trim switched by the brake" and "the last tooth's law switched by the
 * parking brake"). */
void txframes_clear(uint8_t what, const decode_state_t *st, uint8_t *out)
{
    static const uint8_t key[TXFRAME_DLC] =
        { 'C', 'L', 'R', 'F', 'A', 'U', 'L', 'T' };
    uint8_t num = st->cyl_num;

    static uint8_t w[TXFRAME_DLC];

    memcpy(w, key, TXFRAME_DLC);
    if (what != (uint8_t)GESTURE_FAULT) {
        memset(w, 0, TXFRAME_DLC);
        w[0] = (uint8_t)TRIM_REQUEST;
        w[1] = what;
        if (what == (uint8_t)LAW_OP_STAND) {
            w[0] = (uint8_t)LAW_REQUEST;
            num = st->tune_num;
            if ((st->trial & LAW_TOOTH_MASK) == 0u) {
                /* the image's own: a RESTORE where the release takes one
                 * (9.1), release 12's by name. The status is known, or no
                 * gesture came this far (compute_clear_step). */
                w[2] = (uint8_t)LAW_SETTING;
                if (st->cyl[3] >= (uint8_t)LAW_RESTORE_RELEASE) {
                    w[1] = (uint8_t)LAW_OP_RESTORE;
                    w[2] = 0u;
                }
            }
        }
        if (++num == 0u) {
            num = 1u;
        }
        w[6] = num;
        w[7] = decode_crc8(w, 7u);
    }
    memcpy(out, w, TXFRAME_DLC);
}
