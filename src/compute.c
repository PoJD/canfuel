/* compute.c -- see compute.h. PURE C, no hardware.
 *
 * The traps this file exists to avoid are written up in docs/firmware/can-decoding.md.
 * Three of the four live in here: the restart rule, the modulo delta and the
 * minimum distance under the average.
 */

#include <string.h>

#include "compute.h"
#include "divconst.h"
#include "fastmul.h"

/* --- helpers ------------------------------------------------------------ */

/* Where the start detector is. The order is not meaningful. */
#define HEALTH_START_UNKNOWN    0u      /* since power-up, no 0x280 yet        */
#define HEALTH_START_STOPPED    1u      /* engine speed zero                   */
#define HEALTH_START_CRANKING   2u      /* turning, not yet START_FIRED_RPM    */
#define HEALTH_START_DIPWIN     3u      /* fired, watching the fall-back       */
#define HEALTH_START_RUNNING    4u      /* measured, or never seen from rest   */

static uint32_t elapsed(uint32_t now, uint32_t then)
{
    /* The millisecond clock is free running and wraps after 49 days. Unsigned
     * subtraction gives the right answer across the wrap, which a signed
     * comparison would not. */
    return now - then;
}

static uint32_t div_round(uint32_t num, uint32_t den)
{
    return den == 0u ? 0u : (num + den / 2u) / den;
}

static uint16_t clamp_u16(uint32_t v, uint32_t limit)
{
    return (uint16_t)(v > limit ? limit : v);
}

/* The misfire window and count, empty: at power-up and at every new start.
 * Only the bucket being filled is zeroed; the others are zeroed as the window
 * steps into them, and misf_filled says until when their contents are stale.
 * So there is no loop here, and nothing for tools/cycles.py to budget. */
static void misf_clear(health_t *h)
{
    h->misf_bucket[0] = 0u;
    h->misf_idx = 0u;
    h->misf_sum = 0u;
    h->misf_filled = 0u;
    h->misf_next_ms = 1000u;
    h->misf_total = 0u;
    h->misf_armed = true;
}

/* The cylinder frame's state, empty; defined with the rest of 0x605 below. */
static void cyl_clear(health_t *h);

/* --- the flow window ---------------------------------------------------- */

static void flow_clear(compute_t *c)
{
    memset(c->flow, 0, sizeof c->flow);
    c->flow_open = 0;
    c->flow_ul_s = 0;
}

/* ! HOT PATH. Runs on every 0x480, which is ~26 times a second. Read
 * ! docs/firmware/optimisation.md before adding anything to it -- especially a
 * ! division, which costs 1,026 cycles on this part.
 *
 * A frame adds to the open bucket and nothing else. When that bucket has held
 * FLOW_BUCKET_MS it closes, the four buckets are averaged, and the oldest is
 * emptied to become the new open one -- so the division happens four times a
 * second rather than twenty-six, and the window is always a whole number of
 * buckets rather than a queue to be trimmed one sample at a time.
 *
 * The previous shape, a 32-slot ring with a drop loop, is described in
 * config.h next to FLOW_BUCKET_MS along with what this trades for it. */
static void flow_push(compute_t *c, uint16_t ul, uint16_t ms)
{
    flow_bucket_t *open = &c->flow[c->flow_open];
    uint32_t sum_ul = 0;
    uint16_t sum_ms = 0;
    uint8_t i;

    open->ul = (uint16_t)(open->ul + ul);
    open->ms = (uint16_t)(open->ms + ms);

    if (open->ms < (uint16_t)FLOW_BUCKET_MS) {
        return;                 /* still filling, and that is the whole cost */
    }

    for (i = 0; i < (uint8_t)FLOW_BUCKETS; i++) {
        sum_ul += c->flow[i].ul;
        sum_ms = (uint16_t)(sum_ms + c->flow[i].ms);
    }
    c->flow_ul_s = div_round(mul_u32_u16(sum_ul, 1000u), sum_ms);

    /* Compare rather than a modulo, as everywhere else here. The bucket we
     * move to is the oldest of the four and has to be emptied to become the
     * new open one. */
    if (++c->flow_open >= (uint8_t)FLOW_BUCKETS) {
        c->flow_open = 0;
    }
    c->flow[c->flow_open].ul = 0;
    c->flow[c->flow_open].ms = 0;
}

/* --- the rolling basis behind Range -------------------------------------- */

/* One completed kilometre folded into the basis. Called from compute_tick, so
 * at most once per 10 ms step and in practice once every 45 seconds of
 * motorway driving -- there is nothing hot about this path.
 *
 * ONE MICROLITRE PER METRE IS EXACTLY 0.1 l/100 km, and a segment is exactly
 * one kilometre, so the whole conversion is a division by 1000 -- and 1000 is
 * one of the divisors with a free shift in divconst.h.
 *
 * THERE IS NO SEEDING CASE HERE ANY MORE, AND ITS ABSENCE IS THE POINT.
 * This used to open with `if (basis_q4 == 0) { basis_q4 = km_q4; return; }` --
 * one kilometre became the whole estimate, undamped. Every consumer of that
 * branch was a moment when the basis had just been zeroed: an ignition cycle
 * (basis_q4 did not reach the EEPROM, total_mm did) or a refuelling. Both put
 * the car at a filling station, so the kilometre that seeded the number was
 * the worst kilometre available -- forecourt manoeuvring, a cold-ish engine,
 * and minutes of idling whose microlitres all land in one segment because
 * seg_cur_ul grows while the car stands still and seg_cur_mm does not.
 * Measured, not assumed: 17_drive_property_z1 is 880 m of exactly that and
 * runs at 23.2 l/100 km, against 11-ish on the road. Range therefore halved
 * on leaving a filling station and crawled back over the next fifty
 * kilometres at one time constant of sixteen. config.h has the numbers.
 *
 * The basis is never zero now -- compute_init, compute_restore and
 * compute_reset_trip between them guarantee it -- so every kilometre goes
 * through the filter below and no single one can move the estimate by more
 * than a sixteenth. A kilometre that burned nothing at all, possible on a
 * long descent where the ECU cuts the injectors, is one such kilometre and
 * needs no special case either. */
static void range_basis_update(compute_t *c)
{
    uint16_t km_q4 = (uint16_t)(clamp_u16(div_const(c->seg_cur_ul, DIVC_1000),
                                          FUELNOW_CLAMP_D) << RANGE_BASIS_Q4);

    if (km_q4 > c->basis_q4) {
        c->basis_q4 = (uint16_t)(c->basis_q4 +
                      ((km_q4 - c->basis_q4) >> RANGE_BASIS_SHIFT));
    } else {
        c->basis_q4 = (uint16_t)(c->basis_q4 -
                      ((c->basis_q4 - km_q4) >> RANGE_BASIS_SHIFT));
    }
}

/* --- the tank, and the refuelling trigger -------------------------------- */

/* The settled level: first order over the at-rest samples, in 1/256 l so the
 * step is a shift and not a division. TANK_REST_SHIFT is the time constant in
 * samples, i.e. in seconds. Pulled out of tank_sample() so the settling
 * window and the armed path can share it without either drifting. */
static void tank_rest_filter(compute_t *c, uint16_t target_q8)
{
    if (target_q8 > c->tank_rest_q8) {
        c->tank_rest_q8 = (uint16_t)(c->tank_rest_q8 +
                          ((target_q8 - c->tank_rest_q8) >> TANK_REST_SHIFT));
    } else {
        c->tank_rest_q8 = (uint16_t)(c->tank_rest_q8 -
                          ((c->tank_rest_q8 - target_q8) >> TANK_REST_SHIFT));
    }
    c->tank_stable_l = (uint8_t)(c->tank_rest_q8 >> 8);
}

