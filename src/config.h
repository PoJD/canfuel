/* config.h -- every constant and switch of the converter in one place.
 *
 * Nothing here may depend on the PIC. The pure core (decode.c, compute.c,
 * txframes.c) includes this file and must stay compilable with gcc.
 *
 * Units are spelled out in every name because the whole core works in scaled
 * integers, not floats: an 8-bit PIC at 16 MHz has no floating point unit and
 * the accumulators have to be exact anyway.
 *
 *   _UL   microlitres          _MM   millimetres
 *   _MMH  0.001 km/h           _CNM  0.01 Nm
 *   _D    tenths (0.1 of the named unit)
 *   _C    hundredths (0.01 of the named unit)
 */
#ifndef CONFIG_H
#define CONFIG_H

/* --- CAN identifiers ---------------------------------------------------- */

/* Incoming, from the car. Documented in docs/firmware/can-decoding.md. */
#define CAN_ID_SPEED            0x1A0u  /* road speed + validity gate       */
#define CAN_ID_WHEELS           0x4A0u  /* the four wheels' speeds (10.0)   */
#define CAN_ID_ENGINE           0x280u  /* rpm, throttle, load, torque      */
#define CAN_ID_COOLANT          0x288u  /* coolant temperature              */
#define CAN_ID_TANK             0x320u  /* fuel level, reserve lamp, doors  */
#define CAN_ID_OIL              0x420u  /* oil temperature                  */
#define CAN_ID_FUEL             0x480u  /* the fuel counter; assume no rate */
#define CAN_ID_TEL_FAST         0x6B4u  /* the ECU's own, image ...-tel9: every pass */
#define CAN_ID_TEL_CYL          0x6B5u  /* a cylinder a pass                */
#define CAN_ID_TEL_REST         0x6B6u  /* the rest, by pages               */
#define CAN_ID_CYL              0x6B2u  /* the idle's four bytes, image ...-tel6 */

/* Outgoing, ours. Free on this bus -- see docs/firmware/frames.md. */
#define CAN_ID_TX_FUEL          0x600u  /* 100 ms */
#define CAN_ID_TX_ENGINE        0x601u  /* 100 ms */
#define CAN_ID_TX_TRIP          0x602u  /*   1 s  */
/* 0x603, our diagnostics, is sent no more since 10.0 (below). */
#define CAN_ID_TX_HEALTH        0x604u  /*   1 s  idle, the pull's knocks, Tire */
#define CAN_ID_TX_ROUGH         0x605u  /*   1 s  roughness                 */
#define CAN_ID_TX_MISF          0x606u  /*   1 s  misfires                  */
#define CAN_ID_TX_KNOCK         0x607u  /*   1 s  knock                     */
#define CAN_ID_TX_LAMBDA        0x608u  /* 100 ms lambda                    */
#define CAN_ID_TX_DRIVE         0x609u  /*   1 s  this drive                */
/* 0x60A, the previous drive, is sent no more since 4.0 (the display had no
 * row for it, and the bytes paid for 0x60B); its record is still written. */
#define CAN_ID_TX_AIR           0x60Bu  /* 100 ms air, plate, spark, intake, fault, supply */

/* --- 0x603, the diagnostic frame: gone since 10.0 ------------------------ */

/* THE OWNER, 30/12/2026: dropped for the program memory it took, 456 bytes,
 * and because nothing it could say had ever been needed in the car; "keep it
 * in a comment, in case we want it back". From 1.0 to 9.1 it went out once a
 * second, WHILE JP1 (DBG_EN) WAS FITTED, on slot 37 (free now): our own state,
 * nothing off the bus, and so the one frame that did not go to nought on a
 * quiet one. The code is in git, `git show ad951ce:src/txframes.c` and the
 * same commit's main.c (diag_flags(), tx_fail, rx_lost, uptime_s), hal_sys.c
 * (hal_sys_reset_cause()) and config.h, which had the reasons. Its layout, the
 * second one (3.0):
 *
 *   b0  ECAN receive error counter, RXERRCNT
 *   b1  ECAN transmit error counter, TXERRCNT
 *   b2  RxLost: the passes since power-up in which the receive FIFO
 *       overflowed outside an EEPROM write, saturating at 255
 *   b3  0x01 CAN_OK        hal_can_init() reached its mode
 *       0x02 SILENT        a silent build
 *       0x04 UNHEALTHY     latched: an error counter off nought or an
 *                          overflow, ever, since power-up
 *       0x08 DATA_LIVE     frames are arriving
 *       0x10 PERSIST_OK    persist_load() found a record
 *       0x20 UNHEALTHY_NOW the same fault, now, with LED_FAULT_HOLD's hold
 *   b4  bits 4-0 why the part last started, of RCON and STKPTR: 0x01
 *       power-on, 0x02 brown-out, 0x04 watchdog, 0x08 a RESET instruction,
 *       0x10 the stack; 0 an MCLR reset; bits 7-5 the layout, 2
 *   b5  hal_can_send() refusals since power-up, saturating
 *   b6-b7  uptime, seconds, high byte first, saturating
 *
 * WHAT IS LEFT OF IT IS THE LED, JP1's as before (main.c, leds_update()):
 * LED_CAN blinks at 2.5 Hz while an error counter is off nought or the FIFO
 * has just overflowed. An overflow is an instant, and a 100 ms blink is not
 * something anybody can see, so it is held: the hold counts down once per
 * TX_FAST_MS, so fifteen of them is 1.5 s, and the light goes out by itself
 * when the bus recovers -- the counters walk back to nought on their own
 * (measured, from 128). */
#define LED_FAULT_HOLD          15u

/* --- the engine-health frame, 0x604 ------------------------------------- */

/* VERSION 3.0, RE-CUT 19/12/2026: THE CONVERTER READS THE ECU'S OWN FRAMES --
 * after 7.0 the three of an image ending in -tel9 (below, "the ECU's own
 * frames"). Each cylinder's roughness (VCDS 202), its
 * misfires and its knock retard come from there, named by the ECU itself,
 * and so do the lambda controller, both probes and 032. What the converter
 * used to estimate from 0x280's timing -- the stroke share, the dips as
 * misfires, the knock retard from b4 - b1, the start -- is gone; IdleHealth
 * stays, graded from 0x280 as before. docs/firmware/frames.md has the
 * layouts of 0x604 to 0x609 and 0x60B and what each figure means.
 *
 *   b0  IdleHealth   0-200, 100 = the engine before the repair
 *   b1-b4  Knock1-Knock4  the knocks the ECU decided on each cylinder in the
 *                    pull running or the last one (10.0; below, "the knock
 *                    frame"). IdleSec, MisfIdle, CylWeak and WeakBy until
 *                    then, which no page of the display had
 *   b5  Load         the ECU's load in VCDS's per cent, 0-100, the last
 *                    second's (version 4.0; the raw A6 until then)
 *   b6  Tire         0 no tyre soft, 1-4 the wheel (10.0; below, "the
 *                    tyres"). Learn from 6.0 to 8.0, then free
 *   b7  HEALTH_FLAG_* in bits 4-0, HEALTH_LAYOUT_VERSION in bits 7-5
 *
 * ⚠ **255 IS "NOT KNOWN" EVERYWHERE INSIDE, AND ZERO NEVER IS.** A grade of
 * zero is a perfectly smooth engine, the one wrong answer that will be
 * believed, so every field that is not known yet holds 255 rather than zero,
 * and the raw fields saturate at 254 to keep 255 unambiguous. On the wire
 * the same field is one up and "not known" is 0 (WIRE_BIAS, below), so the
 * whole frame is zero while the bus is quiet, as the other frames are. */
#define HEALTH_LAYOUT_VERSION   1u     /* 1 for every layout of the re-cut 3.0 */
#define HEALTH_VERSION_SHIFT    5u
#define HEALTH_UNKNOWN          255u
#define HEALTH_SAT              254u

/* LOAD, 0x604 b5, IN VCDS'S PER CENT (version 4.0; the owner, 19/12/2026:
 * the raw A6 read 29 at a warm idle where VCDS shows 20 %). The ECU's own
 * rule (aqyecu's tools/loadaxis.py) is 100 x A6 / D, A6 and D a hundredth of
 * its two words, the load the maps read (CA90) and the cap on it (CA92,
 * which moves with the air's density, so no constant stands in for it).
 * 0x6B6's page 0 brings both, so the hundredths are not taken: over the
 * second, 100 x (the sum of the load) / (the cap x the pages), rounded, never
 * above LOAD_PCT_MAX (VCDS's field is 255 from A6 = D up). Not known with no
 * page, and with no cap: the engine stopped (the cap 0). Checked against a
 * warm stop (aqyecu's 94): cap 14,894, A6 29 -> 20 %, VCDS 037.2
 * 19.9-21.4 %. */
#define LOAD_PCT_MAX            100u

/* ON THE WIRE, "NOT KNOWN" IS ZERO, AND EVERY READING IS ONE UP (version 3.0;
 * the owner's decision, 18/12/2026). Inside the firmware a figure byte of
 * 0x604 to 0x609 is what is said above -- HEALTH_UNKNOWN where not known,
 * its reading saturating at HEALTH_SAT.
 * txframes.c adds WIRE_BIAS to every such byte as it assembles the frame,
 * and the TRI takes one unit off again: 255 wraps to 0, so every "not known"
 * on the display is the row's lowest figure, and a quiet bus, zero in every
 * byte of every frame, reads "not known" on these rows too.
 *
 * A row scaled in tenths cannot reach -1 with one unit, so it is biased by
 * ten (the drive's MisfIdle): its reading saturates at 24.5 a minute. A signed
 * 16-bit figure (Rough1-4, Lambda) is not biased: its "not known" is 0x8000,
 * TEL_S16_UNKNOWN, the row's lowest figure, and a reading stops one above.
 * IdleMin (0x609 b0) is a duration that is always known, zero on a
 * quiet bus, and is sent as it is; so are the flags. */
#define WIRE_BIAS               1u
#define WIRE_BIAS_TENTHS        10u

#define HEALTH_FLAG_IDLING      0x01u   /* IdleNow: settled idle, the grade steps */
#define HEALTH_FLAG_DATA_LIVE   0x02u   /* Live: frames are arriving right now  */
#define HEALTH_FLAG_BAND1       0x04u   /* the ECU's crank wheel band 1 learnt,
                                         * every 0x6B5 of the last second      */
#define HEALTH_FLAG_COUNTING    0x08u   /* misfire detection on, the same      */
#define HEALTH_FLAG_MISF_VALID  0x10u   /* both: the last second was counting  */

/* THE GRADE. The constants are carried over from tools/idledips.py VERBATIM
 * and are frozen there, with a test whose only job is to fail if they move:
 * the 100 point of the index is the engine before the repair, and that engine
 * no longer exists, so nothing can re-anchor the scale. test_idledips.py also
 * reads this file and fails if the two disagree.
 *
 * The measure is the step between one firing event and the next,
 * max(0, |delta rpm| - ROUGH_DEADBAND_RPM), averaged by a first-order filter
 * over 2**ROUGH_SHIFT firing events -- about 9.7 s of warm idle. It is taken
 * once per CHANGE of 0x280's speed field and not once per frame, because the
 * field is held for three or four frames at idle and the hold length moves
 * with engine speed (docs/firmware/can-decoding.md, trap 6). acc >> ROUGH_OUT_SHIFT is
 * 1/32 rpm, a pure shift. */
#define ROUGH_DEADBAND_RPM      3u
#define ROUGH_SHIFT             8u
#define ROUGH_OUT_SHIFT         5u
#define IDLE_ROUGH_100          64u     /* 2.00 rpm; measured 2.12, see idledips */
#define IDLE_INDEX_MAX          200u

/* THE SETTLED IDLE (version 7.5; the owner, 24/12/2026: IdleHealth is moved
 * by the car pulling away and by its coming to a stop, and is to say neither)
 * -- which steps are graded, and when the display is shown them. The engine's
 * settled idle and nothing of the car's arriving or leaving; the grade itself
 * and its scale are as they were. Idle is STANDSTILL_MMH and THROTTLE_REST from
 * the torque rule, the same two definitions and not copies of them. The
 * measurements are aqyecu's 114 captures `19` to `132`, 712 warm stops, each
 * figure in points of IdleHealth against the same stop's own level.
 *
 * SETTLED is IDLE_SETTLE_MS of QUIET, not of elapsed time. A first-order
 * baseline follows engine speed from the moment the gate opens, over
 * 2**IDLE_BASE_SHIFT frames (2.7 s), and two things restart the delay:
 *
 *   IDLE_TRIP_RPM  the speed so far under its baseline: the descent from
 *                  driving speed, whose tail a fixed delay grades on every
 *                  stop longer than the delay (idledips.dips_cheap() has the
 *                  measurement);
 *   IDLE_OVER_RPM  the baseline so far over the speed the ECU itself is
 *                  holding the engine to (0x288 b5): after an arrival it hangs
 *                  there for up to 25 s, and a step graded while it stands 15 to
 *                  80 rpm over its rest is 11 to 39 points rougher. A warm
 *                  idle's own baseline stands 17 rpm over the target (99 % of
 *                  the time under 26, under this limit in all but 0.05 %).
 *
 * Four seconds, not the three of 7.4 and before: after an engine start the
 * strokes of the fourth second are 90 points over the idle's level, of the
 * fifth 39. Settled stays settled until the gate shuts. IDLE_STAND_MS AFTER
 * THE CAR STOOD STILL IT IS SETTLED WHATEVER THE ENGINE DOES: a cold engine
 * and one with the A/C on stand over that limit 8 and 6 % of the time, and one
 * with a dead cylinder is never quiet -- pulled up with an injector cut, four
 * captures of six read "not known" for as long as the cut lasted; now they
 * read 200 after 28 s.
 *
 * THE FIGURE SHOWN IS THE GRADE OF IDLE_TICK_MS TO TWICE THAT AGO. The clutch
 * takes hold while the car still stands: over 258 departures the strokes of
 * the last half second are 50 points over the stop's level, of the one before
 * 18, and from 2.5 s back nothing is seen. So once a tick the figure that
 * waited is shown and the grade's waits in its place; when the gate shuts the
 * waiting one is thrown away and the grade begins again from the figure shown
 * -- which stands through the drive and into the next stop, as before, but
 * clean. A stop too short to be settled for two ticks leaves it as it was.
 *
 * A FALL OF IDLE_DROP_RPM under the baseline in a settled idle is the clutch
 * bitten early, with the car standing on for seconds more: of 87 such falls 63
 * ended in the car leaving or the pedal within ten seconds, while a misfire is
 * 24 to 39 rpm deep and a cylinder cut dead 50 to 60. The next tick then waits
 * IDLE_DROP_MS: the figure shown stands, and what came after the fall counts
 * only if the car is still there. Once between two ticks, so an engine that falls
 * so by itself is still followed, a figure every IDLE_DROP_MS.
 *
 * WHAT IT GIVES, the rule of 7.4 against this one:
 *
 *   the figure carried off as the car moves, over its stop's
 *   own level, mean                                             +4.0   -1.3
 *   ... by more than 15 points, of the stops                    14 %    2 %
 *   the first 30 s of a stop, over its own level, mean         +10.2   +5.7
 *   releases 6 to 11 of the ECU's image, 230 min of warm
 *   standing, shown at 60 or over                              3.9 %  2.7 %
 *   ... in the first minute of a stop                           17 %    8 %
 *   ... the median                                               45     45
 *
 * What it costs: a figure two to four seconds older; the first one of an
 * engine start after 12 quiet seconds in one stand and not 7; a stop's own
 * after 8 s at the best, on the car usually about 20; an engine that turns half
 * as rough again is half shown after 9 s and not 6. Every neighbour of these
 * numbers (settle 3-5 s, over 32-48, standing 15-30 s, the tick 1.5-3 s, a fall
 * of 60-100, its wait 10-14 s) reads the same within a few tenths: they are
 * DECISIONS inside a flat valley, not a fit. */
