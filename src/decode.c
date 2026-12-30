/* decode.c -- see decode.h. PURE C, no hardware.
 *
 * Every formula here is from the table in docs/firmware/can-decoding.md and every one
 * of them was measured on the car, not taken from a database.
 */

#include <string.h>

#include "decode.h"
#include "config.h"

/* Little endian on the wire. The car is little endian throughout; only the
 * frames we transmit ourselves are big endian, deliberately, so the two can
 * never be confused. */
static uint16_t u16le(const uint8_t *d, uint8_t i)
{
    return (uint16_t)(d[i] | ((uint16_t)d[i + 1] << 8));
}

/* The coolant, from the engine ECU on 0x288. */
static int16_t temp_c100(uint8_t raw)
{
    if (raw == 0xFFu) {
        return DECODE_TEMP_INVALID;
    }
    return (int16_t)((int16_t)raw * 75 - 4800);   /* raw * 0.75 - 48 C */
}

/* The oil, from the instrument cluster on 0x420 (Kombi_2): a different module
 * with its own scaling, raw - 60 C, as opendbc's vw_pq.dbc defines it
 * (docs/firmware/can-decoding.md question 10). Nothing in the firmware consumes it --
 * the display reads 0x420 itself through mfd15's S-AQY.TRI, which carries the
 * same formula. */
static int16_t oil_c100(uint8_t raw)
{
    if (raw == 0xFFu) {
        return DECODE_TEMP_INVALID;
    }
    return (int16_t)((int16_t)raw * 100 - 6000);  /* raw - 60 C */
}

void decode_init(decode_state_t *st)
{
    /* Nought is right for every field but the five below. One memset and not
     * a store a field: each of those is an indirect access, and the thirty of
     * them were 224 bytes more (optimisation.md, section 14). */
    memset(st, 0, sizeof *st);
    st->clt_c100 = DECODE_TEMP_INVALID;
    st->oil_c100 = DECODE_TEMP_INVALID;
    st->idle_target = IDLE_NO_TARGET;
    st->fault_hold = FAULT_WAITING;
    st->fault_bcd = FAULT_NOT_KNOWN;
}

/* THE CRC of 0x6B2 and of 0x6B8's request (config.h), A BYTE AT A TIME AND NO LOOP OVER ITS BITS. A byte through the
 * register is that byte times x^8, and x^8 is x^2 + x + 1 by the polynomial
 * (CYL_CRC_POLY, 0x07): the byte, the byte shifted once and the byte shifted
 * twice, XORed. The two bits the shifts push off the top are x^8 and x^9
 * again: bit 6 comes back as 0x07, bit 7 (which fell off both shifts) as
 * 0x0E ^ 0x07 = 0x09 (CYL_CRC_BIT6, CYL_CRC_BIT7). Eight bit steps a byte
 * are 0.4 ms a status by tools/cycles.py's count; this is a dozen
 * instructions a byte (docs/firmware/timing.md). test_decode.c holds it to the bit loop on every
 * byte. It runs over all eight bytes: with the check byte last and nothing
 * XORed in, a frame that holds leaves 0; over the first seven of a request
 * it is the check byte. */
uint8_t decode_crc8(const uint8_t *q, uint8_t n)
{
    uint8_t crc = 0u, v;

    do {
        v = crc ^ *q++;
        crc = (uint8_t)(v << 1);
        crc = v ^ crc ^ (uint8_t)(crc << 1);
        if ((v & 0x40u) != 0u) {
            crc ^= (uint8_t)CYL_CRC_BIT6;
        }
        if ((v & 0x80u) != 0u) {
            crc ^= (uint8_t)CYL_CRC_BIT7;
        }
    } while (--n != 0u);
    return crc;
}

/* One status of 0x6B2 (config.h, "the idle's four bytes"): is it one to
 * show, and does it agree with the one before. The number two agreed on
 * stays while another four, whole by itself, waits for its second; a
 * second that differs again ends it. */