static void tank_sample(compute_t *c, const decode_state_t *st)
{
    uint32_t target_ml;
    uint16_t target_q8;

    /* Nothing has told us the level yet, so there is nothing to sample. A
     * zero here is not a reading, it is decode_init(), and the difference
     * cannot be recovered later: the first at-rest sample LATCHES the
     * baseline the refuelling rule compares against for the rest of the
     * trip, and persist.c writes it to the EEPROM. On a bench with no 0x320
     * on the bus that fabricated "0 litres, trustworthy" survives the power
     * cycle and then reads a normal tank as a refuelling. In the car 0x320 is
     * periodic and arrives long before the first sample, so this gate never
     * fires there -- which is exactly why nothing on the car would have
     * caught it. */
    if (!st->tank_valid) {
        return;
    }

    target_ml = mul_u32_u16(st->tank_l, 1000u);

    /* The displayed level is damped whether we are moving or not -- that is
     * what the damping is for. First order, one sample a second, so the time
     * constant is TANK_DAMP_SAMPLES seconds. */
    if (!c->tank_damped_valid) {
        c->tank_damped_ml = target_ml;
        c->tank_damped_valid = true;
    } else if (target_ml > c->tank_damped_ml) {
        c->tank_damped_ml += (target_ml - c->tank_damped_ml) >> TANK_DAMP_SHIFT;
    } else {
        c->tank_damped_ml -= (c->tank_damped_ml - target_ml) >> TANK_DAMP_SHIFT;
    }

    /* The baseline the refuelling rule watches is only fed while standing.
     * While driving the float sloshes over a 9-10 L spread on every corner,
     * so the reading is worthless; at rest one litre dominates completely --
     * 1584 of 1622 measured samples were the same litre.
     * docs/firmware/refuel-reset.md has the measurement.
     *
     * THAT MEASUREMENT WAS TAKEN ON A CAR THAT HAD BEEN STANDING, which is
     * not the same claim as "a car whose speed has just reached zero", and
     * the difference is the settling window below. */
    if (st->speed_mmh >= TANK_STATIONARY_MMH) {
        c->rest_s = 0;
        c->refuel_high = 0;
        c->have_moved = true;
        return;
    }

    target_q8 = (uint16_t)((uint16_t)st->tank_l << 8);

    if (!c->tank_stable_valid) {
        /* First at-rest reading ever, or the first after an empty EEPROM.
         * Initialise only -- resetting here would clear the average every
         * time the device is powered up. */
        c->tank_rest_q8 = target_q8;
        c->tank_stable_l = st->tank_l;
        c->tank_stable_valid = true;
        return;
    }

    /* THE FLOAT IS STILL MOVING FOR THE FIRST REFUEL_ARM_S OF ANY STOP, so
     * the rule is not armed yet. config.h has what that cost: the raw level
     * spans five litres on a fully stopped car in a log of repeated short
     * stops, and only the consecutive-sample counter stood between that and a
     * cleared trip.
     *
     * WHAT HAPPENS TO THE REFERENCE IN THAT WINDOW IS THE WHOLE DESIGN, and
     * the two cases want opposite things:
     *
     *   ARRIVED HERE (have_moved). The filter runs, so the reference takes up
     *   whatever the level reads at this spot -- including a tilt, which is
     *   what stops a car parked on a slope reading as a refuelling. The rule
     *   then arms against the level HERE, so only a rise that happens while
     *   we are parked can fire it. Absorbing a genuine fill this way needs
     *   somebody to stop, get out, open the cap and be pumping inside twenty
     *   seconds.
     *
     *   STARTED HERE (!have_moved). The filter is frozen and the EEPROM
     *   reference stands, because a refuelling with the ignition off leaves
     *   no arrival to observe and that stored figure is the only record of
     *   what the tank held beforehand. Chasing the level here would lose the
     *   ordinary way of refuelling altogether.
     *
     * ⚠ The price of the second case is in config.h and it is not a tuning
     * problem: parked on a slope and key-cycled is indistinguishable from
     * fuel added while parked, and this firmware resolves it in favour of
     * detecting the fill. */
    if (c->rest_s < (uint8_t)REFUEL_ARM_S) {
        c->rest_s++;
        if (c->have_moved) {
            tank_rest_filter(c, target_q8);
        }
        return;
    }

    /* Persistently higher than the settled level means somebody refuelled.
     *
     * THE BASELINE IS FROZEN WHILE THE COUNTER RUNS, and that is the whole
     * trick: if the filter below were allowed to chase the new level it would
     * raise tank_stable_l under the comparison and disqualify the very rise it
     * is in the middle of confirming -- a 4 l fill would be detected or not
     * depending on how fast the filter happened to move. Held still, the rule
     * is exactly what it says: REFUEL_CONFIRM_S consecutive at-rest samples
     * more than REFUEL_RISE_L above the settled level.
     *
     * The subtraction cannot underflow: the > guards it. */
    if (st->tank_l > c->tank_stable_l &&
        (uint8_t)(st->tank_l - c->tank_stable_l) > REFUEL_RISE_L) {
        if (++c->refuel_high >= (uint8_t)REFUEL_CONFIRM_S) {
            compute_reset_trip(c);
            c->refuels++;
            c->refuel_high = 0;
            /* Snap everything to the new level rather than letting the filters
             * crawl up to it. A refuelling is the one change in tank level
             * that is both large and instantaneous, and it is the one moment
             * the driver is certain to look at the gauge. Without this the
             * level and the range would both read minutes-old for minutes
             * after filling up. */
            c->tank_rest_q8 = target_q8;
            c->tank_stable_l = st->tank_l;
            c->tank_damped_ml = mul_u32_u16(st->tank_l, 1000u);
        }
        return;
    }
    c->refuel_high = 0;

    tank_rest_filter(c, target_q8);
}

/* --- lifecycle ---------------------------------------------------------- */

void compute_init(compute_t *c)
{
    memset(c, 0, sizeof *c);
    /* A device that has never driven a kilometre still has to divide by
     * something, and the conservative default is that something. Starting the
     * filter here rather than at zero is what removes the undamped seeding
     * case from range_basis_update() -- see the comment there. */
    c->basis_q4 = (uint16_t)(RANGE_DEFAULT_L100_D << RANGE_BASIS_Q4);

    /* Nothing is known about the start until the engine has been seen
     * stopped: a converter that wakes with the crank already turning must not
     * publish a crank time it started timing late. */
    c->health.start_phase = HEALTH_START_UNKNOWN;
    c->health.start_crank = HEALTH_UNKNOWN;
    c->health.start_dip   = HEALTH_UNKNOWN;
    c->health.start_clt   = HEALTH_UNKNOWN;
    misf_clear(&c->health);
    cyl_clear(&c->health);
    /* No pull read yet: the three figures are not known, not nought. */
    c->knock.pull_bits = HEALTH_UNKNOWN;
    c->knock.drv_bits  = HEALTH_UNKNOWN;
    c->knock.knocks    = HEALTH_UNKNOWN;
}

void compute_reset_trip(compute_t *c)
{
    c->total_ul = 0;
    c->total_mm = 0;
    c->seg_cur_ul = 0;
    c->seg_cur_mm = 0;
    /* THE BASIS DELIBERATELY SURVIVES THIS, and it used to be zeroed here.
     * The old reasoning was that the basis is a property of the trip that was
     * just discarded. It is not: the trip counter is a property of the
     * counter, the rolling basis is a property of how the car is being
     * driven, and filling the tank changes the first and nothing at all about
     * the second. The same car with the same driver on the same road burns
     * the same fuel a minute after a refuelling as it did a minute before.
     *
     * Zeroing it here is half of the fault described in range_basis_update():
     * it handed the next kilometre -- the one pulling off a forecourt -- the
     * whole estimate. The other half was the ignition cycle, and
     * compute_restore() closes that one. */
}

void compute_restore(compute_t *c, uint32_t total_ul, uint32_t total_mm,
                     uint8_t tank_stable_l, bool tank_stable_valid)
{
    c->total_ul = total_ul;
    c->total_mm = total_mm;
    c->tank_stable_l = tank_stable_l;
    c->tank_stable_valid = tank_stable_valid;
    /* Seed the filter from what came out of the EEPROM rather than from the
     * first sample after the restart. Seeding it from the sample would let a
     * single reading move the baseline by however much the tank had changed
     * while the ignition was off -- which is precisely the change the
     * refuelling rule exists to notice. */
    c->tank_rest_q8 = (uint16_t)((uint16_t)tank_stable_l << 8);

    /* AND THE RANGE FILTER GETS THE SAME TREATMENT, for the same reason and
     * one line lower. It did not, and that was the other half of the fault in
     * range_basis_update(): the record carries the totals but not basis_q4,
     * so every ignition cycle restored a large total_mm beside a basis of
     * zero, and the first kilometre after the key turn became the whole
     * estimate.
     *
     * THE SEED IS THE TRIP AVERAGE, WHICH COSTS NOTHING TO STORE BECAUSE IT
     * IS ALREADY STORED. total_ul over total_mm is this car's own consumption
     * over everything since the last fill-up -- a far better opening guess
     * than RANGE_DEFAULT_L100_D and a far better one than any single
     * kilometre. Adding basis_q4 to persist_record_t would be the obvious
     * alternative and it is not worth a byte of EEPROM: the record is packed
     * to twelve with a full CRC-16, a thirteenth byte drops the ring from 64
     * slots to 59, and the number it would store is one the ring can already
     * reconstruct.
     *
     * RANGE_MIN_MM and not AVG_MIN_MM: below five kilometres the ratio is a
     * handful of city blocks and the conservative default is the better
     * guess. compute_avg_l100_d() clamps to FUELNOW_CLAMP_D, so the shift
     * cannot overflow the uint16; it returns zero below AVG_MIN_MM, which
     * RANGE_MIN_MM already excludes, and the test costs one compare against
     * the alternative of dividing by it. */
    if (c->total_mm >= RANGE_MIN_MM) {
        uint16_t avg_d = compute_avg_l100_d(c);
        if (avg_d > 0u) {
            c->basis_q4 = (uint16_t)(avg_d << RANGE_BASIS_Q4);
        }
    }
}

/* --- the fuel counter --------------------------------------------------- */