#define IDLE_BASE_SHIFT         8u
#define IDLE_TRIP_RPM           20u
#define IDLE_OVER_RPM           40u
#define IDLE_SETTLE_MS          4000u
#define IDLE_STAND_MS           20000u
#define IDLE_NO_TARGET          0xFFu   /* no 0x288 yet: 2,550 rpm             */
#define IDLE_TICK_MS            2000u
#define IDLE_DROP_RPM           80u
#define IDLE_DROP_MS            12000u

/* THE GRADE'S FIRST SECONDS (the owner, 18/12/2026: "ideally 5 s"; until
 * then IdleHealth waited 30 s, because a filter that starts from zero reads
 * HEALTHY until it has converged). The filter starts as a plain mean, which
 * reads the right level from its first step and only gets quieter: the first
 * IDLE_FIRST_STEPS steps of a start are summed, the next as far as
 * 2**ROUGH_SHIFT go through the filter of half the length (shift
 * ROUGH_SHIFT - 1, read doubled), and at 2**ROUGH_SHIFT the accumulator is
 * doubled into the grade's own filter -- shifts by constants only. The grade
 * is known from IDLE_FIRST_STEPS steps, about 4.8 s of settled idle, and shown
 * two ticks later (above). MEASURED (aqyecu's corpus, 128 warm stops of a
 * minute or more, 57 captures, against the minute's mean, a stop grading
 * 45-101): 5 s of steps are a median 9 and a 90th percentile 28 points out,
 * 20 s 8 and 17, from about 40 s 5 and 12. A DECISION: a noisier first figure
 * over none for half a minute. tools/idledips.py IdleTrack is the oracle. */
#define IDLE_FIRST_STEPS        128u
#if IDLE_FIRST_STEPS != (1u << (ROUGH_SHIFT - 1u))
#error "IDLE_FIRST_STEPS must be half of 2**ROUGH_SHIFT: the gears are shifts."
#endif

/* --- the ECU's own frames, 0x6B4 to 0x6B6, and the figures made of them -- */

/* WHAT ARRIVES (aqyecu's ecu/frames.md and its ecu/m59bus.py, LAYOUT; an
 * image whose recipe ends in -tel9). THE ECU'S OWN CELLS, EACH ONCE, a word
 * low byte first; b0's low half the ECU's burst counter, 0-15, in all three:
 *
 *   0x6B4   every pass, 10 ms: b0 bit 6 misfire detection NOT counting
 *           (014.4 "deaktiv."), b1-2 the air by the air mass meter, b3 the
 *           throttle plate, b4 the last cylinder's spark, b5 the front probe,
 *           b6-7 the lambda controller
 *   0x6B5   every pass, a cylinder a pass, the counter mod 4 + 1: b0 bit 7
 *           the crank wheel's band 1 learnt, b1-2 its roughness (a signed
 *           word; / 256 in units of the misfire threshold), b3 its misfire
 *           counter (the low byte; the ECU clears it every 1,000
 *           revolutions), b4 its knock retard (0.75 degCA a step), b5-6 the
 *           knock sensor's level and b7 the fuel factor (neither read here)
 *   0x6B6   every second pass, b0's high half the page: page 0 every 40 ms,
 *           pages 1 to 8 in turn between them, 320 ms each (to 9 from
 *           release 11, 360 ms each; to 10 from release 16, 400 ms each --
 *           page 10, the converter's test, is passed over here; to 12 from
 *           release 19, 480 ms each, and 13 from release 20, 520 ms)
 *     page 0  b1-2 the load the maps read (A6 a hundredth of it), b3-4 the
 *             cap on it, b5 the rear probe
 *     page 1  b1 the altitude factor (128 = 1.0), b2 the intake air, b3 the
 *             ECU's supply, b4 032.1 (a signed byte), b5 032.2 (128 = 0 %)
 *     page 2  b1-2 the idle regulator (055.2), b3-4 the idle's learnt air
 *             (055.3) -- both centred on 0x8000, 0.00054 g/s a count -- and
 *             b5 the ECU's switch inputs, bit 0 the A/C asked for (below,
 *             "the idle's air")
 *     page 6  the fault memory (below, "the cells of 0x60B")
 *     page 9  from release 11: b1-b4 the image's own four idle bytes,
 *             cylinders 1, 3, 4, 2 (below, "the idle's four bytes")
 *     page 11 from release 19: the knocks the ECU decided, a cylinder a page
 *             (below, KNOCK)
 *
 * UNTIL 7.0 THESE FIGURES CAME ON 0x6B0 AND 0x6B1 (images from -tel2 to
 * -tel8), four pages of cells a pass apart. Neither is read any more (the
 * owner, 23/12/2026: the clean frames before the old images): with such an
 * image in the ECU every figure below is "not known".
 *
 * A LOST FRAME is a step of 0x6B4's counter other than one, mod 16: counted,
 * never filled in. Every figure is made of the frames that came. An EEPROM
 * write loses several (docs/firmware/timing.md).
 *
 * NOT KNOWN: no 0x6B4 for TEL_TIMEOUT_MS makes every figure from the three
 * "not known" -- the engine off, an ECU without the frames, bus-off. A
 * DECISION: 500 ms is fifty of them; the same as
 * DATA_TIMEOUT_MS for the bus. Nothing falls back on the old estimates.
 *
 * THE SECOND. Everything once a second is closed by compute_tel_second(),
 * called from the 0x604 slot (and by the replay on the log's clock): the
 * last second is the frames since the last call. A second is
 *
 *   IDLE      when it had both a 0x6B4 and a 0x6B5, every 0x6B4 came with the pedal at
 *             rest, engine speed TEL_IDLE_MIN_Q4..TEL_IDLE_MAX_Q4 (500 to
 *             1,150 rpm, the 0x605 gate of 2.1: standing or crawling) and
 *             every 0x6B5 band 1 learnt (the owner, 18/12 night: "only the learnt crank
 *             wheel")
 *   COUNTING  when it had both and every 0x6B4 said the detection counts
 *             and every 0x6B5 band 1 learnt: with band 1 unlearnt the ECU's idle threshold is 10
 *             instead of 4-5 and a dead cylinder reads under it (aqyecu's
 *             `85`); only counting seconds enter a misfire window, sum or
 *             mean, the rest are left out, not counted as zero (the owner)
 *   WARM      with the oil at HIST_WARM_OIL_C100 at its close
 *
 * ROUGHNESS, 0x605 (version 5.1): each cylinder the mean of every value
 * received in the last TEL_SHOW_S seconds, in hundredths of the ECU's unit,
 * signed; no value for a cylinder in them: TEL_S16_UNKNOWN. Until 5.1 the
 * last second's alone (the owner, 21/12/2026: "a 1 s value jumps too much
 * to read; 5-10 s, yet a few seconds of one cylinder's weak strokes must
 * still show"). MEASURED on aqyecu's 94, 98, 99, 100 and 101, their warm
 * stops, four cylinders: the shown figure moved 0.33 a second on average
 * with the second's mean, 0.07 with five seconds', 0.04 with eight; one
 * cylinder raised by 1.0 for three seconds, put 60 times into each stop,
 * rose clear of the figure's own scatter (the 99th percentile of its
 * distance from its minute's median) 98 % of the time with one second, 90 %
 * with five, 51 % with eight, 31 % with ten -- and raised by 0.5 for five
 * seconds 56, 67, 33 and 21 %. A DECISION: five, the longest window that
 * still shows three seconds; the weakest cylinder by the figure was 3 in
 * 86 % of 100's stop's seconds with one, 98 % with five. A single misfire
 * hardly moves even the second's mean: that is 0x606's. The idle summaries
 * below still take each idle SECOND's own mean, never the window's, so
 * that their seconds stay independent. They take each idle second
 * with all four known: the drive's WeakCyl and WeakBy over its
 * warm ones (a mean of the seconds' means); not known under TEL_WEAK_MIN_S
 * seconds (a DECISION: ten
 * seconds' means, the scatter of one second about +-0.4 a cylinder at a warm
 * idle, aqyecu's `86` and `87`, so the mean of ten about +-0.13, under the
 * 0.3 to 1.0 that set 3 apart there).
 *
 * MISFIRES, 0x606: a rise of a counter is new - old; a fall is a clear,
 * and the rise is new (a DECISION: 256 misfires of one cylinder in the
 * 40 ms between two of its frames is not possible). A lost frame loses nothing,
 * the counter carries it. The rises of a second enter the figures only if
 * it was counting: each cylinder's last TEL_WINDOW_S counting seconds,
 * STANDING OR MOVING SINCE 10.0 (the owner, 30/12/2026: Misf1-4 live on the
 * road too; the idle's alone until then), 0x606 b0-b3, known from the drive's
 * first counting second and never lost again -- through a stretch the ECU does
 * not count they stand; the drive's sum
 * of every counting second (b4-b7), not known before the first; the drive
 * record's, WHICH STAYS THE WARM IDLE'S ALONE, misfires a minute of counting warm idle, 0.1 a minute
 * (MISF_AVG_SCALE), not known under HIST_MIN_IDLE_S of it.
 *
 * KNOCK, 0x607: the four retards, by cylinder. A pull is
 * KNOCK_PULL_THROTTLE held for KNOCK_HOLD_FRAMES 0x280 frames, as since 3.0;
 * PullRetard / PullCyl are the largest retard of any cylinder through the
 * pull running or the last one, and its cylinder; DrvRetard / DrvRetCyl the
 * largest of the drive's pulls (the retard figures only in a pull, the
 * owner); a cylinder is named only for a retard over nought.
 *
 * THE KNOCKS ARE THE ECU'S OWN COUNT SINCE 10.0 (the owner, 30/12/2026: "the
 * ECU's knocks by cylinder on the display"), 0x6B6's page 11, which an image of
 * release 19 or later sends (aqyecu's ecu/frames.md): one cylinder a page, in
 * the firing order, b1 bits 1-0 which (0-3: cylinders 1, 3, 4, 2), b2 its
 * knocks decided by the reference and b3 those by the level outright, two
 * counts that turn over at 256. A cylinder's comes round every 1.92 s, 2.08 on
 * release 20, and a page lost costs nothing: the next one's difference has it.
 *
 *   Knock1-Knock4 (0x604 b1-b4)  the pull running or the last one, from nought
 *       as the next one begins. Each cylinder's first page after the pull
 *       still belongs to it.
 *   Knocks (0x607 b4)            every pull of the drive, the four together.
 *
 * PULLS ALONE, both of them: cylinder 2 is counted low down at pulling away,
 * where the exhaust's own resonance is the suspect, and that would swell the
 * sum (the owner's objection to 9.1's). WHAT THE TWO SECONDS COST: a knock as
 * much as that before the pull is in it, and one at the very end of a pull may
 * be the next one's when that follows within them; the sum has every one once.
 * Saturating at KNOCK_COUNT_MAX. Not known until all four counts were heard
 * once, two seconds in; for good on an image that sends no page 11.
 *
 * TO 9.1 the converter counted for itself, from the retards of 0x6B5: a rise
 * of one step of the control's, through the whole drive, no cylinder named
 * (`git show ad951ce:src/compute.c`).
 *
 * LAMBDA, 0x608, ten a second (the owner: not livelier than the fuel
 * figures): the controller's word less 0x8000, the mean of its values since
 * the last 0x608 (a value every 10 ms), held over a tenth with none; the
 * probes, 032 and the altitude factor as last received. Raw ECU units; the
 * TRI scales them. 032.1 is sent centred on 128, as 032.2 is, so that both
 * stay unsigned bytes on the wire. */
#define TEL_TIMEOUT_MS          500u
#define TEL_IDLE_MIN_Q4         2000u    /*  500 rpm */
#define TEL_IDLE_MAX_Q4         4600u    /* 1150 rpm */
#define TEL_WINDOW_S            60u
#define TEL_WEAK_MIN_S          10u
#define TEL_FAST_NOCOUNT        0x40u    /* 0x6B4 b0: detection not counting */
#define TEL_CYL_BAND1           0x80u    /* 0x6B5 b0: band 1 learnt          */
#define TEL_PAGE_MASK           0xF0u    /* 0x6B6 b0: the page               */
#define TEL_PAGE_SLOW           0x10u    /* page 1: altitude, intake, supply, 032 */
#define TEL_PAGE_IDLE           0x20u    /* page 2: the idle regulator, its learnt air */
#define TEL_PAGE_FAULT          0x60u    /* page 6: the fault memory         */
#define TEL_PAGE_TUNE           0x70u    /* page 7: the tuning's record      */
#define TEL_PAGE_OWN            0x90u    /* page 9: the image's own idle four, the idle's setting */
#define TEL_PAGE_KNOCK          0xB0u    /* page 11: a cylinder's knocks     */
#define TEL_LOAD_A6             100u     /* the load's word over the maps' A6 */
#define TEL_S16_UNKNOWN         (-32768)
#define TEL_S16_MIN             (-32767)
#define TEL_ROUGH_N_MAX         255u     /* values a second, a cylinder     */
#define TEL_SHOW_S              5u       /* 0x605's window, seconds         */
#if TEL_SHOW_S * TEL_ROUGH_N_MAX * 32768UL > 0xFFFFFFFFUL / 100UL
#error "TEL_SHOW_S: |the window's sum| x 100 must fit 32 bits (compute.c, rough_mean)."
#endif
#define MISF_AVG_SCALE          600u    /* 0.1 events a minute: 60 s x 10    */

/* --- the drive's summary, 0x609 ------------------------------------------ */

/* A SUMMARY OF EVERY DRIVE. The owner's request, 22/11/2026, re-cut with
 * version 3.0 on the ECU's frame: a handful of numbers per drive that he
 * can report, so that drives can be compared without a capture. A drive is
 * one power-up of the converter, i.e. one ignition cycle; an engine restart
 * inside it does not start a new one.
 *
 *   IdleS     seconds of warm settled idle (the 0x604 gate and settle
 *             rule, oil at HIST_WARM_OIL_C100), saturating at 65535; on the
 *             wire IdleMin, whole minutes
 *   Health    the mean of IdleHealth, the figure shown, one sample every
 *             IDLE_TICK_MS of warm settled idle once it is known (one a
 *             second to version 7.4)
 *   MisfIdle  misfires a minute of counting warm idle, all four, 0.1 units;
 *             not known under HIST_MIN_IDLE_S of it (Misf until 7.0)
 *   Misf      the whole drive's misfires, all four, a count: every counting
 *             second, idle or not, cold or warm -- the sum of 0x606's
 *             DrvMisf1-4 (the owner, 23/12/2026); not known before the first
 *   WeakCyl   the cylinder with the highest mean roughness over the drive's
 *             warm idle seconds, and WeakBy its mean less the four's
 *
 * 255 is "not known" in each, 0 on the wire. 0x609 is this drive's, live,
 * FROM ZERO AT EVERY POWER-UP (the owner, 22/11/2026)
 * (docs/firmware/frames.md):
 *
 *   b0  IdleMin   b1  Health   b2  MisfIdle   b3  Misf   b4  WeakBy
 *   b5-b6   Learn, a word, one up (9.0; below, LEARN_*): not of the drive,
 *           here because its four digits are over 0x604 b6's 255 (free, 0,
 *           from 7.0; b3, b5 and b6 were Knocks, Adapt1 and Adapt2 until
 *           then, copies of 0x607 b4 and 0x608 b4-b5)
 *   b7  bit 1 Live, bits 4-2 WeakCyl (1-4, 0 not known),
 *       bits 7-5 HIST_LAYOUT_VERSION
 *
 * THE PREVIOUS DRIVE IS KEPT NO MORE (version 4.0). Until then the summary
 * was written to the EEPROM (two slots of sixteen bytes from 768, at most
 * once in five minutes) and sent at the next power-up as 0x60A, in 0x609's
 * layout. The display had no row for 0x60A (the 63-row limit, mfd15's
 * docs/sensors.md), and the record's code was what paid for 0x6B1 and
 * 0x60B in a program memory that was all but full: `git show
 * 3be0b4a:src/persist.c`, version 3.0's, has it. */
