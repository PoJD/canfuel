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
#define CAN_ID_ENGINE           0x280u  /* rpm, throttle, load, torque      */
#define CAN_ID_COOLANT          0x288u  /* coolant temperature              */
#define CAN_ID_TANK             0x320u  /* fuel level, reserve lamp, doors  */
#define CAN_ID_OIL              0x420u  /* oil temperature                  */
#define CAN_ID_FUEL             0x480u  /* the fuel counter; no fixed period */

/* Outgoing, ours. Free on this bus -- see docs/firmware/frames.md. */
#define CAN_ID_TX_FUEL          0x600u  /* 100 ms */
#define CAN_ID_TX_ENGINE        0x601u  /* 100 ms */
#define CAN_ID_TX_TRIP          0x602u  /*   1 s  */
#define CAN_ID_TX_DIAG          0x603u  /*   1 s  */
#define CAN_ID_TX_HEALTH        0x604u  /*   1 s  */
#define CAN_ID_TX_CYL           0x605u  /*   1 s  */
#define CAN_ID_TX_DRIVE         0x606u  /*   1 s  */
#define CAN_ID_TX_PREV          0x607u  /*   1 s  */

/* --- the diagnostic frame, 0x603 ---------------------------------------- */

/* 0x603 exists so that "is this thing healthy" can be answered from the bus
 * instead of from a blink pattern somebody has to interpret. The ECAN error
 * counters are otherwise readable only by code running on the part: nothing
 * transmits them, IPECMD reads flash and EEPROM but not RAM, and a live read
 * would mean a debugger and the IDE this project does not use. So the LED was
 * the only instrument, and an LED asks a human to tell 2.5 Hz from 5 Hz
 * correctly, once, in a car, from an awkward angle.
 *
 * ⚠ **It is only transmitted while the DBG_EN jumper is fitted.** Nobody is
 * reading it in a closed dashboard, and a frame a second for nobody is bus
 * traffic and CPU we can decline to spend. JP1 already means "somebody is
 * looking at this device"; this is the second thing that means.
 *
 * ⚠ It cannot help in HAL_CAN_MODE_LISTEN_ONLY, and no frame could: that mode
 * transmits nothing at all (DS39977C §27.3.4). There the LED is still the only
 * channel there is. tools/bench_test.py reads this frame; docs/firmware/install.md
 * steps 7 and 9 are where it is used, and docs/firmware/frames.md is the layout.
 *
 * S-AQY.TRI decodes it, bit by bit, so it can be read off the display with the
 * jumper fitted.
 *
 *   b0  ECAN receive error counter, RXERRCNT
 *   b1  ECAN transmit error counter, TXERRCNT
 *   b2  COMSTAT bits 5-0, the module's own error state (Register 27-4)
 *   b3  DIAG_FLAG_*, ours
 *   b4  bits 4-0 RESET_CAUSE_*, bits 7-5 DIAG_LAYOUT_VERSION
 *   b5  hal_can_send() refusals since power-up, saturating
 *   b6  uptime, seconds, high byte  } saturating at 0xFFFF, which is
 *   b7  uptime, seconds, low byte   } 18 hours
 *
 * The version shares a byte with the reset cause because all eight bytes are
 * spoken for and neither needs a whole one: five reset causes exist and three
 * bits of version is seven revisions of a frame that lives in one repository
 * and is pinned by test_txframes.c.
 */
#define DIAG_LAYOUT_VERSION     1u
#define DIAG_VERSION_SHIFT      5u
#define DIAG_RESET_CAUSE_MASK   0x1Fu

#define DIAG_FLAG_CAN_OK        0x01u   /* hal_can_init() reached its mode   */
#define DIAG_FLAG_SILENT        0x02u   /* a silent build -- loopback, since
                                         * listen only cannot transmit this  */
#define DIAG_FLAG_UNHEALTHY     0x04u   /* latched: an error or an overflow,
                                         * ever, since power-up             */
#define DIAG_FLAG_DATA_LIVE     0x08u   /* frames are arriving right now     */
#define DIAG_FLAG_PERSIST_OK    0x10u   /* persist_load() found a record     */
#define DIAG_FLAG_UNHEALTHY_NOW 0x20u   /* the same fault, but current       */

/* TWO FLAGS FOR ONE FAULT, AND THE LED FOLLOWS THE SECOND.
 *
 * The module's error counters walk back to zero on their own once the bus
 * behaves -- measured, from 128 to 0 -- so a fault that came and went leaves
 * no trace at all. That is what DIAG_FLAG_UNHEALTHY is for, and why it never
 * clears: it is the only thing that can say "something happened while nobody
 * was looking".
 *
 * The cost of driving LED_CAN from it is that one transient blinks the LED
 * until the next reset, and after that the light says nothing about now.
 * DIAG_FLAG_UNHEALTHY_NOW is the live half: set while an error counter is
 * non-zero or an overflow has just been seen, and held for a moment
 * afterwards, because an overflow is an instant and a 100 ms blink is not
 * something anybody can see. The LED follows this one, so it goes out when the
 * bus recovers; the frame keeps both, so the history is not lost.
 *
 * The hold counts down once per TX_FAST_MS, in the slot that reads the
 * counters, so fifteen of them is 1.5 s: long enough that a single overflow is
 * unmistakable, short enough that the light stays honest about the present. */