void compute_on_fuel(compute_t *c, const decode_state_t *st, uint32_t now_ms)
{
    uint16_t delta_ul;
    uint32_t dt_ms;

    if (!st->fuel_counter_valid) {
        return;
    }

    c->last_data_ms = now_ms;
    c->have_data = true;

    /* Trap 2. The counter drops to zero when the ignition goes off, so the
     * next delta would be tens of thousands of microlitres out of nowhere.
     * The engine also has to be turning for a delta to mean anything. */
    if (st->fuel_counter == 0u || st->rpm_q4 == 0u) {
        if (c->have_prev) {
            c->restarts++;
        }
        c->prev_counter = st->fuel_counter;
        c->last_fuel_ms = now_ms;
        c->have_prev = true;
        /* Drop the window too, so the flow reads zero with the engine
         * stopped instead of freezing at whatever was burning when it was
         * switched off. tools/replay.py does the same. */
        flow_clear(c);
        return;
    }

    if (!c->have_prev) {
        c->prev_counter = st->fuel_counter;
        c->last_fuel_ms = now_ms;
        c->have_prev = true;
        return;
    }

    /* Fifteen bits, so the difference is taken modulo 32768. Bit 15 has
     * already been masked off in decode.c -- it is a wrap flag, not data. */
    delta_ul = (uint16_t)((st->fuel_counter - c->prev_counter) % COUNTER_MODULO);
    c->prev_counter = st->fuel_counter;

    dt_ms = elapsed(now_ms, c->last_fuel_ms);
    c->last_fuel_ms = now_ms;

    c->total_ul += delta_ul;
    c->seg_cur_ul += delta_ul;

    if (dt_ms > 0u && dt_ms <= (uint32_t)FLOW_WINDOW_MS) {
        flow_push(c, delta_ul, (uint16_t)dt_ms);
    } else if (dt_ms > (uint32_t)FLOW_WINDOW_MS) {
        /* A gap longer than the whole window. Whatever the buckets held
         * describes a different situation entirely -- and the bus is declared
         * dead at half this, so the display is already showing zeros. The
         * bound is also what keeps a bucket inside its uint16 fields. */
        flow_clear(c);
    }
}

/* --- distance and the periodic sampling --------------------------------- */

void compute_tick(compute_t *c, const decode_state_t *st, uint32_t now_ms)
{
    uint32_t dt_ms;

    if (!c->have_tick) {
        c->have_tick = true;
        c->last_tick_ms = now_ms;
        c->last_tank_ms = now_ms;
        return;
    }

    /* DIST_TICK_MS AND NOT EVERY CALL, and config.h argues that at length: on
     * the real part a pass is 113 us, so integrating on every one of them
     * means a delta of one millisecond, and a millisecond of distance
     * truncated to whole millimetres loses several per cent of the trip --
     * everything, below 3.6 km/h. Time that has not been integrated yet stays
     * in last_tick_ms, so nothing is lost by waiting for the step. */
    dt_ms = elapsed(now_ms, c->last_tick_ms);
    if (dt_ms >= (uint32_t)DIST_TICK_MS) {
        c->last_tick_ms = now_ms;

        /* v [0.001 km/h] * t [ms] / 3600 = s [mm]. A gap longer than a second
         * means we were not watching, and guessing across it would invent
         * distance the car may never have covered.
         *
         * DIST_MIN_MMH and not > 0: a standing car sends 0.005 km/h, not
         * zero, and with the remainder carried below that would creep 83 mm
         * per minute of idling. config.h has the measurement. */
        if (st->speed_valid && st->speed_mmh > (uint32_t)DIST_MIN_MMH &&
            dt_ms <= 1000u) {
            /* The remainder of the division is carried into the next step
             * rather than discarded, which is what makes the integration
             * exact instead of biased low by up to one millimetre per step.
             * It is under 3600 by construction -- under one millimetre of
             * distance -- so one left behind by the gap above is meaningless
             * and is deliberately not cleared.
             *
             * dt_ms is gated to 1000 by the condition above, so it fits the
             * uint16 mul_u32_u16 takes -- which is why that gate is
             * load-bearing for more than just the distance it guards. */
            uint32_t num = mul_u32_u16(st->speed_mmh, (uint16_t)dt_ms)
                         + c->dist_rem;
            uint32_t mm = div_const(num, DIVC_3600);

            c->dist_rem = (uint16_t)(num - mul_u32_u16(mm, 3600u));
            c->total_mm += mm;
            c->seg_cur_mm += mm;

            while (c->seg_cur_mm >= RANGE_SEGMENT_MM) {
                range_basis_update(c);
                c->seg_cur_ul = 0;
                c->seg_cur_mm -= RANGE_SEGMENT_MM;
            }
        }
    }

    if (elapsed(now_ms, c->last_tank_ms) >= TANK_SAMPLE_MS) {
        c->last_tank_ms = now_ms;
        tank_sample(c, st);
    }

    /* The last line of defence, and it is checked here rather than where the
     * accumulators grow so that there is exactly one of it. Nothing else ever
     * clears them but a detected refuelling, and total_mm wraps at 4,295 km --
     * config.h argues the caps and why this resets rather than saturates.
     * Two 32-bit compares a hundred times a second; it costs nothing and it
     * is the only thing standing between a failed tank sender and a trip
     * meter that silently starts counting again from zero. */
    if (c->total_mm >= TRIP_MAX_MM || c->total_ul >= TRIP_MAX_UL) {
        compute_reset_trip(c);
    }
}

bool compute_data_live(const compute_t *c, uint32_t now_ms)
{
    return c->have_data && elapsed(now_ms, c->last_data_ms) <= DATA_TIMEOUT_MS;
}

/* --- derived quantities -------------------------------------------------- */

uint16_t compute_flow_lh_c(const compute_t *c)
{
    /* l/h = ul/s * 3.6 / 1000, so in 0.01 l/h it is ul/s * 0.36. */
    return clamp_u16(div_const_round(mul_u32_u16(c->flow_ul_s, 36u), 50u,
                                     DIVC_100), 0xFFFFu);
}

uint16_t compute_fuel_now_d(const compute_t *c, const decode_state_t *st)
{
    /* Dual unit, a single threshold and no hysteresis: the jump when it
     * switches is the visual cue that it switched. Without a trustworthy
     * speed, l/100 km is meaningless, so l/h is sent. */
    if (!st->speed_valid || st->speed_mmh < FUELNOW_LH_BELOW_MMH) {
        /* l/h at 0.1 = ul/s * 3.6 / 100 */
        return clamp_u16(div_const_round(mul_u32_u16(c->flow_ul_s, 36u), 500u,
                                         DIVC_1000), FUELNOW_CLAMP_D);
    }
    /* l/100 km at 0.1 = ul/s * 3600 / v[0.001 km/h] */
    return clamp_u16(div_round(mul_u32_u16(c->flow_ul_s, 3600u), st->speed_mmh),
                     FUELNOW_CLAMP_D);
}

uint16_t compute_avg_l100_d(const compute_t *c)
{
    /* Trap 4. Right after starting, distance is nearly zero and the ratio
     * runs away -- on 06_trip_reset it gave 21,395 l/100 km before the car
     * had moved at all. */
    if (c->total_mm < AVG_MIN_MM) {
        return 0;
    }
    /* One microlitre per metre is exactly 0.1 l/100 km, which is the unit the
     * frame wants, so the whole conversion is one division. */
    return clamp_u16(div_round(c->total_ul, div_const(c->total_mm, DIVC_1000)),
                     FUELNOW_CLAMP_D);
}

uint16_t compute_tank_d(const compute_t *c)
{
    return clamp_u16(div_const_round(c->tank_damped_ml, 50u, DIVC_100), 0xFFFFu);
}

uint16_t compute_range_km(const compute_t *c)
{
    /* THERE IS NO DISTANCE GATE HERE ANY MORE. It used to read
     * `if (total_mm >= RANGE_MIN_MM && basis_q4 > 0)`, falling back to the
     * default otherwise, and both halves have gone for the same reason: the
     * basis now always holds a usable number. It starts at the default in
     * compute_init(), is seeded from the persisted trip average in
     * compute_restore(), survives compute_reset_trip(), and moves by at most
     * a sixteenth per kilometre after that. The gate also produced a step --
     * Range jumped the instant the trip crossed five kilometres, from the
     * default to whatever the first few kilometres had built -- which is the
     * jumping this whole filter exists to avoid.
     *
     * The floor below is not the old gate in disguise and it must stay. With
     * RANGE_BASIS_SHIFT = 4 a difference under sixteen shifts to zero, so a
     * basis below 1.0 l/100 km cannot walk down any further but can sit at
     * 15/16 of a tenth, which truncates to zero tenths. Reachable only on a
     * kilometre that burned nothing -- and reachable is the whole test:
     * test_props.c fuzzes every getter precisely because a division by a
     * reachable zero here is SIGFPE, not a wrong number. */
    uint32_t basis_d = (uint32_t)(c->basis_q4 >> RANGE_BASIS_Q4);

    if (basis_d == 0u) {
        basis_d = RANGE_DEFAULT_L100_D;
    }

    /* THE DAMPED LEVEL, NOT THE INSTANTANEOUS ONE. Reading
     * st->tank_l, which is the raw float position and slosh and all: on
     * 07_accel the raw value swings over 10 L during a pull-away, which is
     * 111 km of range appearing and disappearing several times a second while
     * the level shown right next to it sat still. The damping that
     * compute_tank_d already had is worth exactly as much here, and the two
     * gauges have no business disagreeing about how much fuel is in the tank.
     *
     * The settled level would be steadier still, but it only updates at rest,
     * so it would leave the range frozen for a whole motorway drive. The
     * damped value tracks consumption; that is the point of it.
     *
     * km = litres / (l/100 km) * 100, and basis is in tenths. Litres here are
     * millilitres, so the 1000 of the old line is gone. */
    return clamp_u16(c->tank_damped_ml / basis_d, 0xFFFFu);
}

uint32_t compute_trip_ml(const compute_t *c)
{
    return div_const(c->total_ul, DIVC_1000);
}