#define HIST_WARM_OIL_C100      8500    /* oil at 85 C                       */
#define HIST_MIN_IDLE_S         60u     /* a minute of warm idle, at least   */
#define HIST_LAYOUT_VERSION     1u
#define HIST_FLAG_DATA_LIVE     0x02u   /* frames are arriving right now     */
#define HIST_WEAKCYL_SHIFT      2u

/* --- the knock frame, 0x607, the lambda frame, 0x608 -------------------- */

/* KNOCK_PULL_THROTTLE: 0x280 b5 with the pedal on the floor reads 217-218;
 * 205 leaves margin. KNOCK_HOLD_FRAMES: about a second of 0x280 frames at
 * full throttle before a pull is read, so that a stab at the pedal is not
 * one (as since 3.0). KNOCK_COUNT_MAX: Knocks saturates at 254. */
#define KNOCK_PULL_THROTTLE     205u
#define KNOCK_HOLD_FRAMES       100u
#define KNOCK_COUNT_MAX         254u
#define KNOCK_FLAG_PULL         0x01u   /* PullNow: a pull is being read     */
#define KNOCK_FLAG_LIVE         0x02u   /* Live: the ECU's frame is arriving */
#define LAMBDA_FLAG_LIVE        0x02u   /* Live: the ECU's frame is arriving */

/* --- the idle's four bytes, 0x6B2, onto 0x607 as CylConfig (version 5.0) - */

/* WHAT ARRIVES (aqyecu's ecu/m59tel.py, `status6`; an image whose recipe
 * ends in -tel6): the status of the four low-speed fuel factors the ECU
 * uses, every 160 ms, before the start and with the engine running:
 *
 *   b0     the high nibble the format, 6; bits 1-0 whose the four are
 *          (the image's, a request's for this key cycle, saved, the image's
 *          after a record that did not hold); bit 2 locked, bit 3 the last
 *          request refused
 *   b1     the ECU image's release, 1 to 255
 *   b2-b5  the four factor bytes, cylinders 1, 3, 4, 2
 *   b6     the last request's number
 *   b7     CRC-8 over b0 to b6: polynomial 0x07, from 0, not reflected
 *
 * WHAT GOES OUT: ONE NUMBER OF FOUR DIGITS, cylinders 1, 2, 3, 4 from the
 * left, a digit for each byte: ITS STEP FROM THE IMAGE'S OWN BYTE -- 5 is
 * that byte, 6 one step richer ... 9 four AND MORE, 4 one
 * leaner ... 1 four AND MORE (version 6.0; the owner, 21/12/2026: "the four
 * corrections, as they move"; "and more" from 9.1, below).
 *
 * WHICH FOUR ARE THE IMAGE'S OWN (version 7.3; the owner, 24/12/2026: 5555
 * always the image's own): release CYL_OWN_RELEASE and later say them,
 * 0x6B6's page 9, and the digits count from those -- "not known" until the
 * page came (360 ms; 400 from release 16), never a number counted from a guess; a byte of 0
 * there is no byte. An earlier release sends no such page: from set B, 128 /
 * 128 / 138 / 134 on 1 / 2 / 3 / 4, which releases 4 to 10 bake in (release 2's
 * own 130 / 128 / 136 / 134 reads 7535). To 7.2 every release was counted
 * from B: release 11's own 131 / 127 / 136 / 134 read 8435.
 *
 * Any byte, odd or
 * even, CYL_REACH either side of the image's own has its digit: the trim of
 * an image ending in -tel8 steps by one byte, and to the ECU's release 12
 * never further than that from the image's own (aqyecu's ecu/README.md,
 * *The idle's bytes trimmed by the ECU*).
 *
 * FURTHER THAN THE REACH IS 1 OR 9 (version 9.1; the owner, 26/12/2026: the
 * ECU's release 13 trims six steps either way, and the number stays the
 * four digits it is). A byte under the reach reads 1 and one over it 9, so
 * each of the two stands for CYL_REACH steps and for more -- which of them,
 * the digit does not say. THE SUM TELLS IT (his): the trim moves one byte
 * up and another down, so its four steps add to nought and the four digits
 * to 20; where they do not, a cylinder is past its digit by what is
 * missing. Only for a byte the ECU takes, CYL_BYTE_LOW to CYL_BYTE_HIGH
 * (aqyecu's cylfuel.LOWEST, HIGHEST: a request's and the trim's own
 * bounds): one outside them and further than the reach has no digit, and
 * the whole number is then "not known" as before -- a status that carries
 * it is no ECU's of ours. To 9.0 every byte further than the reach had
 * none: release 13's trim would have read "not known" at its fifth step.
 * Version 5.0
 * gave a digit to the even bytes 128-140 alone, which a trim stands off
 * most of the time; the owner's 124-140 in steps of two would have kept
 * that fault (a decision, 21/12/2026). It is a LABEL of what the ECU says
 * it uses and nothing is computed from it (the contract was aqyecu's
 * docs/audit/engine-health/AQY-tel6-CylConfig.md, its `m59tel.cylconfig`
 * 5.0's number; this one is the firmware's own).
 *
 * WHETHER THE TRIM RUNS goes out in Learn, 0x609 b5-b6 (0x604 b6 from 6.0
 * to 8.0; the owner, 21/12/2026): one number read digit by digit -- FOUR
 * DIGITS FROM 9.0, EACH 1 OR 2 (the owner, 25/12/2026: the ECU's own learning
 * first, ours behind it; aqyecu's docs/proposals.md E15):
 *
 *   thousands  the crank wheel's band 1, 2 learnt (0x604's own
 *              HEALTH_FLAG_BAND1)
 *   hundreds   the idle's air, 2 learnt (below, "the idle's air")
 *   tens       the trim, 2 running -- the number known, a release from
 *              CYL_TRIM_RELEASE on, the four the ECU's own (source 0); TEMP,
 *              SAVED and FALLBACK hold the trim off
 *   units      the last tooth's law, 2 in force (below, "the last tooth's
 *              law"): a gain in the setting 0x6B6's page 9 says is in force
 *              -- not the one kept, so that an ECU fallen back to none shows;
 *              1 before release LAW_RELEASE, whose page has a 0 there
 *
 * 2222 is all four, the usual reading; 2221 the law switched off; 2122 or
 * 1122 after a write of the ECU. One up on the wire as every figure from
 * 0x604 on, a word for it is over 255; "not known", 0, without 0x6B4. A
 * digit whose own page or status has not come reads 1, the air's 2. To 7.5
 * two digits, 0, 1, 10, 11 (band 1, the trim); in 8.0 three, 111 to 222
 * (band 1, the trim, the air). A number and
 * not bits because the display's row takes one multiplier over a masked
 * field and cannot make 1000 of one bit and 10 of the other.
 *
 * WHEN IT IS KNOWN (decode.c): the frame is eight bytes long, its CRC
 * holds, the format is 6, the release is not 0 and every byte has a digit;
 * and TWO SUCH IN A ROW AGREE in the format, whose they are, the release and
 * the four -- the lock and the request's outcome may differ. THE NUMBER
 * STAYS WHILE ANOTHER WAITS FOR ITS SECOND (aqyecu's docs/proposals.md E13):
 * a status that holds by itself and differs leaves the last number agreed
 * on, and Learn's tens, where they are for the next one to agree with it --
 * and if that one differs again the number is "not known", so that fours
 * taking turns never hold an old one up (a decision, 22/12/2026). A step
 * of the ECU's trim is one such, and to 6.0 each was 160 ms of "not known",
 * a second of it on the display about one time in six. Nothing unconfirmed
 * is shown. The brake's gesture (below) does not go by a number
 * held so: it asks for the two that agree. A status that does not hold by
 * itself and it is "not known" at once, and so is it CYL_AGE_MS after
 * the last one came: the age is measured when a status arrives (one that
 * follows a gap longer than that begins a new run of two) and when 0x607 is
 * put together (decode.h, decode_cyl_seen() and decode_cyl_age()) -- ten times a
 * second since 10.0. The time
 * is the pass's, so a status that waited in the FIFO behind an EEPROM write
 * is taken as up to that write younger than it is. Nothing of it depends on
 * 0x6B4, on JP1 or on the EEPROM.
 *
 * ON THE WIRE: 0x607 b5-b6, a word, the number one up, 0 "not known" -- as
 * every figure from 0x604 on (WIRE_BIAS), and the two bytes were free and
 * 0 before, so an older display file reads the frame as it did. */
#define CYL_FORMAT              0x60u   /* b0's high nibble                  */
#define CYL_FORMAT_MASK         0xF0u
#define CYL_KEY_MASK            0xF3u   /* b0 without the lock, the refusal  */
#define CYL_CRC_POLY            0x07u   /* x^8 + x^2 + x + 1                 */
#define CYL_CRC_BIT6            CYL_CRC_POLY                    /* x^8 back in */
#define CYL_CRC_BIT7            ((CYL_CRC_POLY << 1) ^ CYL_CRC_POLY)   /* x^9 */
#define CYL_OWN_RELEASE         11u     /* the first that says its own four  */
#define CYL_B_1                 128u    /* set B, cylinder 1: digit 5        */
#define CYL_B_2                 128u
#define CYL_B_3                 138u
#define CYL_B_4                 134u
#define CYL_REACH               4u      /* a digit's reach: 1 to 9 round 5   */
#define CYL_BYTE_LOW            124u    /* the bytes the ECU takes: further  */
#define CYL_BYTE_HIGH           140u    /*   than the reach, 1 or 9 (9.1)    */
#define CYL_SOURCE_MASK         0x03u   /* b0's whose-the-four-are           */
#define CYL_SOURCE_OWN          0u      /* the ECU's own: the trim runs      */
#define CYL_SOURCE_SAVED        2u      /* a SAVE's or a FIX's: the trim off */
#define CYL_TRIM_RELEASE        4u      /* the first release that trims      */
#define LEARN_NONE              1111u   /* Learn with none of the four       */
#define LEARN_BAND1             1000u   /* its thousands: band 1 learnt      */
#define LEARN_AIR               100u    /* its hundreds: the idle's air learnt */
#define LEARN_TRIM              10u     /* its tens: the trim running        */
#define LEARN_LAW               1u      /* its units: the last tooth's law in force */
#define CYL_AGREE               2u      /* statuses alike before it is shown */
#define CYL_WAITING             3u      /* shown, and another waits for its second */
#define CYL_AGE_MS              500u    /* a status older is no status       */

/* --- the idle's air learnt, Learn's hundreds (version 8.0; its units there) */

/* THE OWNER, 24/12/2026: whether the ECU's idle regulator has learnt its
 * air, "the correction under +-0.2 at the idle", as a digit of Learn.
 *
 * WHAT THE ECU DOES (aqyecu's ecu/README.md; its image read, its captures
 * 92 to 132). Its idle regulator (VCDS 055.2) adds to a learnt word (055.3)
 * that is kept over the key and RESET TO 0x8000 BY EVERY WRITE OF THE ECU
 * and by nothing else. The word is learnt only at a warm standing idle --
 * the coolant byte of 0x288 at 178 and over, 85.5 C, the idle 20 s old --
 * and by no more than 512 counts, 0.28 g/s, an idle. So after a write the
 * regulator carries the whole of it, about -1.3 g/s on this engine, and the
 * word takes it over a step a warm stop; learnt, the regulator stands at
 * nought. With the A/C asked for the ECU shows another word and holds the
 * regulator off nought for good: nothing is read then.
 *
 * THE RULE, on 0x6B6's page 2, a page every 480 ms on release 19 and every
 * 520 on release 20 (360 from release 11, 400 from release 16). The rule
 * counts pages, and its three numbers are RELEASE 19's SINCE 10.0: 20, 10 and
 * 60 s there, 22, 11 and 65 on release 20 -- to 9.1 they were release 11's,
 * and would have been 29, 15 and 87 (aqyecu's docs/proposals.md, E14). A page
 * counts while the converter's own idle gate holds (standing, the pedal at
 * rest, the engine turning: idle_grade()) and the A/C is not asked for
 * (b5 bit 0, AIR_AC); any other page starts the idle's count anew and
 * LEAVES THE VERDICT AS IT WAS.
 *   - THE LEARNT WORD AS A WRITE LEAVES IT, 0x8000 or from the ECU's release
 *     18 0x7800, on the idle's second page or later (the first may still show
 *     the word of the A/C's): NOT LEARNT at once, unless an idle of this key
 *     has been judged already. It is judged on like any other word: release
 *     18's own can be right as it stands, and is then said learnt after the
 *     10 s below (10.0; 0x8000 alone, and never judged, to 9.1: behind a
 *     write of release 18 the air read learnt from the first idle);
 *   - nothing on the idle's first AIR_WAIT pages (20 s, the ECU's own
 *     wait) or with the coolant under AIR_WARM_C100 (the ECU's own
 *     threshold);
 *   - LEARNT after AIR_IN_PAGES pages in a row (10 s) with the regulator
 *     within AIR_IN counts of nought: 370 x 0.00054 g/s is the owner's
 *     +-0.20 g/s;
 *   - NOT LEARNT again after AIR_OUT_PAGES in a row (60 s) with it more than
 *     AIR_OUT counts, two of the ECU's steps, UNDER nought. Under only: a
 *     load -- the fan, the lights, the steering, the clutch -- asks for more
 *     air, never for less.
 * BEFORE ANY OF IT, AND OVER THE KEY, IT IS LEARNT (a DECISION): nothing is
 * kept in the EEPROM, and "not learnt" is said on evidence only -- else
 * every short or cold drive and every one with the A/C on would read "not
 * learnt" from end to end. What it costs: a drive after a write in which
 * the word has moved reads "learnt" until a warm stop of 80 s says not.
 *
 * WHAT IT GIVES (aqyecu's tools/idleair.py, the same rule by the clock, its
 * captures 92 to 132): after a write "learnt" at the third to the fifth
 * warm stop of 30 s and more; in 14,000 s of warm idle with the word learnt
 * never "not learnt" by mistake -- the regulator was under AIR_OUT for 5 s
 * at the most there, and for 27 to 53 s with one or two steps still to
 * learn; taken back once, rightly (its 108, the word two steps short).
 *
 * THE PAGES ARE COUNTED, NOT THE CLOCK (a DECISION: two bytes of state
 * and no arithmetic). An ECU image that sends page 2 at another period
 * moves the three times with it: release 16's 400 ms makes them 17, 8 and
 * 50 s. */
#define AIR_AC                  0x01u   /* page 2 b5: the A/C asked for      */
#define AIR_ZERO                0x8000u /* the regulator at nought, and the
                                         * learnt word never learnt          */
#define AIR_OWN                 0x7800u /* the learnt word release 18 and
                                         * later leave behind a write        */