#define DIAG_UNHEALTHY_HOLD     15u

/* Why the part last started, out of RCON and STKPTR -- see hal_sys.h. Zero is
 * a legitimate answer: an MCLR reset is none of these, and that is what a
 * programmer leaves behind. */
#define RESET_CAUSE_POWER_ON    0x01u
#define RESET_CAUSE_BROWN_OUT   0x02u   /* the car's supply sagged past BORV */
#define RESET_CAUSE_WATCHDOG    0x04u   /* a hang; the one that means a bug  */
#define RESET_CAUSE_RESET_INSTR 0x08u
#define RESET_CAUSE_STACK       0x10u   /* STKFUL/STKUNF, with STVREN on     */

/* --- the engine-health frame, 0x604 ------------------------------------- */

/* A trend instrument, not a fault detector. It grades how steadily the engine
 * idles and records how it started, from engine speed and a clock alone, so
 * that plugs or an injector going off can be SEEN on the display over months
 * rather than inferred from how the car feels. docs/firmware/frames.md has the layout
 * and the argument; docs/firmware/can-decoding.md, trap 6, has the worked arithmetic
 * from a raw frame to the byte.
 *
 * ⚠ **NOT JP1-gated.** 0x603 sets the opposite precedent: CAN diagnostics are
 * for somebody who has opened the dashboard. This is for a closed one, so it
 * is an ordinary frame like 0x600-0x602.
 *
 * ⚠ **Built before a healthy idle was ever recorded, deliberately.** The
 * design said nothing gets built until a healthy grade separates from a sick
 * one, and the post-repair drive could not supply one because the idle was
 * not healthy yet. The maintainer's decision was to build it anyway, BECAUSE
 * the idle is about to be worked on and the effect is wanted on the display
 * rather than by capture. So the index is anchored at the old engine (100)
 * and has not been validated against a well one. The layout carries a
 * version, so a later re-anchoring costs no layout change.
 *
 *   b0  IdleHealth   0-200, 100 = the engine before the repair.
 *                    255 = not known (under IDLE_FIRST_STEPS graded)
 *   b1  Misfires     dips of IDLE_TRIP_RPM in the last MISF_WINDOW_S s of
 *                    settled idle, saturating at 254. 255 = no settled idle
 *                    yet this start
 *   b2  IdleSec      settled idle this start, seconds, saturating at 254
 *   b3  MisfAvg      the start's dips per minute of settled idle, 0.1 units,
 *                    saturating at 254. 255 = under a second of idle
 *   b4  StartCrank   first turn to first firing, 32 ms units, saturating 254
 *   b5  StartDip     rpm lost after first firing, saturating 254
 *   b6  StartClt     coolant at first firing, C + 50
 *   b7  HEALTH_FLAG_* in bits 4-0, HEALTH_LAYOUT_VERSION in bits 7-5
 *
 *   b4-b6 read 255 when the start was not seen from a standstill, when it is
 *   still being measured, or -- b6 only -- when no 0x288 had arrived.
 *
 * ⚠ **255 IS "NOT KNOWN" EVERYWHERE INSIDE, AND ZERO NEVER IS.** A grade of
 * zero is a perfectly smooth engine, the one wrong answer that will be
 * believed, so every field that is not known yet holds 255 rather than zero,
 * and the raw fields saturate at 254 to keep 255 unambiguous. On the wire
 * the same field is one up and "not known" is 0 (WIRE_BIAS, below), so the
 * whole frame is zero while the bus is quiet, as the other frames are. */
#define HEALTH_LAYOUT_VERSION   3u     /* 2 since 4/11/2026: b1, b3; 3 since
                                          version 3.0: the wire bias below */
#define HEALTH_VERSION_SHIFT    5u
#define HEALTH_UNKNOWN          255u
#define HEALTH_SAT              254u

/* ON THE WIRE, "NOT KNOWN" IS ZERO, AND EVERY READING IS ONE UP (version 3.0;
 * the owner's decision, 18/12/2026). Inside the firmware a figure of 0x604 to
 * 0x607 is what is said above -- HEALTH_UNKNOWN where not known, its reading
 * saturating at HEALTH_SAT -- and the EEPROM keeps it so. txframes.c adds
 * WIRE_BIAS to every such byte as it assembles the frame, and the TRI takes
 * one unit off again: 255 wraps to 0, so every "not known" on the display is
 * the row's lowest figure -- -1 on every row that cannot go below zero, -64.5
 * on the deviations, -51 on StartClt -- and a quiet bus, zero in every byte
 * of every frame, reads "not known" on these rows too. Before, the owner had
 * to remember 255 on most rows, +63.5 on the cylinders and 15 on the nibbles.
 *
 * A row scaled in tenths cannot reach -1 with one unit, so it is biased by
 * ten (MisfAvg, Misf): its reading saturates at 24.5 a minute instead of
 * 25.4, which no idle without an injector unplugged has come near. StartCrank
 * in 32 ms units is biased by 31, the whole units in a second: with the TRI's
 * offset of -1 s, "not known" reads -1.00 and every reading 8 ms low, a
 * quarter of its own step; saturating at 7.17 s instead of 8.1. The nibbles
 * of 0x605 b6 are biased one each, 15 wrapping to 0. IdleS (0x606/0x607
 * b0-b1) is a duration that is always known, zero on a quiet bus, and is
 * sent as it is; so are the flags. */
