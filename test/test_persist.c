/* test_persist.c -- the EEPROM circular buffer.
 *
 * The two questions worth asking of it are "does the wear really spread" and
 * "what happens when the ignition is pulled halfway through a write". Both
 * are answered here against a RAM array standing in for the EEPROM, which is
 * the entire reason persist.c reaches the memory through function pointers.
 */

#include <string.h>

#include "config.h"
#include "persist.h"
#include "tt.h"

#define EEPROM_BYTES    (PERSIST_SLOTS * PERSIST_RECORD_BYTES)

typedef struct {
    uint8_t  cell[EEPROM_BYTES];
    uint32_t writes[EEPROM_BYTES];      /* cycles used, per byte */
} fake_eeprom_t;

static uint8_t fake_read(uint16_t addr, void *ctx)
{
    fake_eeprom_t *e = (fake_eeprom_t *)ctx;
    return addr < EEPROM_BYTES ? e->cell[addr] : 0xFFu;
}

static void fake_write(uint16_t addr, uint8_t value, void *ctx)
{
    fake_eeprom_t *e = (fake_eeprom_t *)ctx;
    if (addr >= EEPROM_BYTES) {
        return;
    }
    e->cell[addr] = value;
    e->writes[addr]++;
}

static fake_eeprom_t eeprom;
static persist_backend_t backend;

static void eeprom_erase(void)
{
    /* An erased EEPROM on the K80 reads back as 0xFF, not 0x00. */
    memset(eeprom.cell, 0xFF, sizeof eeprom.cell);
    memset(eeprom.writes, 0, sizeof eeprom.writes);
    backend.read = fake_read;
    backend.write = fake_write;
    backend.ctx = &eeprom;
}

static persist_record_t make_rec(uint32_t ul, uint32_t mm, uint8_t tank)
{
    persist_record_t r;
    r.total_ul = ul;
    r.total_mm = mm;
    r.tank_stable_l = tank;
    r.tank_stable_valid = true;
    return r;
}

/* --- the CRC ------------------------------------------------------------ */

static void test_crc_known_vector(void)
{
    /* CRC-16/CCITT-FALSE over "123456789" is 0x29B1. If this ever moves, a
     * record written by an older firmware stops being readable. */
    const uint8_t v[] = "123456789";
    TT_EQ(persist_crc16(v, 9), 0x29B1);
}

/* --- an empty EEPROM ---------------------------------------------------- */

static void test_virgin_eeprom_is_not_an_error(void)
{
    persist_t p;
    persist_record_t out;
    eeprom_erase();
    TT_FALSE(persist_load(&p, &backend, &out));
    /* Starting from empty accumulators is correct, not fatal. */
    TT_EQ(out.total_ul, 0);
    TT_EQ(out.total_mm, 0);
    TT_FALSE(out.tank_stable_valid);
}

/* --- the round trip ----------------------------------------------------- */

static void test_write_then_read_back(void)
{
    persist_t p, q;
    persist_record_t out;
    persist_record_t rec = make_rec(1234567u, 89012345u, 43u);

    eeprom_erase();
    persist_load(&p, &backend, &out);
    TT_TRUE(persist_save_now(&p, &rec));

    /* A fresh persist_t is what a power cycle looks like. */
    TT_TRUE(persist_load(&q, &backend, &out));
    TT_EQ(out.total_ul, rec.total_ul);
    TT_EQ(out.total_mm, rec.total_mm);
    TT_EQ(out.tank_stable_l, rec.tank_stable_l);
    TT_TRUE(out.tank_stable_valid);
}

static void test_invalid_tank_flag_survives(void)
{
    persist_t p, q;
    persist_record_t out;
    persist_record_t rec = make_rec(10u, 20u, 0u);

    eeprom_erase();
    rec.tank_stable_valid = false;
    persist_load(&p, &backend, &out);
    persist_save_now(&p, &rec);
    TT_TRUE(persist_load(&q, &backend, &out));
    TT_FALSE(out.tank_stable_valid);
}

