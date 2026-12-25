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

    c->health.shown = c->health.next = (uint8_t)HEALTH_UNKNOWN;
    /* Nothing from the ECU's frame yet: every figure not known, not nought. */
    c->tel.rough[0] = c->tel.rough[1] = c->tel.rough[2] = c->tel.rough[3] =
        (int16_t)TEL_S16_UNKNOWN;
    c->tel.lambda = (int16_t)TEL_S16_UNKNOWN;
    memset(&c->tel.front, HEALTH_UNKNOWN, 7u);      /* front to weak_by */
    c->tel.load = (uint8_t)HEALTH_UNKNOWN;
    memset(&c->tel.knocks, HEALTH_UNKNOWN, 5u);     /* knocks to drv_cyl */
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

/* THE STATE IS WORKED ON IN A FILE-STATIC COPY (optimisation.md, sections 12
 * and 13): a field behind the torque_t * is an indirect access at every one
 * of some fifty, a file-static a direct one. torque_step() copies the state
 * in, runs the frame on the copy and copies it back; the state proper stays
 * in compute_t. Not re-entrant: only compute_on_engine() calls it, from the
 * main loop. */
static torque_t tqw;

/* The pedal shown: slowly through the band 0..PEDAL_BAND_CP, fast above it,
 * one regime per frame (config.h, the pedal). dt is at most
 * TORQUE_DT_MAX_MS, so every step fits a uint16. */
static void pedal_step(uint16_t x, uint16_t dt)
{
    uint16_t y = tqw.pedal_cp;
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
    tqw.pedal_cp = y;
}

/* One 0x280: the pedal, the filter, and every TORQUE_PUBLISH_MS what 0x601
 * shows. No loop and no division but the two constant ones. On tqw, the
 * working copy (above). */
static void torque_frame(const decode_state_t *st, uint32_t now_ms)
{
    uint32_t dt = 0u;
    uint32_t d_mag, step, p_d;
    int32_t d;
    bool at_rest, hard;

    if (tqw.have_prev) {
        dt = elapsed(now_ms, tqw.prev_ms);
        if (dt > TORQUE_DT_MAX_MS) {
            dt = TORQUE_DT_MAX_MS;
        }
    }
    tqw.prev_ms = now_ms;
    tqw.have_prev = true;

    pedal_step(compute_pedal_raw_cp(st->throttle), (uint16_t)dt);

    /* The pedal at rest counts once it has stayed there PEDAL_REST_MS. */
    if (st->throttle > THROTTLE_REST) {
        tqw.resting = false;
    } else if (!tqw.resting) {
        tqw.resting = true;
        tqw.rest_ms = now_ms;
    }
    at_rest = tqw.resting && elapsed(now_ms, tqw.rest_ms) >= PEDAL_REST_MS;

    hard = compute_torque_hard_zero(st);
    if (hard) {
        tqw.y_cnm = 0;
    } else {
        d = compute_torque_target_cnm(st, at_rest) - tqw.y_cnm;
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
        tqw.y_cnm += signed_as(d, step);
    }

    /* Publish on a TORQUE_PUBLISH_MS grid; a gap longer than two periods
     * starts the grid again rather than catching up. */
    if (tqw.have_pub && elapsed(now_ms, tqw.pub_ms) < TORQUE_PUBLISH_MS) {
        return;
    }
    if (tqw.have_pub && elapsed(now_ms, tqw.pub_ms) < 2u * TORQUE_PUBLISH_MS) {
        tqw.pub_ms += TORQUE_PUBLISH_MS;
    } else {
        tqw.pub_ms = now_ms;
    }
    tqw.have_pub = true;

    if (hard) {
        tqw.shown_nm = 0;
        tqw.shown_cnm = 0;
        tqw.shown_kw = 0;
        tqw.shown_d = 0;
        return;
    }
    if (mag_s32(tqw.y_cnm - tqw.shown_cnm) >= TORQUE_HYST_CNM) {
        uint32_t nm = div_const_round(mag_s32(tqw.y_cnm), 50u, DIVC_100);
        tqw.shown_nm = (int16_t)signed_as(tqw.y_cnm, nm);
        tqw.shown_cnm = signed_as(tqw.y_cnm, mul_u32_u16(nm, 100u));
    }
    /* power_d [0.1 kW] = torque_cnm * rpm / 95500; |y| * rpm < 2**30 as
     * divconst.py requires (the trim's ceiling included). */
    p_d = div_const_round(mul_u32_u16(mag_s32(tqw.y_cnm), (uint16_t)decode_rpm(st)),
                          POWER_DIVISOR / 2u, DIVC_95500);
    if (mag_s32(signed_as(tqw.y_cnm, p_d) - (int32_t)tqw.shown_d) >= POWER_HYST_D) {
        uint32_t kw = div_const_round(p_d, 5u, DIVC_10);
        tqw.shown_kw = (int16_t)signed_as(tqw.y_cnm, kw);
        tqw.shown_d = (int16_t)signed_as(tqw.y_cnm, mul_u32_u16(kw, 10u));
    }
}