#define WIRE_BIAS               1u
#define WIRE_BIAS_TENTHS        10u
#define WIRE_BIAS_CRANK         31u

#define HEALTH_FLAG_IDLING      0x01u   /* settled idle now: the grade steps  */
#define HEALTH_FLAG_START_SEEN  0x02u   /* this start was watched from rest   */
#define HEALTH_FLAG_DATA_LIVE   0x04u   /* frames are arriving right now      */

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

/* THE IDLE GATE AND THE SETTLE RULE, which decide which samples are graded at
 * all -- dips_cheap()'s, verbatim, so that the grade and the count are taken
 * over the same samples. Idle is STANDSTILL_MMH and THROTTLE_REST from the
 * torque rule, the same two definitions and not copies of them.
 *
 * A first-order baseline follows engine speed from the moment the gate opens,
 * over 2**IDLE_BASE_SHIFT frames (2.7 s). Grading starts after IDLE_SETTLE_MS
 * of QUIET, not of elapsed time: any sample IDLE_TRIP_RPM or more below the
 * baseline before then restarts the delay. A fixed delay books the tail of
 * the descent from driving speed as roughness on every stop longer than the
 * delay -- the fixtures' stops are too short to show it and a three-minute
 * idle shows it every time. dips_cheap()'s docstring has the measurement. */
#define IDLE_BASE_SHIFT         8u
#define IDLE_TRIP_RPM           20u
#define IDLE_SETTLE_MS          3000u

/* THE GRADE'S FIRST SECONDS (the owner, 18/12/2026: "ideally 5 s"; until
 * then IdleHealth waited IDLE_CONVERGE_S = 30 s, because a filter that starts
 * from zero reads HEALTHY until it has converged). The filter now starts as a
 * plain mean, which reads the right level from its first step and only gets
 * quieter: the first IDLE_FIRST_STEPS steps of a start are summed, the next
 * as far as 2**ROUGH_SHIFT go through the filter of half the length (shift
 * ROUGH_SHIFT - 1, read doubled), and at 2**ROUGH_SHIFT the accumulator is
 * doubled into the grade's own filter -- shifts by constants only. IdleHealth
 * and 0x606's samples are known from IDLE_FIRST_STEPS steps, about 4.8 s of
 * warm idle. MEASURED (aqyecu's corpus, 128 warm stops of a minute or more,
 * 57 captures, against the minute's mean, a stop grading 45-101): at 5 s a
 * median 9 and a 90th percentile 28 points out, at 20 s 8 and 17, from about
 * 40 s 5 and 12 as before; the old filter published 5 and 11 at 30 s. A
 * DECISION: a noisier first figure over none for half a minute; the first
 * seconds of a stop read some 10 % rougher than its minute, which the bus
 * shows too. tools/idledips.py roughness() is the oracle. */
#define IDLE_FIRST_STEPS        128u
#if IDLE_FIRST_STEPS != (1u << (ROUGH_SHIFT - 1u))
#error "IDLE_FIRST_STEPS must be half of 2**ROUGH_SHIFT: the gears are shifts."
#endif

/* THE MISFIRE ESTIMATE, b1 and b3 (layout 2, 4/11/2026, the owner's request:
 * replacing IdleRough, which only restated IdleHealth, and the never-used
 * StartHealth). dips_cheap() in tools/idledips.py on the idle gate above: an
 * event is a sample IDLE_TRIP_RPM or more below the baseline, and the next
 * needs engine speed back within MISF_REARM_RPM of it first. Counted into
 * MISF_WINDOW_S buckets of one second of SETTLED IDLE, so the window holds
 * still while the car moves. misfires() in idledips.py is the oracle.
 *
 * Why 20 and a minute, measured (docs/firmware/can-decoding.md question 11,
 * *Misfires*): over every capture with a VCDS 014 log beside it, warm and
 * standing, no moment had 014 counting in the previous minute with this
 * window at zero, and it read zero in about a quarter of the moments 014 was
 * silent. Per event it
 * misses most of 014's counts, so it is a minute counter or nothing. It is
 * an ESTIMATE of 014 at a standing idle, not 014; driving it does not count.
 *
 * MisfAvg is total * MISF_AVG_SCALE / whole idle seconds, rounded: one
 * division by a variable a second, in the 1 s health slot. A DECISION: the
 * alternative, an average of completed minutes, is the same division. */
#define MISF_REARM_RPM          10u
#define MISF_WINDOW_S           60u
#define MISF_AVG_SCALE          600u    /* 0.1 events a minute: 60 s x 10    */
#define MISF_TOTAL_MAX          65535u