uint32_t compute_trip_m(const compute_t *c)
{
    return div_const(c->total_mm, DIVC_1000);
}

bool compute_torque_hard_zero(const decode_state_t *st)
{
    /* Cranking is not running, and b7 is not torque while the starter turns
     * the engine -- see TORQUE_MIN_RPM. This also covers the engine being off,
     * where rpm is zero. A standing car is a hard zero whatever the pedal does
     * (config.h, the gate): in neutral the crank drives nothing. */
    return decode_rpm(st) < TORQUE_MIN_RPM || st->speed_mmh <= STANDSTILL_MMH;
}

static uint32_t mag_s32(int32_t v)
{
    return (v < 0) ? (uint32_t)(-v) : (uint32_t)v;
}

static int32_t signed_as(int32_t sign_of, uint32_t mag)
{
    return (sign_of < 0) ? -(int32_t)mag : (int32_t)mag;
}

int32_t compute_torque_target_cnm(const decode_state_t *st, bool pedal_at_rest)
{
    /* Drag torque -- friction, pumping, alternator -- is not constant; it
     * rises with engine speed and is modelled linearly. The four calibration
     * points come out of the warm free-revving holds, see config.h. */
    uint32_t rpm = decode_rpm(st);
    uint32_t drag_cnm, mag, w;
    int32_t net;

    if (compute_torque_hard_zero(st)) {
        return 0;
    }

    /* A shift of 16 is byte moves and no loop at all, which is why the
     * slope is scaled by 2**16 rather than by 10,000 -- but only when the
     * product sits in a variable first: shifted straight off the call's
     * return, XC8 v4.00 emits a sixteen-step rotate loop (the listing, until
     * 2/12/2026). rpm is under 16384, so the product cannot leave 32 bits. */
    drag_cnm = mul_u32_u16(rpm, (uint16_t)DRAG_TORQUE_SLOPE_Q16);
    drag_cnm = (uint32_t)DRAG_TORQUE_BASE_CNM + (drag_cnm >> 16);
    net = (int32_t)st->torque_ind_cnm - (int32_t)drag_cnm;

    /* The owner's own gain, zero unless somebody set it -- config.h argues
     * why it exists. On the magnitude, so engine braking scales with it. */
    mag = compute_trim_apply(mag_s32(net), TORQUE_TRIM_Q8);

    if (!pedal_at_rest) {
        return signed_as(net, mag);
    }
    /* The pedal at rest: engine braking only, faded out towards idle, where
     * the governor lifts b7 above the drag line with nobody asking. */
    if (net >= 0 || rpm <= TORQUE_IDLE_LO_RPM) {
        return 0;
    }
    if (rpm >= TORQUE_IDLE_LO_RPM + TORQUE_IDLE_FADE_RPM) {
        return -(int32_t)mag;
    }
    w = (uint32_t)((uint16_t)(rpm - TORQUE_IDLE_LO_RPM) * (uint16_t)TORQUE_IDLE_FADE_Q8) >> 8;
    return -(int32_t)(mul_u32_u16(mag, (uint16_t)w) >> 8);
}

uint16_t compute_pedal_raw_cp(uint8_t b5)
{
    if (b5 <= PEDAL_RAW_REST) {
        return 0u;
    }
    if (b5 >= PEDAL_RAW_FULL) {
        return (uint16_t)PEDAL_FULL_CP;
    }
    return (uint16_t)(mul_u32_u16((uint32_t)(b5 - PEDAL_RAW_REST),
                                  (uint16_t)PEDAL_SCALE_Q8) >> 8);
}

/* The pedal shown: slowly through the band 0..PEDAL_BAND_CP, fast above it,
 * one regime per frame (config.h, the pedal). dt is at most
 * TORQUE_DT_MAX_MS, so every step fits a uint16. */
static void pedal_step(torque_t *t, uint16_t x, uint16_t dt)
{
    uint16_t y = t->pedal_cp;
    uint16_t lim, step;

    if (x > y) {
        if (y < (uint16_t)PEDAL_BAND_CP) {
            lim = (x < (uint16_t)PEDAL_BAND_CP) ? x : (uint16_t)PEDAL_BAND_CP;
            step = (uint16_t)(dt * PEDAL_SLOW_CP_PER_MS);
        } else {
            lim = x;
            step = (uint16_t)(dt * PEDAL_FAST_CP_PER_MS);
        }
        y = (lim - y > step) ? (uint16_t)(y + step) : lim;
    } else if (x < y) {
        if (y > (uint16_t)PEDAL_BAND_CP) {
            lim = (x > (uint16_t)PEDAL_BAND_CP) ? x : (uint16_t)PEDAL_BAND_CP;
            step = (uint16_t)(dt * PEDAL_FAST_CP_PER_MS);
        } else {
            lim = x;
            step = (uint16_t)(dt * PEDAL_SLOW_CP_PER_MS);
        }
        y = (y - lim > step) ? (uint16_t)(y - step) : lim;
    }
    t->pedal_cp = y;
}

/* One 0x280: the pedal, the filter, and every TORQUE_PUBLISH_MS what 0x601
 * shows. No loop and no division but the two constant ones. */
static void torque_step(torque_t *t, const decode_state_t *st, uint32_t now_ms)
{
    uint32_t dt = 0u;
    uint32_t d_mag, step, p_d;
    int32_t d;
    bool at_rest, hard;

    if (t->have_prev) {
        dt = elapsed(now_ms, t->prev_ms);
        if (dt > TORQUE_DT_MAX_MS) {
            dt = TORQUE_DT_MAX_MS;
        }
    }
    t->prev_ms = now_ms;
    t->have_prev = true;

    pedal_step(t, compute_pedal_raw_cp(st->throttle), (uint16_t)dt);

    /* The pedal at rest counts once it has stayed there PEDAL_REST_MS. */
    if (st->throttle > THROTTLE_REST) {
        t->resting = false;
    } else if (!t->resting) {
        t->resting = true;
        t->rest_ms = now_ms;
    }
    at_rest = t->resting && elapsed(now_ms, t->rest_ms) >= PEDAL_REST_MS;

    hard = compute_torque_hard_zero(st);
    if (hard) {
        t->y_cnm = 0;
    } else {
        d = compute_torque_target_cnm(st, at_rest) - t->y_cnm;
        d_mag = mag_s32(d);
        /* |d| is under 2**16 (b7 at most 27,030 cNm, the drag under 6,000)
         * and the factor under 2**16 (config.h checks it), so the product
         * fits 32 bits. The step is rounded UP: truncated, it would stall
         * wherever |d| * factor < 2**16, up to 0.4 Nm short of a held
         * target, and the display would read one under it for good. The
         * factor is below 2**16, so the rounded step never passes d. */
        step = (mul_u32_u16(d_mag, (uint16_t)((uint16_t)dt *
                   (uint16_t)((d > 0) ? TORQUE_ALPHA_UP_Q16 : TORQUE_ALPHA_DOWN_Q16)))
                + 0xFFFFu) >> 16;
        t->y_cnm += signed_as(d, step);
    }

    /* Publish on a TORQUE_PUBLISH_MS grid; a gap longer than two periods
     * starts the grid again rather than catching up. */
    if (t->have_pub && elapsed(now_ms, t->pub_ms) < TORQUE_PUBLISH_MS) {
        return;
    }
    if (t->have_pub && elapsed(now_ms, t->pub_ms) < 2u * TORQUE_PUBLISH_MS) {
        t->pub_ms += TORQUE_PUBLISH_MS;
    } else {
        t->pub_ms = now_ms;
    }
    t->have_pub = true;

    if (hard) {
        t->shown_nm = 0;
        t->shown_cnm = 0;
        t->shown_kw = 0;
        t->shown_d = 0;
        return;
    }
    if (mag_s32(t->y_cnm - t->shown_cnm) >= TORQUE_HYST_CNM) {
        uint32_t nm = div_const_round(mag_s32(t->y_cnm), 50u, DIVC_100);
        t->shown_nm = (int16_t)signed_as(t->y_cnm, nm);
        t->shown_cnm = signed_as(t->y_cnm, mul_u32_u16(nm, 100u));
    }
    /* power_d [0.1 kW] = torque_cnm * rpm / 95500; |y| * rpm < 2**30 as
     * divconst.py requires (the trim's ceiling included). */
    p_d = div_const_round(mul_u32_u16(mag_s32(t->y_cnm), (uint16_t)decode_rpm(st)),
                          POWER_DIVISOR / 2u, DIVC_95500);
    if (mag_s32(signed_as(t->y_cnm, p_d) - (int32_t)t->shown_d) >= POWER_HYST_D) {
        uint32_t kw = div_const_round(p_d, 5u, DIVC_10);
        t->shown_kw = (int16_t)signed_as(t->y_cnm, kw);
        t->shown_d = (int16_t)signed_as(t->y_cnm, mul_u32_u16(kw, 10u));
    }
}

int16_t compute_torque_nm(const compute_t *c)
{
    return c->tq.shown_nm;
}

int16_t compute_power_kw(const compute_t *c)
{
    return c->tq.shown_kw;
}

uint8_t compute_pedal_pct(const compute_t *c)
{
    return (uint8_t)div_const_round(c->tq.pedal_cp, 50u, DIVC_100);
}

