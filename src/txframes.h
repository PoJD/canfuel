/* txframes.h -- assembling the frames we put on the bus. PURE C.
 *
 * Everything is unsigned big endian. The car is little endian throughout and
 * we are deliberately not, so a byte order mistake shows up as an absurd
 * number rather than as a plausible one.
 *
 * The layout is docs/firmware/frames.md and it is consumed by mfd15/tri/S-AQY.TRI,
 * which is already uploaded to a real display. Changing the layout here means
 * changing it there in the same breath -- a mismatch produces no error at
 * all, just wrong numbers that look right.
 */
#ifndef TXFRAMES_H
#define TXFRAMES_H

#include <stdbool.h>
#include <stdint.h>

#include "compute.h"
#include "decode.h"

#define TXFRAME_DLC     8

/* Everything the three frames carry, already in the unit of the wire. Pulled
 * out into a struct so the assembly can be tested without an accumulator and
 * so main.c gathers once and transmits three times. */
typedef struct {
    /* 0x600 */
    uint16_t fuel_now_d;        /* 0.1, l/h or l/100 km depending on speed */
    uint16_t fuel_avg_d;        /* 0.1 l/100 km                            */
    uint16_t fuel_tank_d;       /* 0.1 l, damped                           */
    uint16_t range_km;          /* 1 km                                    */
    /* 0x601 */
    int16_t  power_kw;          /* whole kW, signed; + POWER_OFFSET_KW on the wire */
    uint8_t  pedal_pct;         /* the pedal shown, 0-100 %                */
    int16_t  torque_nm;         /* whole Nm, signed, drag already removed  */
    uint16_t flow_c;            /* 0.01 l/h                                */
    uint16_t vdd_c;             /* 0.01 V, measured by the PIC on itself   */
    /* 0x602 */
    uint32_t trip_ml;           /* 0.001 l since the last reset            */
    uint32_t trip_m;            /* metres since the last reset             */
    /* 0x603 -- diagnostics, and nothing here comes off the bus            */
    uint8_t  diag_rx_err;       /* ECAN receive error counter              */
    uint8_t  diag_tx_err;       /* ECAN transmit error counter             */
    uint8_t  diag_rx_lost;      /* RxLost: passes the FIFO overflowed in   */
    uint8_t  diag_flags;        /* DIAG_FLAG_* in config.h                 */
    uint8_t  diag_reset_cause;  /* RESET_CAUSE_* in config.h               */
    uint8_t  diag_tx_fail;      /* hal_can_send() refusals, saturating     */
    uint16_t diag_uptime_s;     /* seconds since power-up, saturating      */
    /* 0x604 to 0x609, HEALTH_UNKNOWN (TEL_S16_UNKNOWN on the signed ones)
     * wherever not known; the wire's bias is added as each frame is
     * assembled (config.h, WIRE_BIAS). One at a time: each gather fills
     * only its own frame's fields. ⚠ health_idle to health_load go out with
     * one memcpy, as diag_rx_err to diag_flags above and hist_record_t's
     * health to misf_all do: in the frame's own order, keep them so
     * (test_txframes.c would say). */
    uint8_t  health_idle;       /* 0x604 IdleHealth                        */
    uint8_t  health_idle_s;     /*       IdleSec                           */
    uint8_t  health_misf;       /*       MisfIdle                          */
    uint8_t  health_weak_cyl;   /*       CylWeak                           */
    uint8_t  health_weak_by;    /*       WeakBy                            */
    uint8_t  health_load;       /*       Load                              */
    uint8_t  health_flags;      /*       HEALTH_FLAG_*                     */
    int16_t  rough[4];          /* 0x605 Rough1-Rough4, 0.01               */
    uint8_t  misf[4];           /* 0x606 Misf1-Misf4                       */
    uint8_t  drv_misf[4];       /*       DrvMisf1-DrvMisf4                 */
    uint8_t  knock[5];          /* 0x607 PullRetard, PullCyl, DrvRetard,
                                 *       DrvRetCyl, Knocks                 */
    uint8_t  knock_flags;       /*       KNOCK_FLAG_*                      */
    int16_t  lambda;            /* 0x608 the controller less 0x8000        */
    uint8_t  lam[5];            /*       Front, Rear, Adapt1, Adapt2,
                                 *       Altitude                          */
    uint8_t  lambda_flags;      /*       LAMBDA_FLAG_*                     */
    /* 0x609 -- the drive (0x60A, the previous one, until 3.0) */
    hist_record_t hist;
    uint8_t  hist_flags;        /* HIST_FLAG_* in config.h                 */
    uint16_t learn;             /* Learn, one up already; 0 not known (9.0) */
} tx_values_t;