static void cyl_status(decode_state_t *st, const uint8_t *d)
{
    /* b2-b5 are cylinders 1, 3, 4, 2; the digits go 1, 2, 3, 4. Each
     * byte's lowest with a digit is the image's own less the reach: what
     * page 9 said from CYL_OWN_RELEASE on, set B's before it. */
    static const uint8_t k_at[4] = { 2u, 5u, 3u, 4u };
    static const uint8_t k_low[4] = {
        CYL_B_1 - CYL_REACH, CYL_B_2 - CYL_REACH,
        CYL_B_3 - CYL_REACH, CYL_B_4 - CYL_REACH
    };
    uint8_t dg[4];
    uint8_t n = 0u, i, v, b;
    uint8_t *p;
    const uint8_t *own = st->cyl_own;
    uint16_t w;

    if (decode_crc8(d, 8u) == 0u && (d[0] & CYL_FORMAT_MASK) == CYL_FORMAT &&
        d[1] != 0u) {
        /* A byte's digit: its step from the image's own, 1 to 9 -- 1 and 9
         * for CYL_REACH steps and for more (9.1), where the byte is one the
         * ECU takes; another has none, and neither has any while the own
         * is not known. */
        for (i = 0u; i < 4u; i++) {
            v = k_low[i];
            if (d[1] >= (uint8_t)CYL_OWN_RELEASE) {
                v = *own++;
                if (v == 0u) {
                    break;
                }
                v -= (uint8_t)CYL_REACH;
            }
            b = d[k_at[i]];
            if (b < v) {
                v = 0u;                                 /* under the reach */
            } else {
                v = (uint8_t)(b - v);
                if (v > (uint8_t)(2u * CYL_REACH)) {
                    v = (uint8_t)(2u * CYL_REACH);      /* over it         */
                } else {
                    /* within the reach: its digit, as before 9.1, whatever
                     * the byte -- the check below passes */
                    b = (uint8_t)CYL_BYTE_LOW;
                }
            }
            if ((uint8_t)(b - CYL_BYTE_LOW) >
                (uint8_t)(CYL_BYTE_HIGH - CYL_BYTE_LOW)) {
                break;
            }
            dg[i] = (uint8_t)(v + 1u);
        }
        if (i == 4u) {
            /* Two byte products and one of two bytes into a word: the
             * hardware's multiplier, no call (optimisation.md, section 5). */
            w = (uint16_t)((uint16_t)(uint8_t)(dg[0] * 10u + dg[1]) * (uint16_t)100u +
                           (uint8_t)(dg[2] * 10u + dg[3]) + WIRE_BIAS);
            dg[0] = (uint8_t)(w >> 8);
            dg[1] = (uint8_t)w;
            dg[2] = (uint8_t)(d[0] & CYL_KEY_MASK);
            dg[3] = d[1];
            /* Agreeing if there was one and nothing of the four differs;
             * a walking pointer, not st->cyl[i] behind st every time
             * (optimisation.md, "What was done"). */
            n = (st->cyl_n != 0u) ? (uint8_t)CYL_AGREE : 1u;
            p = st->cyl_new;
            for (i = 0u; i < 4u; i++) {
                if (*p != dg[i]) {
                    *p = dg[i];
                    n = 1u;
                }
                p++;
            }
            if (n >= (uint8_t)CYL_AGREE) {
                memcpy(st->cyl, st->cyl_new, 4u);
            } else if (st->cyl_n == (uint8_t)CYL_AGREE) {
                n = (uint8_t)CYL_WAITING;
            }
            st->cyl_num = d[6];
        }
    }
    st->cyl_n = n;
}

uint16_t decode_rpm(const decode_state_t *st)
{
    return (uint16_t)(st->rpm_q4 >> 2);
}