static void test_newest_of_many_wins(void)
{
    persist_t p, q;
    persist_record_t out;
    uint32_t i;

    eeprom_erase();
    persist_load(&p, &backend, &out);
    for (i = 1; i <= 200u; i++) {
        persist_record_t rec = make_rec(i * 1000u, i * 10u, (uint8_t)(i % 60u));
        persist_save_now(&p, &rec);
    }
    TT_TRUE(persist_load(&q, &backend, &out));
    TT_EQ(out.total_ul, 200000u);
    TT_EQ(out.total_mm, 2000u);
}

static void test_sequence_number_wraps(void)
{
    /* The sequence number is one byte, so after 256 writes it starts again.
     * A plain "highest wins" comparison would then pick a record that is
     * nearly a full lap old. */
    persist_t p, q;
    persist_record_t out;
    uint32_t i;

    eeprom_erase();
    persist_load(&p, &backend, &out);
    for (i = 1; i <= 600u; i++) {
        persist_record_t rec = make_rec(i, i * 2u, 10u);
        persist_save_now(&p, &rec);
    }
    TT_TRUE(persist_load(&q, &backend, &out));
    TT_EQ(out.total_ul, 600u);
    TT_EQ(out.total_mm, 1200u);
}

/* --- power loss --------------------------------------------------------- */

static void test_torn_write_falls_back_to_the_previous_record(void)
{
    persist_t p, q;
    persist_record_t out;
    persist_record_t good = make_rec(500000u, 8000000u, 40u);
    persist_record_t torn = make_rec(600000u, 9000000u, 39u);

    eeprom_erase();
    persist_load(&p, &backend, &out);
    persist_save_now(&p, &good);

    /* Now write the next record and pull the ignition halfway through it. */
    {
        uint8_t slot = p.next_slot;
        persist_save_now(&p, &torn);
        eeprom.cell[slot * PERSIST_RECORD_BYTES + 3] ^= 0xFFu;
    }

    TT_TRUE(persist_load(&q, &backend, &out));
    /* The damaged record fails its CRC and the one before it is used. Fuel
     * accounting loses at most one minute, which is what the interval is. */
    TT_EQ(out.total_ul, good.total_ul);
    TT_EQ(out.total_mm, good.total_mm);
}

static void test_a_single_bit_flip_is_caught(void)
{
    persist_t p;
    persist_record_t out;
    persist_record_t rec = make_rec(123456u, 654321u, 33u);
    uint8_t i;

    for (i = 0; i < PERSIST_RECORD_BYTES; i++) {
        eeprom_erase();
        persist_load(&p, &backend, &out);
        persist_save_now(&p, &rec);
        eeprom.cell[i] ^= 0x01u;
        /* One slot written, one bit flipped, nothing else valid anywhere. */
        TT_FALSE(persist_load(&p, &backend, &out));
    }
}

/* --- wear --------------------------------------------------------------- */

static void test_wear_is_spread_evenly_over_100000_cycles(void)
{
    persist_t p;
    persist_record_t out;
    uint32_t i;
    uint32_t min_w = 0xFFFFFFFFu, max_w = 0;
    uint16_t b;

    eeprom_erase();
    persist_load(&p, &backend, &out);
    for (i = 1; i <= 100000u; i++) {
        persist_record_t rec = make_rec(i * 7u, i * 3u, (uint8_t)(i % 60u));
        persist_save_now(&p, &rec);
    }

    for (b = 0; b < EEPROM_BYTES; b++) {
        if (eeprom.writes[b] < min_w) { min_w = eeprom.writes[b]; }
        if (eeprom.writes[b] > max_w) { max_w = eeprom.writes[b]; }
    }
    /* 100,000 writes over 64 slots is 1562.5 each, so every byte must have
     * seen either 1562 or 1563 -- nothing may be favoured. */
    TT_EQ(min_w, 1562u);
    TT_EQ(max_w, 1563u);

    /* And the whole point of the exercise: the K80 is specified for 100,000
     * cycles per byte, so one fixed location would have been used up here
     * while the buffer has spent 1.6 % of its life. */
    TT_TRUE(max_w < 2000u);

    TT_TRUE(persist_load(&p, &backend, &out));
    TT_EQ(out.total_ul, 700000u);
}

/* --- the write policy --------------------------------------------------- */