/* THE START. First firing is the first 0x280 at or above START_FIRED_RPM. A
 * DECISION: both recorded starts crank on a plateau of 200-270 rpm and fire
 * at 450-451, so 400 has margin at both ends -- but cranking speed moves with
 * the battery, the oil and the temperature, and two starts bracket none of
 * that. The first few good starts will say whether it wants moving.
 *
 * StartDip is the first-firing speed minus the lowest in the START_DIP_MS
 * after it: 451 -> 311 on the start that nearly died, 450 -> 331 after the
 * repair.
 *
 * StartCrank is in units of 2**START_CRANK_SHIFT ms, 32 ms, where the design
 * proposed 0.05 s. A unit we choose is one we may choose to be a shift
 * (docs/firmware/optimisation.md §11); 32 ms resolves the 0.41 s between the two
 * recorded starts thirteen times over, and 254 counts is 8.1 s of cranking,
 * past which the answer is "a very bad start" whatever the digit.
 *
 * ⚠ A START IS MEASURED ONLY IF THE ENGINE WAS SEEN STOPPED FIRST -- stricter
 * than the design's "first sample below START_FIRED_RPM". A converter that
 * powers up with the starter already turning would start its clock late and
 * report a short crank, which reads as a GOOD start. */
#define START_FIRED_RPM         400u
#define START_DIP_MS            2000u
#define START_CRANK_SHIFT       5u

/* --- the cylinder frame, 0x605 ------------------------------------------ */

/* EACH CYLINDER'S SHARE OF THE IDLE, LIVE. Added 22/11/2026 at the owner's
 * request: the measurement the engine-health investigation turns on --
 * cylinder 3's deficit and its swell (aqyecu's docs/engine-health/open.md S1) -- was
 * available only from a capture through aqyecu's tools/cylscan.py. This is that
 * reading, cut down to what a PIC18 can carry.
 *
 * REBUILT 18/12/2026 on the camshaft's mark (docs/firmware/can-decoding.md,
 * "The camshaft's mark") at the owner's request: the cylinders are named by
 * the timing of 0x280's frames and by nothing else, and the figure is a
 * running one at every idling stroke -- the car standing or crawling in a
 * queue -- instead of one block per 19 s of a settled standing idle.
 *
 * WHAT IT DOES, on every 0x280 frame (cyl_track() in compute.c; CylTrack in
 * tools/idledips.py is the oracle, line for line):
 *
 *  1. THE STROKE COUNT. Every change of 0x280's engine speed is one
 *     180-degree window, one power stroke (can-decoding.md, trap 6). Engine
 *     speed integrated over time is crank angle, so a phase-locked count
 *     puts every change on its stroke and every stroke in one of four
 *     slots. It runs between CYL_LOCK_MIN_Q4 and CYL_LOCK_MAX_Q4 whatever
 *     the pedal and the road speed, so that a name found at one stop is
 *     still the name at the next.
 *  2. THE MARK. The ECU sends the two frames after cylinder 4's change of
 *     speed late: the span from a change to the second frame after it is
 *     about 0.9 ms longer in that slot than in the other three. Each slot's
 *     first CYL_MARK_ROUND spans of a round are summed; when the four are
 *     full the round goes into the totals, and the slot whose total leads
 *     the next by the larger of CYL_MARK_FLOOR_MS and CYL_MARK_SLOPE_MS a
 *     round is cylinder 4's. The totals start again at a decision and after
 *     CYL_MARK_LIMIT rounds. A decision that contradicts the name held
 *     clears the name and everything summed under it.
 *  3. THE FIGURE. A stroke with the pedal at rest (THROTTLE_REST) and
 *     engine speed at or under CYL_IDLE_MAX_Q4, after CYL_QUIET_STROKES of
 *     them in a row, gives its step from the stroke before to its slot.
 *     CYL_SUB_STROKES of them are a sub-block; sub-blocks are summed up to
 *     CYL_ACC_SUBS (512 strokes) and from there each new one comes in
 *     against an eighth let go. With a name held, a figure is made when the
 *     sum holds 1, 2, 4 or 8 sub-blocks -- a shift brings each to the scale
 *     of 512 strokes -- and then at every sub-block: the first about 2.5 s
 *     into an idle, then one about every 2.5 s at 800 rpm. The four sums
 *     become each cylinder's deviation from the four's mean, in per cent of
 *     one stroke's work, the way cylscan.deviation() does it: the crank
 *     wheel's alternation taken out (CYL_WHEEL_Q16), a quarter of each
 *     stroke's loss given back from the slot before (CYL_K*), the slots
 *     named from cylinder 4's by the firing order 1-3-4-2.
 *
 * ⚠ A FIGURE AFTER ONE SUB-BLOCK IS SIXTEEN STROKES A CYLINDER and moves by
 * several per cent; it settles as the sum fills. That is the price of a
 * figure in a queue, and the owner's choice (18/12/2026).
 *
 * ⚠ THE CONVERTER'S TIMESTAMP IS ITS MAIN LOOP'S PASS, not the adapter's
 * clock the mark was measured with (span sd 1.35 ms in the captures). In
 * the car (2.1, 18/12/2026) it cost nothing visible: named at every standing
 * stop; in a crawl CYL_FLAG_NAMED is often 0, and the oracle, which has no
 * such clock, does the same (docs/firmware/frames.md, 0x605).
 *
 *   b0-b3  Cyl1-Cyl4  deviation, 0.5 % of a stroke, 128 = the mean:
 *                     shown = raw x 0.5 - 64. Saturates at 0 and 254.
 *   b4     CylWeak    the weakest of the four, 1-4
 *   b5     CylBlocks  figures made this start, saturating at 254
 *   b6     the knock control's retard, two nibbles (below, "the knock
 *          control's retard"): PullRetard low, DrvRetard high. Layout 2;
 *          reserved, 255, in layout 1 -- it is here because the byte was
 *          free, not because it is a cylinder's
 *   b7     CYL_FLAG_* in bits 4-0, CYL_LAYOUT_VERSION in bits 7-5
 *
 * 255 is "not known" in every byte, as on 0x604 -- 0 on the wire, every
 * figure one up (WIRE_BIAS): before the first figure of a start, and on a
 * quiet bus. A figure is HELD until the next one or the
 * next start, so the display keeps the last idle's reading through the
 * drive that follows. CYL_FLAG_NAMED says a name is held NOW: without it no
 * figure is made, so it tells a live reading from a held one. A figure is
 * never sent under a guessed name.
 *
 * The constants below that are not a unit are DECISIONS, each against
 * cylscan's floating-point reading on the captures:
 *
 *   CYL_PLL_SHIFT     the phase correction per change, 1/16 against
 *                     cylscan's 0.05: a shift, not a multiply. cylscan's
 *                     look-ahead of 0.75 stroke is left out -- it cannot be
 *                     done causally.
 *   CYL_MAX_DT_MS     a gap between two 0x280 frames longer than this drops
 *                     the lock, the name and the sums; cylscan ends a run
 *                     at 100 ms and the EEPROM write alone blocks for about
 *                     48.
 *   CYL_MAX_SKIP      more strokes than this between two changes is a lost
 *                     count, not held values: everything starts again.
 *   CYL_STEP_CLAMP_Q4 one step is clamped to +-100 rpm, far outside any idle
 *                     step (a dead stroke is -24 to -33 rpm), so it keeps the
 *                     sums unsigned and changes nothing real.
 *   CYL_LOCK_MIN_Q4, CYL_LOCK_MAX_Q4   500 and 2400 rpm: under the first the
 *                     engine is cranking or stalling; over the second a
 *                     stroke is under 12.5 ms and the 10 ms frame no longer
 *                     shows every one. Measured on the captures of
 *                     17/12/2026: no slip of the count between two stops of
 *                     a drive inside these.
 *   CYL_MARK_MAX_Q4   1800 rpm: the mark sits in cylinder 4's slot up to
 *                     there and spills into the next above 2300
 *                     (can-decoding.md).
 *   CYL_IDLE_MAX_Q4   1150 rpm: an idle and its fast idle, and a crawl in
 *                     gear with the pedal at rest; above it the pedal at
 *                     rest is an overrun, not an idle.
 *   CYL_QUIET_STROKES 16, about 0.6 s: the pedal's release and the idle
 *                     controller's catch are not a cylinder's.
 *   CYL_SUB_STROKES, CYL_ACC_SUBS   64 x 8 = 512: powers of two, so that
 *                     every sum is a mean without a division.
 *   CYL_MARK_LOST_MS  a span of 25 ms or more lost a frame and is left out.
 *   CYL_MARK_ROUND, CYL_MARK_FLOOR_MS, CYL_MARK_SLOPE_MS, CYL_MARK_LIMIT
 *                     64 spans a slot, 80 ms, 28 ms a round, 32 rounds. On
 *                     the 358 standing runs of aqyecu's corpus: 354 named,
 *                     none wrong, the median after 612 strokes; with the
 *                     spans put on random slots, none named (aqyecu's
 *                     tools/cammark.py --rounds, --shuffled). A floor alone
 *                     named a third of those falsely.
 *
 * And the two carried over from aqyecu's tools/cylscan.py, where each is
 * measured:
 *
 *   CYL_WHEEL_Q16     WHEEL_ALT, 0.00217 of engine speed, x 2**16 = 142.
 *   CYL_K0..CYL_K3    the inverse of OWN_SHARE = 0.77, the stroke's loss in
 *                     its own slot, already divided by STROKE_RPM = 34 rpm
 *                     of step for a whole stroke and scaled to half per
 *                     cents of the units the sums are in, x 2**20. K1 and K3
 *                     are negative; their magnitudes are here. */