bool decode_frame(decode_state_t *st, uint16_t can_id,
                  const uint8_t *data, uint8_t dlc)
{
    uint16_t *w;

    switch (can_id) {

    case CAN_ID_ENGINE:
        if (dlc < 8) {
            return false;
        }
        st->rpm_q4 = u16le(data, 2);
        st->throttle = data[5];
        /* Both operands cast to uint16 explicitly: written as a plain
         * data[7] * CONST, XC8 promotes to 32 bits and calls ___lmul for what
         * is an 8x8 product the hardware multiplier does in one cycle. */
        st->torque_ind_cnm = (uint16_t)((uint16_t)data[7] *
                                        (uint16_t)TORQUE_CNM_PER_BIT);
        return true;

    case CAN_ID_SPEED:
        if (dlc < 4) {
            return false;
        }
        /* Byte 1 is a bit field, not a value. 0x40 says the speed is usable;
         * the low two bits mark the ~0.4 s init ramp after ignition on, where
         * the raw value falls 464 -> 0 and means nothing. Bits 0x08 and 0x10
         * carry something else and do not affect validity -- in 07_accel the
         * majority state is in fact 0x48, so testing b1 == 0x40 would discard
         * two thirds of the log. docs/firmware/can-decoding.md, trap 1. */
        st->brake = (uint8_t)(data[1] & TRIM_BRAKE_BIT);
        st->speed_valid = (data[1] & SPEED_GATE_REQUIRED) != 0u &&
                          (data[1] & SPEED_GATE_FORBIDDEN) == 0u;
        if (st->speed_valid) {
            /* raw * 0.005 km/h: the word times five, as its two bytes'
             * products -- each one MULWF, which a plain wide multiply is
             * not (XC8 would call ___lmul). Not mul_u32_u16(): this was its
             * only use in this file, and a static function of a header is
             * linked once for every file that calls it (optimisation.md,
             * section 13). */
            st->speed_mmh = (uint32_t)((uint16_t)data[2] * (uint16_t)5u) +
                            ((uint32_t)((uint16_t)data[3] * (uint16_t)5u) << 8);
        }
        return true;

    case CAN_ID_WHEELS:
        /* Four words, low byte first, whose lowest bit is not the speed's
         * (docs/firmware/can-decoding.md): front left, front right, rear
         * left, rear right. */
        if (dlc < 8) {
            return false;
        }
        w = st->wheel;
        *w++ = (uint16_t)(u16le(data, 0) >> 1);
        *w++ = (uint16_t)(u16le(data, 2) >> 1);
        *w++ = (uint16_t)(u16le(data, 4) >> 1);
        *w = (uint16_t)(u16le(data, 6) >> 1);
        return true;

    case CAN_ID_COOLANT:
        if (dlc < 6) {
            return false;
        }
        st->clt_c100 = temp_c100(data[1]);
        st->idle_target = data[5];
        return true;

    case CAN_ID_OIL:
        if (dlc < 4) {
            return false;
        }
        st->oil_c100 = oil_c100(data[3]);
        return true;

    case CAN_ID_TANK:
        if (dlc < 3) {
            return false;
        }
        /* Bit 7 is the reserve lamp. It is not decoded: nothing in the
         * firmware or on the display uses it, and the display reads 0x320
         * itself with a 0x7F mask anyway. */
        st->hand = (uint8_t)(data[1] & LAW_HAND_BIT);
        st->tank_l = (uint8_t)(data[2] & 0x7Fu);
        st->tank_valid = true;
        return true;

    case CAN_ID_FUEL: {
        uint16_t raw;
        if (dlc < 4) {
            return false;
        }
        raw = u16le(data, 2);
        /* Bit 15 is not part of the number and it is not constant either --
         * it is zero from ignition on until the first wrap, then permanently
         * one. The mask drops it and nothing needs it as a flag; trap 3 in
         * docs/firmware/can-decoding.md is where that behaviour is recorded. */
        st->fuel_counter = (uint16_t)(raw & COUNTER_MASK);
        st->fuel_counter_valid = true;
        return true;
    }

    case CAN_ID_TEL_FAST:
    case CAN_ID_TEL_CYL:
    case CAN_ID_TEL_REST: {
        /* Copied for compute_on_tel(), and the cells of 0x60B taken as it
         * carries them (config.h, "the cells of 0x60B"). The copy is written
         * out rather than a loop or memcpy: eight moves, and no backward
         * branch on the path every frame takes. */
        uint8_t *t = st->tel2;
        uint16_t air;
        uint8_t n;

        if (dlc < 8) {
            return false;
        }
        st->tel[0] = data[0]; st->tel[1] = data[1];
        st->tel[2] = data[2]; st->tel[3] = data[3];
        st->tel[4] = data[4]; st->tel[5] = data[5];
        st->tel[6] = data[6]; st->tel[7] = data[7];
        if (can_id == CAN_ID_TEL_FAST) {
            air = (uint16_t)(u16le(data, 1) + WIRE_BIAS);
            t[0] = (uint8_t)(air >> 8);
            t[1] = (uint8_t)air;
            t[2] = (uint8_t)(data[3] + 1u);     /* the plate           */
            t[3] = (uint8_t)~data[4];           /* the spark, inverted */
            return true;
        }
        if (can_id == CAN_ID_TEL_CYL) {
            return true;
        }
        n = (uint8_t)(data[0] & TEL_PAGE_MASK);
        if (n == TEL_PAGE_SLOW) {
            t[4] = (uint8_t)((data[2] >> 1) + 1u);  /* the intake air  */
            t[7] = (uint8_t)(data[3] + 1u);     /* the supply          */
        } else if (n == TEL_PAGE_OWN) {         /* cylinders 1, 3, 4, 2 */
            st->cyl_own[0] = data[1];
            st->cyl_own[1] = data[4];
            st->cyl_own[2] = data[2];
            st->cyl_own[3] = data[3];
            st->trial = data[6];                /* the idle's setting  */
        } else if (n == TEL_PAGE_TUNE) {
            st->tune_num = data[2];
        } else if (n == TEL_PAGE_FAULT) {       /* the fault memory    */
            n = data[1];
            if (n == 0u) {                      /* empty: code 0       */
                st->fault_want = 0u;
                st->fault_hold = FAULT_WAITING;
                st->fault_bcd = 0u;
                return true;
            }
            /* The code shown stands FAULT_HOLD_PAGES pages, then the next
             * record's is waited for, however long its turn takes. */
            if (st->fault_hold != FAULT_WAITING &&
                ++st->fault_hold >= FAULT_HOLD_PAGES) {
                st->fault_hold = FAULT_WAITING;
                st->fault_want++;
            }
            if (st->fault_want >= n) {
                st->fault_want = 0u;
            }
            /* b2 is the record and its part (bits 7-6, 0 the code's) */
            if (data[2] == st->fault_want) {
                st->fault_bcd = (uint16_t)(((uint16_t)data[3] << 8) | data[4]);
                if (st->fault_hold == FAULT_WAITING) {
                    st->fault_hold = 0u;
                }
            }
        }
        return true;
    }

    case CAN_ID_CYL:
        /* A frame of another length is no status, and unsettles the number
         * as any other that is not one to show. */
        if (dlc != 8u) {
            st->cyl_n = 0u;
            return false;
        }
        cyl_status(st, data);
        return true;

    default:
        return false;
    }
}