static void test_save_respects_the_interval(void)
{
    persist_t p;
    persist_record_t out;
    persist_record_t rec = make_rec(1000u, 2000u, 40u);

    eeprom_erase();
    persist_load(&p, &backend, &out);

    TT_TRUE(persist_save(&p, &rec, 0));                     /* first one goes */
    rec.total_ul = 2000u;
    TT_FALSE(persist_save(&p, &rec, PERSIST_INTERVAL_MS - 1u));
    TT_TRUE(persist_save(&p, &rec, PERSIST_INTERVAL_MS));
}

static void test_save_skips_when_nothing_changed(void)
{
    persist_t p;
    persist_record_t out;
    persist_record_t rec = make_rec(1000u, 2000u, 40u);
    uint32_t before;

    eeprom_erase();
    persist_load(&p, &backend, &out);
    persist_save(&p, &rec, 0);
    before = eeprom.writes[0];

    /* Standing at a level crossing with the engine running burns fuel but
     * the accumulator only moves once the counter does. */
    TT_FALSE(persist_save(&p, &rec, PERSIST_INTERVAL_MS));
    TT_FALSE(persist_save(&p, &rec, 10u * PERSIST_INTERVAL_MS));
    TT_EQ(eeprom.writes[0], before);

    rec.total_ul++;
    TT_TRUE(persist_save(&p, &rec, 10u * PERSIST_INTERVAL_MS));
}

static void test_save_writes_nothing_onto_a_virgin_part(void)
{
    persist_t p, q;
    persist_record_t out;
    persist_record_t empty = { 0u, 0u, 0u, false };
    uint32_t now;

    /* main.c on a bench: released from reset, nothing on the bus, the slow
     * slot offering the accumulators once a second. Both of persist_save()'s
     * gates are open on the first call -- no last write, no last record -- so
     * without the empty check slot 0 gets a record of zeros within a second,
     * which is well formed, useless, and looks like corruption on a readback.
     */
    eeprom_erase();
    TT_FALSE(persist_load(&p, &backend, &out));

    for (now = 1000u; now <= 5u * PERSIST_INTERVAL_MS; now += 1000u) {
        TT_FALSE(persist_save(&p, &empty, now));
    }
    TT_EQ(eeprom.writes[0], 0u);
    TT_EQ(eeprom.cell[0], 0xFFu);           /* still erased */

    /* And a later load still says there is nothing, rather than restoring a
     * record that only ever said "nothing". */
    TT_FALSE(persist_load(&q, &backend, &out));
}

static void test_the_first_real_value_is_not_delayed(void)
{
    persist_t p;
    persist_record_t out;
    persist_record_t rec = { 0u, 0u, 0u, false };

    /* The empty check must not become an interval: the moment an accumulator
     * moves off zero the write happens on that same slow slot. */
    eeprom_erase();
    persist_load(&p, &backend, &out);

    TT_FALSE(persist_save(&p, &rec, 1000u));
    rec.total_ul = 1u;                      /* one microlitre is enough */
    TT_TRUE(persist_save(&p, &rec, 2000u));

    TT_TRUE(persist_load(&p, &backend, &out));
    TT_EQ(out.total_ul, 1u);
}

static void test_distance_alone_is_enough_to_be_saved(void)
{
    persist_t p;
    persist_record_t out;
    persist_record_t rec = { 0u, 500u, 0u, false };

    /* Coasting with the injectors shut moves millimetres and no microlitres,
     * so the check must not be "has any fuel been burned". */
    eeprom_erase();
    persist_load(&p, &backend, &out);
    TT_TRUE(persist_save(&p, &rec, 1000u));
    TT_TRUE(persist_load(&p, &backend, &out));
    TT_EQ(out.total_mm, 500u);
}

static void test_a_known_tank_level_is_enough_to_be_saved(void)
{
    persist_t p;
    persist_record_t out;
    persist_record_t rec = { 0u, 0u, 0u, true };

    /* Both accumulators still zero, but the tank baseline is now trustworthy
     * and it is what the refuelling rule compares against across a power
     * cycle. Losing it would let the next start adopt whatever the float
     * happened to read -- the very change the rule exists to notice. */
    eeprom_erase();
    persist_load(&p, &backend, &out);
    TT_TRUE(persist_save(&p, &rec, 1000u));
    TT_TRUE(persist_load(&p, &backend, &out));
    TT_TRUE(out.tank_stable_valid);
}

