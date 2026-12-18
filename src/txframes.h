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
    uint8_t  diag_can_status;   /* COMSTAT 5-0, DS39977C Register 27-4     */
    uint8_t  diag_flags;        /* DIAG_FLAG_* in config.h                 */
    uint8_t  diag_reset_cause;  /* RESET_CAUSE_* in config.h               */
    uint8_t  diag_tx_fail;      /* hal_can_send() refusals, saturating     */
    uint16_t diag_uptime_s;     /* seconds since power-up, saturating      */
    /* 0x604 -- engine health, HEALTH_UNKNOWN (255) wherever not known;
     * the wire's bias is added in txframes_health() (config.h, WIRE_BIAS).
     * ⚠ idle to clt are cleared with one memset: keep them together.     */
    uint8_t  health_idle;       /* IdleHealth, 0-200                       */
    uint8_t  health_misf;       /* Misfires, the last minute of idle       */
    uint8_t  health_misf_avg;   /* MisfAvg, 0.1 a minute                   */
    uint8_t  health_idle_s;     /* IdleSec                                 */
    uint8_t  health_crank;      /* StartCrank, 32 ms                       */
    uint8_t  health_dip;        /* StartDip, rpm                           */
    uint8_t  health_clt;        /* StartClt, C + 50                        */
    uint8_t  health_flags;      /* HEALTH_FLAG_* in config.h               */
    /* 0x605 -- each cylinder's share, HEALTH_UNKNOWN (255) where not known;
     * the wire's bias is added in txframes_cyl() (config.h, WIRE_BIAS).
     * ⚠ cyl_dev to cyl_blocks are cleared with one memset: keep them so.  */
    uint8_t  cyl_dev[4];        /* Cyl1-Cyl4, 0.5 % of a stroke, 128 = mean */
    uint8_t  cyl_weak;          /* CylWeak, 1-4                            */
    uint8_t  cyl_blocks;        /* CylBlocks, this start                   */
    uint8_t  knock_retard;      /* b6: PullRetard low nibble, DrvRetard high */
    uint8_t  cyl_flags;         /* CYL_FLAG_* in config.h                  */
    /* 0x606 and 0x607 -- a drive's warm idles and its knocks, one at a time */
    hist_record_t hist;
    uint8_t  hist_flags;        /* HIST_FLAG_* in config.h                 */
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
 * The other two frames go to zero rather than show a stale number to a driver;
 * a diagnostic frame that went silent exactly when the bus went wrong would be
 * useless at the only moment anybody reads it. */
void txframes_gather_diag(tx_values_t *v, uint8_t rx_err, uint8_t tx_err,
                          uint8_t can_status, uint8_t flags,
                          uint8_t reset_cause, uint8_t tx_fail,
                          uint16_t uptime_s);

/* The health frame's contents, out of the core. Call it immediately before
 * txframes_health(), for the same reason as the other slow gathers.
 *
 * ⚠ **A quiet bus publishes 255 in every field, not zero** -- the opposite of
 * 0x600-0x602, and for the same reason they go to zero: each frame goes to
 * the value that cannot be mistaken for a reading. Zero here is a perfectly
 * smooth engine and a zero-second crank. */
void txframes_gather_health(tx_values_t *v, const compute_t *c, uint32_t now_ms);

/* The cylinder frame's contents, out of the core, under the same rules as
 * the health gather above: call it immediately before txframes_cyl(), and a
 * quiet bus publishes 255 in every field. config.h, 0x605. */
void txframes_gather_cyl(tx_values_t *v, const compute_t *c, uint32_t now_ms);

/* 0x606, this drive's warm idles, and 0x607, the previous drive's as the
 * EEPROM held it at power-up (stored false: none). Call each immediately
 * before txframes_hist(); a quiet bus publishes 255 everywhere and IdleS 0,
 * as 0x604 does. config.h, 0x606. */
void txframes_gather_drive(tx_values_t *v, const compute_t *c, uint32_t now_ms);
void txframes_gather_prev(tx_values_t *v, const compute_t *c,
                          const hist_record_t *prev, bool stored, uint32_t now_ms);

/* Each writes exactly TXFRAME_DLC bytes. */
void txframes_fuel(const tx_values_t *v, uint8_t *out);     /* 0x600, 100 ms */
void txframes_engine(const tx_values_t *v, uint8_t *out);   /* 0x601, 100 ms */
void txframes_trip(const tx_values_t *v, uint8_t *out);     /* 0x602, 1 s    */
void txframes_diag(const tx_values_t *v, uint8_t *out);     /* 0x603, 1 s    */
void txframes_health(const tx_values_t *v, uint8_t *out);   /* 0x604, 1 s    */
void txframes_cyl(const tx_values_t *v, uint8_t *out);      /* 0x605, 1 s    */
void txframes_hist(const tx_values_t *v, uint8_t *out);     /* 0x606, 0x607  */

#endif /* TXFRAMES_H */