#define CYL_STROKE_PH           120000UL /* rpm_q4 x ms in one stroke: 30000 x 4 */
#define CYL_HALF_PH             60000UL
#define CYL_PLL_SHIFT           4u
#define CYL_MAX_DT_MS           200u
#define CYL_MAX_SKIP            3u
#define CYL_STEP_CLAMP_Q4       400u
#define CYL_LOCK_MIN_Q4         2000u    /* 500 rpm  */
#define CYL_LOCK_MAX_Q4         9600u    /* 2400 rpm */
#define CYL_MARK_MAX_Q4         7200u    /* 1800 rpm */
#define CYL_IDLE_MAX_Q4         4600u    /* 1150 rpm */
#define CYL_QUIET_STROKES       16u
#define CYL_SUB_STROKES         64u
#define CYL_ACC_SUBS            8u
#define CYL_MARK_LOST_MS        25u
#define CYL_MARK_ROUND          64u
#define CYL_MARK_FLOOR_MS       80u
#define CYL_MARK_SLOPE_MS       28u
#define CYL_MARK_LIMIT          32u
#define CYL_NO_NAME             255u
#define CYL_WHEEL_Q16           142u
#define CYL_K0                  3943u
#define CYL_K1                  1178u    /* negative */
#define CYL_K2                  352u
#define CYL_K3                  105u     /* negative */
#define CYL_RAW_MEAN            128L     /* the byte for a cylinder at the mean */