/* --- the drive record, 0x606/0x607 -------------------------------------- */

static uint8_t  full[1024];
static uint32_t full_writes[1024];

static uint8_t full_read(uint16_t addr, void *ctx)
{
    (void)ctx;
    return addr < sizeof full ? full[addr] : 0xFFu;
}

static void full_write(uint16_t addr, uint8_t value, void *ctx)
{
    (void)ctx;
    if (addr < sizeof full) {
        full[addr] = value;
        full_writes[addr]++;
    }
}

static persist_backend_t full_be = { full_read, full_write, NULL };

static void full_erase(void)
{
    memset(full, 0xFF, sizeof full);
    memset(full_writes, 0, sizeof full_writes);
}

static hist_record_t drive(uint16_t s, uint8_t health)
{
    hist_record_t r;
    r.idle_s = s;
    r.health = health;
    r.misf = 71u;
    r.knocks = 12u;
    r.weak_cyl = 3u;
    r.weak_by = 104u;
    r.adapt1 = 122u;
    r.adapt2 = 135u;
    return r;
}

static void test_a_virgin_part_has_no_previous_drive(void)
{
    hist_store_t h;
    hist_record_t prev;

    full_erase();
    TT_FALSE(hist_load(&h, &full_be, &prev));
    TT_EQ(prev.idle_s, 0u);
    TT_EQ(prev.health, HEALTH_UNKNOWN);
    TT_EQ(prev.weak_cyl, HEALTH_UNKNOWN);
    TT_EQ(prev.knocks, HEALTH_UNKNOWN);
}

static void test_a_drive_survives_the_next_power_up(void)
{
    hist_store_t h;
    hist_record_t prev, d = drive(1356u, 67u);

    full_erase();
    (void)hist_load(&h, &full_be, &prev);
    TT_TRUE(hist_save(&h, &d, 1000u));
    TT_TRUE(hist_load(&h, &full_be, &prev));
    TT_EQ(prev.idle_s, 1356u);
    TT_EQ(prev.health, 67u);
    TT_EQ(prev.misf, 71u);
    TT_EQ(prev.knocks, 12u);
    TT_EQ(prev.weak_cyl, 3u);
    TT_EQ(prev.weak_by, 104u);
    TT_EQ(prev.adapt1, 122u);
    TT_EQ(prev.adapt2, 135u);

    /* The record on the part, byte for byte (config.h, "the drive's
     * record"): little endian, Knocks at 4, the sequence number at 6,
     * WeakBy, 032.1 and 032.2 at 7-9, the CRC over the ten before it. */
    TT_EQ(HIST_RECORD_BYTES, 12u);
    TT_EQ(full[HIST_BASE_ADDR + 0u], 1356u & 0xFFu);
    TT_EQ(full[HIST_BASE_ADDR + 1u], 1356u >> 8);
    TT_EQ(full[HIST_BASE_ADDR + 4u], 12u);
    TT_EQ(full[HIST_BASE_ADDR + 5u], 3u);
    TT_EQ(full[HIST_BASE_ADDR + 7u], 104u);
    TT_EQ(full[HIST_BASE_ADDR + 8u], 122u);
    TT_EQ(full[HIST_BASE_ADDR + 9u], 135u);
    TT_EQ((uint16_t)(full[HIST_BASE_ADDR + 10u] |
                     ((uint16_t)full[HIST_BASE_ADDR + 11u] << 8)),
          persist_crc16(&full[HIST_BASE_ADDR], 10u));
    TT_EQ(full[HIST_BASE_ADDR + 12u], 0xFFu);   /* and not a byte more */
}

/* Knocks is part of the record: a drive whose knocks alone moved is a
 * changed record, by the interval's rule like any other. */
static void test_the_knocks_alone_are_a_change(void)
{
    hist_store_t h;
    hist_record_t prev, d = drive(100u, 70u);

    full_erase();
    (void)hist_load(&h, &full_be, &prev);
    TT_TRUE(hist_save(&h, &d, 0u));
    TT_FALSE(hist_save(&h, &d, HIST_INTERVAL_MS));          /* unchanged */
    d.knocks = 13u;
    TT_TRUE(hist_save(&h, &d, HIST_INTERVAL_MS));
    d.knocks = 14u;
    TT_FALSE(hist_save(&h, &d, 2u * HIST_INTERVAL_MS - 1u)); /* the interval */
    TT_TRUE(hist_load(&h, &full_be, &prev));
    TT_EQ(prev.knocks, 13u);
}