uint32_t compute_trim_apply(uint32_t value, int16_t trim_q8)
{
    uint32_t delta;

    /* The default is one comparison and a return, so a build nobody has
     * trimmed pays essentially nothing for the feature existing. */
    if (trim_q8 == 0) {
        return value;
    }

    if (trim_q8 > 0) {
        /* value is a net torque in 0.01 Nm, so at the full scale b7 can reach
         * it is under 26,100; times a trim under 256 it cannot leave 32 bits. */
        return value + (mul_u32_u16(value, (uint16_t)trim_q8) >> 8);
    }

    delta = mul_u32_u16(value, (uint16_t)(-trim_q8)) >> 8;
    return (delta >= value) ? 0u : value - delta;
}

/* --- engine health, 0x604 ----------------------------------------------- */

static uint8_t sat_u8(uint32_t v)
{
    return (v > HEALTH_SAT) ? (uint8_t)HEALTH_SAT : (uint8_t)v;
}

/* --- each cylinder's share, 0x605 --------------------------------------- *
 *
 * CylTrack in tools/idledips.py, line for line; config.h, 0x605, has the
 * reasoning and every constant. Four pieces: the phase-locked stroke count
 * on every 0x280 (cyl_track), the camshaft's mark that names the slots
 * (cyl_mark_add, cyl_mark_round), the running per-slot sums (cyl_commit,
 * cyl_fold), and at each figure the four sums made into four deviations
 * (cyl_finish, in the 0x605 slot). */

/* The lock, the name and everything summed under them, forgotten: at every
 * gap, every lost count and outside CYL_LOCK_MIN_Q4..CYL_LOCK_MAX_Q4. The
 * last figure sent is not touched -- it is what the display holds -- and
 * neither is one waiting for the 0x605 slot: it was summed under a name. */
static void cyl_drop(health_t *h)
{
    h->cyl_lock = 0u;
    h->cyl_quiet = 0u;
    h->cyl_span_open = false;
    h->cyl_name = CYL_NO_NAME;
    memset(&h->cyl_mark, 0, sizeof h->cyl_mark);
    memset(&h->cyl_acc, 0, sizeof h->cyl_acc);
}

/* Nothing known: at power-up and at every new start. */
static void cyl_clear(health_t *h)
{
    cyl_drop(h);
    h->cyl_have_prev = false;
    h->cyl_dev[0] = HEALTH_UNKNOWN;
    h->cyl_dev[1] = HEALTH_UNKNOWN;
    h->cyl_dev[2] = HEALTH_UNKNOWN;
    h->cyl_dev[3] = HEALTH_UNKNOWN;
    h->cyl_weak = HEALTH_UNKNOWN;
    h->cyl_blocks = 0u;
    h->cyl_pending = false;
}

/* A signed value times one of the small constants, through fastmul.h: the
 * magnitudes are multiplied and the sign put back. Once per block, so the
 * branch costs nothing that matters. */
static int32_t cyl_mul(int32_t v, uint16_t k)
{
    return (v < 0) ? -(int32_t)mul_u32_u16((uint32_t)(-v), k)
                   : (int32_t)mul_u32_u16((uint32_t)v, k);
}

/* One cylinder's byte: invert() in aqyecu's tools/cylscan.py over the four values in
 * firing order, starting at index k, in half per cents of a stroke, offset
 * to CYL_RAW_MEAN and saturated to 0-254. */
static uint8_t cyl_out(const int32_t *f, uint8_t k)
{
    int32_t t = cyl_mul(f[k], CYL_K0) - cyl_mul(f[(k + 1u) & 3u], CYL_K1)
              + cyl_mul(f[(k + 2u) & 3u], CYL_K2) - cyl_mul(f[(k + 3u) & 3u], CYL_K3)
              + (CYL_RAW_MEAN << 20) + (1L << 19);
    uint32_t raw;

    if (t < 0) {
        return 0u;
    }
    raw = (uint32_t)t >> 20;
    return (raw > HEALTH_SAT) ? (uint8_t)HEALTH_SAT : (uint8_t)raw;
}

/* A value clamped to +-CYL_D_MAX, so that the four products of cyl_out()
 * cannot leave 32 bits whatever the sums hold. Nothing at an idle comes near
 * it: that is tens of rpm of step in every stroke of the block. */
#define CYL_D_MAX   380000L
static int32_t cyl_clampd(int32_t v)
{
    return (v > CYL_D_MAX) ? CYL_D_MAX : ((v < -CYL_D_MAX) ? -CYL_D_MAX : v);
}

/* A figure: four sums, on the scale of 512 strokes, into four deviations.
 * The offset every step carries is the same in the four and leaves with the
 * mean. */
static void cyl_finish(health_t *h)
{
    int32_t p[5];
    int32_t d[4];
    int32_t f[4];
    int32_t tot, w;
    uint8_t s2, o, weak;

    /* The sums as they were handed over, doubled up to the scale of
     * CYL_ACC_SUBS sub-blocks: 1, 2 or 4 of them are 3, 2 or 1 doublings. */
    for (o = 0u; o < 5u; o++) {
        uint32_t v = h->cyl_done[o];
        if (h->cyl_done_n < 8u) { v += v; }
        if (h->cyl_done_n < 4u) { v += v; }
        if (h->cyl_done_n < 2u) { v += v; }
        p[o] = (int32_t)v;
    }

    /* The late slot is cylinder 4's; 2's is the one after it (2, 1, 3, 4). */
    s2 = (uint8_t)((h->cyl_done_late + 1u) & 3u);

    /* Four times each slot's deviation from the four's mean, and the wheel's
     * alternation in the same units: cylinders 2 and 3 (offsets 0 and 2 from
     * cylinder 2's slot) read high by it, 1 and 4 low. */
    tot = p[0] + p[1] + p[2] + p[3];
    w = (int32_t)(mul_u32_u16((uint32_t)p[4] >> 8, CYL_WHEEL_Q16) >> 8);
    for (o = 0u; o < 4u; o++) {
        int32_t q = p[(s2 + o) & 3u];
        q = q + q + q + q - tot;
        d[o] = cyl_clampd((o & 1u) ? q + w : q - w);
    }

    /* Firing order 1-3-4-2 from offset 1: cylinder 1, 3, 4, 2. */
    f[0] = d[1];
    f[1] = d[2];
    f[2] = d[3];
    f[3] = d[0];
    h->cyl_dev[0] = cyl_out(f, 0u);     /* cylinder 1 */
    h->cyl_dev[2] = cyl_out(f, 1u);     /* cylinder 3 */
    h->cyl_dev[3] = cyl_out(f, 2u);     /* cylinder 4 */
    h->cyl_dev[1] = cyl_out(f, 3u);     /* cylinder 2 */

    weak = 0u;
    if (h->cyl_dev[1] < h->cyl_dev[weak]) { weak = 1u; }
    if (h->cyl_dev[2] < h->cyl_dev[weak]) { weak = 2u; }
    if (h->cyl_dev[3] < h->cyl_dev[weak]) { weak = 3u; }
    h->cyl_weak = (uint8_t)(weak + 1u);

    /* 0x606: the weakest cylinder of a figure summed warm. */
    if (h->cyl_done_warm && h->hist_weak_n < 0xFFFFu) {
        h->hist_weak_sum += h->cyl_dev[weak];
        h->hist_weak_n++;
        if (h->hist_weak_count[weak] < 0xFFFFu) {
            h->hist_weak_count[weak]++;
        }
    }

    if (h->cyl_blocks < HEALTH_SAT) {
        h->cyl_blocks++;
    }
}

/* A round of the mark is full: the decision (config.h, 0x605: a floor and
 * a slope). Written out per slot, so that tools/cycles.py has no loop to
 * bound here. */
static void cyl_mark_round(health_t *h)
{
    uint16_t t0 = h->cyl_mark.total[0];
    uint16_t t1 = h->cyl_mark.total[1];
    uint16_t t2 = h->cyl_mark.total[2];
    uint16_t t3 = h->cyl_mark.total[3];
    uint16_t best, need;
    uint8_t top, over;

    h->cyl_mark.rounds++;
    h->cyl_mark.need += CYL_MARK_SLOPE_MS;
    h->cyl_mark.cnt[0] = 0u;
    h->cyl_mark.cnt[1] = 0u;
    h->cyl_mark.cnt[2] = 0u;
    h->cyl_mark.cnt[3] = 0u;
    h->cyl_mark.full = 0u;

    /* The longest total; the lowest index wins a tie. */
    top = 0u;
    best = t0;
    if (t1 > best) { top = 1u; best = t1; }
    if (t2 > best) { top = 2u; best = t2; }
    if (t3 > best) { top = 3u; best = t3; }
    need = (h->cyl_mark.need < CYL_MARK_FLOOR_MS) ? CYL_MARK_FLOOR_MS
                                                  : h->cyl_mark.need;

    /* "The longest leads the next by `need`" is "only the longest is over
     * the longest less `need`": four comparisons and no second place. */
    over = 0u;
    if (best >= need) {
        best = (uint16_t)(best - need);
        if (t0 > best) { over++; }
        if (t1 > best) { over++; }
        if (t2 > best) { over++; }
        if (t3 > best) { over++; }
    }
    if (over == 1u) {
        if (h->cyl_name != CYL_NO_NAME && h->cyl_name != top) {
            /* The count slipped: nothing summed under the old name holds. */
            h->cyl_name = CYL_NO_NAME;
            memset(&h->cyl_acc, 0, sizeof h->cyl_acc);
        } else {
            h->cyl_name = top;
        }
    } else if (h->cyl_mark.rounds < CYL_MARK_LIMIT) {
        return;
    }
    memset(&h->cyl_mark, 0, sizeof h->cyl_mark);
}