#define AIR_IN                  370u    /* counts: 0.20 g/s                  */
#define AIR_OUT                 1024u   /* counts: two steps of 512, 0.55 g/s */
#define AIR_WARM_C100           8550    /* 0x288 b1 at 178: 85.5 C           */
#define AIR_WAIT                42u     /* an idle's pages before it is read:
                                         * from its 43rd on, 20 s            */
#define AIR_IN_PAGES            21u     /* 10 s                              */
#define AIR_OUT_PAGES           125u    /* 60 s; with AIR_WAIT under 256     */

/* --- the cells of 0x60B (version 4.0) ----------------------------------- */

/* WHAT IS TAKEN, of 0x6B4 and 0x6B6 (above; of 0x6B1 until 7.0). Six cells,
 * and only the fault code is computed:
 *
 *   0x6B4         the air (003.2), as it comes: the ECU sends the meter's own
 *                 word (CD6E), in a steady state equal to the register behind
 *                 VCDS's 003.2 (its 4E), whose scale the display's row has
 *                 kept. The ECU halves the word it stores and makes the load
 *                 of the one before, so the load is the word x 4K / the
 *                 segment's time and 4E the load x that time / 4K; 7.1 took it
 *                 for 2K, halved the word and showed half the air (measured,
 *                 aqyecu's 119). The
 *                 throttle plate (003.3); the last cylinder's spark (003.4)
 *   0x6B6 page 1  the intake air (004.4), taken >> 1 (below); the ECU's
 *                 supply voltage (004.2, 0.07 V a count; the owner,
 *                 19/12/2026: the voltage the ECU sees, on the display)
 *   0x6B6 page 6  b1 the records in the fault memory, 0 to 30; b2 which
 *                 record this frame shows (bits 5-0) and which of its three
 *                 parts (bits 7-6), 255 with none; in part 0 b3-b4 its P-code,
 *                 BCD, the high byte first (P1240 is 12 40)
 *
 * decode.c keeps them as the wire wants them (decode_state_t.tel2, 255 and
 * 0xFFFF "not known" until the frame or the page has come once); txframes.c
 * puts them on 0x60B. NOT KNOWN as everywhere from 0x604 on: 0 on the wire,
 * every figure one up, and everything not known while 0x6B4 is not live
 * (TEL_TIMEOUT_MS).
 *
 * TWO DECISIONS, each so that the display needs only a positive multiplier
 * and an offset (no file of CANchecked's shows a negative initCalc):
 *   - THE INTAKE AIR goes out >> 1, the ECU's own step (VCDS: 1.5 degC x
 *     ((v >> 1) - 32)); the TRI's shift cannot do it after the bias.
 *   - THE SPARK goes out INVERTED, 255 - v, and not one up: the ECU's
 *     0.75 x (96 - v) degBTDC falls as the byte rises. Inverted, "not known"
 *     (255) is 0 by itself, and the TRI reads 0.75 x w - 119.25.
 * A cell at 255 reads "not known": none of them can
 * reach it (the air, a word halved by the ECU, never; the plate's 110 deg, an intake of 142 degC, a spark of -119 deg,
 * a supply of 17.85 V).
 *
 * Every cell is the last one received, sent ten times a second: the ECU
 * sends the air, the plate and the spark every 10 ms, and a mean of ten is
 * not worth the code. A DECISION; a tile too
 * restless to read is the reason to revisit it.
 *
 * 0x60B HAS NO FLAG BYTE, unlike 0x604 to 0x609: its eight bytes are the
 * cells, every one 0 while not known, so a Live bit would say nothing a
 * byte does not (version 4.0, re-cut for the fault code: b7 is the supply).
 *
 * FAULT (the owner, 19/12/2026: which fault, without VCDS). The display
 * shows numbers, and every one of the 99 codes this ECU can file is P0 or
 * P1 and four decimal digits (aqyecu's tools/faultwords.py), so the code
 * goes out as the number without its P -- P0300 is 300, P1240 1240 --
 * a word, one up: 0 not known, 1 the memory empty. With more than one
 * record the code walks through them: each stands FAULT_HOLD_PAGES pages
 * of the fault memory from the frame that brought it, then the next
 * record's is waited for -- a record's code comes once in three of its
 * pages, the record after it three pages on. The fault page comes every
 * 320 ms (80 to 7.0), so 9 pages are 2.9 s: long enough to read a four-digit
 * number. The next record's code is due at 3 + 3n pages with n records, so
 * two faults stand 2.9 s each, three 3.8, five 5.8. A DECISION. The count of records went with it: how many there are is
 * read by watching the codes go round. A record whose entry has no code
 * in the ECU's table sends 0 (aqyecu's ecu/frames.md) and reads as 0 here --
 * none of the 99 entries has none. */
#define FAULT_HOLD_PAGES        9u      /* 4.3 s of fault pages at 480 ms, 2.9 at release 10's 320 */
#define FAULT_WAITING           255u    /* the next record's code awaited    */
#define FAULT_NOT_KNOWN         0xFFFFu /* decode_state_t.fault_bcd, no page */

/* --- the fault memory cleared by the pedal, 0x6B8 (version 4.0) --------- */

/* THE GESTURE (the owner, 19/12/2026: a fault cleared without VCDS). The
 * ignition on, the engine stopped: the accelerator to
 * the floor CLEAR_PRESSES times, released between, all within
 * CLEAR_WINDOW_TICKS of the first -- and ONE frame goes out, "CLRFAULT" on
 * 0x6B8, on which an ECU image from -tel3 on runs its own clearing
 * (aqyecu's ecu/README.md, *The fault memory cleared over CAN*). IT CLEARS
 * WHAT VCDS's 05 CLEARS: the lambda adaptations, the readiness and the
 * misfire counters with the faults. Fault on the display going to 0 is the
 * acknowledgement, and with the memory empty Adapt1 and Adapt2 going to 0;
 * nothing is sent again by itself.
 *
 * One of the three requests of ours that command another unit (the trim's,
 * 6.0, and the law's, 9.0, below, are the others), so it is gated two
 * ways (compute_clear_step()): 0x280 says engine speed 0 and 0x6B4 is
 * arriving. NOT BY A FAULT IN THE MEMORY since 7.1 (the owner, 23/12/2026:
 * the adaptations put back to nought when he wants it, without a fault made
 * for it); to 7.0 an empty memory, or a fault page not read yet, sent
 * nothing. The ECU has a gate of its own: it looks at the frame only before
 * the start.
 *
 * MEASURED (19/12/2026, the owner's car, the engine stopped): three presses
 * without hurry, b5 221 at the floor for 0.8 s each, 35 between them, 4.3 s
 * from the first to the last release. Hence 200 for pressed, 45 for
 * released, and DECISIONS: three presses, and seven seconds rather than
 * five. Looked at once in a tenth of a second, in 0x60B's slot. */
#define CAN_ID_TX_CLEAR         0x6B8u
#define CLEAR_PEDAL_DOWN        200u
#define CLEAR_PEDAL_UP          45u
#define CLEAR_PRESSES           3u
#define CLEAR_WINDOW_TICKS      70u     /* 7 s, in 0x60B's tenths            */

/* --- the ECU's trim switched by the brake, 0x6B8 (version 6.0) --------- */

/* THE GESTURE (the owner, 21/12/2026; aqyecu's docs/proposals.md E10; since
 * 10.0 with the accelerator off the floor, below which the same three presses
 * are the tyres' own, above). The
 * ignition on, the engine stopped, an ECU image that trims (0x6B2's release
 * CYL_TRIM_RELEASE or later, its status known): the brake pedal pressed
 * CLEAR_PRESSES times, released between, all within CLEAR_WINDOW_TICKS of
 * the first (the accelerator's own counts, compute.c gesture_step()) -- and ONE request goes out on 0x6B8 that turns the trim the
 * other way (aqyecu's ecu/README.md, *The idle's bytes trimmed by the ECU*,
 * *The switch over CAN*):
 *
 *   the trim running (source 0, the ECU's own)  -> FIX: the image's own
 *       four saved, set B, the trim off at every start;
 *   the trim off by a SAVE or a FIX (source 2)  -> RESTORE: the image's
 *       own four, the trim on again, what it had learnt forgotten.
 *
 * A SET's TEMP and FALLBACK get nothing (a decision: a SET is the laptop's
 * instrument for one key cycle, FALLBACK a record the ECU could not vouch
 * for -- both are read at the laptop, not undone by a foot). Trim on the
 * display (Learn's tens) is the acknowledgement; nothing is sent again by
 * itself.
 *
 *   b0 'F', b1 the operation, b2-b5 noughts, b6 the number after the one
 *   0x6B2 says was processed last (1 after 255, never 0), b7 CRC-8 over
 *   b0-b6 (CYL_CRC_POLY, from 0) -- the request's own layout.
 *
 * The ECU judges it only before the start and unlocked: in the first 2 s of
 * a key-on after a drive it refuses, and the gesture is made again.
 *
 * THE BRAKE, not the accelerator, so that it can never be the fault
 * memory's gesture (the owner's). 0x1A0 b1 bit 3, BR1_Lichtschalt
 * (can-decoding.md, *The bus byte by byte*): measured pressed in every
 * slowing to a stop of 47, and 0x1A0 measured arriving with the ignition
 * alone (01_ign_only, 08_ign_only_z1); the bit pressed with the engine
 * stopped measured on aqyecu's 114 (22/12/2026, three presses, each seen).
 * Looked at ten times a second, as the accelerator's, so a press
 * has to last a tenth of a second. */
#define TRIM_BRAKE_BIT          0x08u   /* 0x1A0 b1                          */
#define TRIM_REQUEST            0x46u   /* 'F'                               */
#define TRIM_OP_RESTORE         0x63u
#define TRIM_OP_FIX             0x64u

/* --- the last tooth's law switched by the parking brake (version 9.0) --- */

/* WHAT IS SWITCHED (aqyecu's ecu/README.md, *The idle's settings, tried
 * against each other*; its docs/proposals.md E15). The ECU's release 12 fires
 * the idle's spark with the crank's last tooth taken into it, by a setting
 * of 0 to 63 whose bits 1-0 are that law's gain, 0 none. The setting in
 * force is 0x6B6's page 9, b6, with bit 7 up while an order of two settings
 * runs; whether it has a gain is Learn's units.
 *
 * THE GESTURE (the owner, 25/12/2026: a switch with the converter alone).
 * The ignition on, the engine stopped: the parking brake pulled
 * CLEAR_PRESSES times, released between, all within CLEAR_WINDOW_TICKS of
 * the first -- and ONE request STAND goes out on 0x6B8, which the ECU keeps
 * for every later start:
 *
 *   a gain in force  -> a STAND of setting 0, release 11's idle;
 *   none             -> THE IMAGE'S OWN SETTING, WHICH THIS FIRMWARE DOES
 *                       NOT KNOW (version 9.1; the owner, 26/12/2026: no new
 *                       converter for an image's new default). From
 *                       LAW_RESTORE_RELEASE on the ECU takes a RESTORE,
 *                       LAW_OP_RESTORE with noughts behind it, which drops
 *                       whatever is kept: its own setting in force at once
 *                       and at every later start -- release 13's is tooth48
 *                       with the idle's injection ended thirty teeth
 *                       earlier, and the next image's whatever that one
 *                       runs by itself. Release 12 has no RESTORE and is
 *                       asked for its own by name, a STAND of LAW_SETTING,
 *                       tooth48: the one constant of an image left here,
 *                       and of an image that is written and done.
 *
 *   b0 'T', b1 the operation, b2 the setting, b3-b5 noughts, b6 the number
 *   after the last request's in the tuning's record (page 7, b2; the record
 *   counts from 0 at every key), 1 after 255, never 0, b7 CRC-8 over b0-b6.
 *   NOT 0x6B2's number: that is the idle four's, and the ECU ignores a 'T'
 *   whose number is the record's last.
 *
 * Learn's units going over is the acknowledgement; nothing is sent again by
 * itself. Nothing goes out before LAW_RELEASE, while an order runs (the
 * laptop's instrument, and a STAND would end it), or without 0x6B2's status
 * known by two that agree -- which is also how the setting is known: that
 * number is counted from page 9's own four (CYL_OWN_RELEASE), so page 9
 * came. The ECU would take a STAND at the standing idle too; left out, the
 * parking brake is used there every day.
 *
 * THE FIRST 3.5 s ARE NOT LOOKED AT, and it is not a nicety. MEASURED
 * (aqyecu's captures, 19 key-ons with the brake on): the cluster sends the
 * bit as released for its first 2.94 to 2.98 s, brake pulled or not, and
 * then as it is -- a pull nobody made, at every key-on of a parked car, and
 * two real ones behind it would have been three. From the first 0x480, which
 * is when the bus is live here, it comes 2.71 to 2.83 s in; LAW_WAIT_TICKS
 * leaves 0.7 s over it. Counted anew whenever the bus was quiet or the
 * engine turned (compute_t.law_live).
 *
 * 0x320 b1 bit 1, Bremsinfo (can-decoding.md, *The bus byte by byte*).
 * MEASURED: 0x320 comes every 32 ms with the engine stopped as with it
 * running, and the bit was seen to hold for as little as 97 ms, so the
 * cluster does not smooth a quick pull away. Looked at ten times a second,
 * so a pull and a release each have to last a tenth. */
#define LAW_HAND_BIT            0x02u   /* 0x320 b1                          */
#define LAW_WAIT_TICKS          35u     /* 3.5 s, in 0x60B's tenths          */
#define LAW_RELEASE             12u     /* the first that has the law        */
#define LAW_TOOTH_MASK          0x03u   /* the setting's: a gain, 0 none     */
#define LAW_ORDER               0x80u   /* an order of two settings runs     */
#define LAW_REQUEST             0x54u   /* 'T', the tuning's                 */
#define LAW_OP_STAND            0x75u
#define LAW_SETTING             1u      /* tooth48: release 12's own         */
#define LAW_RESTORE_RELEASE     13u     /* the first that takes a RESTORE    */
#define LAW_OP_RESTORE          0x76u   /* the kept setting dropped (9.1)    */

/* --- the tyres (version 10.0) -------------------------------------------- */