/* The record version 2.x wrote -- 2.1 is in the car -- was nine bytes: the same six, the sequence
 * number, and the CRC over those seven at 7-8, byte 9 never written. It is
 * not read by 3.0 -- the owner's decision, 18/12/2026: no code for it -- so
 * the first power-up after the flash finds no previous drive rather than a
 * Knocks made of half a checksum, and the first record of the new layout
 * replaces it. */
static void test_a_record_of_the_layout_before_3_0_is_not_a_previous_drive(void)
{
    hist_store_t h;
    hist_record_t prev, d = drive(200u, 70u);
    uint8_t old[9] = { 0x4Cu, 0x05u, 67u, 71u, 104u, 3u, 0u, 0u, 0u };
    uint16_t crc = persist_crc16(old, 7u);
    uint8_t slot, i;

    old[7] = (uint8_t)(crc & 0xFFu);
    old[8] = (uint8_t)(crc >> 8);
    full_erase();
    for (slot = 0; slot < 2u; slot++) {
        old[6] = slot;
        crc = persist_crc16(old, 7u);
        old[7] = (uint8_t)(crc & 0xFFu);
        old[8] = (uint8_t)(crc >> 8);
        for (i = 0; i < 9u; i++) {
            full[HIST_BASE_ADDR + slot * HIST_SLOT_BYTES + i] = old[i];
        }
    }
    TT_FALSE(hist_load(&h, &full_be, &prev));
    TT_EQ(prev.idle_s, 0u);
    TT_EQ(prev.health, HEALTH_UNKNOWN);
    TT_EQ(prev.knocks, HEALTH_UNKNOWN);

    TT_TRUE(hist_save(&h, &d, 0u));
    TT_TRUE(hist_load(&h, &full_be, &prev));
    TT_EQ(prev.idle_s, 200u);
    TT_EQ(prev.knocks, 12u);
}

/* 032 at the drive's end is part of the record: it alone moving is a
 * change. */
static void test_the_adaptation_alone_is_a_change(void)
{
    hist_store_t h;
    hist_record_t prev, d = drive(100u, 70u);

    full_erase();
    (void)hist_load(&h, &full_be, &prev);
    TT_TRUE(hist_save(&h, &d, 0u));
    TT_FALSE(hist_save(&h, &d, HIST_INTERVAL_MS));
    d.adapt1 = 121u;
    TT_TRUE(hist_save(&h, &d, HIST_INTERVAL_MS));
    TT_TRUE(hist_load(&h, &full_be, &prev));
    TT_EQ(prev.adapt1, 121u);
}

static void test_an_empty_drive_is_never_written(void)
{
    hist_store_t h;
    hist_record_t prev, d = drive(0u, HEALTH_UNKNOWN);
    size_t i;
    uint32_t total = 0;

    full_erase();
    (void)hist_load(&h, &full_be, &prev);
    TT_FALSE(hist_save(&h, &d, 1000u));
    for (i = 0; i < sizeof full; i++) {
        total += full_writes[i];
    }
    TT_EQ(total, 0u);
}

/* Under HIST_MIN_IDLE_S of warm idle, or with no grade yet, a drive leaves
 * the previous drive's record where it is (config.h, 0x606; 30/11). */
static void test_a_drive_too_short_to_say_anything_is_not_written(void)
{
    hist_store_t h;
    hist_record_t prev, d = drive(1356u, 67u);

    full_erase();
    (void)hist_load(&h, &full_be, &prev);
    TT_TRUE(hist_save(&h, &d, 0u));             /* the drive before */

    TT_TRUE(hist_load(&h, &full_be, &prev));    /* the next power-up */
    d = drive((uint16_t)(HIST_MIN_IDLE_S - 1u), 70u);
    TT_FALSE(hist_save(&h, &d, 0u));
    d = drive(1u, HEALTH_UNKNOWN);
    TT_FALSE(hist_save(&h, &d, 0u));
    d = drive((uint16_t)HIST_MIN_IDLE_S * 10u, HEALTH_UNKNOWN);
    TT_FALSE(hist_save(&h, &d, 0u));
    TT_TRUE(hist_load(&h, &full_be, &prev));
    TT_EQ(prev.idle_s, 1356u);
    TT_EQ(prev.health, 67u);

    d = drive((uint16_t)HIST_MIN_IDLE_S, 70u);   /* a minute, graded */
    TT_TRUE(hist_save(&h, &d, 0u));
}