static void torque_step(torque_t *t, const decode_state_t *st, uint32_t now_ms)
{
    tqw = *t;
    torque_frame(st, now_ms);
    *t = tqw;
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

/* health_t's working copy for one 0x280, as tqw is torque_t's (above;
 * optimisation.md, sections 12 and 13): compute_on_engine() copies the state
 * in, start_watch(), idle_grade() and pull_watch() run on the copy, and it
 * is copied back. Not re-entrant, for the same reason. */
static health_t hw;

/* The running grade as IdleHealth: 1/32 rpm held to a byte, times 100/64 --
 * 25/16, a uint8 x uint8 product and a shift, no division. Before
 * IDLE_FIRST_STEPS steps it is "not known" and never zero: zero is a perfectly
 * smooth engine, the one wrong answer that would be believed. */
static uint8_t idle_index(void)
{
    uint32_t acc = hw.rough_acc;
    uint16_t idx;

    if (hw.rough_n < IDLE_FIRST_STEPS) {
        return (uint8_t)HEALTH_UNKNOWN;
    }
    if (hw.rough_n < (1u << ROUGH_SHIFT)) {
        acc <<= 1;                          /* the half-length gear's scale */
    }
    idx = (uint16_t)(((uint16_t)sat_u8(acc >> ROUGH_OUT_SHIFT) * 25u) >> 4);
    return (idx > IDLE_INDEX_MAX) ? (uint8_t)IDLE_INDEX_MAX : (uint8_t)idx;
}

/* The running grade begins again from the figure shown, and with none from
 * nothing: what came after it is thrown away (config.h, IDLE_TICK_MS). A
 * point of the figure is 20.48 of the accumulator, here 41/2; the 26 take it
 * past what idle_index() cuts off, so that every figure comes back as itself. */
static void idle_from_shown(void)
{
    hw.next = hw.shown;
    hw.rough_acc = 0u;
    hw.rough_n = 0u;
    if (hw.shown != HEALTH_UNKNOWN) {
        hw.rough_acc = (uint16_t)((((uint16_t)hw.shown * 41u) >> 1) + 26u);
        hw.rough_n = 1u << ROUGH_SHIFT;
    }
}

/* THE IDLE GRADE. IdleTrack in tools/idledips.py, line for line, and the
 * order of the lines matters as much as their content -- the host diff holds
 * the two to the same byte over every timestamped fixture. config.h, 0x604,
 * has the reasoning behind every constant; what is here is only the order. */
static void idle_grade(const decode_state_t *st, uint32_t now_ms)
{
    uint16_t rpm_q4 = st->rpm_q4;
    uint16_t now = (uint16_t)now_ms;
    uint16_t baseline, below, dt;

    /* The gate: standing, pedal released, engine turning -- STANDSTILL_MMH
     * as in the torque rule's hard zero, THROTTLE_REST as in its pedal at
     * rest. Leaving it throws away what the display has not shown, and NOT
     * the grade: the grade belongs to the start, and a drive between two
     * idles is part of one. */
    if (st->speed_mmh > STANDSTILL_MMH || st->throttle > THROTTLE_REST ||
        rpm_q4 == 0u) {
        if (hw.in_gate) {
            idle_from_shown();
        }
        hw.in_gate = false;
        hw.idling = false;
        return;
    }

    if (!hw.in_gate) {
        hw.in_gate = true;
        hw.gate_ms = now;
        hw.quiet_ms = now;
        hw.prev_ms = now;
        hw.tick_ms = IDLE_TICK_MS;
        hw.held = false;
        hw.prev_rpm_q4 = rpm_q4;
        hw.base = (uint32_t)rpm_q4 << IDLE_BASE_SHIFT;
    }
    baseline = (uint16_t)(hw.base >> IDLE_BASE_SHIFT);  /* by 8: free */
    below = (baseline > rpm_q4) ? (uint16_t)(baseline - rpm_q4) : 0u;
    dt = (uint16_t)(now - hw.prev_ms);

    /* Settling means QUIET, not elapsed time: an excursion restarts it, and
     * so does a speed hanging over the ECU's own target. Once settled it is
     * so until the gate shuts, and after IDLE_STAND_MS whatever it does. */
    if (!hw.idling) {
        if ((uint16_t)(now - hw.quiet_ms) >= IDLE_SETTLE_MS ||
            (uint16_t)(now - hw.gate_ms) >= IDLE_STAND_MS) {
            hw.idling = true;
        } else if (below >= IDLE_TRIP_RPM * 4u ||
                   baseline >= (uint16_t)((uint16_t)st->idle_target * 40u) +
                               IDLE_OVER_RPM * 4u) {
            hw.quiet_ms = now;
        }
    }

    if (hw.idling) {
        bool warm = st->oil_c100 >= (int16_t)HIST_WARM_OIL_C100;

        hw.idle_ms += dt;
        if (warm) {
            hw.hist_warm_ms += dt;
        }
        /* The tick: the figure shown is the one that has waited since the
         * tick before, and the grade as it stands now, before this frame's
         * step, waits in its place. 0x609's one sample of a warm tick. */
        if (hw.tick_ms > dt) {
            hw.tick_ms -= dt;
        } else {
            hw.tick_ms = IDLE_TICK_MS;
            hw.held = false;
            hw.shown = hw.next;
            hw.next = idle_index();
            if (warm && hw.shown != HEALTH_UNKNOWN &&
                hw.hist_health_n < 0xFFFFu) {
                hw.hist_health_sum += hw.shown;
                hw.hist_health_n++;
            }
        }
        /* The clutch taking hold: the figure shown waits to see whether the
         * car leaves. Once between two ticks and no more, or an engine that
         * falls so by itself every second would keep its last calm figure
         * for good. */
        if (below >= IDLE_DROP_RPM * 4u && !hw.held) {
            hw.held = true;
            hw.tick_ms = IDLE_DROP_MS;
        }
        /* One step per CHANGE of the field: a repeated value is the ECU
         * holding its last 180-degree window, not a firing event. */
        if (rpm_q4 != hw.prev_rpm_q4) {
            uint16_t step = (rpm_q4 > hw.prev_rpm_q4)
                          ? (uint16_t)(rpm_q4 - hw.prev_rpm_q4)
                          : (uint16_t)(hw.prev_rpm_q4 - rpm_q4);
            step = (step > ROUGH_DEADBAND_RPM * 4u)
                 ? (uint16_t)(step - ROUGH_DEADBAND_RPM * 4u) : 0u;
            /* The gears (config.h, IDLE_FIRST_STEPS): a sum, the filter of
             * half the length, the grade's own -- shifts by constants. */
            if (hw.rough_n >= (1u << ROUGH_SHIFT)) {
                hw.rough_acc -= hw.rough_acc >> ROUGH_SHIFT;
            } else if (hw.rough_n >= IDLE_FIRST_STEPS) {
                hw.rough_acc -= hw.rough_acc >> (ROUGH_SHIFT - 1u);
            }
            hw.rough_acc += step;
            if (hw.rough_n < (1u << ROUGH_SHIFT)) {
                hw.rough_n++;
                if (hw.rough_n == (1u << ROUGH_SHIFT)) {
                    hw.rough_acc <<= 1;
                }
            }
        }
    }
    hw.prev_ms = now;
    hw.prev_rpm_q4 = rpm_q4;

    /* The baseline steps on ARRIVAL, every frame, because it is a time
     * constant -- the opposite of the grade above, and deliberately so. */
    hw.base = hw.base + rpm_q4 - baseline;
}

/* A NEW START CLEARS THE GRADE: it belongs to one start, and its first
 * IDLE_FIRST_STEPS steps count from there (config.h). A start is engine
 * speed off zero after a zero seen since power-up; a converter that wakes
 * with the engine running grades from its first frame. */
static void start_watch(const decode_state_t *st)
{
    if (st->rpm_q4 == 0u) {
        hw.stopped = true;
    } else if (hw.stopped) {
        hw.stopped = false;
        hw.shown = HEALTH_UNKNOWN;
        idle_from_shown();
        hw.idle_ms = 0u;
    }
}

/* A PULL (config.h, "the knock frame"): KNOCK_PULL_THROTTLE held for
 * KNOCK_HOLD_FRAMES frames of 0x280. From then until the pedal lifts, the
 * retards of 0x6B5 are read into PullRetard and DrvRetard. */
static void pull_watch(tel_t *t, const decode_state_t *st)
{
    if (st->throttle < (uint8_t)KNOCK_PULL_THROTTLE) {
        hw.pull_held = 0u;
        t->pull_now = false;
    } else if (hw.pull_held < (uint8_t)KNOCK_HOLD_FRAMES) {
        hw.pull_held++;
        if (hw.pull_held == (uint8_t)KNOCK_HOLD_FRAMES) {
            t->pull_now = true;
            t->pull_ret = 0u;
            t->pull_cyl = (uint8_t)HEALTH_UNKNOWN;
            if (t->drv_ret == (uint8_t)HEALTH_UNKNOWN) {
                t->drv_ret = 0u;
            }
        }
    }
}

void compute_on_engine(compute_t *c, const decode_state_t *st, uint32_t now_ms)
{
    /* The same order as ever; health_t on its working copy throughout
     * (hw, above), torque_t on its own inside torque_step(). */
    hw = c->health;
    start_watch(st);
    idle_grade(st, now_ms);
    torque_step(&c->tq, st, now_ms);
    pull_watch(&c->tel, st);
    c->health = hw;
}

uint8_t compute_idle_health(const compute_t *c)
{
    return c->health.shown;
}

uint8_t compute_idle_s(const compute_t *c)
{
    uint32_t s = div_const(c->health.idle_ms, DIVC_1000);

    /* 254, not 255: the wire adds one (config.h, WIRE_BIAS). */
    return (s > HEALTH_SAT) ? (uint8_t)HEALTH_SAT : (uint8_t)s;
}

/* --- the ECU's own frames, 0x6B4 to 0x6B6 ---------------------------------
 *
 * config.h, "the ECU's own frames", has every rule; TelTrack in
 * tools/idledips.py is the oracle, line for line. compute_on_tel() runs for
 * every frame, about 250 a second, and only adds; the divisions are
 * in compute_tel_second(), once a second, and compute_tel_lambda(), ten
 * times a second. */

static uint8_t sat_raw(uint8_t v)
{
    return (v > HEALTH_SAT) ? (uint8_t)HEALTH_SAT : v;
}

/* num / den, rounded half away from nought; den above nought. */
static int32_t div_round_s(int32_t num, uint32_t den)
{
    if (num < 0) {
        return -(int32_t)div_round((uint32_t)(-num), den);
    }
    return (int32_t)div_round((uint32_t)num, den);
}

void compute_on_tel(compute_t *c, const decode_state_t *st, uint16_t can_id,
                    uint32_t now_ms)
{
    tel_t *t = &c->tel;
    const uint8_t *d = st->tel;
    uint8_t i, v, w;

    if (can_id == CAN_ID_TEL_FAST) {
        /* The ECU's counter steps by one a frame, mod 16; anything else is a
         * frame this receiver never saw. */
        if (t->seen && (uint8_t)((uint8_t)(d[0] - t->prev_b0) & 0x0Fu) != 1u &&
            t->lost < 0xFFFFu) {
            t->lost++;
        }
        t->prev_b0 = d[0];
        t->seen = true;
        t->last_ms = now_ms;
        t->fast = true;
        if (st->throttle > THROTTLE_REST || st->rpm_q4 < TEL_IDLE_MIN_Q4 ||
            st->rpm_q4 > TEL_IDLE_MAX_Q4) {
            t->not_idle = true;
        }
        if ((d[0] & TEL_FAST_NOCOUNT) != 0u) {
            t->not_count = true;
        }
        t->front = sat_raw(d[5]);
        if (t->ln < 255u) {
            t->lsum += (int32_t)((uint16_t)d[6] | ((uint16_t)d[7] << 8)) - 32768L;
            t->ln++;
        }
        return;
    }

    if (can_id == CAN_ID_TEL_CYL) {
        i = (uint8_t)(d[0] & 0x03u);            /* cylinder i + 1 */
        t->one = true;
        if ((d[0] & TEL_CYL_BAND1) == 0u) {
            t->not_band = true;
        }
        if (t->rn[i] < (uint8_t)TEL_ROUGH_N_MAX) {
            t->rsum[i] += (int16_t)(uint16_t)((uint16_t)d[1] | ((uint16_t)d[2] << 8));
            t->rn[i]++;
        }

        v = d[3];
        if (t->mhave[i]) {
            /* A fall is the ECU's clear every 1,000 revolutions. */
            w = t->mprev[i];
            v = (v >= w) ? (uint8_t)(v - w) : v;
            w = (uint8_t)(t->pend[i] + v);
            t->pend[i] = (w < v) ? 255u : w;
        }
        t->mhave[i] = true;
        t->mprev[i] = d[3];

        v = sat_raw(d[4]);
        w = t->rprev[i];
        t->rprev[i] = v;
        if (t->knocks == (uint8_t)HEALTH_UNKNOWN) {
            t->knocks = 0u;
        }
        /* One step of the ECU's, not every rise (config.h, the knock
         * frame): no more than a step, and from nought a step with
         * the control working -- which the first frame of all never is,
         * so a retard already standing is no knock. */
        if (v > w && (uint8_t)(v - w) <= (uint8_t)KNOCK_STEP_MID &&
            t->knocks < (uint8_t)KNOCK_COUNT_MAX &&
            (w != 0u || (v >= (uint8_t)KNOCK_STEP_END &&
                         t->load_on == (uint8_t)KNOCK_ON_ALL))) {
            t->knocks++;
        }
        if (t->pull_now) {
            i++;
            if (v > t->pull_ret) {
                t->pull_ret = v;
                t->pull_cyl = i;
            }
            if (v > t->drv_ret) {
                t->drv_ret = v;
                t->drv_cyl = i;
            }
        }
        return;
    }

    /* 0x6B6, by its page */
    v = (uint8_t)(d[0] & TEL_PAGE_MASK);
    if (v == 0u) {
        uint16_t load = (uint16_t)((uint16_t)d[1] | ((uint16_t)d[2] << 8));

        if (t->load_n < 255u) {
            t->load_sum += load;
            t->load_n++;
        }
        /* a bit a page 0, the newest lowest: set with the load at
         * KNOCK_LOAD and over */
        t->load_on = (uint8_t)(t->load_on << 1);
        if (load >= (uint16_t)KNOCK_LOAD * TEL_LOAD_A6) {
            t->load_on |= 1u;
        }
        t->cap = (uint16_t)((uint16_t)d[3] | ((uint16_t)d[4] << 8));
        t->rear = sat_raw(d[5]);
    } else if (v == TEL_PAGE_SLOW) {
        t->altitude = sat_raw(d[1]);
        t->adapt1 = sat_raw((uint8_t)(d[4] ^ 0x80u));
        t->adapt2 = sat_raw(d[5]);
    } else if (v == TEL_PAGE_IDLE) {
        /* The idle's air (config.h, AIR_*). One count for both: to AIR_WAIT
         * the idle's pages before this one, over it the pages in a row that
         * speak against the verdict. i is what it was, w what it will be, v
         * the count that turns the verdict -- locals, for the bytes: a
         * field is an indirect access. */
        uint16_t reg;

        if (!c->health.in_gate || (d[5] & AIR_AC) != 0u) {
            t->air_n = 0u;
            return;
        }
        i = t->air_n;
        w = (uint8_t)AIR_WAIT;
        if (i < w) {
            w = (uint8_t)(i + 1u);
        }
        if (d[4] == (uint8_t)(AIR_ZERO >> 8) && d[3] == 0u) {
            if (i != 0u) {
                t->air_short = true;            /* never learnt */
            }
        } else if (i >= (uint8_t)AIR_WAIT &&
                   st->clt_c100 >= (int16_t)AIR_WARM_C100) {
            reg = (uint16_t)((uint16_t)d[1] | ((uint16_t)d[2] << 8));
            v = (uint8_t)(AIR_WAIT + AIR_OUT_PAGES);
            if (t->air_short) {
                v = (uint8_t)(AIR_WAIT + AIR_IN_PAGES);
                reg = (uint16_t)(reg - (AIR_ZERO - AIR_IN));
                if (reg > 2u * AIR_IN) {
                    reg = AIR_ZERO;             /* outside: no page of it */
                }
            }
            if (reg < AIR_ZERO - AIR_OUT) {
                w = (uint8_t)(i + 1u);
                if (w == v) {
                    t->air_short = (v == (uint8_t)(AIR_WAIT + AIR_OUT_PAGES));
                    w = (uint8_t)AIR_WAIT;
                }
            }
        }
        t->air_n = w;
    }
}

/* The cylinder with the highest sum, 1-4, the first of equals, and its mean
 * less the four's in 0.02: (4 max - total) / (8 n) of hundredths. */
static void tel_weak(const int32_t *sum, uint16_t n, uint8_t *cyl, uint8_t *by)
{
    uint8_t i, q = 0u;
    int32_t total;

    if (n < (uint16_t)TEL_WEAK_MIN_S) {
        *cyl = (uint8_t)HEALTH_UNKNOWN;
        *by = (uint8_t)HEALTH_UNKNOWN;
        return;
    }
    total = sum[0] + sum[1] + sum[2] + sum[3];
    for (i = 1u; i < 4u; i++) {
        if (sum[i] > sum[q]) {
            q = i;
        }
    }
    *cyl = (uint8_t)(q + 1u);
    /* 4 max - total is never negative; in unsigned arithmetic, since a
     * shift of a negative sum is undefined. */
    *by = sat_u8(div_round(((uint32_t)sum[q] << 2) - (uint32_t)total,
                           (uint32_t)n << 3));
}

/* The mean of rm_n roughness words summing to rm_sum, in hundredths of the
 * word / 256, |sum| x 100 / (256 n), rounded half away from nought; not
 * known with none. |sum| x 100 fits 32 bits for TEL_SHOW_S full seconds
 * (config.h). The mean of int16 words is within +-12,800, so it needs no
 * clamp and never reads TEL_S16_UNKNOWN. Its input is file-static rather
 * than two arguments: a 32-bit argument costs its copy at every call
 * (optimisation.md §12). One function for slot 7's second and the getter's
 * window rather than the mean written out twice: hundreds of bytes smaller,
 * and with the input file-static no dearer in slot 7 (tools/cycles.py). */
static int32_t rm_sum;
static uint16_t rm_n;

static int16_t rough_mean(void)
{
    uint32_t mag;
    int16_t m;

    if (rm_n == 0u) {
        return (int16_t)TEL_S16_UNKNOWN;
    }
    mag = (rm_sum < 0) ? (uint32_t)(-rm_sum) : (uint32_t)rm_sum;
    m = (int16_t)div_round(mul_u32_u16(mag, 100u), (uint32_t)rm_n << 8);
    return (rm_sum < 0) ? (int16_t)-m : m;
}

void compute_tel_second(compute_t *c, const decode_state_t *st)
{
    tel_t *t = &c->tel;
    bool warm = st->oil_c100 != DECODE_TEMP_INVALID &&
                st->oil_c100 >= (int16_t)HIST_WARM_OIL_C100;
    bool band = t->one && !t->not_band;
    bool counting = t->fast && !t->not_count;
    bool valid = band && counting;
    bool idle = band && t->fast && !t->not_idle;
    bool all4 = true;
    uint8_t i;
    uint16_t sum4 = 0u, all;
    int32_t *ws = t->sw_sum[t->sw_idx];
    uint8_t *wn = t->sw_n[t->sw_idx];

    for (i = 0u; i < 4u; i++) {
        if (t->rn[i] == 0u) {
            all4 = false;
        }
        rm_sum = t->rsum[i];
        rm_n = t->rn[i];
        t->rough[i] = rough_mean();
        /* 0x605's window (config.h, TEL_SHOW_S): the oldest second out, this
         * one in; compute_tel_rough() takes its mean. */
        ws[i] = t->rsum[i];
        wn[i] = t->rn[i];
    }
    t->sw_idx = (t->sw_idx + 1u < (uint8_t)TEL_SHOW_S) ? (uint8_t)(t->sw_idx + 1u) : 0u;
    /* VCDS's per cent (config.h, "Load"): the load over its cap, over the
     * second's page 0s; not known without a cap. */
    t->load = (t->load_n == 0u || t->cap == 0u) ? (uint8_t)HEALTH_UNKNOWN
            : (uint8_t)clamp_u16(div_round(mul_u32_u16(t->load_sum, 100u),
                                           mul_u32_u16(t->cap, t->load_n)),
                                 LOAD_PCT_MAX);
    t->sec_flags = (uint8_t)((band ? HEALTH_FLAG_BAND1 : 0u) |
                             (counting ? HEALTH_FLAG_COUNTING : 0u) |
                             (valid ? HEALTH_FLAG_MISF_VALID : 0u));

    if (idle && all4) {
        for (i = 0u; i < 4u; i++) {
            if (t->rw_n >= (uint8_t)TEL_WINDOW_S) {
                t->rwsum[i] -= t->rwin[t->rw_idx][i];
            }
            t->rwin[t->rw_idx][i] = t->rough[i];
            t->rwsum[i] += t->rough[i];
            if (warm) {
                t->dw_sum[i] += t->rough[i];
            }
        }
        if (t->rw_n < (uint8_t)TEL_WINDOW_S) {
            t->rw_n++;
        }
        t->rw_idx = (t->rw_idx + 1u < (uint8_t)TEL_WINDOW_S) ? (uint8_t)(t->rw_idx + 1u) : 0u;
        if (warm && t->dw_n < 0xFFFFu) {
            t->dw_n++;
        }
    }

    if (valid) {
        t->drv_counted = true;
        for (i = 0u; i < 4u; i++) {
            /* Saturating: a sum that wrapped is under what was added. One
             * read of each cell through the pointer, not three. */
            uint8_t p = t->pend[i];

            all = (uint16_t)(t->drv_misf[i] + p);
            t->drv_misf[i] = (all < p) ? 0xFFFFu : all;
            sum4 = (uint16_t)(sum4 + p);
        }
        /* 0x609's Misf (7.0): the four together, in a byte of its own, since
         * summing the four words as the frame is gathered did not fit the
         * program memory. Five bytes' sum is well inside sixteen bits;
         * sat_u8()'s thirty-two put the worst pass over its ceiling. */
        all = (uint16_t)(sum4 + t->drv_all);
        t->drv_all = (all > (uint16_t)HEALTH_SAT) ? (uint8_t)HEALTH_SAT : (uint8_t)all;
        if (idle) {
            for (i = 0u; i < 4u; i++) {
                if (t->mw_n >= (uint8_t)TEL_WINDOW_S) {
                    t->mwsum[i] -= t->mwin[t->mw_idx][i];
                }
                t->mwin[t->mw_idx][i] = t->pend[i];
                t->mwsum[i] += t->pend[i];
            }
            if (t->mw_n < (uint8_t)TEL_WINDOW_S) {
                t->mw_n++;
            }
            t->mw_idx = (t->mw_idx + 1u < (uint8_t)TEL_WINDOW_S) ? (uint8_t)(t->mw_idx + 1u) : 0u;
            if (warm && t->warm_cnt_s < 0xFFFFu) {
                t->warm_cnt_s++;
                t->warm_misf = (t->warm_misf > (uint16_t)(0xFFFFu - sum4))
                             ? 0xFFFFu : (uint16_t)(t->warm_misf + sum4);
            }
        }
    }

    /* The next second starts empty. */
    memset(t->rsum, 0, sizeof t->rsum);
    memset(t->rn, 0, sizeof t->rn);
    memset(t->pend, 0, sizeof t->pend);
    t->load_sum = 0u;
    t->load_n = 0u;
    t->fast = false;
    t->one = false;
    t->not_idle = false;
    t->not_count = false;
    t->not_band = false;
}

void compute_tel_lambda(compute_t *c)
{
    tel_t *t = &c->tel;
    int32_t m;

    /* A tenth with no value holds the last mean: an EEPROM write can take
     * a whole one (config.h). */
    if (t->ln != 0u) {
        m = div_round_s(t->lsum, t->ln);
        t->lambda = (int16_t)((m < (int32_t)TEL_S16_MIN) ? (int32_t)TEL_S16_MIN : m);
        t->lsum = 0;
        t->ln = 0u;
    }
}

bool compute_tel_live(const compute_t *c, uint32_t now_ms)
{
    return c->tel.seen && elapsed(now_ms, c->tel.last_ms) <= (uint32_t)TEL_TIMEOUT_MS;
}

/* 0x605's figure: the mean of every word of the last TEL_SHOW_S seconds
 * (config.h), taken here, when 0x605 is gathered in slot 12 -- out of slot
 * 7, the dearest of the second, which only moves the window. */
int16_t compute_tel_rough(const compute_t *c, uint8_t cyl)
{
    uint8_t i = (uint8_t)((cyl - 1u) & 3u), k;

    rm_sum = 0;
    rm_n = 0u;
    for (k = 0u; k < (uint8_t)TEL_SHOW_S; k++) {
        rm_sum += c->tel.sw_sum[k][i];
        rm_n = (uint16_t)(rm_n + c->tel.sw_n[k][i]);
    }
    return rough_mean();
}

/* The window's weakest cylinder, once a second in a slot of its own
 * (TX_SLOT_ROUGH, main.c): out of TX_SLOT_HEALTH, where the second closes,
 * so that the two do not stack in one pass. 0x604 carries the one of the second before. */
void compute_tel_weak(compute_t *c)
{
    tel_weak(c->tel.rwsum, c->tel.rw_n, &c->tel.weak_cyl, &c->tel.weak_by);
}

uint8_t compute_tel_weak_cyl(const compute_t *c)
{
    return c->tel.weak_cyl;
}

uint8_t compute_tel_weak_by(const compute_t *c)
{
    return c->tel.weak_by;
}

/* The live misfire figures: not known while the last second was not a
 * counting one, or before the window holds a second. */
static bool tel_misf_known(const tel_t *t)
{
    return (t->sec_flags & HEALTH_FLAG_MISF_VALID) != 0u && t->mw_n != 0u;
}

uint8_t compute_tel_misf(const compute_t *c, uint8_t cyl)
{
    return tel_misf_known(&c->tel) ? sat_u8(c->tel.mwsum[(cyl - 1u) & 3u])
                                   : (uint8_t)HEALTH_UNKNOWN;
}

uint8_t compute_tel_misf_idle(const compute_t *c)
{
    const tel_t *t = &c->tel;

    return tel_misf_known(t)
         ? sat_u8((uint32_t)t->mwsum[0] + t->mwsum[1] + t->mwsum[2] + t->mwsum[3])
         : (uint8_t)HEALTH_UNKNOWN;
}

uint8_t compute_tel_drv_misf(const compute_t *c, uint8_t cyl)
{
    return c->tel.drv_counted ? sat_u8(c->tel.drv_misf[(cyl - 1u) & 3u])
                              : (uint8_t)HEALTH_UNKNOWN;
}

uint8_t compute_idle_min(uint16_t idle_s)
{
    uint32_t m = div_const(idle_s, DIVC_60);

    return (uint8_t)((m > 255u) ? 255u : m);
}

void compute_hist(const compute_t *c, hist_record_t *out)
{
    const health_t *h = &c->health;
    const tel_t *t = &c->tel;
    uint32_t s = div_const(h->hist_warm_ms, DIVC_1000);

    out->idle_s = (uint16_t)((s > 0xFFFFu) ? 0xFFFFu : s);
    out->health = (h->hist_health_n == 0u) ? (uint8_t)HEALTH_UNKNOWN
                : sat_u8(div_round(h->hist_health_sum, h->hist_health_n));
    out->misf = (t->warm_cnt_s < (uint16_t)HIST_MIN_IDLE_S) ? (uint8_t)HEALTH_UNKNOWN
              : sat_u8(div_round(mul_u32_u16(t->warm_misf, MISF_AVG_SCALE),
                                 t->warm_cnt_s));
    out->misf_all = t->drv_counted ? t->drv_all : (uint8_t)HEALTH_UNKNOWN;
    tel_weak(t->dw_sum, t->dw_n, &out->weak_cyl, &out->weak_by);
}

/* Where a gesture's pedal stands: its gate closed, up, between the two
 * thresholds, down. */
#define AT_CLOSED   0u
#define AT_UP       1u
#define AT_BETWEEN  2u
#define AT_DOWN     3u

/* One gesture a tenth of a second. Closed, it forgets the presses and takes
 * the pedal as down until it is seen up -- one already pressed when the gate
 * opens is not a press. True once, on the last press. */
static bool gesture_step(gesture_t *gp, uint8_t at)
{
    /* A local copy: XC8's compiled stack makes it direct, banked access,
     * where every field behind gp would be indirect (optimisation.md,
     * section 12). */
    gesture_t g = *gp;
    bool done = false;

    if (at == AT_CLOSED) {
        g.n = 0u;
        g.down = true;
    } else {
        if (g.n != 0u && ++g.ticks > (uint8_t)CLEAR_WINDOW_TICKS) {
            g.n = 0u;
        }
        if (at == AT_UP) {
            g.down = false;
        } else if (at == AT_DOWN && !g.down) {
            g.down = true;
            if (g.n == 0u) {
                g.ticks = 0u;
            }
            if (++g.n >= (uint8_t)CLEAR_PRESSES) {
                g.n = 0u;
                done = true;
            }
        }
    }
    *gp = g;
    return done;
}

uint8_t compute_clear_step(compute_t *c, const decode_state_t *st, uint32_t now_ms)
{
    uint8_t at, w = 0u, release = 0u;
    uint8_t r = GESTURE_NONE;

    /* The engine stopped and the bus live: for how long (LAW_WAIT_TICKS),
     * and the ECU's release where its status is known -- by the last two,
     * not one held while another waits (CYL_WAITING): two of the three
     * command the ECU by it. */
    if (st->rpm_q4 == 0u && compute_data_live(c, now_ms)) {
        w = c->law_live;
        if (w < (uint8_t)LAW_WAIT_TICKS) {
            w++;
        }
        if (st->cyl_n == (uint8_t)CYL_AGREE) {
            release = st->cyl[3];
        }
    }
    c->law_live = w;

    /* The fault memory: 0x6B4 arriving, whether a record is in it or not. */
    at = AT_CLOSED;
    if (w != 0u && compute_tel_live(c, now_ms)) {
        at = AT_BETWEEN;
        if (st->throttle >= (uint8_t)CLEAR_PEDAL_DOWN) {
            at = AT_DOWN;
        } else if (st->throttle <= (uint8_t)CLEAR_PEDAL_UP) {
            at = AT_UP;
        }
    }
    if (gesture_step(&c->clear, at)) {
        return GESTURE_FAULT;
    }
    /* The trim: an image that trims, the trim running (FIX) or saved off
     * (RESTORE). */
    at = AT_CLOSED;
    if (release >= (uint8_t)CYL_TRIM_RELEASE) {
        uint8_t src = (uint8_t)(st->cyl[2] & CYL_SOURCE_MASK);

        if (src == (uint8_t)CYL_SOURCE_OWN) {
            r = TRIM_OP_FIX;
        } else if (src == (uint8_t)CYL_SOURCE_SAVED) {
            r = TRIM_OP_RESTORE;
        }
        if (r != GESTURE_NONE) {
            at = (st->brake != 0u) ? AT_DOWN : AT_UP;
        }
    }
    if (gesture_step(&c->trim, at)) {
        return r;
    }
    /* The law: an image that has it, no order running, and its setting
     * known: the status is, so page 9 came, which carries both the four its
     * number is counted from and the setting. */
    at = AT_CLOSED;
    if (w >= (uint8_t)LAW_WAIT_TICKS && release >= (uint8_t)LAW_RELEASE &&
        (st->trial & LAW_ORDER) == 0u) {
        at = (st->hand != 0u) ? AT_DOWN : AT_UP;
    }
    if (gesture_step(&c->law, at)) {
        return LAW_OP_STAND;
    }
    return GESTURE_NONE;
}