/* THE OWNER, 30/12/2026: one figure, Tire, nought by itself, and the number of
 * the wheel whose tyre is soft: 1 the front driver's, 2 the front passenger's,
 * 3 the rear passenger's, 4 the rear driver's (left-hand drive: front left,
 * front right, rear right, rear left).
 *
 * WHAT IS READ. 0x4A0, the brake unit's four wheel speeds, every 7 ms: front
 * left, front right, rear left, rear right, 0.01 km/h (can-decoding.md). A
 * soft tyre rolls on a smaller circle and turns faster. Two axles, each its
 * left wheel against its right, and the figure is THE FRONT'S LESS THE REAR'S:
 * a bend moves both alike and falls out, a tyre moves one.
 *
 * A WINDOW is TYRE_WINDOW of the rear left wheel's speed added up ten times a
 * second, 4.66 km, between TYRE_SPEED_MIN and _MAX (50 to 130 km/h) and with
 * the rear wheels within 1/64 of each other, which leaves the tight bends
 * out -- and no tighter: at 1/128 the gate cuts one side of the bends where a
 * rear tyre is soft, and showed a fifth of that tyre's difference less. The
 * sums of the differences over it are a mean by distance; 2**24 so
 * that dividing by it is a shift.
 *
 * TAUGHT FIRST: the four tyres are never quite the same size, so the first
 * TYRE_TEACH_N windows, some 19 km, are the reference, a quarter of each. It
 * need not be one drive: every window goes into the EEPROM as it closes. Until
 * then Tire is not known.
 *
 * THEN each window against it: over TYRE_LIMIT (131 of 65536, 0.2 %) off, the
 * axle that moved the more is the tyre's, and on it the wheel that turns the
 * faster. TWO WINDOWS RUNNING HAVE TO SAY THE SAME before Tire says it, or
 * takes it back: some 10 km. The verdict and the last window's go into the
 * EEPROM as they change, so short drives add up and a soft tyre is still named
 * at the next key.
 *
 * MEASURED (30/12/2026, twenty unfiltered drives of aqyecu's, 24/9 to 28/12, 76
 * windows). The order of the words: the first two run 0.9 % ahead of the others
 * at hard acceleration and 0.46 % steady, so the front, driven ones; in a left
 * bend by 0x5A0 the first and the third are the slower. The figure stands
 * within 0.04 %, one sigma; the furthest window 0.13 % from any four in a row
 * taken for the reference: at 0.2 % no false alarm in the
 * three months. A wheel put 0.3 % off in the numbers is named rightly in 99
 * windows of a hundred, 0.25 % in 87, 0.2 % in half. GENERAL, NOT MEASURED: a
 * quarter of the pressure gone is some 0.2 to 0.4 %.
 *
 * WHAT IT CANNOT SEE: all four soft alike, both of an axle, anything under 50
 * km/h; and A TYRE BLOWN TOO HARD READS AS ITS NEIGHBOUR ON THE AXLE, which
 * then is the softer of the two.
 *
 * TAUGHT ANEW by the owner: the ignition on, the engine stopped, the
 * accelerator held to the floor and the brake pressed CLEAR_PRESSES times
 * (compute_clear_step(); Tire goes to not known, nothing is sent). After a
 * change of tyres, of the wheels' places, or of the pressures they are kept
 * at. NOT after a soft one is pumped back to where it was, or all four
 * together: the figure comes back by itself.
 *
 * IN THE EEPROM, eight bytes at TYRE_EE_ADDR, over the trip's ring (768 bytes)
 * and clear of 768 to 799, where a board that ran a version before 4.0 has the
 * drive records of those (tyre.h, tyre_kept_t). The last byte checks the seven:
 * a write torn by the key is nothing taught, and the teaching starts again. */
#define TYRE_SPEED_MIN          5000u       /* 50 km/h                       */
#define TYRE_SPEED_MAX          13000u      /* 130 km/h                      */
#define TYRE_TURN_SHIFT         6u          /* the rear pair within 1/64     */
#define TYRE_WINDOW             0x1000000UL /* 2**24 x 0.01 km/h x 0.1 s     */
#define TYRE_TEACH_N            4u
#define TYRE_TEACH_SHIFT        2u          /* 2**2 = TYRE_TEACH_N           */
#define TYRE_LIMIT              131u        /* 0.2 % in 1/65536              */
#define TYRE_EE_ADDR            1008u
#define TYRE_EE_MARK            0xA5u
#if (1u << TYRE_TEACH_SHIFT) != TYRE_TEACH_N
#error "TYRE_TEACH_N must be 2**TYRE_TEACH_SHIFT."
#endif

/* --- which ECAN mode the firmware starts in ----------------------------- */

/* One of the HAL_CAN_MODE_* names from hal_can.h, which is where the three
 * modes and the reasons for them are documented. Normal is the converter;
 * the other two are diagnostic builds that put nothing on the wire.
 *
 * It is deliberately a compile-time choice and not a jumper. The obvious
 * jumper is JP1/DBG_EN, and overloading it would be a trap: DBG_EN means "the
 * LEDs may light", which is exactly as useful while transmitting as while
 * listening, so the two have no reason to move together.
 *
 * Overridable from the build, so that a diagnostic hex needs no edit here and
 * leaves no chance of one being committed by accident:
 *
 *     make -C mplab CAN_MODE=LISTEN_ONLY
 *     make -C mplab CAN_MODE=LOOPBACK
 */
#ifndef CAN_START_MODE
#define CAN_START_MODE          HAL_CAN_MODE_NORMAL
#endif

/* --- the supply reading, and the one calibration it can have ------------- */

/* VddConv IS CALIBRATED PER UNIT, AND HAS TO BE.
 *
 * The firmware measures the internal 1.024 V band gap against VDD and inverts
 * it, so the whole reading rests on that 1.024 V -- and DS39977C gives it **no
 * tolerance anywhere**. The figure appears only in the channel list of
 * Register 23-1; Section 31.0 has no min, typ or max for it. On the one board
 * measured, the nominal arithmetic was out by 4.1 %, which is 0.20 V on a 5 V
 * rail and quite enough to send somebody chasing a supply fault.
 *
 * THE VALUE BELOW IS BOARD 2's, the board in the car since November 2026,
 * and it is a DECISION rather than a measurement (below). If you are building
 * from docs/firmware/install.md it is
 * somebody else's part and somebody else's band gap. Recalibrate, or accept a
 * few per cent -- nothing downstream of VddConv is a decision, so an
 * uncalibrated reading is untidy rather than dangerous.
 *
 * HOW TO CALIBRATE, from any starting point including this one:
 *
 *   1. Put a meter on U1 pin 20 against pin 19 with the converter running and
 *      transmitting, and read VddConv out of 0x601 at the same moment. The
 *      rail sags a little under bus traffic, so a pair taken seconds apart is
 *      not a pair.
 *   2. VDD_NUMERATOR_C = VDD_NUMERATOR_C x meter / shown, both in 0.01 V.
 *   3. Rebuild, reflash, and check the two agree.
 *
 * It is written as the numerator rather than as the pair of readings on
 * purpose: the pair only means anything alongside the numerator that was in
 * force when it was taken, and a constant that cannot be re-derived from its
 * own comment is a trap. Starting from scratch means starting at
 * VDD_NOMINAL_C.
 *
 * TAKE THE SHOWN VALUE AS A MEAN, NOT AS ONE READING. 299 consecutive samples
 * off board 1 spanned 4.86 to 4.91 V with a mean of 4.876 -- so the A/D's own
 * scatter is about +/-0.025 V, which is five times the 0.005 V an LSB is worth
 * at this code. Calibrating against a single frame chases that scatter: the
 * first two passes here landed 0.03 V high and then 0.03 V low while the rail
 * and the meter both sat still. `canlog.py --dump --id 0x601` over half a
 * minute is the reading to use.
 *
 * Board 1: mean 4.876 shown against 4.89-4.90 on the meter, both with the bus
 * running, which made the numerator 436344. The reading is not more precise
 * than the scatter, and there is no point pretending otherwise -- what this
 * buys is the 4.1 % systematic error gone, not a third decimal place.
 *
 * Board 2, 22/11/2026, A DECISION WITHOUT A METER (the owner's): with board
 * 1's 436344 it shows a steady 5.12-5.13 V in the car, about 2.5 % above the
 * 5.00 V board 1 settled around on the same supply, which is the display's.
 * The rail was not measured again; the owner chose to scale board 2 to read
 * 5.00 like board 1 did, since nothing downstream of VddConv is a decision:
 * 436344 x 5.00 / 5.125 = 425701. If a meter ever disagrees, step 2 above
 * starts from this value. */
#define VDD_NUMERATOR_C         425701UL

/* VddConv IS FILTERED, because the A/D's scatter is bigger than its LSB.
 *
 * One conversion is good to about +/-0.025 V on the board measured -- five
 * times what an LSB is worth at this code -- so an unfiltered reading walks
 * the last digit of the display around at ten changes a second for no reason.
 * Nothing in the car changes the supply that fast except cranking, and that is
 * the brown-out detector's job rather than this field's.
 *
 * First order, in the same shape as the tank filter in compute.c: the value is
 * carried at 1/32 of a hundredth of a volt -- which keeps it inside a uint16,
 * and the 32-bit version of the same filter cost 518 bytes -- and each new
 * sample moves it by 1/16 of the difference. At the ten samples a second slot 0 gives, that is a
 * time constant of about 1.6 s and it divides the scatter by about four. A
 * shift keeps it a shift; do not make this a divisor. */
#define VDD_FILTER_SHIFT        4

/* The uncalibrated numerator, and where to start from:
 *
 *   VDD = 1.024 x 4096 / code, and in 0.01 V that is 100 x 4194.304 / code
 *
 * 4096 and not 1023: this A/D is twelve bits (DS39977C Table 31-25, parameter
 * A01) and the ten-bit formula from a different PIC would report four times
 * the real supply. */
#define VDD_NOMINAL_C           419430UL

/* --- timing ------------------------------------------------------------- */

/* ONE FRAME PER SLOT, AND IT IS A CORRECTNESS RULE RATHER THAN TIDINESS.
 *
 * The four transmitted frames used to be sent in two bursts -- 0x600 and 0x601
 * back to back every 100 ms, 0x602 and 0x603 behind them once a second. At
 * 500 kbps a frame is about 230 us on the wire, so that is three or four
 * frames inside a millisecond, from one node, with no gap between them.
 *
 * MEASURED ON THE BENCH: A RECEIVER WITH TWO BUFFERS LOSES THE THIRD ONE.
 * Both USBtin adapters (MCP2515) dropped whichever of our frames came third on
 * the wire, silently, without setting their own overrun flag, and on an
 * otherwise empty bus -- so it is not throughput. Moving a frame out of the
 * burst restored it to exactly its nominal rate; moving a different frame into
 * the burst broke that one instead. Two directions, same hardware.
 *
 * WHICH FRAME IS THIRD IS NOT WHICH SEND IS THIRD. DS39977C 27.6.3: buffers of
 * equal priority go out highest buffer number first, and all of ours are
 * priority 0, so the wire order depends on which of TXB0..TXB2 happened to be
 * free. That is why the symptom moved between 0x601, 0x602 and 0x603 as the
 * code around it changed, and why it cannot be reasoned about from the order
 * of the hal_can_send() calls.
 *
 * The converter was never at fault: the module reported every one of those
 * frames as successfully transmitted, which in CAN requires an acknowledgement
 * from another node. So this is insurance, not a repair. It is bought because
 * the MFD15 is a small device too, because nothing can be instrumented once
 * the dashboard is closed, and because every future bench measurement would
 * otherwise carry a hole exactly where one of our frames lands third.
 *
 * So the scheduler emits AT MOST ONE FRAME PER SLOT. The slot is 20 ms since
 * version 4.0 (25 ms until then, forty a second): a fourth frame at ten a
 * second, 0x60B, needed a fifth of the slots, and 0x601 was not to slow
 * down (the owner, 19/12/2026). Twenty milliseconds apart is still some
 * eighty frames' time between two of ours, so the third-in-a-burst loss
 * above cannot arise; the rule is one frame a slot, not the slot's width.
 * TX_SUB counts the slots of each tenth, 0 to TX_SUBS - 1, beside the slot
 * itself (no division: fifty is ten fives):
 *
 *   sub 0           0x600, ten times a second
 *   sub 1           0x601, ten times a second, 20 ms behind it
 *   sub 2           the once-a-second slots, by slot number, below
 *   sub 3           0x608, ten times a second (version 3.0)
 *   sub 4           0x60B, ten times a second (version 4.0)
 *
 *   slot == 2       0x602, once a second
 *   slot == 7       the ECU frame's second closed, then 0x604
 *   slot == 12      0x605, once a second
 *   slot == 17      0x606, once a second
 *   slot == 22      0x607, once a second
 *   slot == 27      the EEPROM slot, 540 ms, in a slot that sends nothing
 *   slot == 32      free (the drive record's EEPROM slot until 4.0)
 *   slot == 37      free (0x603 until 10.0)
 *   slot == 42      0x609, once a second
 *   slot == 47      free (0x60A until 4.0)
 *
 * The ten slots of sub 2 carry the six 1 s frames and the EEPROM write;
 * three are free. Until 4.0 these were slots 2, 6 ... 38 of forty, in the
 * same order, and the fast frames slot & 3. */
#define TX_SLOT_MS              20      /* one frame per slot, never two      */
#define TX_SLOTS_PER_SEC        50      /* 50 x 20 ms = one second            */
#define TX_SUBS                 5       /* slots in each tenth of a second    */
#define TX_SUB_FUEL             0       /* 0x600                              */
#define TX_SUB_ENGINE           1       /* 0x601                              */
#define TX_SUB_SLOW             2       /* the once-a-second slots below      */
#define TX_SUB_LAMBDA           3       /* 0x608                              */
#define TX_SUB_AIR              4       /* 0x60B                              */
#define TX_SLOT_TRIP            2       /* 0x602 at 40 ms                     */
#define TX_SLOT_HEALTH          7       /* 0x604 at 140 ms                    */
#define TX_SLOT_ROUGH           12      /* 0x605 at 240 ms                    */
#define TX_SLOT_MISF            17      /* 0x606 at 340 ms                    */
#define TX_SLOT_KNOCK           22      /* 0x607 at 440 ms                    */
#define TX_SLOT_PERSIST         27      /* 540 ms, and sends nothing          */
#define TX_SLOT_DRIVE           42      /* 0x609 at 840 ms                    */

#if TX_SLOT_MS * TX_SLOTS_PER_SEC != 1000 || TX_SLOTS_PER_SEC % TX_SUBS != 0
#error "The slots must make one second, in whole tenths."
#endif
#if TX_SLOT_TRIP % TX_SUBS != TX_SUB_SLOW || TX_SLOT_HEALTH % TX_SUBS != TX_SUB_SLOW || \
    TX_SLOT_ROUGH % TX_SUBS != TX_SUB_SLOW || TX_SLOT_MISF % TX_SUBS != TX_SUB_SLOW || \
    TX_SLOT_KNOCK % TX_SUBS != TX_SUB_SLOW || TX_SLOT_PERSIST % TX_SUBS != TX_SUB_SLOW || \
    TX_SLOT_DRIVE % TX_SUBS != TX_SUB_SLOW
#error "A once-a-second slot is not one of sub 2's."
#endif

#define TX_FAST_MS              100     /* 0x600, 0x601, 0x608, 0x60B         */
#define TX_SLOW_MS              1000    /* 0x602, 0x604 and the EEPROM slot   */
#define RX_POLL_MS              10      /* scheduler slot that drains the CAN */

/* The step distance is integrated on. NOT every pass of the scheduler, and the
 * difference is worth several per cent of every distance this device reports.
 *
 * A pass of the main loop takes about 113 us, so integrating on every one of
 * them hands compute_tick() a delta of a single millisecond -- and
 * v [0.001 km/h] * 1 ms / 3600 is then truncated to a whole millimetre, a
 * thousand times a second. At 100 km/h that throws away 0.78 mm of every
 * 27.78 (-2.8 %), at 50 km/h 0.89 of every 13.89 (-6.4 %), and BELOW 3.6 km/h
 * the quotient is zero, so the car covers no distance at all. It goes straight
 * into total_mm, and from there into FuelAvg, Range and the trip.
 *
 * Ten milliseconds makes each truncation ten times smaller and the remainder
 * carried in compute_t (dist_rem) removes what is left, so the integration is
 * exact and cannot drift. The division count falls from ~1000/s to 100/s with
 * it, which is the largest single saving in the firmware -- but the reason for
 * the change is the arithmetic, not the cycles.
 *
 * Why 10 and not 100: 0x1A0 arrives at 130 Hz, so a 10 ms step still samples
 * the speed faster than the car sends it, while a 100 ms one would integrate
 * an acceleration from its end point and overstate it. Why not 1: that is what
 * the paragraph above is about.
 *
 * NOTHING IN THE FIXTURES EVER SAW THIS. test/replay_core.h drives
 * compute_tick() from the 0x480 frames, which are ~38 ms apart, so the tests
 * integrate with a delta at which the truncation is 0.8 % and invisible under
 * the tolerance replay.py compares on. It is a hardware-only fault, found by
 * reading rather than by running. */