#define CYL_LAYOUT_VERSION      2u
#define CYL_FLAG_NAMED          0x01u   /* the mark holds a name now            */
#define CYL_FLAG_DATA_LIVE      0x04u   /* frames are arriving right now        */

/* --- the drive's warm idles, 0x606 and 0x607, and their EEPROM record --- */

/* A SUMMARY OF EVERY DRIVE'S WARM IDLES. The owner's request, 22/11/2026:
 * a handful of numbers per drive that he can report, so that drives can be
 * compared without a capture. A drive is one power-up of the converter, i.e.
 * one ignition cycle; an engine restart inside it does not start a new one.
 *
 * With the oil at or above HIST_WARM_OIL_C100: IdleS, Health and Misf over
 * the drive's settled standing idle (the 0x604 gate and settle rule, warm),
 * Weak and WeakCyl over every warm 0x605 figure, crawling ones included
 * (version 2.1), and Knocks over the drive's pulls, warm or not:
 *
 *   IdleS     seconds of warm settled idle, saturating at 65535
 *   Health    the mean of IdleHealth, sampled once per second of warm
 *             settled idle once the grade is known (IDLE_FIRST_STEPS)
 *   Misf      the misfire estimate's events (0x604's Misfires) per minute
 *             of warm idle, 0.1 units: MisfAvg's arithmetic, warm only
 *   Weak      the mean of the weakest cylinder's 0x605 byte over the
 *             figures made warm, same units: shown = raw x 0.5 - 64.5 %
 *   WeakCyl   the cylinder that was the weakest in most of those figures
 *
 * 255 is "not known" in each, as on 0x604 -- 0 on the wire, every figure one
 * up, Misf ten (WIRE_BIAS). 0x606 is this drive's, live,
 * FROM ZERO AT EVERY POWER-UP and never seeded from the EEPROM (the owner,
 * 22/11/2026); 0x607 is the previous drive's, as the EEPROM held it at
 * power-up. The two
 * frames have the same layout:
 *
 *   b0-b1  IdleS, big endian     b2  Health     b3  Misf
 *   b4     Weak                  b5  WeakCyl    b6  Knocks (layout 2; the
 *                                               knock control's retard,
 *                                               below; reserved before)
 *   b7     HIST_FLAG_* in bits 4-0, HIST_LAYOUT_VERSION in bits 7-5
 *
 * DECISIONS, the owner's of 22/11/2026: a MEAN, not a median (a sum and a
 * count, no values kept); the current drive and the one before, not more.
 * Mine: warm is oil at 85 C, aqyecu's tools/cylscan.py's WARM_OIL_C, so a drive's
 * figure and a capture's warm runs mean the same thing.
 *
 * THE RECORD, HIST_RECORD_BYTES at HIST_BASE_ADDR, two slots HIST_SLOT_BYTES
 * apart, written alternately so that a write torn by the ignition leaves the
 * other intact; the sequence number says which is newer. In the 256 bytes the
 * trip ring leaves free (persist.h):
 *
 *   0-1 IdleS   2 Health   3 Misf   4 Weak   5 WeakCyl   6 seq   7 Knocks
 *   8-9 CRC-16
 *
 * TEN BYTES SINCE VERSION 3.0 (18/12/2026), nine before: Knocks came in
 * under the CRC. A nine-byte record fails the ten-byte check -- its CRC's
 * low byte is read as Knocks and its high byte, with a byte never written,
 * as the CRC; only two of the 65,536 CRC values pass -- so the first
 * power-up on 3.0 finds no previous drive and 0x607 says so until this
 * drive's record is written. The owner's decision, the same day: no code
 * spent on reading the old record for one drive.
 *
 * WRITTEN AT MOST ONCE IN HIST_INTERVAL_MS, ONLY WHEN IT CHANGED, AND NEVER
 * BEFORE IT SAYS SOMETHING: not before HIST_MIN_IDLE_S of warm idle and a
 * known Health. A drive with less leaves the previous drive's record in
 * place, so 0x607 shows the last drive that had one. The first write that
 * qualifies may come at once. DECISION, 2/12/2026: until then the first
 * write came at the first warm second, and the next five minutes later; a
 * drive with less warm idle than that left a one-second record over the
 * previous drive's -- Health 255 after a warm restart (the grade converges
 * on the drive's whole idle, cold included), and Misf from one second (0
 * or 254). The owner's drive home of 30/11 did it: half a minute of warm
 * idle, and 0x607 read 255 / 0.0 / not known at the next power-up. A
 * minute, not more, so a drive with a short stop still leaves a figure; not
 * less, so Misf rests on at least a minute's events. Endurance: the
 * data EEPROM is specified for 100 K erase/write cycles a byte minimum
 * (DS39977C Table 31-1, D120); two slots at one write in five minutes is
 * 200 K writes, over 16,000 hours of the converter powered. A write is
 * HIST_RECORD_BYTES x 4 ms typical (D122) of blocking, in a slot of its own
 * that sends nothing, as the trip record's is. Up to HIST_INTERVAL_MS of the
 * drive is lost at ignition-off; for a summary of a drive that is the
 * design, not a fault. */