/* One span of the mark into its slot: the first CYL_MARK_ROUND of a round
 * count, so that the four totals are always of as many spans. */
static void cyl_mark_add(health_t *h, uint8_t slot, uint16_t span_ms)
{
    if (h->cyl_mark.cnt[slot] >= CYL_MARK_ROUND) {
        return;
    }
    h->cyl_mark.total[slot] += span_ms;
    h->cyl_mark.cnt[slot]++;
    if (h->cyl_mark.cnt[slot] < CYL_MARK_ROUND) {
        return;
    }
    h->cyl_mark.full++;
    if (h->cyl_mark.full >= 4u) {
        cyl_mark_round(h);
    }
}

/* CYL_SUB_STROKES are in: into the running mean -- a plain sum up to
 * CYL_ACC_SUBS of them, then each new one against an eighth let go -- and,
 * with a name held and 1, 2, 4 or 8 sub-blocks in the sum, a figure. Handed
 * over, not finished here: cyl_finish() is milliseconds and this runs on a
 * received frame. compute_cyl_update() does it in the 0x605 slot.
 *
 * A loop of five, once in CYL_SUB_STROKES strokes: written out it was a
 * kilobyte of 32-bit arithmetic through a pointer, and the part is full. */
static void cyl_fold(health_t *h)
{
    bool fade = h->cyl_acc.n >= CYL_ACC_SUBS;
    uint8_t o;

    if (!fade) {
        h->cyl_acc.n++;
    }
    for (o = 0u; o < 5u; o++) {
        uint32_t a = h->cyl_acc.acc[o];
        if (fade) {
            a -= a >> 3;
        }
        a += h->cyl_acc.sub[o];
        h->cyl_acc.sub[o] = 0u;
        h->cyl_acc.acc[o] = a;
        h->cyl_done[o] = a;         /* read only once cyl_pending says so */
    }
    h->cyl_acc.sub_n = 0u;

    /* 1, 2, 4 or 8: a power of two has no bit in common with itself less 1. */
    if (h->cyl_name == CYL_NO_NAME ||
        (h->cyl_acc.n & (uint8_t)(h->cyl_acc.n - 1u)) != 0u) {
        return;
    }
    h->cyl_done_n = h->cyl_acc.n;
    h->cyl_done_late = h->cyl_name;
    h->cyl_done_warm = h->cyl_warm;
    h->cyl_pending = true;
}

/* One stroke's step -- clamped to +-CYL_STEP_CLAMP_Q4 and offset by it, so
 * unsigned -- into its slot. */
static void cyl_commit(health_t *h, uint8_t slot, uint16_t step)
{
    h->cyl_acc.sub[slot & 3u] += step;
    h->cyl_acc.sub[4] += h->cyl_r_cur;
    h->cyl_acc.sub_n++;
    if (h->cyl_acc.sub_n >= CYL_SUB_STROKES) {
        cyl_fold(h);
    }
}

/* cyl_track() writes the stroke count out for exactly this bound. */
#if CYL_MAX_SKIP != 3u
#error "cyl_track() unrolls the stroke count for CYL_MAX_SKIP == 3; rewrite it."
#endif

/* Start counting strokes at this change of the field. */
static void cyl_anchor(health_t *h, uint16_t rpm_q4)
{
    h->cyl_lock = 1u;
    h->cyl_ph = CYL_HALF_PH;
    h->cyl_r_cur = rpm_q4;
    h->cyl_slot = 0u;
}

/* THE CYLINDERS. CylTrack.frame() in tools/idledips.py, line for line, on
 * EVERY 0x280 frame -- the car standing or not. config.h, 0x605, has the
 * reasoning; what is here is the order: the open span of the mark, the
 * stroke count (track() in aqyecu's tools/cylscan.py, causal), the step of
 * an idling stroke into its slot. */
static void cyl_track(health_t *h, const decode_state_t *st, uint32_t now_ms)
{
    uint16_t rpm_q4 = st->rpm_q4;
    uint32_t dt = h->cyl_have_prev ? elapsed(now_ms, h->cyl_prev_ms) : 0u;
    bool changed = h->cyl_have_prev && rpm_q4 != h->cyl_prev_rpm;
    uint8_t m;
    uint32_t e;

    h->cyl_prev_ms = now_ms;
    h->cyl_prev_rpm = rpm_q4;
    h->cyl_have_prev = true;

    if (rpm_q4 < CYL_LOCK_MIN_Q4 || rpm_q4 > CYL_LOCK_MAX_Q4) {
        cyl_drop(h);
        return;
    }
    if (dt > CYL_MAX_DT_MS) {
        cyl_drop(h);
    }

    /* The mark: from the frame that opened a stroke to the second after it. */
    if (h->cyl_span_open) {
        h->cyl_span_frames++;
        if (h->cyl_span_frames >= 2u) {
            uint16_t span = (uint16_t)((uint16_t)now_ms - h->cyl_span_t0);
            h->cyl_span_open = false;
            if (span < CYL_MARK_LOST_MS) {
                cyl_mark_add(h, h->cyl_span_slot, span);
            }
        }
    }

    if (h->cyl_lock == 0u) {
        if (changed) {
            cyl_anchor(h, rpm_q4);
        }
        return;
    }

    /* Crank angle: rpm_q4 x ms is CYL_STROKE_PH a stroke. dt is at most
     * CYL_MAX_DT_MS here, so it fits the uint16 the multiply takes. */
    h->cyl_ph += mul_u32_u16(rpm_q4, (uint16_t)dt);
    if (!changed) {
        return;
    }

    /* How many strokes since the last change: the phase rounded. Written
     * out rather than looped, one comparison per stroke up to
     * CYL_MAX_SKIP + 1, so that tools/cycles.py has no loop to bound here. */
    m = 0u;
    if (h->cyl_ph >= CYL_STROKE_PH) { h->cyl_ph -= CYL_STROKE_PH; m++; }
    if (h->cyl_ph >= CYL_STROKE_PH) { h->cyl_ph -= CYL_STROKE_PH; m++; }
    if (h->cyl_ph >= CYL_STROKE_PH) { h->cyl_ph -= CYL_STROKE_PH; m++; }
    if (h->cyl_ph >= CYL_STROKE_PH) { m++; }
    if (m > CYL_MAX_SKIP) {
        cyl_drop(h);
        cyl_anchor(h, rpm_q4);
        return;
    }

    if (m == 0u) {
        h->cyl_r_cur = rpm_q4;          /* the same stroke, read again */
    } else {
        /* An idling stroke -- the pedal at rest, engine speed at an idle's,
         * the car standing or crawling -- gives its step once
         * CYL_QUIET_STROKES of them have passed in a row. */
        if (st->throttle <= THROTTLE_REST && rpm_q4 <= CYL_IDLE_MAX_Q4) {
            if (h->cyl_lock == 2u && h->cyl_quiet >= CYL_QUIET_STROKES) {
                uint16_t step;

                h->cyl_warm = st->oil_c100 != DECODE_TEMP_INVALID &&
                              st->oil_c100 >= (int16_t)HIST_WARM_OIL_C100;
                if (h->cyl_r_cur >= h->cyl_r_prev) {
                    step = (uint16_t)(h->cyl_r_cur - h->cyl_r_prev);
                    step = (uint16_t)(CYL_STEP_CLAMP_Q4 +
                        ((step > CYL_STEP_CLAMP_Q4) ? CYL_STEP_CLAMP_Q4 : step));
                } else {
                    step = (uint16_t)(h->cyl_r_prev - h->cyl_r_cur);
                    step = (uint16_t)(CYL_STEP_CLAMP_Q4 -
                        ((step > CYL_STEP_CLAMP_Q4) ? CYL_STEP_CLAMP_Q4 : step));
                }
                cyl_commit(h, h->cyl_slot, step);
                /* A held value hid these strokes: each reads the value
                 * before it, a step of zero, as cylscan's Run fills them.
                 * At most CYL_MAX_SKIP - 1 = 2 of them, written out. */
                if (m >= 2u) {
                    cyl_commit(h, (uint8_t)(h->cyl_slot + 1u), CYL_STEP_CLAMP_Q4);
                }
                if (m >= 3u) {
                    cyl_commit(h, (uint8_t)(h->cyl_slot + 2u), CYL_STEP_CLAMP_Q4);
                }
            }
            if (h->cyl_quiet < CYL_QUIET_STROKES) {
                h->cyl_quiet++;
            }
        } else {
            h->cyl_quiet = 0u;
        }
        h->cyl_r_prev = h->cyl_r_cur;
        h->cyl_r_cur = rpm_q4;
        h->cyl_slot = (uint8_t)((h->cyl_slot + m) & 3u);
        h->cyl_lock = 2u;
        h->cyl_span_open = rpm_q4 <= CYL_MARK_MAX_Q4;
        h->cyl_span_t0 = (uint16_t)now_ms;
        h->cyl_span_frames = 0u;
        h->cyl_span_slot = h->cyl_slot;
    }

    /* The phase error, taken in by 1/2**CYL_PLL_SHIFT. */
    if (h->cyl_ph >= CYL_HALF_PH) {
        e = h->cyl_ph - CYL_HALF_PH;
        h->cyl_ph = CYL_HALF_PH + e - (e >> CYL_PLL_SHIFT);
    } else {
        e = CYL_HALF_PH - h->cyl_ph;
        h->cyl_ph = CYL_HALF_PH - (e - (e >> CYL_PLL_SHIFT));
    }
}