#define DIST_TICK_MS            10u

/* Below this the car is standing still and the distance integrator must see
 * nothing at all.
 *
 * A STANDING CAR DOES NOT SEND ZERO. 0x1A0 reads raw 1 -- 0.005 km/h, or
 * 1.39 mm/s -- in every log while stationary, and the next value that ever
 * appears is above raw 40 (0.2 km/h); nothing in between exists in any
 * fixture. It is the same measurement STANDSTILL_MMH rests on and the
 * same number, kept as a separate name because the two guard different things
 * and have no reason to move together.
 *
 * THIS IS DECIDED, NOT HIDDEN. With a one-millisecond step the
 * quotient of anything under 3.6 km/h was zero, so the standing value
 * integrated to nothing by accident. Making the integration exact turned that
 * accident into 83 mm over a minute of idling -- which 02_idle_60s and
 * 01_ign_only caught the moment the remainder was carried. */
#define DIST_MIN_MMH            100u        /* 0.1 km/h */

/* The bus is declared dead after this long without a fuel frame; every
 * transmitted value then goes to zero rather than freezing at its last
 * reading, which would look plausible and be wrong. */
#define DATA_TIMEOUT_MS         500u

/* Sliding window the instantaneous flow is averaged over, as four quarter
 * second buckets rather than one slot per frame.
 *
 * The ECU sends 0x480 every 10 ms, but a receiver that loses frames sees any
 * number of them -- the captures hold 18 to 26 a second (docs/firmware/can-decoding.md
 * question 1) -- so nothing here may assume a rate. The window is a whole
 * number of buckets: each frame is added into the open bucket, and the bucket
 * closes as soon as it holds FLOW_BUCKET_MS, so the four together span 1.00 to
 * 1.03 s in practice.
 *
 * A 32-SLOT RING of (microlitres, milliseconds) was rejected, with the oldest
 * samples dropped one at a time until the window fitted a second. That is 128
 * bytes of RAM, a drop loop, and -- because the answer was recomputed on every
 * frame -- **a 32-bit division by a variable a hundred times a second**, at
 * 1,026 cycles each, for a number transmitted ten times a second. The buckets
 * divide four times a second instead, which is still more often than the
 * display can show a change.
 *
 * What it costs: the flow steps four times a second rather than continuously,
 * and the window is 0.75-1.0 s of history at the moment it is read rather than
 * exactly 1.0. Neither is visible on a gauge reading 0.1 l/h.
 *
 * FLOW_WINDOW_MS is now the gap that invalidates the window rather than its
 * length: a frame further than this from the last one describes a different
 * situation entirely, and the bus is declared dead at half of it anyway
 * (DATA_TIMEOUT_MS). It also bounds what a single bucket can hold, which is
 * what keeps the uint16 fields in flow_sample_t from overflowing. */
#define FLOW_WINDOW_MS          1000u
#define FLOW_BUCKET_MS          250u
#define FLOW_BUCKETS            4

/* --- fuel counter ------------------------------------------------------- */

/* The counter in 0x480 b2-b3 is 15 bits; bit 15 is a wrap flag, not data, and
 * the mask simply drops it. Trap 3 in docs/firmware/can-decoding.md records what that
 * bit does -- it is zero from ignition on until the first wrap and then
 * permanently one -- but nothing here reads it. */
#define COUNTER_MODULO          32768u
#define COUNTER_MASK            0x7FFFu

/* --- speed validity gate ------------------------------------------------ */

/* Byte 1 of 0x1A0 is a bit field. It is NOT an equality test -- getting this
 * wrong throws away two thirds of the samples. docs/firmware/can-decoding.md, trap 1. */
#define SPEED_GATE_REQUIRED     0x40u   /* this bit must be set              */
#define SPEED_GATE_FORBIDDEN    0x03u   /* these mark the post-ignition ramp */

/* --- FuelNow, the dual-unit channel ------------------------------------- */

/* Below this speed FuelNow carries l/h, at or above it l/100 km. A single
 * threshold, no hysteresis: the jump is the visual cue that it switched.
 * Why 4 and not 3 km/h is argued in docs/firmware/frames.md. */
#define FUELNOW_LH_BELOW_MMH    4000u   /* 4.000 km/h */

/* 99.9 on the display. The TRI gauge tops out there and behaves
 * unpredictably above it, so everything is clamped before transmission. */
#define FUELNOW_CLAMP_D         999u

/* --- FuelAvg ------------------------------------------------------------ */

/* Below this distance the average divides by nearly zero. On 06_trip_reset
 * that produced 21,395 l/100 km before the car had moved at all. */
#define AVG_MIN_MM              100000ul    /* 100 m */

/* THE OTHER END OF THE SAME PROBLEM: the trip is capped, and this is a safety
 * net rather than a feature.
 *
 * Nothing clears the accumulators except a detected refuelling. If the tank
 * sender fails, or reads plausibly but never rises -- or the rule simply never
 * fires -- they grow without bound, and total_mm is millimetres in a uint32_t,
 * so at 4,295 km it WRAPS. Silently: the distance restarts near zero while the
 * fuel total does not, and FuelAvg becomes whatever that ratio is. A tank is
 * about 600 km, so reaching this needs a fault -- and a fault is exactly what
 * a safety net is for.
 *
 * 2,000 km IS A DECISION, and the maintainer's: it is more than three
 * tankfuls, an average taken over such a distance means nothing to him, and it
 * sits at 47 % of the point where the arithmetic breaks. Nothing of value is
 * lost by starting again there.
 *
 * The litre cap is the same rule for the other accumulator. Distance alone
 * cannot bound it, because idling burns fuel and covers no ground: 400 l is
 * what 2,000 km costs at 20 l/100 km, and reaching it any other way takes
 * months of continuous idling.
 *
 * WHY IT RESETS RATHER THAN SATURATES. Saturating would freeze a number that
 * is already meaningless -- an average across three tankfuls and a broken
 * sender -- and freeze it for ever, because only a refuelling would ever
 * release it. Resetting says what actually happened: we lost track, here is a
 * fresh average that means something. It goes through compute_reset_trip(),
 * the same path a refuelling takes, so Range falls back to its conservative
 * default for the first 5 km exactly as it does after filling up. It does NOT
 * count as a refuelling -- `refuels` keeps meaning "the tank was seen to
 * rise", and a diagnostic that lies about why is worse than no diagnostic. */
#define TRIP_MAX_MM             2000000000ul    /* 2 000 km */
#define TRIP_MAX_UL             400000000ul     /*   400 l  */

/* --- Range -------------------------------------------------------------- */

/* The basis Range divides by: a rolling consumption figure updated once per
 * kilometre, so the estimate falls gradually after a hard pull rather than
 * jumping.
 *
 * A FLAT AVERAGE OVER THE LAST 30 KILOMETRES was rejected, held as 30
 * microlitre totals -- 120 bytes of RAM that were summed on every gather, ten
 * times a second, to produce a number that can only change once a kilometre.
 * It is a first-order filter now, one shift per completed kilometre, which is
 * the same idea with none of the storage: mean age 16 km against the flat
 * window's 15, so the estimate is very nearly as steady and reaches a new
 * consumption level at much the same rate.
 *
 * The filter carries four extra bits (RANGE_BASIS_Q4) and that is not
 * decoration. In whole tenths of l/100 km a shift of four cannot move a value
 * below 1.6 l/100 km of difference at all, so the filter would stall a long
 * way from the truth; with the extra bits it stalls within 0.1 l/100 km, which
 * is one digit of the average shown beside it. */
#define RANGE_SEGMENT_MM        1000000ul   /* 1 km */
#define RANGE_BASIS_SHIFT       4u          /* tau = 16 km                  */
#define RANGE_BASIS_Q4          4u          /* the basis is in 1/16 tenths  */

/* THE BASIS IS NEVER ZERO, AND THAT IS A CORRECTNESS RULE RATHER THAN
 * TIDINESS. It starts at RANGE_DEFAULT_L100_D in compute_init(), is seeded
 * from the persisted trip average in compute_restore(), and survives
 * compute_reset_trip(). Nothing else writes it but the filter, which moves it
 * by at most a sixteenth per kilometre.
 *
 * WHAT IT COST WHEN IT COULD BE ZERO. The filter used to take a zero basis as
 * "no history" and let the next completed kilometre become the whole
 * estimate, undamped. Two things zeroed it and both happen at a filling
 * station: a refuelling, and an ignition cycle -- basis_q4 is not in
 * persist_record_t while total_mm is, so every restart restored a long trip
 * beside an empty filter. The kilometre that then defined the number was the
 * one pulling off the forecourt, and fuel burned standing still goes into
 * seg_cur_ul while seg_cur_mm does not move, so the minutes spent filling up
 * land in that same kilometre.
 *
 * Reported from the car, and the arithmetic reproduces it with the tank level
 * as the only free parameter. 17_drive_property_z1 is 880 m of forecourt-
 * grade pottering at 23.2 l/100 km; against a road basis of 11.5 and ~46 l in
 * the tank:
 *
 *   before the stop, basis 11.5                     400 km
 *   first kilometre after it BECOMES the basis      198 km
 *   ...after 20 km of normal driving                323 km
 *   ...after 40 km                                  396 km
 *
 * which is the halving and the fifty-kilometre crawl back that were seen.
 * With the basis carried across, the same kilometre moves it 11.5 -> 12.2 and
 * Range reads 377 km instead of 198.
 *
 * THE FIX IS NOT A SHORTER WINDOW, and that is worth writing down because it
 * is the obvious thing to reach for. tau is sixteen kilometres; shortening it
 * to five would triple the weight of exactly the kilometre that caused this.
 * The window was never the problem -- the restart was. */

/* Below this the persisted trip average is a handful of city blocks rather
 * than a consumption figure, so compute_restore() keeps the conservative
 * default instead of seeding from it. It is NOT a display gate: it used to be
 * one in compute_range_km() and produced a step the moment the trip crossed
 * it. */
#define RANGE_MIN_MM            5000000ul   /* 5 km */
#define RANGE_DEFAULT_L100_D    90u         /* 9.0 l/100 km */

/* --- tank level and the refuelling reset -------------------------------- */

/* The instantaneous level is unusable: standing it varies by 2-3 L, driving
 * by 9-10 L because the float sloshes. The value taken at rest is rock solid.
 * docs/firmware/refuel-reset.md has the measurements. */
#define TANK_SAMPLE_MS          1000u       /* one sample per second        */

/* "AT REST" IS 0.1 km/h, AND IT USED TO BE 1 km/h WITH NOTHING BEHIND IT.
 * A standing car sends 0.005 km/h and the next value that ever appears in any
 * fixture is 0.2 km/h, so everything from there to 1 km/h is a car that is
 * genuinely creeping -- and the refuelling rule was sampling the float
 * through all of it. Measured on 17_drive_property_z1: 2,755 of its 47,093
 * speed samples sit in that band, 5.9 % of the log, every one of them a
 * moving car the rule called stationary.
 *
 * 0.1 km/h is the same figure STANDSTILL_MMH uses for the torque gate and it
 * rests on the same measurement. They are deliberately two constants and not
 * one: they are independent rules that happen to share an observation about
 * the speed signal, and coupling them would let a change to either move the
 * other silently. */
#define TANK_STATIONARY_MMH     100u        /* 0.1 km/h; standing sends 5   */

/* The settled level -- the baseline a refuelling is judged against -- is a
 * first-order filter over the at-rest samples, one shift per sample, so this
 * is a time constant of 16 seconds at TANK_SAMPLE_MS.
 *
 * A MEDIAN of a 25-slot ring read out of a 128-bucket histogram was
 * rejected. The reasoning is in docs/firmware/optimisation.md: the median was our
 * choice rather than a requirement, it cost 2,453 cycles and 153 bytes of
 * RAM, and what it was actually being
 * asked for -- "is the level suddenly and persistently higher than it was" --
 * is answered by the counter below without sorting or counting anything.
 *
 * A shift and not a divisor: on this part a division by a non-power of two is
 * a reciprocal multiply, and the whole filter is two bytes of state and one
 * rotate this way. 16 s is long enough to sit still through the 2-3 L the
 * sender wanders at rest and short enough to have settled by the time anybody
 * has finished refuelling. */
#define TANK_REST_SHIFT         4u          /* 1/16 per sample, tau = 16 s  */

/* THE RULE ARMS ONLY AFTER THIS MANY CONSECUTIVE AT-REST SAMPLES, and its
 * absence is what let a Beetle meet clear a 250 km trip.
 *
 * WHAT WENT WRONG. The rule tested a STATE -- "is the level higher than the
 * long-run baseline" -- where it should test an EVENT: "did the level rise
 * while we were parked here". Nothing required the float to have stopped
 * moving first. The displayed level is damped with a time constant of
 * TANK_DAMP_SAMPLES precisely because the raw reading is unusable, and the
 * refuelling rule read it raw with five seconds of confirmation and no
 * settling at all.
 *
 * The amplitude to clear the threshold is routinely there. On
 * 17_drive_property_z1 the raw level spans 5 L while the car is FULLY
 * STOPPED -- 0 L x473, 1 L x399, 3 L x58, 4 L x27 -- because the log is
 * repeated short stops and the float is still swinging from the last one.
 * Only the consecutive-sample counter held it: replayed over every fixture
 * the rule never fires, and the longest run above the threshold is 1 of 5.
 * One barrier, no margin behind it, and a field exit is exactly what removes
 * it.
 *
 * TWENTY SECONDS. TANK_REST_SHIFT is a time constant of 16 s, so this is
 * about 1.25 of them -- long enough for the settling filter to have taken up
 * most of whatever the level is at this stop, and far shorter than anybody
 * has ever taken to stop, get out, open a filler cap and start pumping.
 *
 * ⚠ WHAT IT CANNOT FIX, AND THIS IS NOT A TUNING PROBLEM. A car parked on a
 * slope reads persistently high, and across an ignition cycle that is
 * INDISTINGUISHABLE from fuel having been added while it stood there. Both
 * are "the level is higher than the last stored reference, at rest, at
 * power-up", and the firmware has no third fact to separate them. The choice
 * made is to keep trusting the EEPROM reference on a power-up, because
 * refuelling with the ignition off is how refuelling normally happens and
 * chasing the level there would lose the feature altogether. The tilt case
 * that IS fixed is the one where the car drove in and stayed powered: the
 * settling window below lets the reference take up the tilt before the rule
 * can fire on it. docs/firmware/refuel-reset.md carries the rest. */
#define REFUEL_ARM_S            20u         /* at-rest samples before arming */