#define HIST_WARM_OIL_C100      8500    /* oil at 85 C                       */
#define HIST_INTERVAL_MS        300000UL /* five minutes                     */
#define HIST_MIN_IDLE_S         60u     /* a minute of warm idle, at least   */
#define HIST_BASE_ADDR          768u
#define HIST_SLOT_BYTES         16u
#define HIST_RECORD_BYTES       10u
#define HIST_LAYOUT_VERSION     2u
#define HIST_FLAG_DATA_LIVE     0x04u   /* frames are arriving right now     */
#define HIST_FLAG_STORED        0x01u   /* 0x607: a record was found         */

/* --- the knock control's retard through a pull: 0x605 b6, 0x606 b6 ------ */

/* AN APPROXIMATION OF VCDS BLOCK 020, FROM 0x280 ALONE. The owner's request,
 * 18/12/2026: the spark the ECU's knock control takes back in a
 * full-throttle pull, without a laptop. docs/firmware/can-decoding.md, "The
 * knock control's retard on 0x280", has what the bus carries and how it was
 * measured; frames.md what the display shows.
 *
 * WHAT THE BUS CARRIES. 0x280 b1 and b4 are one torque, at two sparks: b4 at
 * the map's spark with the four cylinders' mean knock retard, b1 at the spark
 * of the cylinder the ECU computed last, its own retard in it. A frame
 * carries whichever cylinder came last, so ONE CYLINDER'S RETARD STANDS ON
 * ABOUT ONE FRAME IN FOUR, AT ITS FULL SIZE, and the frames between read
 * nothing, or a bit or two the other way:
 *
 *     b4 - b1:   0 0 0 5 0 0 3 0 0 0 5 0 ...      one cylinder at 4.5 degCA
 *
 * WHAT IT DOES, on every 0x280 frame (knock_frame() in compute.c; KnockTrack
 * in tools/idledips.py is the oracle, line for line):
 *
 *  1. THE PULL. The throttle byte at KNOCK_PULL_THROTTLE or more; read from
 *     KNOCK_HOLD_FRAMES after it got there. Under it everything but the
 *     figures is cleared.
 *  2. THE DIFFERENCE, b4 - b1 + KNOCK_D_BIAS in one byte; a frame where it is
 *     over KNOCK_D_SPAN is not the knock control's and breaks the run of
 *     neighbours.
 *  3. A SPIKE: the frame before this one stood KNOCK_SPIKE bits or more over
 *     both its neighbours. That is one cylinder's own retard by
 *     construction -- what all four share is on neighbouring frames alike.
 *  4. THE LEAKY COUNT: KNOCK_GAIN up at a spike, one down at every frame
 *     read, never over KNOCK_CEIL. A RETARD IS PRESENT with the count at
 *     KNOCK_PRESENT or more.
 *  5. THE FIGURES, while one is present: the spike's size, in bits, into the
 *     pull's largest and the drive's largest; and A KNOCK counted when a
 *     retard becomes present, and again whenever a spike stands KNOCK_STEP
 *     bits or more over the size the last knock was counted at.
 *
 *   0x605 b6, low nibble   PullRetard  the largest spike of the pull now
 *                          running or last finished, bits; 0 = read, nothing
 *                          found; saturates at KNOCK_NIBBLE_MAX
 *   0x605 b6, high nibble  DrvRetard   the largest of the drive, the same
 *   0x606 b6               Knocks      the drive's knocks, saturating at
 *                          KNOCK_COUNT_MAX; kept in the drive record, so
 *                          0x607 b6 is the previous drive's
 *
 * NOT KNOWN is all ones, as everywhere: 15 in a nibble and 255 in Knocks,
 * until the drive's first pull has been read, and on a quiet bus; on the
 * wire every nibble and Knocks are one up and "not known" is 0 (WIRE_BIAS). A drive
 * is one power-up, as for 0x606.
 *
 * WHAT A BIT IS. The torque that cylinder loses on the ECU's own curve of
 * spark efficiency, so its worth in degrees moves with where the map's spark
 * stands on that curve. On the ECU images of 17/12/2026, against 020:
 * ABOUT ONE BIT A DEGREE AT 4,700-5,900 RPM (3.0 degCA reads 3, 4.5 reads
 * 5), less above 6,000 (3 to 5 degCA read 2, once nothing). NOT CONVERTED TO
 * DEGREES -- a decision, the owner's and mine, 18/12/2026: it would take the
 * image's own spark line and the ECU's curve in here, and above 6,000 rpm
 * the retard is under the byte's resolution whatever is multiplied.
 *
 * WHAT IT IS NOT. No cylinder is named (no byte says which a frame carries,
 * and the camshaft's mark lets go above CYL_LOCK_MAX_Q4). Knocks is A FLOOR:
 * a second cylinder knocking under the first's retard only makes spikes
 * more often, and a knock that brings a retard back to where it stood is
 * not told from its holding. And it counts RETARDS, NOT BANGS: one the ECU
 * had stored and puts back after a gear change is counted like a fresh one
 * if it outlasts KNOCK_HOLD_FRAMES. Blind where the map's spark stands
 * before the ECU's optimum (the original calibration above about 5,900 rpm).
 *
 * The constants are DECISIONS, each against the 020 logs of aqyecu's
 * captures 86, 87 and 88 (46 pulls: a knock found in 12 of the 13 that 020
 * shows 1.4 degCA or more in, in none of the 33 where 020 stays at zero;
 * aqyecu's tools/knockbus.py --vcds is the same rule):
 *
 *   KNOCK_PULL_THROTTLE  205: the pedal on the floor reads 217-218; away
 *                        from it the difference carries the spark's reserve
 *                        and every intervention.
 *   KNOCK_HOLD_FRAMES    100, about a second: the tip-in's own retard and
 *                        the torque's build-up are over.
 *   KNOCK_D_BIAS, KNOCK_D_SPAN   b4 - b1 from -8 to 30 is read. The rev
 *                        limiter puts 41-46 on it, a gear change and the
 *                        traction control 40 to 110; a cylinder without a
 *                        retard reads a bit or two under the mean's. The
 *                        bias keeps the byte unsigned.
 *   KNOCK_SPIKE          2: the bytes' own rounding is two bits, and comes
 *                        in runs, on neighbouring frames alike.
 *   KNOCK_GAIN, KNOCK_CEIL, KNOCK_PRESENT   8, 64, 24: one retarded cylinder
 *                        spikes on 15-25 % of a pull's frames and the count
 *                        climbs; the stray spikes of a rounding run (under
 *                        5 %) leak away. Four spikes on alternate frames,
 *                        or five at one frame in four, make a retard
 *                        present; the size its knock was counted at is
 *                        forgotten when the count has run out, 64 frames
 *                        after the last spike at most.
 *   KNOCK_STEP           2: the ECU takes 3.0 or 4.5 degCA a knock.
 *   KNOCK_NIBBLE_MAX     14: 15 is "not known" (0 on the wire, WIRE_BIAS). The ECU's own ceiling is
 *                        15 degCA a cylinder.
 *   KNOCK_COUNT_MAX      254: 255 is "not known". */