static void test_five_minutes_between_writes_and_only_on_change(void)
{
    hist_store_t h;
    hist_record_t prev, d = drive(100u, 70u);

    full_erase();
    (void)hist_load(&h, &full_be, &prev);
    TT_TRUE(hist_save(&h, &d, 0u));             /* the first, at once */
    d.idle_s = 200u;
    TT_FALSE(hist_save(&h, &d, HIST_INTERVAL_MS - 1u));
    TT_TRUE(hist_save(&h, &d, HIST_INTERVAL_MS));
    TT_FALSE(hist_save(&h, &d, 3u * HIST_INTERVAL_MS));   /* unchanged */
}

static void test_the_slots_alternate_and_a_torn_one_falls_back(void)
{
    hist_store_t h;
    hist_record_t prev, d = drive(100u, 70u);

    full_erase();
    (void)hist_load(&h, &full_be, &prev);
    TT_TRUE(hist_save(&h, &d, 0u));             /* slot 0 */
    d.idle_s = 200u;
    TT_TRUE(hist_save(&h, &d, HIST_INTERVAL_MS));   /* slot 1 */
    TT_EQ(full_writes[HIST_BASE_ADDR], 1u);
    TT_EQ(full_writes[HIST_BASE_ADDR + HIST_SLOT_BYTES], 1u);
    TT_TRUE(hist_load(&h, &full_be, &prev));
    TT_EQ(prev.idle_s, 200u);

    /* The ignition goes off in the middle of the newer slot's write. */
    full[HIST_BASE_ADDR + HIST_SLOT_BYTES + 3u] ^= 0x5Au;
    TT_TRUE(hist_load(&h, &full_be, &prev));
    TT_EQ(prev.idle_s, 100u);

    /* And the trip ring's bytes were never touched. */
    TT_EQ(full_writes[0], 0u);
    TT_EQ(full_writes[HIST_BASE_ADDR - 1u], 0u);
}

int main(void)
{
    printf("test_persist\n");
    TT_RUN(test_crc_known_vector);
    TT_RUN(test_virgin_eeprom_is_not_an_error);
    TT_RUN(test_write_then_read_back);
    TT_RUN(test_invalid_tank_flag_survives);
    TT_RUN(test_newest_of_many_wins);
    TT_RUN(test_sequence_number_wraps);
    TT_RUN(test_torn_write_falls_back_to_the_previous_record);
    TT_RUN(test_a_single_bit_flip_is_caught);
    TT_RUN(test_wear_is_spread_evenly_over_100000_cycles);
    TT_RUN(test_save_respects_the_interval);
    TT_RUN(test_save_skips_when_nothing_changed);
    TT_RUN(test_save_writes_nothing_onto_a_virgin_part);
    TT_RUN(test_the_first_real_value_is_not_delayed);
    TT_RUN(test_distance_alone_is_enough_to_be_saved);
    TT_RUN(test_a_known_tank_level_is_enough_to_be_saved);
    TT_RUN(test_a_virgin_part_has_no_previous_drive);
    TT_RUN(test_a_drive_survives_the_next_power_up);
    TT_RUN(test_the_knocks_alone_are_a_change);
    TT_RUN(test_a_record_of_the_layout_before_3_0_is_not_a_previous_drive);
    TT_RUN(test_the_adaptation_alone_is_a_change);
    TT_RUN(test_an_empty_drive_is_never_written);
    TT_RUN(test_a_drive_too_short_to_say_anything_is_not_written);
    TT_RUN(test_five_minutes_between_writes_and_only_on_change);
    TT_RUN(test_the_slots_alternate_and_a_torn_one_falls_back);
    return TT_SUMMARY();
}