/* Read everything out of the core into transmit units.
 *
 * vdd_c comes from hal_sys and is passed in rather than read, so this stays
 * pure. When the bus has been quiet for longer than DATA_TIMEOUT_MS every
 * value derived from it goes to zero -- see txframes.c for why vdd_c does not.
 */
void txframes_gather(tx_values_t *v, const compute_t *c,
                     const decode_state_t *st, uint16_t vdd_c, uint32_t now_ms);

/* The two trip totals of 0x602, which is transmitted once a second while the
 * gather above runs ten times a second. Call it immediately before
 * txframes_trip(): the gather clears the whole struct, so these do not
 * survive the next fast slot. Obeys the same quiet-bus rule as the gather. */
void txframes_gather_trip(tx_values_t *v, const compute_t *c, uint32_t now_ms);

/* The diagnostic frame's contents, which come from the HAL and from main.c
 * rather than from the core -- passed in as scalars so this file stays pure.
 * Call it immediately before txframes_diag(), for the same reason as the trip
 * gather above: txframes_gather() clears the whole struct.
 *
 * ⚠ **This one does not zero on a quiet bus**, and that is the point of it.
 * A diagnostic frame that went silent exactly when the bus went wrong would
 * be useless at the only moment anybody reads it. */
void txframes_gather_diag(tx_values_t *v, uint8_t rx_err, uint8_t tx_err,
                          uint8_t rx_lost, uint8_t flags,
                          uint8_t reset_cause, uint8_t tx_fail,
                          uint16_t uptime_s);

/* The gathers of 0x604 to 0x609, out of the core. Call each immediately
 * before its frame's assembly. ⚠ **A quiet bus publishes "not known" in
 * every field** -- 0 on the wire, the opposite of a reading -- and so does
 * a quiet ECU frame in every field made of it (compute_tel_live()). */
void txframes_gather_health(tx_values_t *v, const compute_t *c, uint32_t now_ms);
void txframes_gather_rough(tx_values_t *v, const compute_t *c, uint32_t now_ms);
void txframes_gather_misf(tx_values_t *v, const compute_t *c, uint32_t now_ms);
void txframes_gather_knock(tx_values_t *v, const compute_t *c, uint32_t now_ms);
void txframes_gather_lambda(tx_values_t *v, const compute_t *c, uint32_t now_ms);

/* 0x609, this drive and Learn (config.h, "the drive's summary" and
 * LEARN_*). Call immediately before txframes_hist(); a quiet bus publishes
 * "not known" everywhere and IdleMin 0, a quiet ECU frame Learn alone. */
void txframes_gather_drive(tx_values_t *v, const compute_t *c,
                           const decode_state_t *st, uint32_t now_ms);

/* Each writes exactly TXFRAME_DLC bytes. */
void txframes_fuel(const tx_values_t *v, uint8_t *out);     /* 0x600, 100 ms */
void txframes_engine(const tx_values_t *v, uint8_t *out);   /* 0x601, 100 ms */
void txframes_trip(const tx_values_t *v, uint8_t *out);     /* 0x602, 1 s    */
void txframes_diag(const tx_values_t *v, uint8_t *out);     /* 0x603, 1 s    */
void txframes_health(const tx_values_t *v, uint8_t *out);   /* 0x604, 1 s    */
void txframes_rough(const tx_values_t *v, uint8_t *out);    /* 0x605, 1 s    */
void txframes_misf(const tx_values_t *v, uint8_t *out);     /* 0x606, 1 s    */
/* 0x607, 1 s. b5-b6 are CylConfig, the ECU's status of 0x6B2, straight out
 * of `st` (config.h, "the idle's four bytes"): known or not by that status
 * alone, whatever the bus and 0x6B4 do to the knock figures before it. */
void txframes_knock(const tx_values_t *v, const decode_state_t *st,
                    uint8_t *out);
void txframes_lambda(const tx_values_t *v, uint8_t *out);   /* 0x608, 100 ms */
void txframes_hist(const tx_values_t *v, uint8_t *out);     /* 0x609, 1 s    */
/* 0x6B8, once, when compute_clear_step() says so: "CLRFAULT" for
 * GESTURE_FAULT, else the request with that operation -- the trim's, numbered
 * after the one 0x6B2 says was processed last, or the law's, after the
 * tuning's own and with the setting the other way from the one in force. */
void txframes_clear(uint8_t what, const decode_state_t *st, uint8_t *out);
/* 0x60B, 100 ms: the ECU's cells as they are, gathered and written at
 * once (config.h, "the cells of 0x60B"). */
void txframes_air(const compute_t *c, const decode_state_t *st,
                  uint32_t now_ms, uint8_t *out);

#endif /* TXFRAMES_H */