#define KNOCK_PULL_THROTTLE     205u
#define KNOCK_HOLD_FRAMES       100u
#define KNOCK_D_BIAS            8u
#define KNOCK_D_SPAN            38u     /* b4 - b1 from -8 to 30             */
#define KNOCK_SPIKE             2u
#define KNOCK_GAIN              8u
#define KNOCK_CEIL              64u
#define KNOCK_PRESENT           24u
#define KNOCK_STEP              2u
#define KNOCK_NIBBLE_MAX        14u
#define KNOCK_COUNT_MAX         254u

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
 * So the scheduler emits AT MOST ONE FRAME PER SLOT and the slot is 25 ms:
 *
 *   slot & 3 == 0   0x600, ten times a second
 *   slot & 3 == 1   0x601, ten times a second, 25 ms behind it
 *   slot == 2       0x602, once a second
 *   slot == 3       0x603, once a second (with JP1 fitted)
 *   slot == 6       0x604, once a second
 *   slot == 10      0x605, once a second
 *   slot == 14      0x606, once a second
 *   slot == 18      0x607, once a second
 *   slot == 22      the EEPROM slot, 550 ms, in a slot that sends nothing
 *   slot == 26      the drive summary's EEPROM slot, 650 ms, the same way
 *
 * Nothing on the wire changes rate: both fast frames are still 10 Hz and the
 * slow ones 1 Hz. */
#define TX_SLOT_MS              25      /* one frame per slot, never two      */
#define TX_SLOTS_PER_SEC        40      /* 40 x 25 ms = one second            */
#define TX_SLOT_TRIP            2       /* 0x602 at 50 ms                     */
#define TX_SLOT_DIAG            3       /* 0x603 at 75 ms                     */
#define TX_SLOT_HEALTH          6       /* 0x604 at 150 ms; (6 & 3) == 2      */
#define TX_SLOT_CYL             10      /* 0x605 at 250 ms; (10 & 3) == 2     */
#define TX_SLOT_DRIVE           14      /* 0x606 at 350 ms; (14 & 3) == 2     */
#define TX_SLOT_PREV            18      /* 0x607 at 450 ms; (18 & 3) == 2     */
#define TX_SLOT_HIST            26      /* 650 ms, and sends nothing          */
#define TX_SLOT_PERSIST         22      /* 550 ms, and sends nothing          */

#define TX_FAST_MS              100     /* 0x600 and 0x601, four slots apart  */
#define TX_SLOW_MS              1000    /* 0x602-0x604 and the EEPROM slot    */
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
 * 0x480 has NO fixed period -- measured with adapter timestamps it is 26.4
 * frames/s at idle and 18.0 at 2586 rpm, on a 10 ms grid (docs/firmware/can-decoding.md
 * question 1) -- so nothing here may assume a rate. The window is a whole
 * number of buckets: each frame is added into the open bucket, and the bucket
 * closes as soon as it holds FLOW_BUCKET_MS, so the four together span 1.00 to
 * 1.03 s in practice.
 *
 * A 32-SLOT RING of (microlitres, milliseconds) was rejected, with the oldest
 * samples dropped one at a time until the window fitted a second. That is 128
 * bytes of RAM, a drop loop, and -- because the answer was recomputed on every
 * frame -- **a 32-bit division by a variable twenty-six times a second**, at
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
 * is spent blind behind a 48 ms write instead of 0.08 %, and about 51 frames a
 * minute are dropped instead of 17. All of them are harmless: the fuel counter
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