/* The grade on the scale of 2**ROUGH_SHIFT steps: the half-length gear is
 * read doubled (config.h, IDLE_FIRST_STEPS). */
static uint32_t rough_scaled(const health_t *h)
{
    return (h->rough_n < (1u << ROUGH_SHIFT)) ? (h->rough_acc << 1)
                                               : h->rough_acc;
}

/* THE IDLE GRADE. roughness() in tools/idledips.py, line for line, and the
 * order of the lines matters as much as their content -- the host diff holds
 * the two to the same byte over every timestamped fixture. config.h, 0x604,
 * has the reasoning behind every constant; what is here is only the order. */
static void idle_grade(health_t *h, const decode_state_t *st, uint32_t now_ms)
{
    uint16_t rpm_q4 = st->rpm_q4;
    uint32_t baseline;
    bool     settled;

    /* The gate: standing, pedal released, engine turning -- STANDSTILL_MMH
     * as in the torque rule's hard zero, THROTTLE_REST as in its pedal at
     * rest. Leaving it
     * forgets the baseline and the settle clock, but NOT the grade: the grade
     * belongs to the start, and a drive between two idles is part of one. */
    if (st->speed_mmh > STANDSTILL_MMH || st->throttle > THROTTLE_REST ||
        rpm_q4 == 0u) {
        h->in_gate = false;
        h->have_prev_ms = false;
        h->have_prev_rpm = false;
        h->idling = false;
        h->misf_armed = true;
        return;
    }

    if (!h->in_gate) {
        h->in_gate = true;
        h->idle_since_ms = now_ms;
        h->base = (uint32_t)rpm_q4 << IDLE_BASE_SHIFT;
    }
    baseline = h->base >> IDLE_BASE_SHIFT;          /* a shift of 8: free */
    settled = elapsed(now_ms, h->idle_since_ms) >= (uint32_t)IDLE_SETTLE_MS;

    /* Settling means QUIET, not elapsed time: an excursion restarts it.
     * "baseline - rpm >= trip", written without a signed subtraction: all
     * unsigned, so it is byte arithmetic on this part rather than a signed
     * 32-bit compare. */
    if (!settled && baseline >= (uint32_t)rpm_q4 + IDLE_TRIP_RPM * 4u) {
        h->idle_since_ms = now_ms;
    }

    h->hist_warm = st->oil_c100 != DECODE_TEMP_INVALID &&
                   st->oil_c100 >= (int16_t)HIST_WARM_OIL_C100;
    if (settled) {
        if (h->have_prev_ms) {
            h->idle_ms += elapsed(now_ms, h->prev_ms);
            if (h->hist_warm) {
                h->hist_warm_ms += elapsed(now_ms, h->prev_ms);
            }
        }
        /* The window steps once per whole second of settled idle: once per
         * frame at most, and frames come every 40 ms at idle, so a step is
         * never owed for long. */
        if (h->idle_ms >= h->misf_next_ms) {
            h->misf_next_ms += 1000u;
            h->misf_idx = (h->misf_idx + 1u < MISF_WINDOW_S)
                        ? (uint8_t)(h->misf_idx + 1u) : 0u;
            if (h->misf_filled >= MISF_WINDOW_S - 1u) {
                h->misf_sum -= h->misf_bucket[h->misf_idx];
            } else {
                h->misf_filled++;
            }
            h->misf_bucket[h->misf_idx] = 0u;
            /* 0x606: one sample of IdleHealth per warm second, once the
             * grade has converged -- compute_idle_health()'s arithmetic on
             * the grade as it stands before this frame's step. */
            if (h->hist_warm && h->rough_n >= IDLE_FIRST_STEPS) {
                uint16_t idx = (uint16_t)(((uint16_t)sat_u8(rough_scaled(h) >> ROUGH_OUT_SHIFT)
                                           * 25u) >> 4);
                h->hist_health_sum += (idx > IDLE_INDEX_MAX) ? IDLE_INDEX_MAX : idx;
                if (h->hist_health_n < 0xFFFFu) {
                    h->hist_health_n++;
                }
            }
        }
        /* dips_cheap()'s latch: one count per excursion past the trip, re-armed
         * only once engine speed is back within MISF_REARM_RPM. */
        if (h->misf_armed && baseline >= (uint32_t)rpm_q4 + IDLE_TRIP_RPM * 4u) {
            h->misf_armed = false;
            if (h->misf_bucket[h->misf_idx] < 255u) {
                h->misf_bucket[h->misf_idx]++;
                h->misf_sum++;
            }
            if (h->misf_total < MISF_TOTAL_MAX) {
                h->misf_total++;
            }
            if (h->hist_warm && h->hist_misf < 0xFFFFu) {
                h->hist_misf++;
            }
        } else if (!h->misf_armed &&
                   baseline <= (uint32_t)rpm_q4 + MISF_REARM_RPM * 4u) {
            h->misf_armed = true;
        }
        /* One step per CHANGE of the field: a repeated value is the ECU
         * holding its last 180-degree window, not a firing event. */
        if (h->have_prev_rpm && rpm_q4 != h->prev_rpm_q4) {
            uint16_t diff = (rpm_q4 > h->prev_rpm_q4)
                          ? (uint16_t)(rpm_q4 - h->prev_rpm_q4)
                          : (uint16_t)(h->prev_rpm_q4 - rpm_q4);
            uint16_t step = (diff > ROUGH_DEADBAND_RPM * 4u)
                          ? (uint16_t)(diff - ROUGH_DEADBAND_RPM * 4u) : 0u;
            /* The gears (config.h, IDLE_FIRST_STEPS): a sum, the filter of
             * half the length, the grade's own -- shifts by constants. */
            if (h->rough_n < IDLE_FIRST_STEPS) {
                h->rough_acc += step;
            } else if (h->rough_n < (1u << ROUGH_SHIFT)) {
                h->rough_acc = h->rough_acc + step
                             - (h->rough_acc >> (ROUGH_SHIFT - 1u));
            } else {
                h->rough_acc = h->rough_acc + step - (h->rough_acc >> ROUGH_SHIFT);
            }
            if (h->rough_n < (1u << ROUGH_SHIFT)) {
                h->rough_n++;
                if (h->rough_n == (1u << ROUGH_SHIFT)) {
                    h->rough_acc <<= 1;
                }
            }
        }
    }
    h->prev_ms = now_ms;
    h->have_prev_ms = true;
    if (!h->have_prev_rpm || rpm_q4 != h->prev_rpm_q4) {
        h->prev_rpm_q4 = rpm_q4;
        h->have_prev_rpm = true;
    }
    h->idling = settled;

    /* The baseline steps on ARRIVAL, every frame, because it is a time
     * constant -- the opposite of the grade above, and deliberately so.
     * base + rpm - (base >> 8) never goes below zero, so the unsigned
     * wrap-around of the intermediate is exact. */
    h->base = h->base + rpm_q4 - baseline;
}

/* THE START. start_fields() in tools/idledips.py is the oracle. */
static void start_watch(health_t *h, const decode_state_t *st, uint32_t now_ms)
{
    uint16_t rpm = (uint16_t)(st->rpm_q4 >> 2);

    if (st->rpm_q4 == 0u) {
        if (h->start_phase == HEALTH_START_DIPWIN) {
            h->start_dip = sat_u8(h->fire_rpm);     /* stalled: all the way */
        }
        h->start_phase = HEALTH_START_STOPPED;
        return;
    }

    if (h->start_phase == HEALTH_START_UNKNOWN) {
        h->start_phase = HEALTH_START_RUNNING;      /* already turning */
        return;
    }

    if (h->start_phase == HEALTH_START_STOPPED) {
        /* A new start. Everything about the last one goes, including the
         * grade: an unconverged grade reads healthy, and this is where the
         * convergence clock has to start again from. */
        h->start_phase = HEALTH_START_CRANKING;
        h->start_seen = true;
        h->start_ms = now_ms;
        h->start_crank = HEALTH_UNKNOWN;
        h->start_dip = HEALTH_UNKNOWN;
        h->start_clt = HEALTH_UNKNOWN;
        h->rough_acc = 0u;
        h->rough_n = 0u;
        h->idle_ms = 0u;
        misf_clear(h);
        cyl_clear(h);
    }

    if (h->start_phase == HEALTH_START_CRANKING) {
        if (rpm >= START_FIRED_RPM) {
            h->start_crank = sat_u8(elapsed(now_ms, h->start_ms) >>
                                    START_CRANK_SHIFT);
            /* C + 50, from hundredths: raw * 0.75 - 48 + 50 is never
             * negative, and this runs once per start. */
            h->start_clt = (st->clt_c100 == DECODE_TEMP_INVALID)
                ? (uint8_t)HEALTH_UNKNOWN
                : (uint8_t)div_const((uint32_t)((int32_t)st->clt_c100 + 5000),
                                     DIVC_100);
            h->start_phase = HEALTH_START_DIPWIN;
            h->start_ms = now_ms;
            h->fire_rpm = rpm;
            h->low_rpm = rpm;
        }
        return;
    }

    if (h->start_phase == HEALTH_START_DIPWIN) {
        if (elapsed(now_ms, h->start_ms) >= (uint32_t)START_DIP_MS) {
            h->start_dip = sat_u8((uint32_t)(h->fire_rpm - h->low_rpm));
            h->start_phase = HEALTH_START_RUNNING;
        } else if (rpm < h->low_rpm) {
            h->low_rpm = rpm;
        }
    }
}