/* A rise of more than this above the settled level means somebody refuelled,
 * and the trip accumulators are cleared -- but only after this many
 * CONSECUTIVE at-rest samples say so.
 *
 * WHY A COUNTER RATHER THAN A MEDIAN. The asymmetry in docs/firmware/refuel-reset.md
 * governs: a missed refuelling costs one late reset, a false one silently
 * destroys an average the driver has watched for 600 km. A median rejected a
 * single outlier by construction; five consecutive seconds rejects it by
 * evidence, and rejects a sustained one that a median of 25 would have let
 * through once it reached the thirteenth sample. Five is also what the median
 * needed before it was trusted at all (TANK_MEDIAN_MIN, gone with it), so the
 * sequence at a filling station -- ignition off, ring empty on the next start,
 * driver pulls away within seconds -- is no worse off than before.
 *
 * The baseline is deliberately FROZEN while the counter is running, or the
 * filter above would chase the new level and disqualify a rise it was in the
 * middle of confirming. compute.c does that in one branch.
 *
 * FOUR LITRES AND NOT THREE, AND NOT FIVE EITHER. Three sat inside the 2-3 L
 * the sender wanders at rest, which is no margin at all. Five is what the
 * maintainer offered -- nothing under 5 L has ever gone into this car -- and
 * it is refused, because the threshold is a `>` on an INDICATED rise and this
 * sender under-reads: 6 L into a nearly empty tank settled at 5 L. At five, a
 * real 6 L fill showing as +5 would be missed, and the asymmetry above says a
 * missed refuelling is the cheaper error only when it is rare. Four keeps a
 * litre of margin on both sides, and with the arming window above the
 * threshold is no longer what is holding the rule up. */
#define REFUEL_RISE_L           4u
#define REFUEL_CONFIRM_S        5u

/* First-order damping of the transmitted tank level, in samples at
 * TANK_SAMPLE_MS -- so this is the time constant in seconds. It feeds both the
 * displayed level and the range.
 *
 * It was 60. Measured against the fixtures, the filter turns the float's slosh
 * into this much residual ripple:
 *
 *   07_accel (driving, raw spread 10 L)   60 s -> 0.44 L    120 s -> 0.18 L
 *   06_trip_reset (near empty, spread 8)  60 s -> 3.45 L    120 s -> 2.67 L
 *
 * In range that is 5 km of swing against 2 on the first and 38 against 29 on
 * the second. A DECISION, not a measurement: 120 s halves the ripple, and what
 * it costs -- 90 % of any step in about 4.6 minutes instead of 2.3 -- costs
 * nothing here, because the only fast change a tank ever makes is refuelling
 * and compute.c now snaps straight to the level the sender is reporting when
 * it detects one. Fuel being burnt moves the level over hours.
 *
 * 06_trip_reset is the honest caveat: it was recorded with the reserve lamp on
 * and the sender at the bottom of its travel, where it is at its worst, and no
 * amount of damping makes that reading good.
 *
 * 128 AND NOT 120, and the eight seconds are not the point.
 * A divisor that is not a power of two is a reciprocal multiply on this part --
 * mulhi_u32 plus a rotate, about 360 cycles -- where a power of two is the
 * rotate alone, about 70. The time constant was a decision inside a range
 * where 60 and 120 were both defensible, so moving it 7 % to buy that is free;
 * what it also buys is one fewer magic number in divconst.h to derive and
 * prove. The dead zone the integer step leaves grows from 0.120 l to 0.128,
 * which is still one digit of the display. */
#define TANK_DAMP_SAMPLES       128u
#define TANK_DAMP_SHIFT         7u          /* 2**7 = TANK_DAMP_SAMPLES */

/* --- torque and power --------------------------------------------------- */

/* Indicated torque is 0x280 b7, one byte, full scale 255.
 *
 * THE SCALE IS MEASURED NOW, ONCE, AND BOTH FACTORY RATINGS AGREE ON IT. The
 * ME7 does not send Nm: b7 is a percentage of a reference torque that lives in
 * the ECU's calibration, at ~0.39 % per bit (mfd15/docs/sensors.md §8), and
 * nobody here has the reference. What settles the scale instead is what b7
 * actually reads when the engine makes its rated figures.
 *
 * Held full-throttle pulls in 4th, 19_postfix_drive_z1, median b7 in a
 * +-150 rpm window:
 *
 *   2400 rpm   b7 = 185     the 170 Nm rating
 *   5200 rpm   b7 = 191     the 85 kW rating, i.e. 156.1 Nm
 *
 * b7 is INDICATED torque -- 05_rev3000 reads 37 at 2940 rpm in neutral, where
 * the crank makes nothing -- so the rating is what is left after the drag line
 * below, and the drag line is held IN BYTES:
 *
 *   170 Nm   / (185 - 24.74)  = 1.061 Nm/bit
 *   156.1 Nm / (191 - 42.98)  = 1.055 Nm/bit
 *
 * Two independent ratings, two independent readings, 0.6 % apart. 1.06 sits
 * inside that bracket and is a decision within it: it reproduces about
 * 170 Nm at 2400 and 85.4 kW at 5200 on a pull like that one, and
 * test_compute.c pins both.
 *
 * WHAT THIS REPLACES, AND WHY IT WAS 30 % LOW. The old premise was that
 * b7 = 255 is the rated crank torque plus the drag at that speed, which gave
 * 0.74. It was never observed and it is now refuted: the plateau is 185-206,
 * relative load is flat at 78-81 % across it, and b7 falls away above
 * 4500 rpm while the pedal stays on the floor. 255 is a normalisation real air
 * does not reach. Under the old premise the two ratings "agreed" only because
 * both were nailed to 255; here they are separate measurements. And the
 * 0.90-0.96 bracket docs/firmware/frames.md once derived from the same plateau divided
 * a drag figure that was itself in Nm at 0.74 -- the drag scales with the
 * scale, and held in bytes the bracket lands where the ratings do.
 *
 * TWO CAVEATS, STATED RATHER THAN RESOLVED. The intake temperature during the
 * pulls was not logged, and b7 carries the ECU's charge normalisation, so a hot
 * day reads lower and a frosty one higher -- that is physics, not an error in
 * the scale, and TORQUE_TRIM_PCT is NOT the place to chase it. And the engine
 * was not wholly well on the day: every fault it had was a low-load one, no
 * misfire was counted during any pull, and load and air matched the earlier
 * drive. The scale was set from these pulls on that judgement.
 *
 * IT DOES NOT MOVE ALONE. The drag line below is fitted in BYTES and multiplied
 * by this scale, so the two are one calibration and both ceiling tests in
 * test_compute.c are rewritten with them.
 *
 * OVERFLOW. 255 x 106 = 27,030 cNm, which still fits the uint16 decode.c
 * writes it into. compute.c and divconst.py carry the downstream bounds. */
#define TORQUE_CNM_PER_BIT      106u        /* 1.06 Nm -- see above */

#if 255 * TORQUE_CNM_PER_BIT > 65535
#error "b7 = 255 no longer fits the uint16 decode.c stores torque_ind_cnm in."
#endif

/* Optional gain on the displayed torque and power, in whole per cent.
 *
 * ZERO BY DEFAULT, AND THAT DEFAULT IS THE POINT. Out of the box this firmware
 * reproduces the FACTORY figures for a stock AQY and claims nothing else. This
 * constant exists so that somebody who has a real measurement -- their own car
 * on a dynamometer, a remap with a known gain -- can make the display agree
 * with it, without touching the scale above or the drag line below and without
 * re-deriving either.
 *
 * IT IS A PRESENTATION KNOB, NOT A CALIBRATION. Everything above is an
 * argument about what the ECU's byte MEANS. This is an argument about what the
 * owner of a particular car wants their gauge to read, and the two must not be
 * confused: setting this does not make the scale better founded, and a scale
 * that is genuinely wrong is fixed above rather than papered over here.
 *
 * WHY A KNOB IS LEGITIMATE AND NOT A FUDGE. A factory rating is itself a
 * NORMALISED number, quoted at a standard air condition rather than measured
 * on the day. A dynamometer does the same: it measures what the engine made in
 * the cell and its software corrects that to the same standard before anyone
 * is shown a figure. So every gauge and every printout in this field reports a
 * corrected number, and one more correction with its reasoning written down is
 * in keeping with the practice rather than a departure from it.
 *
 * WHAT WE CANNOT DO, AND WHY IT IS A FIXED CONSTANT RATHER THAN A LIVE
 * CORRECTION. A real correction factor needs the intake air temperature and
 * pressure, and INTAKE AIR TEMPERATURE IS NOT ON THIS BUS -- 0x420 bytes 1-2
 * are documented as ambient temperature and read zero on this car, and b3 is
 * the oil (docs/firmware/can-decoding.md question 4). The car does display an outside
 * temperature in the mirror console, which changes nothing: ambient is not
 * intake air -- the intake draws from the engine bay, about ten degrees above
 * it -- and a number a driver reads is not one this firmware can use. The only
 * air-related quantity available is the ECU's own load, which is already
 * normalised and is not a temperature. So a live per-frame correction is out
 * of reach and this is a constant somebody sets once, knowingly.
 *
 * APPLIED TO NET TORQUE, after the drag line is subtracted, which is where a
 * dynamometer measures. Power follows it because it is worked out from the
 * trimmed torque (compute.c, torque_step()); nothing else moves, and in particular the FUEL figures
 * are untouched -- this is not a fuel trim and must never become one.
 *
 * GRANULARITY IS 0.39 %, and that is deliberate rather than a limitation. The
 * gain is carried as 1/256 so that dividing it out is a shift of 8, which is
 * three byte moves on this part rather than a rotate loop
 * (docs/firmware/optimisation.md §11 is the general rule). One step is therefore worth
 * exactly one count of b7, which is the finest the input itself resolves --
 * asking for more precision than the signal carries would be false precision.
 *
 * A value outside -50..+100 is a compile error rather than a silent clamp. */
#define TORQUE_TRIM_PCT         0

/* Percent to 1/256, rounded to nearest, at compile time so the runtime never
 * sees the division. The sign carried into the rounding term keeps C's
 * truncation-toward-zero from biasing negative trims away from zero.
 * Exposed as a macro OF its argument so test_compute.c can check the
 * derivation itself rather than only the one value this build uses. */
#define TORQUE_TRIM_Q8_OF(pct)  ((int16_t)(((int32_t)(pct) * 256 + \
                                            ((pct) >= 0 ? 50 : -50)) / 100))
#define TORQUE_TRIM_Q8          TORQUE_TRIM_Q8_OF(TORQUE_TRIM_PCT)

#if TORQUE_TRIM_PCT < -50 || TORQUE_TRIM_PCT > 100
#error "TORQUE_TRIM_PCT is outside -50..+100. Past that the displayed torque \
stops being a description of this engine, and the scale above is what wants \
changing instead."
#endif

/* Drag torque -- friction, pumping, alternator -- rises with engine speed and
 * is modelled linearly:
 *
 *   drag_cnm = BASE + rpm * SLOPE / 10000
 *
 * FITTED on the four warm free-revving holds, rather than a line
 * through two COLD-OIL fixture points. Stationary, in neutral, oil 101-106 C
 * off 0x420 b3, ~2,375 frames of 0x280 averaged per hold:
 *
 *   13_rev1500_z1   1536 rpm, b7 = 18.81, oil 101 C, throttle 48
 *   14_rev1850_z1   1850 rpm, b7 = 20.66, oil 103 C, throttle 51
 *   15_rev2372_z1   2372 rpm, b7 = 26.32, oil 104 C, throttle 56
 *   16_rev2926_z1   2926 rpm, b7 = 27.23, oil 106 C, throttle 61
 *
 * In neutral the crank drives nothing, so net torque is zero at every one of
 * them and b7 IS the drag there. Least squares gives, in bytes,
 *
 *   drag_b7 = 9.11 + 0.006514 * rpm     residuals -0.9 to +1.8 counts
 *
 * and BASE/SLOPE below are that line times TORQUE_CNM_PER_BIT. The calibration
 * is in BYTES, not Nm -- change the scale and this must be refitted with it.
 *
 * What it replaces and why. The old line was fitted on 02_idle_60s (85 C)
 * and 05_rev3000 (56 C), and cooler oil overstates drag most exactly where the
 * fit is most sensitive to it. Since this is SUBTRACTED from indicated torque,
 * an overstated drag understates torque and power on the display: the old line
 * showed zero for 51 % of 17_drive_property_z1, where the new one shows a
 * number for 78 % of it. Peak torque over that drive barely moved (105.8 ->
 * 107.0 Nm, at the 0.74 scale of the time) because at high load the drag is
 * a small term; the whole
 * difference is at part throttle, which is where a driver spends the time.
 *
 * THE IDLE POINT IS DELIBERATELY EXCLUDED, AND THE DRIVING GATE COVERS IT.
 * 11_idle_noac_z1 is 798 rpm at b7 = 24.96 on the same warm oil, which is ABOVE
 * the line the other four make -- b7 falls 24.96 -> 18.81 between idle and
 * 1536 rpm and only then starts rising. Idle is a different state: the
 * throttle is at its rest position 38 against 48-61 for the holds, so the
 * pumping loss against a nearly closed throttle is large, and the ECU is
 * regulating speed rather than letting the engine free-rev. A straight line in
 * rpm cannot pass through both, so idle is ASSERTED rather than fitted -- see
 * STANDSTILL_MMH and THROTTLE_REST below, which return zero outright whenever
 * the car is not moving or the pedal is not pressed, which is every state the
 * engine idles in. Do not "fix" the residual by raising BASE: that puts the
 * line back above all four measured points and restores the understatement the
 * refit removed, and the gate has already dealt with the only places it
 * showed.
 *
 * FITTED HOT. The holds' oil, 101-106 C, is where real driving runs (98-107 C),
 * which closed question 7 (docs/firmware/can-decoding.md). Question 10 there,
 * whether the oil sender reads right, was closed without a warm-end
 * thermometer; one finding the warm end several degrees out would reopen both.
 *
 * THE SLOPE IS SCALED BY 2**16, NOT BY 10,000. It is our own
 * fixed-point choice and nothing outside this file reads it, so a power of two
 * makes the division a free byte shift instead of a reciprocal multiply and a
 * 13-bit rotate -- and takes another magic number out of divconst.h.
 *
 * BOTH CONSTANTS ARE THE BYTE LINE TIMES THE SCALE, ROUNDED TO NEAREST, and
 * are recomputed from the byte line whenever the scale moves -- never scaled
 * from their previous values, which would compound the old rounding:
 *
 *   BASE   9.11     x 106           =   965.66  -> 966
 *   SLOPE  0.006514 x 106 x 65536   = 45251.6   -> 45252
 *
 * The slope still fits the uint16 compute.c hands to mul_u32_u16(). */
#define DRAG_TORQUE_BASE_CNM    966l        /* 9.66 Nm at 0 rpm  (9.11 b7)  */
#define DRAG_TORQUE_SLOPE_Q16   45252l      /* 0.6905 cNm per rpm, x 2**16  */

#if DRAG_TORQUE_SLOPE_Q16 > 65535
#error "DRAG_TORQUE_SLOPE_Q16 no longer fits the uint16 compute_torque_target_cnm() multiplies by. Rescale the fixed point rather than widening the product."
#endif