/* --- the knock control's retard through a pull ---------------------------
 *
 * config.h, "the knock control's retard", has the rule and every constant;
 * KnockTrack in tools/idledips.py is its oracle, line for line.
 *
 * THE STATE IS WORKED ON IN A COPY, AND THAT IS ABOUT PROGRAM SPACE. XC8
 * reaches a field through a pointer by loading FSR for every access, and
 * this function touches its nine bytes some forty times: written like the
 * trackers above, straight through k, it took 1,002 bytes of the 838 the
 * part had left (a prototype on version 2.1, 18/12/2026); on a copy at a
 * fixed address, 636 with both copies paid for. kw holds nothing between
 * two calls -- the state is compute_t's, as all of the core's is.
 * docs/firmware/optimisation.md, "State through a pointer". */
static knock_t kw;

static void knock_frame(uint8_t throttle, uint8_t d)
{
    uint8_t m, s;

    if (throttle < KNOCK_PULL_THROTTLE) {
        kw.held = 0u;
        kw.n_hist = 0u;
        kw.count = 0u;
        kw.held_bits = 0u;
        return;
    }
    if (kw.held < KNOCK_HOLD_FRAMES) {
        kw.held++;
        if (kw.held == KNOCK_HOLD_FRAMES) {
            /* A pull is being read from here: its figure starts at nought,
             * and the drive's two are known from its first one on. */
            kw.pull_bits = 0u;
            if (kw.knocks == (uint8_t)HEALTH_UNKNOWN) {
                kw.knocks = 0u;
                kw.drv_bits = 0u;
            }
        }
        return;
    }
    if (d > KNOCK_D_SPAN) {
        /* The limiter, a gear change, the traction control: not the knock
         * control's, and no neighbour to the frames either side of it. */
        kw.n_hist = 0u;
        return;
    }
    if (kw.n_hist == 2u) {
        m = (kw.d2 > d) ? kw.d2 : d;
        if (kw.d1 >= (uint8_t)(m + KNOCK_SPIKE)) {
            s = (uint8_t)(kw.d1 - m);
            kw.count = (uint8_t)(kw.count + KNOCK_GAIN);
            if (kw.count > KNOCK_CEIL) {
                kw.count = KNOCK_CEIL;
            }
            if (kw.count >= KNOCK_PRESENT) {
                if (kw.held_bits == 0u ||
                    s >= (uint8_t)(kw.held_bits + KNOCK_STEP)) {
                    kw.held_bits = s;
                    if (kw.knocks < KNOCK_COUNT_MAX) {
                        kw.knocks++;
                    }
                }
                /* The two figures are kept as they are sent, a nibble
                 * each; the knock above was counted on the whole size. */
                if (s > KNOCK_NIBBLE_MAX) {
                    s = KNOCK_NIBBLE_MAX;
                }
                if (s > kw.pull_bits) {
                    kw.pull_bits = s;
                }
                if (s > kw.drv_bits) {
                    kw.drv_bits = s;
                }
            }
        }
    } else {
        kw.n_hist++;
    }
    kw.d2 = kw.d1;
    kw.d1 = d;
    if (kw.count != 0u) {
        kw.count--;
        if (kw.count == 0u) {
            kw.held_bits = 0u;
        }
    }
}

static void knock_step(knock_t *k, const decode_state_t *st)
{
    kw = *k;
    /* b4 - b1 + KNOCK_D_BIAS in one byte: -8 to 30 becomes 0 to 38 and
     * everything else lands above KNOCK_D_SPAN, bar a difference of 248 and
     * more, which needs b4 at the byte's ceiling and b1 near nought -- no
     * frame at full throttle has had it, and the oracle wraps the same way. */
    knock_frame(st->throttle,
                (uint8_t)(st->trq_ref - st->trq_now + KNOCK_D_BIAS));
    *k = kw;
}

uint8_t compute_knock_retard(const compute_t *c)
{
    /* Each is at most KNOCK_NIBBLE_MAX once a pull has been read, and both
     * are HEALTH_UNKNOWN before: all ones then, 15 in each nibble, with no
     * test for it. */
    return (uint8_t)((uint8_t)(c->knock.drv_bits << 4) | c->knock.pull_bits);
}

void compute_on_engine(compute_t *c, const decode_state_t *st, uint32_t now_ms)
{
    /* The start first: a new start clears the grade. The frame that began it
     * cannot be graded against the previous start anyway -- the frame before
     * it was a zero, which closed the gate -- so the order is belt and
     * braces rather than a fix. */
    start_watch(&c->health, st, now_ms);
    cyl_track(&c->health, st, now_ms);
    idle_grade(&c->health, st, now_ms);
    torque_step(&c->tq, st, now_ms);
    knock_step(&c->knock, st);
}

uint8_t compute_idle_rough(const compute_t *c)
{
    /* Too little graded yet this start reads "not known", never zero: zero
     * is a perfectly smooth engine, the one wrong answer that would be
     * believed. A sum of fewer than IDLE_FIRST_STEPS steps is not a grade. */
    if (c->health.rough_n < IDLE_FIRST_STEPS) {
        return (uint8_t)HEALTH_UNKNOWN;
    }
    return sat_u8(rough_scaled(&c->health) >> ROUGH_OUT_SHIFT);
}

uint8_t compute_idle_health(const compute_t *c)
{
    uint16_t idx;

    if (c->health.rough_n < IDLE_FIRST_STEPS) {
        return (uint8_t)HEALTH_UNKNOWN;
    }
    /* 100/64 is 25/16: a uint8 x uint8 product and a shift, no division.
     * The rough byte saturates at 254, and 254 x 25 >> 4 is 396, so the
     * product fits a uint16 and the clamp below is what bounds it. */
    idx = (uint16_t)(((uint16_t)compute_idle_rough(c) * 25u) >> 4);
    return (idx > IDLE_INDEX_MAX) ? (uint8_t)IDLE_INDEX_MAX : (uint8_t)idx;
}

uint8_t compute_idle_s(const compute_t *c)
{
    uint32_t s = div_const(c->health.idle_ms, DIVC_1000);

    return (s > 255u) ? 255u : (uint8_t)s;
}

uint8_t compute_misfires(const compute_t *c)
{
    if (c->health.idle_ms == 0u) {
        return (uint8_t)HEALTH_UNKNOWN;
    }
    return sat_u8(c->health.misf_sum);
}

uint8_t compute_misf_avg(const compute_t *c)
{
    /* Whole seconds, so the product fits: 65535 x 600 < 2^32. The one
     * division by a variable is here, once a second (config.h, MisfAvg). */
    uint32_t s = div_const(c->health.idle_ms, DIVC_1000);

    if (s == 0u) {
        return (uint8_t)HEALTH_UNKNOWN;
    }
    return sat_u8(div_round(mul_u32_u16(c->health.misf_total, MISF_AVG_SCALE), s));
}

void compute_cyl_update(compute_t *c)
{
    if (c->health.cyl_pending) {
        c->health.cyl_pending = false;
        cyl_finish(&c->health);
    }
}

void compute_hist(const compute_t *c, hist_record_t *out)
{
    const health_t *h = &c->health;
    uint32_t s = div_const(h->hist_warm_ms, DIVC_1000);
    uint8_t q = 0u;

    out->idle_s = (uint16_t)((s > 0xFFFFu) ? 0xFFFFu : s);
    out->health = (h->hist_health_n == 0u) ? (uint8_t)HEALTH_UNKNOWN
                : sat_u8(div_round(h->hist_health_sum, h->hist_health_n));
    out->misf = (s == 0u) ? (uint8_t)HEALTH_UNKNOWN
              : sat_u8(div_round(mul_u32_u16(h->hist_misf, MISF_AVG_SCALE), s));
    out->weak = (h->hist_weak_n == 0u) ? (uint8_t)HEALTH_UNKNOWN
              : sat_u8(div_round(h->hist_weak_sum, h->hist_weak_n));
    if (h->hist_weak_count[1] > h->hist_weak_count[q]) { q = 1u; }
    if (h->hist_weak_count[2] > h->hist_weak_count[q]) { q = 2u; }
    if (h->hist_weak_count[3] > h->hist_weak_count[q]) { q = 3u; }
    out->weak_cyl = (h->hist_weak_n == 0u) ? (uint8_t)HEALTH_UNKNOWN : (uint8_t)(q + 1u);
    out->knocks = c->knock.knocks;
}

uint8_t compute_cyl_dev(const compute_t *c, uint8_t cyl)
{
    return (cyl >= 1u && cyl <= 4u) ? c->health.cyl_dev[cyl - 1u] : HEALTH_UNKNOWN;
}

uint8_t compute_cyl_weak(const compute_t *c)
{
    return c->health.cyl_weak;
}

uint8_t compute_cyl_blocks(const compute_t *c)
{
    return c->health.cyl_blocks;
}

bool compute_cyl_named(const compute_t *c)
{
    return c->health.cyl_name != CYL_NO_NAME;
}