/* THE DRIVING GATE, AS THE OWNER SET IT ON 2/12/2026 (it replaced the rule of
 * 15/10, below, which he found too sharp in a queue: the figure flipped
 * between zero and a value every time a light foot crossed the pedal's rest).
 *
 *   STANDING OR CRANKING: a HARD ZERO, the filter cleared -- as before.
 *   MOVING, THE PEDAL PRESSED: the net torque, b7 less the drag line, SIGNED.
 *   MOVING, THE PEDAL AT REST (debounced, PEDAL_REST_MS): only the NEGATIVE
 *     part -- engine braking -- faded out between TORQUE_IDLE_LO_RPM and
 *     TORQUE_IDLE_LO_RPM + TORQUE_IDLE_FADE_RPM, so the idle governor's lift
 *     (the roll to a stop below) never shows and nothing jumps at the fade.
 *   Then a first-order filter (TORQUE_TAU_UP_MS rising, TORQUE_TAU_DOWN_MS
 *   falling), published every TORQUE_PUBLISH_MS in whole Nm and kW, moved
 *   only when the filtered value leaves the shown one by a hysteresis.
 *
 * Tuned in simulation, tools/torquesim.py, on `50`'s queue and `62`'s drive
 * (docs/firmware/torquesim/); the owner's decision on every number. The
 * engine braking shown is the ECU's own b7 under the drag line (-8 to -13 Nm
 * at 2,000-3,000 rpm with the fuel cut, `50`), not a measured braking torque.
 * The two halves of the old rule below still hold where they matter: a
 * standing car is a hard zero, and a released pedal never shows a positive
 * figure. test_compute.c and test_torque.c hold the rule.
 *
 * THE RULE OF 15/10/2026, kept for its measurements. IT USED TO BE AN AND AND
 * BECAME AN OR, and that was the whole change.
 * Gating on "standing AND released" left two states on the display that the
 * car is not in:
 *
 *   REVVING IN NEUTRAL AT A STANDSTILL showed a number. The crank drives
 *   nothing there -- that is exactly what makes the four free-revving holds a
 *   calibration rather than data -- so the honest answer is zero. 1,528
 *   samples of 17_drive_property_z1 are this state.
 *
 *   ROLLING TO A STOP OFF THE THROTTLE showed a number for the last few
 *   seconds of every stop, after showing zero for the part before it. High in
 *   the deceleration the ECU cuts fuel, b7 falls below the drag line and the
 *   answer is zero; once engine speed drops back onto the idle governor b7
 *   climbs 7 -> 27 while the pedal never moves, and 27 is well above what the
 *   drag line claims at 800 rpm. Off one real stop in 17_drive_property_z1,
 *   with the throttle at 38 throughout:
 *
 *       19.6 km/h  1358 rpm  b7 7    ->  0.0 Nm
 *       13.5 km/h   898 rpm  b7 17   ->  2.2 Nm
 *        8.0 km/h   792 rpm  b7 25   -> 11.4 Nm
 *        3.8 km/h   783 rpm  b7 27   -> 13.6 Nm
 *        standing   776 rpm  b7 27   ->  0.0 Nm   (the old gate, at last)
 *
 *   The apparent threshold is engine speed returning to idle, not road speed;
 *   in first gear the two coincide near 4-8 km/h, which makes it look like a
 *   speed threshold and is a coincidence of gearing.
 *
 * BOTH ARE THE SAME FAULT: the drag line is systematically LOW at idle. b7 is
 * 25 there against the 14 the line predicts at 800 rpm, and no straight line
 * in rpm can pass through both idle and the free-revving holds, because at
 * idle the throttle is nearly shut and the pumping loss is large while the ECU
 * regulates speed. So idle is ASSERTED rather than fitted -- and the assertion
 * has to cover every state the engine idles in, not only the parked one.
 * Fitting idle instead is what the old cold-oil line effectively did, and it
 * understated torque everywhere the car is actually driven.
 *
 * WHAT IT COSTS, because it is not free. Over 17_drive_property_z1 the share
 * of samples displaying zero goes 28.4 % -> 58.0 % (the peak does not move:
 * 153.3 Nm). That log is six minutes of first-gear pottering with a great deal
 * of coasting, so it is the worst case rather than a typical drive. And
 * PULLING AWAY NOW READS ZERO UNTIL THE CAR MOVES -- a median of 0.7 s after
 * the pedal leaves rest across the 14 pull-aways in that log, 1.75 s at worst.
 * Real torque against a slipping clutch is not shown for that time. Accepted
 * deliberately: a stationary car showing a number is the thing being fixed.
 *
 * The construction is not ours. SAE J1979 carries actual engine percent torque
 * (PID 0x62) and engine friction percent torque (PID 0x8E) as separate
 * standard PIDs, which is exactly indicated-minus-friction, and PID 0x64
 * "engine percent torque data" gives five reference points of which the FIRST
 * IS IDLE -- i.e. the standard also treats the idle value as its own datum
 * rather than a point on a curve. Read off the OBD-II PID tables at
 * en.wikipedia.org/wiki/OBD-II_PIDs and csselectronics.com, which agree; the
 * J1979 document itself is paywalled and has not been read. EVIDENCE, NOT A
 * SPECIFICATION -- the rule above is a decision and stands on its own.
 *
 * Both thresholds are measured off the fixtures, and neither is an equality:
 *
 * SPEED. A stationary car does not send zero. 0x1A0 raw speed is 1 -- i.e.
 * 0.005 km/h -- in every log while standing: 7953 frames in 06_trip_reset,
 * 8002 in 02_idle_60s, 4859 in 17_drive_property_z1. The next value that ever
 * appears is above 40 (0.2 km/h); nothing in between exists in any log. So the
 * gate is a threshold rather than an equality, and 0.1 km/h sits an order of
 * magnitude above the standing value and half an order below the slowest
 * movement ever recorded.
 *
 * THROTTLE. 0x280 b5 reads exactly 38 at rest and 48-61 across the four
 * free-revving holds; 18,060 of 34,495 frames in 17_drive_property_z1 are at
 * 38, and on that throttle body the next value above 38 that ever appears is
 * 44 -- nothing occupies 39 to 43. The body fitted 2/10/2026 rests at 35,
 * with nothing at 36 to 44 (27_ and 28_sessionA2), so 38 sits in an empty
 * gap on both parts and the gate needs no change. It is the pedal and not the
 * load, which is why it can gate on its own now: a released pedal is a
 * statement about the driver, and what b7 does afterwards is the engine
 * looking after itself.
 *
 * THE b7 = 133 SPIKE IS NOT A COUNTER-EXAMPLE, though it was once read as one.
 * b7 does reach 133 at throttle 38 in 17_drive_property_z1 -- at 4522 rpm,
 * during a gearchange, in a frame where 0x1A0 was not even reporting a valid
 * speed. It is a transient of the pedal and the load byte disagreeing for a
 * few frames, not a state the car sits in: bucketed by engine speed, mean b7
 * at throttle 38 is 14-17 everywhere above 1000 rpm, which is BELOW the drag
 * line, and only the idle bucket sits above it at 27.6. Gating those spikes
 * away is a second thing this rule buys. */
#define STANDSTILL_MMH          100u        /* 0.1 km/h; standing sends 5   */
#define THROTTLE_REST           38u         /* 0x280 b5 at rest             */

/* Below this the engine is not running, it is being turned by the starter,
 * and b7 stops meaning anything: 06_trip_reset holds b7 = 191-192 through the
 * whole crank, which the model would otherwise show as ~190 Nm and ~13 kW for
 * about half a second at every start. Idle is 797-826 rpm in every fixture, so
 * 500 is clear of anything the running engine does. A DECISION -- no datasheet
 * says where cranking ends. */
#define TORQUE_MIN_RPM          500u

/* THE DISPLAY RULE OF 2/12/2026 (the gate above). Every number the owner's,
 * tuned in tools/torquesim.py; none is a measurement of the car.
 *
 * TORQUE_IDLE_LO_RPM, TORQUE_IDLE_FADE_RPM: with the pedal at rest the engine
 * braking shows in full above 1,400 rpm and fades to nothing at 1,000. Idle
 * is 780-830 rpm warm and up to 1,310 cold standing (06_trip_reset), but a
 * cold idle is standing and the hard zero covers it; the roll to a stop
 * reaches the governor below 900 rpm (17). The fade is a multiplication:
 * w = (rpm - LO) x TORQUE_IDLE_FADE_Q8 >> 8 is 0..256, 256/400 = 0.64 and
 * 164/256 = 0.6406 -- 256 is reached 0.6 rpm early.
 *
 * TORQUE_TAU_*_MS: the filter's time constants. A step of the filter is
 * y += (x - y) x dt / tau, with dt / tau as dt x 2**16 / tau, a compile-time
 * constant times the frame's interval, so the frame needs a multiplication
 * and no division. dt is held to TORQUE_DT_MAX_MS so that the factor stays
 * under one: 0x280 comes every 10 ms (`50`), so a longer interval is a gap.
 *
 * TORQUE_PUBLISH_MS: what 0x601 carries moves at most four times a second;
 * the frame still goes every 100 ms. TORQUE_HYST_CNM, POWER_HYST_D: the shown
 * figure moves only when the filtered one leaves it by 0.7 Nm or 0.7 kW, so
 * its last digit does not walk between two values. */
#define TORQUE_IDLE_LO_RPM      1000u
#define TORQUE_IDLE_FADE_RPM    400u
#define TORQUE_IDLE_FADE_Q8     164u        /* 256 / TORQUE_IDLE_FADE_RPM, x 256 */
#define TORQUE_TAU_UP_MS        400u
#define TORQUE_TAU_DOWN_MS      600u
#define TORQUE_ALPHA_UP_Q16     ((65536UL + TORQUE_TAU_UP_MS / 2u) / TORQUE_TAU_UP_MS)
#define TORQUE_ALPHA_DOWN_Q16   ((65536UL + TORQUE_TAU_DOWN_MS / 2u) / TORQUE_TAU_DOWN_MS)
#define TORQUE_DT_MAX_MS        100u
#define TORQUE_PUBLISH_MS       250u
#define TORQUE_HYST_CNM         70u         /* 0.7 Nm                         */
#define POWER_HYST_D            7u          /* 0.7 kW                         */

#if TORQUE_IDLE_FADE_Q8 * TORQUE_IDLE_FADE_RPM < 65536u - 256u || \
    TORQUE_IDLE_FADE_Q8 * TORQUE_IDLE_FADE_RPM > 65536u + 256u
#error "TORQUE_IDLE_FADE_Q8 is not 65536 / TORQUE_IDLE_FADE_RPM: recompute it."
#endif
#if TORQUE_ALPHA_UP_Q16 * TORQUE_DT_MAX_MS > 65535u || TORQUE_ALPHA_DOWN_Q16 * TORQUE_DT_MAX_MS > 65535u
#error "dt x alpha must fit the uint16 the filter multiplies by: shorten TORQUE_DT_MAX_MS or lengthen the taus."
#endif

/* THE PEDAL, 0x601 byte 1 (the owner, 2/12/2026): 0x280 b5 as 0-100 % of
 * its travel. PEDAL_RAW_REST and PEDAL_RAW_FULL are measured on the throttle
 * body fitted 2/10/2026: 35 at rest (217,610 frames of 62_8ae_work), 218 the
 * full-throttle plateau (4,651 frames of 62, 8,896 of 40_refit_drive); the
 * old body read 38 and 211 (17), so both move with the part and want
 * measuring again after another. % x 100 = (b5 - 35) x PEDAL_SCALE_Q8 >> 8,
 * PEDAL_SCALE_Q8 = 10000 x 256 / 183, a compile-time division.
 *
 * Its first step off rest is 6 % -- nothing between 35 and 45 ever appears --
 * and a light foot on the edge flips it every 220 ms at the median (`50`'s
 * queue). So the shown value crosses 0..PEDAL_BAND_CP (hundredths of a per
 * cent) at PEDAL_SLOW_CP_PER_MS, the whole band in 0.6 s, and above it moves
 * at PEDAL_FAST_CP_PER_MS, 400 % a second: no 0 <-> 6 jump, and a
 * full-throttle tip-in reaches 90 % within about 0.9 s (the owner accepts a
 * second). One regime per 0x280 frame: a frame that would cross the band's
 * edge stops on it, 10 ms at most of the other rate lost.
 *
 * PEDAL_REST_MS: the pedal counts as at rest for the torque rule only once
 * it has stayed there this long, the same flipping. */
#define PEDAL_RAW_REST          35u
#define PEDAL_RAW_FULL          218u
#define PEDAL_SCALE_Q8          ((10000UL * 256UL + (PEDAL_RAW_FULL - PEDAL_RAW_REST) / 2u) / \
                                 (PEDAL_RAW_FULL - PEDAL_RAW_REST))
#define PEDAL_FULL_CP           10000u      /* 100.00 %                      */
#define PEDAL_BAND_CP           600u        /* 6.00 %                        */
#define PEDAL_SLOW_CP_PER_MS    1u          /* the band in 600 ms            */
#define PEDAL_FAST_CP_PER_MS    40u         /* 400 % a second                */
#define PEDAL_REST_MS           300u

/* Power goes on the wire in ONE byte, offset: raw = kW + POWER_OFFSET_KW, so
 * -64..191 kW. A DECISION over a signed byte: the display's own reference
 * files carry signed fields only two bytes wide (mfd15, tri/reference), so a
 * one-byte two's complement is unproven there while an offset (initOffset)
 * is what CLT already uses. Torque stays two bytes, signed (Math1 in
 * S-LINKG4X is one such field, big endian). */
#define POWER_OFFSET_KW         64

/* power [kW] = torque [Nm] * rpm / 9550, rearranged for the scaled units:
 * power_d [0.1 kW] = torque_cnm * rpm / 95500 */
#define POWER_DIVISOR           95500ul

/* --- persistence -------------------------------------------------------- */

/* Circular buffer in the PIC's 1 kB EEPROM. 64 slots of 12 bytes is 768 B
 * and spreads the wear sixty-four ways. */
#define PERSIST_RECORD_BYTES    12
#define PERSIST_SLOTS           64

/* TWENTY SECONDS, NOT SIXTY. What the interval really sets
 * is how much is thrown away at every ignition-off: the accumulators live in
 * RAM and the stored record is 0 to PERSIST_INTERVAL_MS old, so a switch-off
 * discards half of it on average. persist.h has the full argument; the short
 * version is that the loss is systematic, one-directional, and larger in fuel
 * than in distance, so it biases FuelAvg low.
 *
 * The four intervals costed, on a 600 km / 55 l tankful of sixty journeys
 * (city driving, the pessimistic end) against D120's 100 K writes per byte
 * over 64 slots:
 *
 *   interval   FuelAvg error   endurance, engine-on   at 1 h of driving a day
 *      60 s       -0.51 %            12.2 years              292 years
 *      30 s       -0.26 %             6.1 years              146 years
 *   >> 20 s       -0.17 %             4.1 years               97 years
 *      10 s       -0.09 %             2.0 years               49 years
 *
 * Endurance is not the constraint in any of those rows and never was -- see
 * the D124 note in CLAUDE.md, which is easy to read as tighter than it
 * is. 20 s cuts the error to a sixth of one display digit and still outlasts
 * the car by a factor of five. Below that the returns are deep into what
 * nothing can show.
 *
 * WHAT IT COSTS. Three writes a minute instead of one, so 0.24 % of the time
 * is spent blind behind a 48 ms write instead of 0.08 %, and about 90 frames a
 * minute are dropped instead of 30 (docs/firmware/timing.md). All of them are harmless: the fuel counter
 * is absolute so a gap costs nothing, and distance is integrated against the
 * clock rather than against frame arrivals. It also triples the chance that a
 * given switch-off tears a write -- one in 417 rather than one in 1,250 --
 * while cutting what a torn write loses from 60 s to 20, which is a better
 * trade than it first looks.
 *
 * WHAT WAS REJECTED. Writing when the car comes to rest, which sounds like the
 * targeted fix and is not: it would take the distance loss to zero and leave
 * the fuel loss alone, and since FuelAvg is a RATIO whose error is the
 * DIFFERENCE between the two losses, removing one of them makes the displayed
 * average slightly worse (-0.55 % against -0.51 %). It would also be hundreds
 * of writes in a traffic jam. Shortening the interval shrinks both losses
 * together, which is why it is the answer and stopping is not. */
#define PERSIST_INTERVAL_MS     20000u      /* at most three times a minute */

#endif /* CONFIG_H */
