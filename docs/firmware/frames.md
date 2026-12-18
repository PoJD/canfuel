# Frames transmitted by the converter

Eight frames of our own on free IDs. Every whole-bus log confirms that nobody
else uses 0x600–0x607 (`test_target_ids_are_free`).

**Everything is unsigned big endian.** The car uses little endian, we use big
endian — deliberately, so the two cannot be confused, and the MFD15 handles
both (the Format column in the TRI file, 0 = big endian).

---

## 0x600 @ 100 ms — fuel

| Bytes | Value | Step | Range |
|---|---|---|---|
| 0–1 | FuelNow | 0.1 | dual unit, see below |
| 2–3 | FuelAvg | 0.1 l/100 km | 0–999 |
| 4–5 | FuelTank | 0.1 l | damped, 128 s time constant |
| 6–7 | Range | 1 km | |

## 0x601 @ 100 ms — engine and diagnostics

| Bytes | Value | Step |
|---|---|---|
| 0 | Power | 1 kW, offset +64 (`POWER_OFFSET_KW`): 64 is zero, below it engine braking |
| 1 | Pedal | 1 % of the pedal's travel |
| 2–3 | Torque | 1 Nm, signed (two's complement): below zero is engine braking |
| 4–5 | Flow | 0.01 l/h |
| 6–7 | VddConv | 0.01 V |

**Layout of 2/12/2026.** Until then bytes 0–1 were Power and 2–3 Torque,
both unsigned in tenths; the owner asked for whole numbers, engine braking
below zero and the pedal as a sensor of its own, and the pedal took the byte
Power no longer needs. Torque, Power and the pedal change at most four times a
second whatever 0x601's own period (*Torque and Power*, below).

Flow is carried separately in 0x601 even when FuelNow is currently sending
l/100 km, so the display can show the instantaneous flow whatever unit FuelNow
happens to be in. S-AQY.TRI has a `Flow` sensor on it.

VddConv is the supply voltage the PIC measures on itself through the built-in
1.024 V fixed voltage reference, with no external parts at all. The converter's
reference is VDD and the measured input is the band gap, so the reading is
inverted:

```
VDD = 1.024 × 4096 / code
```

**4096, not 1024.** The A/D on this part is twelve bits, not ten — DS39977C
Table 31-25 parameter A01, `NR Resolution ... 12 bit`. An earlier revision of
this file had `1.024 × 1023 / ADC`, which is the ten-bit formula from a
different PIC and would have reported four times the real supply.

Two things it is worth being honest about, both of them the datasheet's:

- **1.024 V is quoted with no tolerance**, so the nominal arithmetic cannot be
  an absolute reading. The figure appears in DS39977C only in the channel list
  of Register 23-1; there is no min, typ or max for it anywhere in Section
  31.0. On the board this was measured on it was out by 4.1 %, which is 0.20 V
  on a 5 V rail. **`VDD_NUMERATOR_C` in `src/config.h` is the per-unit
  calibration that closes that**, measured against a meter, with the recipe for
  redoing it beside it — every board wants its own.
- **The A/D scatters more than an LSB, so the field is filtered.** 299
  consecutive *unfiltered* samples off one board spanned 4.86 to 4.91 V — about
  ±0.025 V, five times what an LSB is worth here — which would walk the
  display's last digit around ten times a second for no reason.
  `VDD_FILTER_SHIFT` in `src/config.h` puts a first-order filter on it with a
  time constant of about 1.6 s; the same board then sat on two adjacent values,
  4.90 for 228 samples out of 240 and 4.89 for the other twelve, with the mean
  unmoved. **So what 0x601 carries is already an average**, and the accuracy is
  a couple of hundredths of a volt — plenty for the question this field exists
  to answer.

  ⚠ **The filter is why the field cannot see a fast dip**, and that is
  deliberate: cranking is the brown-out detector's job, and it reports through
  the reset cause in 0x603 rather than here.
- **Below 3 V the number stops meaning anything.** Table 31-25 specifies the
  twelve-bit resolution only for VREF ≥ 3.0 V, and VREF here is VDD itself.
  That is also why the brown-out trip point in `src/pic_config.h` is 3.0 V
  rather than the 1.8 V the sibling projects use.

## 0x602 @ 1 s — distance and fuel since reset

A slow frame, used for diagnostics and to confirm the accumulators behave.

| Bytes | Value | Step |
|---|---|---|
| 0–3 | TripFuel | 0.001 l |
| 4–7 | TripDist | 1 m |

Two 32-bit values rather than four 16-bit ones, because a tankful is around
600 km and 55 l — both overflow 16 bits long before the trip is reset.

**S-AQY.TRI reads this frame** — `TripFuel` and `TripDist`, the two 32-bit
values below — so its layout is no longer ours to change alone. The coupling
described in `CLAUDE.md` covers all four frames. It is also still worth
watching on a USBtin while the accumulators are being trusted for the first
time.

⚠ **Both values read systematically LOW against a real odometer, and by
design.** The accumulators live in RAM and reach the EEPROM every 20 s, so
every ignition-off discards 0 to 20 s of them — ten seconds on average, and in
one direction every time. Over a tankful of twenty to sixty journeys that is
roughly **two tenths of a per cent short**, cumulatively, until the next
refuelling clears the trip. FuelAvg is unaffected because it is a ratio and both halves
shrink together; these two are absolutes and nothing cancels. If you are
comparing TripDist against the cluster or a GPS during bring-up, expect the
shortfall rather than hunting an arithmetic bug. `src/persist.h` has the full
arithmetic and why it is not fixed.

## 0x603 @ 1 s — diagnostics, and only with JP1 fitted

| Byte | Value | Notes |
|---|---|---|
| 0 | RXERRCNT | the ECAN receive error counter, raw |
| 1 | TXERRCNT | the ECAN transmit error counter, raw |
| 2 | COMSTAT bits 5–0 | DS39977C Register 27-4: TXBO, TXBP, RXBP, TXWARN, RXWARN, EWARN |
| 3 | flags | `DIAG_FLAG_*`, below |
| 4 | bits 4–0 reset cause, bits 7–5 layout version | `RESET_CAUSE_*`, below |
| 5 | send refusals | `hal_can_send()` returned false this many times, saturating at 255 |
| 6–7 | uptime | seconds since power-up, saturating at 65535 (18 h) |

**Why it exists.** The ECAN error counters were readable only by code running
on the part. Nothing transmitted them, IPECMD reads flash and EEPROM but not
RAM, and a live read means a debugger and the IDE this project does not use.
That left `LED_CAN`'s blink rate as the only instrument — which asks somebody
to tell 2.5 Hz from 5 Hz correctly, once, in a car, at an angle. This frame is
the same information as numbers.

⚠ **It is transmitted only while the DBG_EN jumper (JP1) is fitted.** Nobody is
reading it in a closed dashboard, so the gather and the frame are skipped
entirely — no bus traffic and no CPU spent on nobody. **A converter that sends
0x600 and 0x601 but no 0x603 is almost always a missing jumper, not a fault.**
JP1 already meant "the LEDs may light"; it now also means "diagnostics on".

⚠ **It cannot exist in `HAL_CAN_MODE_LISTEN_ONLY`, and no frame could** — that
mode transmits nothing at all (DS39977C §27.3.4). During `install.md` step 8
the LED is still the only channel there is.

⚠ **Nothing here is latched except `UNHEALTHY`.** Both counters and every
COMSTAT bit are live state, and bus-off recovery resets the transmit counter —
so a converter that went bus-off and recovered reads clean on bytes 0–2.
`DIAG_FLAG_UNHEALTHY` is the memory, and the two are meant to be read together.

`tools/bench_test.py` decodes this frame and turns it into a verdict;
`test/test_txframes.c` pins the byte offsets from the firmware side and
`tools/test_bench_test.py` from the reader's side. **The two decoders are twins
and a layout change belongs in both.**

**There is a third decoder now: the display.** `mfd15/tri/S-AQY.TRI` carries a
row per field, with the six flag bits split out under their own names rather
than shown as one number — so "is the CAN side healthy" can be read off the
dashboard with the jumper in, and no laptop. Single bits are written there as
`shift = n`, `mask = 1 << n`; `mfd15/docs/tri-format.md` has the evidence for
that ordering, which is the opposite of the obvious one.

### Byte 3 — flags

| Bit | Name | Meaning |
|---|---|---|
| 0x01 | `CAN_OK` | `hal_can_init()` reached the mode it asked for |
| 0x02 | `SILENT` | a silent build. Only loopback can set this *and* be seen |
| 0x04 | `UNHEALTHY` | latched: an error counter was non-zero, or the FIFO overflowed, at any point since power-up |
| 0x08 | `DATA_LIVE` | frames from the car are arriving right now |
| 0x10 | `PERSIST_OK` | `persist_load()` found a stored record at start-up |
| 0x20 | `UNHEALTHY_NOW` | the same fault as 0x04, but **current**: an error counter is non-zero or the FIFO overflowed in the last 1.5 s |

`PERSIST_OK` clear is **not** an error on a freshly programmed board: `-OH`
erases the EEPROM by default, and a virgin ring is a correct start.

**`UNHEALTHY` and `UNHEALTHY_NOW` are the same reading twice, and both are
worth having.** The module's error counters walk back to zero on their own once
the bus behaves, so a fault that came and went leaves no trace in bytes 0–2 —
that is what the latch is for, and why it never clears. But a latch is useless
as a light: one transient and `LED_CAN` blinks until the next reset, saying
nothing about now. **`LED_CAN` therefore follows `UNHEALTHY_NOW`**, which goes
out again when the trouble stops, while the frame keeps the memory.

The 1.5 s hold exists because an overflow is an instant rather than a state —
`hal_can_overflow()` clears it as it reports it — and a 100 ms blink is not
something anybody can see. `DIAG_UNHEALTHY_HOLD` in `src/config.h`.

### What has actually set it, in the car: the display

⚠ **Operating the MFD15 through oDSS disturbs the bus.** Observed in the
vehicle: uploading a TRI file, and changing the display's configuration, each
produced a burst of CAN errors — `LED_CAN` blinked for a few seconds,
`UNHEALTHY` latched, and it stayed latched until the next power-up. The error
counters walked back to zero on their own straight afterwards, and no frame the
converter cares about was lost.

**So `UNHEALTHY` set with the counters at zero, after somebody has been in the
display's setup, is very probably not the converter.** Check that before
hunting a bit-timing problem. It is also exactly the case the `UNHEALTHY` /
`UNHEALTHY_NOW` pair was built for: the latch remembered an event the counters
no longer showed, and `LED_CAN` went steady again the moment the trouble
stopped. The design worked — the fault was somebody else's.

**What is NOT established is what the display does** — whether it transmits
malformed frames, resets its own CAN controller, or floods the bus while it
reads or writes its configuration. All that is known is the correlation, taken
by watching 0x603 while operating oDSS, and that distinction is worth keeping
if it is ever reported to CANchecked. `tools/usbtin_capture.py` during an
upload would say more, and nobody has run it.

**It cannot happen while driving**, which is the only time it would matter:
oDSS needs the display's Wi-Fi hotspot, and the hotspot is off by default.

### Byte 4 — reset cause

Out of RCON and STKPTR, latched by `hal_sys_init()` before anything can
disturb them (DS39977C Register 5-1, whose flags are all active low).

| Bit | Name | Meaning |
|---|---|---|
| 0x01 | power-on | POR |
| 0x02 | brown-out | BOR — **only meaningful with 0x01 clear**, see below |
| 0x04 | **watchdog** | the firmware hung. A bug, not an environment |
| 0x08 | RESET instruction | never executed by this firmware |
| 0x10 | stack | STKFUL or STKUNF, with `STVREN = ON` |

**Zero is a legitimate answer** and means none of these — an MCLR reset, which
is what a programmer leaves behind.

⚠ **Brown-out on its own says nothing, and a cold start always reports it.**
DS39977C §5.4.2: *"the BOR bit always resets to `0' on any Brown-out Reset or
Power-on Reset event. This makes it difficult to determine if a Brown-out Reset
event has occurred just by reading the state of BOR alone. A more reliable
method is to simultaneously check the state of both POR and BOR ... IF BOR is
`0' while POR is `1', it can be reliably assumed that a Brown-out Reset event
has occurred."* So **brown-out matters only when power-on is clear** — the two
bits together are the reading, never `0x02` by itself. Every plain power-up of
this board reports `power-on brown-out`, and that is the hardware working.

The other half of that method is already done: `reset_cause_init()` writes each
flag back to its inactive state after latching it, because nothing in hardware
ever does. Without that, every reset from here to the end of time would still
be reporting the power-on that started the day.

**This byte is worth more than the rest of the frame put together.** A
converter that quietly restarts every few minutes looks, from the display,
exactly like one that works: the accumulators come back out of the EEPROM and
the numbers stay plausible. The uptime beside it makes the restart visible and
this byte says whether it was the watchdog or the car's supply — different
faults with different fixes.

## Not known on 0x604 to 0x607 — zero on the wire, every figure one up

**Since version 3.0 (the owner's decision, 18/12/2026) every figure byte of
0x604 to 0x607 is sent one up, and "not known" is 0**; the TRI takes the
unit off again (initOffset −1 in raw units). So on the display:

- **every row that cannot go below zero reads −1 when not known**: the
  counts, the grades, the seconds, CylWeak and WeakCyl, the nibbles of
  0x605 b6, Knocks;
- **the rows in tenths** (MisfAvg, DrvMisf, PrvMisf) are sent ten up and
  read −1.0, saturating at 24.5 a minute instead of 25.4; **StartCrank**,
  in 32 ms units, is sent 31 up and reads −1.00 s, every reading 8 ms low
  — a quarter of its own step — saturating at 7.17 s instead of 8.1;
- **the rows that are signed in earnest read their lowest figure**: the
  deviations (Cyl1–Cyl4, DrvWeak, PrvWeak) −64.5 %, StartClt −51 °C.

The rule to keep in the head is one: **a figure under the row's possible
range is "not known"**. A quiet bus is zero in every byte of every frame,
0x600 to 0x607 alike. IdleS (0x606/0x607 b0–b1) is a duration that is
always known and is sent as it is; the flags are flags. Inside the
firmware nothing moved — 255 is still "not known" in the core and the
EEPROM, the readings still saturate at 254 — and `txframes.c` adds the
bias as it assembles a frame (`src/config.h`, `WIRE_BIAS`). Before it the
owner had to remember 255 on most rows, +63.5 on the cylinders and 15 on
the nibbles. In the tables below the units are the readings', before the
bias.

## 0x604 @ 1 s — engine health: the idle grade, the misfire estimate and the start

**Not JP1-gated.** An ordinary frame like 0x600–0x602, transmitted whenever the
converter is powered. 0x603 two sections up sets the opposite precedent, and
deliberately: CAN diagnostics are for somebody who has opened the dashboard,
while this is for a closed one.

| Byte | Name | Unit | Notes |
|---|---|---|---|
| 0 | IdleHealth | 0–200 | 100 = the engine before the repair. **255 = not known yet**: under `IDLE_FIRST_STEPS` steps (about 5 s) graded this start |
| 1 | Misfires | count | dips of 20 rpm and more in the **last 60 s of settled idle**, saturating at 254. 255 = no settled idle yet this start. *Layout 2*; was IdleRough |
| 2 | IdleSec | s | settled idle graded this start, saturating at 254 |
| 3 | MisfAvg | 0.1 / min | the start's dips per minute of settled idle, rounded, saturating at 254 (25.4). 255 = under 1 s of idle. *Layout 2*; was StartHealth, reserved |
| 4 | StartCrank | 32 ms | first turn of the crank to first firing, saturating at 254 (8.1 s) |
| 5 | StartDip | rpm | first-firing speed minus the lowest in the 2 s after it, saturating at 254 |
| 6 | StartClt | °C + 50 | coolant at first firing; 255 = no 0x288 had arrived |
| 7 | flags, layout version | | bits 4–0 `HEALTH_FLAG_*`, bits 7–5 `HEALTH_LAYOUT_VERSION`, as 0x603 byte 4 does it |

| Flag | Bit | Meaning |
|---|---|---|
| `IdleNow` | 0 | settled idle right now: the grade is being stepped |
| `StartSeen` | 1 | this start was watched from a standstill, so bytes 4–6 describe it |
| `HealthLive` | 2 | frames are arriving; with it clear, every other byte reads "not known" |

**A trend instrument, not a fault detector.** It needs to move when the engine
moves and sit still when it does not, so that plugs or an injector going off
can be *seen* over months. It will never say *what* is wrong: **the bus carries
the trend, a capture carries the diagnosis.** `tools/idledips.py` is where the
diagnosis lives.

**"Not known" is never a reading of zero.** A grade of zero is a perfectly
smooth engine and a crank of zero is a perfect start — the wrong answers that
would be believed. So every field that is not known yet publishes "not known"
(255 inside, 0 on the wire, −1 on the display), the raw fields saturate at
254 to keep it unambiguous, and **on a quiet bus the whole frame reads "not
known"**: each goes to the value that cannot be mistaken for a reading.

⚠ **Built before a healthy idle was ever recorded, and that was a decision.**
The design said nothing would be built until a healthy grade separated from a
sick one. The post-repair drive could not supply one, because the idle was not
healthy yet. The maintainer's decision was to build the channel anyway,
*because* the idle is about to be worked on — the intake hoses are next — and
the effect is wanted on the display rather than by capture. So the index is
anchored at the old engine (100) and **has not been validated against a well
one**. The layout carries a version, so a later re-anchoring costs no layout
change and `S-AQY.TRI` is touched once, not twice.

What the display shows on day one, from the grade over the recordings so far:

| state | IdleHealth |
|---|---|
| warm idle, oil 76–84 °C, new MAF | 73–100 |
| hot idle, oil 96–99 °C, new MAF | 68–121 |
| August's hot idle, before any work: one 22 s hold (`11`); 29 in the A/C-on hold beside it (`12`). The device reads from about 5 s of such a hold (30 s before version 2.1) | 48 |

⚠ **The index is comparable only at comparable temperature.** The grade is not
monotonic through a warm-up — it falls and then climbs — so a before/after
comparison that does not state the oil temperature says nothing. A driver
reading it at the same point of the same commute does that for free.

### The idle grade

**The step between one firing event and the next, dead-banded and averaged**:
`max(0, |Δrpm| − 3 rpm)`, filtered over 256 firing events (about 9.7 s of warm
idle), over settled idle only. The index is `min(200, IdleRough × 25 >> 4)`,
one `uint8 × uint8` product and a shift. `docs/firmware/can-decoding.md`, trap 6, carries
the chain from a raw 0x280 frame to this byte, worked on a real capture.

- **The step and not the deviation from a baseline.** A first-order baseline
  lags through a warm-up and manufactures about 1.2 rpm of one-sided deviation
  out of nothing. The step between consecutive values is immune to a ramp.
- **Once per CHANGE of the field, not once per frame.** 0x280 holds its
  speed field for three or four frames at idle, and the hold length moves with
  engine speed; stepping per frame would make the grade depend on idle speed
  through the hold ratio. The baseline that decides *whether* the idle has
  settled is the opposite — a time constant, stepped on every frame. Both
  live in `idle_grade()` and both are tested on both sides.
- **Idle is the torque rule's gate**, `STANDSTILL_MMH` and `THROTTLE_REST`,
  the same two definitions and not copies.
- **Settled means quiet, not elapsed.** Grading starts after 3 s in which no
  sample sat 20 rpm or more below the baseline; an excursion restarts the
  delay. A fixed delay grades the tail of every descent from driving speed.
- **The grade belongs to one engine start.** It is cleared when the next start
  begins, not when the car drives off, so every idle of one journey feeds one
  number — and it is withheld (255) until `IDLE_FIRST_STEPS`, 128 steps
  (about 5 s), have been graded. Since 18/12 the grade starts as a plain
  mean and only then becomes its filter, so its first figure is already at
  the idle's level; until then a filter from zero read *healthy* and was
  withheld for 30 s (`config.h`, *IDLE_FIRST_STEPS*, has the measurement).

**100 is 2.00 rpm, and the old engine measured 2.12.** `IDLE_ROUGH_100` is 64
counts because 100/64 is a multiply by 25 and a shift where 100/68 is a
division; the 6 % that costs is inside the 13 % the anchor itself scatters
between 10 s windows. **0 is "no measurable step at all"**, which no engine
reaches, so the index never bottoms out and always has room to show an
improvement.

### The misfire estimate — Misfires and MisfAvg (layout 2, 4/11/2026)

*Added at the owner's request*: a number that reads **zero whenever VCDS
014 has not counted in the last minute**, so that the misfire counter can
be read off the display without connecting VCDS. **It is an estimate of
014 at a standing idle, not 014**, and it does not count while driving.
It replaced IdleRough (only IdleHealth restated: the index is
`IdleRough × 25 >> 4`) and the never-published StartHealth.

**What it counts** is `dips_cheap()` (`tools/idledips.py`) on the idle
grade's own gate, settle rule and baseline: a sample 20 rpm or more below
the baseline, counted once until engine speed is back within 10 rpm of it —
constants frozen before the repair. **Misfires** is the count in the last
60 buckets of one second of settled idle; the window steps only on idle
seconds, so it **holds the last minute of idle while the car moves**.
**MisfAvg** is the start's total over its whole seconds of settled idle,
× 600, rounded — one division by a variable a second, in this slot.
`misfires()` is the oracle, diffed exactly like the grade.

**Why a minute and 20 rpm, measured** (`docs/firmware/can-decoding.md` question 11,
*Misfires*): over every capture with a 014 log beside it, warm and
standing, **no moment had 014 counting in the previous minute with the
window at zero** (0.4 % at 22 rpm, 13 % at 25); when 014 was silent the
window read zero in about a quarter of the moments. **Per single event it
misses most of 014's counts**, so a shorter window would not do: the ECU
times each cylinder off its own crank sensor, while 0x280 carries one
recomputed speed per 180°. **Not while driving**: in gear the whole car's
inertia hangs on the crank and a missed stroke barely moves engine speed;
014's few road counts could not be told from noise.

**Read it as**: zero = 014 most likely did not count in the last minute of
idle; anything above zero = dips the ECU may or may not have counted.

### The start

| | `18_coldstart_z1`, before the repair | `19_postfix_drive_z1`, after |
|---|---|---|
| StartCrank | 38 = 1.22 s | 26 = 0.83 s |
| StartDip | 141 (451 → 310) | 118 (450 → 332) |
| StartClt | 66 = 16 °C | 62 = 12 °C |

- **First firing is the first 0x280 at or above 400 rpm**, a decision:
  both recorded starts crank on a plateau of 200–270 rpm and fire at 450–451.
- **A start is measured only if the engine was seen stopped first.** A
  converter that powers up with the starter already turning would start its
  clock late and report a short crank — a *good* start, the one wrong answer
  that is believed. That is stricter than the design's "first sample below
  400 rpm", on purpose.
- **StartCrank is in 32 ms units, not the design's 0.05 s.** A unit chosen here
  is one that may be chosen to be a shift (`docs/firmware/optimisation.md` §11); 32 ms
  resolves the 0.41 s between the two recorded starts thirteen times over.
- **StartClt is not a nicety.** A hot restart is trivially easy and its numbers
  mean nothing; a summer-afternoon restart and a February morning need the
  temperature beside them to be two different columns. It is also the one
  temperature the display *cannot* take off the bus itself, because it is the
  value at a past instant.
- **StartHealth was never published** and its byte went to MisfAvg in
  layout 2 (4/11/2026). Two starts anchor nothing, and an index embeds
  constants that will be revised; the raw bytes 4–6 survive the revision. A
  start index, if one is ever fitted, needs a byte of its own.

⚠ **A stall is indistinguishable from a bad start inside the 2 s window**, and
no frame this firmware accepts carries a clutch switch, so the converter cannot
tell a clutch dump from the engine. It does not look outside the window, so a
stall thirty seconds later is not a start at all. **A single reading is noise;
the instrument is the distribution over many mornings.**

**The oracle is `tools/idledips.py`** — `roughness()` for the grade,
`misfires()` for the misfire estimate, `start_fields()` for the start — and `replay.py --host-build` diffs the C
against it over every timestamped fixture, **exactly**: integer arithmetic on
both sides, the same samples, the same clock, nothing to round.

---

## 0x605 @ 1 s — each cylinder's share of the idle

**Added 22/11/2026 at the owner's request**, and not JP1-gated, like 0x604.
The measurement the engine-health investigation turns on — cylinder 3 short
of the others at every warm idle, and its swell
([`docs/engine-health/open.md`](https://github.com/PoJD/aqyecu/blob/main/docs/engine-health/open.md) S1) — came only from a capture through
[`tools/cylscan.py`](https://github.com/PoJD/aqyecu/blob/main/tools/cylscan.py). This is that reading, live, cut down to what the PIC
carries. **Rebuilt 18/12/2026** (the owner's request): the cylinders are
named by the camshaft's mark, and a figure comes at every idling stroke,
the car standing or crawling in a queue. **Byte 6 since version 3.0
(layout 2, 18/12/2026)** is not about the idle at all: it is the knock
control's retard through the full-throttle pulls, in the byte this frame
had free (*The knock control's retard through a pull*, below).

| Byte | Name | Unit | Notes |
|---|---|---|---|
| 0–3 | Cyl1–Cyl4 | 0.5 % of a stroke, 128 = the four's mean | the cylinder's deviation, `raw × 0.5 − 64` %; saturates at 0 and 254 |
| 4 | CylWeak | 1–4 | the weakest of the four |
| 5 | CylBlocks | count | figures made since the start, saturating at 254 |
| 6, bits 3–0 | PullRetard | bits of 0x280's b4 − b1, 0–14 | the largest retard of the pull now running, or of the last one; 0 = that pull was clean; −1 = not known |
| 6, bits 7–4 | DrvRetard | the same | the largest of the drive; −1 = not known |
| 7 | flags, layout version | | bits 4–0 `CYL_FLAG_*`, bits 7–5 `CYL_LAYOUT_VERSION` (2; 1 until byte 6 was given its meaning) |

| Flag | Bit | Meaning |
|---|---|---|
| `CylNamed` | 0 | the camshaft's mark holds a name now; without it no new figure is made, and the bytes are the last one held |
| — | 2 | frames are arriving; with it clear every other byte reads "not known" (no TRI row: `HealthLive` on 0x604 says the same) |

**How it is computed** (`src/config.h`, 0x605, has every constant and why;
`compute.c`, `cyl_track()`, on every 0x280 frame):

- **The stroke count.** Each change of 0x280's engine speed is one 180°
  window, one power stroke (`can-decoding.md`, *Trap 6*). Engine speed
  integrated over time is crank angle, so a phase-locked count puts every
  change on its stroke and every stroke in one of four slots. It runs
  between 500 and 2400 rpm whatever the pedal and the road speed do, so a
  slot stays its cylinder from one stop of a drive to the next; a gap in
  the frames, a lost count or engine speed outside that range forgets it.
- **The name** (`can-decoding.md`, *The camshaft's mark*). Up to 1800 rpm,
  the span from a change to the second frame after it is summed per slot
  in rounds of 64; the slot whose total leads the next by 80 ms, and by
  28 ms more for every round it took, is cylinder 4's, and the firing
  order 1-3-4-2 names the rest. A later round that names another slot
  says the count slipped: the name and everything summed under it go.
- **The figure.** A stroke with the pedal at rest and engine speed at or
  under 1150 rpm — an idle, a fast idle, a crawl in gear — gives its step
  from the stroke before to its slot once 16 such strokes have passed in
  a row. Sub-blocks of 64 strokes go into a sum of up to eight (512
  strokes, about 19 s at 800 rpm), from there each against an eighth let
  go. With a name held, a figure is made at the first, second, fourth and
  eighth sub-block — about 2.5, 5, 10 and 19 s into an idle — and at
  every one after; the four sums become four deviations the way
  `cylscan.deviation()` makes them, the crank wheel's alternation taken
  out and a quarter of each stroke's loss given back from the slot
  before.

- **A figure is held** until the next figure or the next start, so the
  display keeps the last idle's reading through the driving after it;
  `CylNamed` clear tells a held reading from a live one.
- **"Not known"** as on 0x604: before the first figure of a start and on a
  quiet bus. On the display the four cylinder rows then read −64.5 and
  CylWeak −1. Byte 6 keeps its own time: −1 in both rows until the drive's
  first pull has been read, whatever the idle's bytes hold.
- ⚠ **A young figure is rough**: after one sub-block it rests on sixteen
  strokes a cylinder and moves by several per cent; it settles as the sum
  fills. That is the price of a figure in a queue (the owner's choice).
- ⚠ **Not comparable with the blocks before 18/12/2026**: those were 512
  strokes of a settled standing idle each, named by the strongest slot.

**How far it is trusted.** `tools/idledips.py`, `CylTrack`, is the oracle,
line for line; `replay.py --host-build` holds the C to it **exactly** on
every timestamped fixture. On every capture of aqyecu's corpus from `09` to
`87`, whole drives (a scratch script, not kept): **no slip of the count**
between two stops, **92 % of the idling time named**, the first figure a
median 1.3 s into a stop, and against `cylscan.deviation()` — floating
point, a look-ahead the converter cannot have — the converter's last figure
of each of 126 long stops within **3.1 %** of a stroke on every cylinder,
mostly under 1. On `20` the mark names the slots as the strongest-slot rule
did there (cylinder 2 the strongest, 3 the weakest;
`test_the_mark_names_the_cylinders_on_the_wire`). **What only the car can
show**: those figures are on the adapter's clock; the converter stamps a
frame with the main-loop pass that polled it, which is noise of a pass's
length on the mark's 0.9 ms; `CylNamed` staying clear at a long idle is how
it would show. **On the car from 18/12/2026** (version 2.1, the owner's photographs):
named at every standing stop; in a crawl in gear `CylNamed` often clear,
and figures to −13 and +21 % for a few seconds. **Both are the design, not
the converter's clock** — the oracle, which has none of the converter's
timing, does the same on aqyecu's corpus (`09`–`88`, a scratch script, not
kept): of the idling strokes a figure may use, **95 % named standing, 73 %
in a crawl**; no round of the mark ever contradicted a held name; of the
514 times a held name was let go, 444 were the engine leaving 500–2,400
rpm while rolling (`CYL_LOCK_MAX_Q4`: above it the 10 ms frame no longer
shows every stroke, so the count cannot be carried), and the name is then
learnt from nothing — one round, `CYL_MARK_ROUND` spans a slot under
1,800 rpm, about ten seconds. So a crawl just after driving is unnamed,
and its first figures are young: on `76`–`88` the first figure after a
name was found stood a median 4 % (p90 9–10 %, at worst 36 %) of a stroke
from the twelfth on its largest cylinder, standing and crawling alike; a
crawl shows more of them only because it finds a name more often.
**On the car from 22/11/2026** (the strongest-slot build): two drives with
warm stops of 25–40 minutes read off the display, block by block — 3 the
weakest at every warm block, 0x603's error counters at 0 throughout
([`docs/engine-health/open.md`](https://github.com/PoJD/aqyecu/blob/main/docs/engine-health/open.md) S1, the display table).

### The knock control's retard through a pull — 0x605 byte 6, and Knocks on 0x606 (version 3.0, 18/12/2026)

**Added at the owner's request**: VCDS block 020's question — did the
knock control take spark back in that pull — answered on the display,
from 0x280 alone. What the two torque bytes are, and how far the reading
was checked against 020, is `can-decoding.md`, *The knock control's
retard on 0x280*; `src/config.h`, "the knock control's retard", has every
constant and why; `compute.c`, `knock_frame()`, is the rule, run on every
0x280 frame.

| Sensor | Where | What it reads |
|---|---|---|
| `PullRetard` | 0x605 b6, low nibble | the largest retard found in the pull now running or, between pulls, in the last one |
| `DrvRetard` | 0x605 b6, high nibble | the largest of the drive |
| `DrvKnocks` | 0x606 b6 | how many times in the drive a retard appeared or grew |
| `PrvKnocks` | 0x607 b6 | the previous drive's `DrvKnocks`, from the EEPROM |

**How the owner reads it: 0 is a clean pull, and any other figure is
spark taken back.** After a pull `PullRetard` stays until the next pull is
read, so it is there to look at when the road allows.

- **A pull** is the throttle byte at `KNOCK_PULL_THROTTLE` or more (the
  pedal on the floor reads 217–218) for `KNOCK_HOLD_FRAMES` frames, a
  second: the tip-in's own retard is in that second and is not read. From
  there every frame is, until the pedal lifts. `PullRetard` goes to 0
  when a pull starts being read, not when the pedal goes down.
- **A spike** is a frame whose b4 − b1 stands `KNOCK_SPIKE` bits or more
  over both its neighbours': one cylinder's own retard, which the ECU
  puts on about one frame in four. What all four cylinders share stands
  on neighbouring frames alike and is no spike. A difference outside
  −8…30 is a rev limiter, a gear change or the traction control, and is
  dropped with its neighbours.
- **A retard is present** when spikes come often enough: a count goes up
  by `KNOCK_GAIN` at a spike and down by one at every frame read, and
  from `KNOCK_PRESENT` the spikes are believed — about five in twenty
  frames. A lone spike or two is not.
- **The size** is the spike itself, in bits of the torque byte, the
  largest kept. **Bits, not degrees** (*the owner*: bits will do): degrees
  would need the image's spark map and the ECU's efficiency curve in the
  converter. On the ECU images of 17/12/2026 it is **about one bit a
  degree at 4,700–5,900 rpm** and less above 6,000; on the original
  calibration the same engine speed read more bits for a retard (aqyecu's
  `54`: one cylinder climbing through 6, 8, 16, 18 and 22 bits in under a
  second at 5,000–5,400 rpm), because its spark stood further down the
  curve. A nibble holds 0–14; a larger spike reads 14.
- **A knock is counted** when a retard becomes present, and again when a
  spike stands `KNOCK_STEP` bits or more over the size the last one was
  counted at — the same cylinder knocking again before its retard has
  decayed. When the count has run out the next is a new one.
  **`Knocks` is a floor, and it counts retards, not bangs**: two
  cylinders knocking together are one; and a retard the ECU had stored
  and puts back after a gear change is counted like a fresh one if it
  outlasts the pull's first second (`50`: one such, of 24 bits). It
  saturates at 254.
- **A drive is one power-up**, as on 0x606. All three read −1 — "not
  known" — until its first pull has been read; a drive with pulls and no
  knock reads 0, 0 and 0.
- **No cylinder is named**, and where the bus does not carry a retard the
  figure cannot either: above about 5,900 rpm on the original
  calibration, and at the very top of the range under-read on the images
  of 17/12/2026 (`can-decoding.md`). 020 stays the instrument for degrees
  and cylinders.
- **`Knocks` rides in the drive record**, so the record's rule is its
  rule: a drive with under a minute of warm idle leaves no record, and
  its knocks are not kept for 0x607.

**How far it is trusted.** `tools/idledips.py`, `KnockTrack`, is the
oracle, line for line, and `replay.py --host-build` holds the C to it
**exactly** on every timestamped fixture; aqyecu's `tools/test_knockbus.py`
holds `KnockTrack` to [`tools/knockbus.py`](https://github.com/PoJD/aqyecu/blob/main/tools/knockbus.py), the measurement it was cut down
from, whose knocks were set against 020 pull by pull: found in 12 of the
13 pulls where 020 shows 1.4 °CA or more, in none of the 33 where 020
stays at zero (aqyecu's `86`, `87`, `88`). The fixtures here: `24` two
knocks, the largest 7 bits, its last pull clean; `31` three clean pulls;
`54` thirty-three (`test_the_knock_control_on_the_wire`,
`test_the_fixtures_knock_exactly_as_the_oracle`). **What only the car can
show**: the figures beside a 020 log of the same drive, off the display.
Not on the car yet.

## 0x606 and 0x607 @ 1 s — this drive's warm idles, and the previous drive's

**Added 22/11/2026 at the owner's request**, not JP1-gated: a handful of
numbers per drive that can be reported and compared, without a capture. A
**drive is one power-up** of the converter, one ignition cycle; an engine
restart inside it does not start a new one. IdleS, Health and Misf are
taken over the drive's **warm** settled standing idle, Weak and WeakCyl over
every warm 0x605 figure, crawling ones included (version 2.1), Knocks over
the drive's pulls: warm is the 0x604 gate and settle rule with the oil at
85 °C or more (`HIST_WARM_OIL_C100`, [`cylscan.py`](https://github.com/PoJD/aqyecu/blob/main/tools/cylscan.py)'s warm).
0x606 is this drive, live; 0x607 is the previous drive, as the EEPROM held
it at power-up. One layout:

| Byte | Name | Unit | Notes |
|---|---|---|---|
| 0–1 | IdleS | s, big endian | warm settled idle of the drive, saturating at 65535 |
| 2 | Health | 0–200 | the mean of IdleHealth, one sample a second of warm idle once the grade is known (`IDLE_FIRST_STEPS`) |
| 3 | Misf | 0.1 / min | the misfire estimate's events per minute of warm idle, `MisfAvg`'s arithmetic |
| 4 | Weak | 0.5 %, 128 = the mean | the mean of the weakest cylinder's 0x605 byte over the figures made warm (before 18/12/2026: the blocks) |
| 5 | WeakCyl | 1–4 | the cylinder weakest in most of those figures |
| 6 | Knocks | count | the knock control's retards through the drive's full-throttle pulls, saturating at 254 (version 3.0; *The knock control's retard through a pull*, above) — the one byte here that is not about the idle, nor only the warm engine |
| 7 | flags, layout version | | bit 0 `HIST_FLAG_STORED` (0x607: a record was found), bit 2 live; bits 7–5 `HIST_LAYOUT_VERSION` (2; 1 until byte 6 was given its meaning) |

"Not known" in bytes 2–6 as on 0x604 (−1, −1.0 on Misf, −64.5 on Weak),
IdleS is 0; a quiet bus publishes the same.

**The EEPROM record** (`src/config.h`, 0x606; `persist.h`): ten bytes
(nine until version 3.0, when `Knocks` came in under the CRC) in
two alternating slots at 768, in the 256 bytes the trip ring leaves free,
each with a sequence number and a CRC-16, so a write torn by the ignition
leaves the other slot. **Written at most once in five minutes, only when it
changed, and not before it says something** (`HIST_MIN_IDLE_S` of warm idle
and a known Health): a drive with less leaves the last one that had them,
which is then what 0x607 shows. Until 2/12/2026 the first write came at the
first warm second; the owner's drive home of 30/11, a warm restart with half a
minute of warm idle, left that second over the drive before it, and 0x607
read 255 / 0.0 / not known at the next power-up (`src/config.h`, 0x606, has
the decision; `test_no_drive_record_is_written_before_it_says_something`). Up to five minutes of a drive
can miss the EEPROM at ignition-off; for a summary that is the design. The
write blocks for ten bytes' worth of EEPROM cycles in slot 26, which sends
nothing, as the trip record's slot 22 does.

⚠ **The first power-up on version 3.0 finds no previous drive**: the
nine-byte record version 2.x left does not pass the ten-byte check, so
`PrvStored` is clear and 0x607's figures read "not known" until the first
drive on 3.0 has written its record. The owner's decision (18/12/2026): no
code to read the old record for the sake of one drive
(`test_a_record_of_the_layout_before_3_0_is_not_a_previous_drive`). Two of
the old record's 65,536 possible checksums would pass, and show that drive
once with a `PrvKnocks` of 74 or 165; nothing is done about that either.

**Decisions** (the owner's, 22/11/2026): a mean, not a median — a sum and a
count, no values kept — and this drive and the one before, no more.

**How far it is trusted.** `tools/idledips.py`, `drive_summary()`, is the
oracle over the whole log, restarts included; `replay.py --host-build` holds
the C to it **exactly** on every timestamped fixture. `54`, the first drive on
the new gasket: 1356 s of warm idle, Health 67, Misf 7.1 a minute, the weakest
−12.5 %, cylinder 3 (−12.0 by the blocks before 18/12/2026).
**On the car from 22/11/2026**: 0x606 filled from the warm idle of two drives
(38.7 and 25.2 minutes), and at the power-up between them 0x607 showed the
first drive as the EEPROM held it (Health 48, Misf 2.5, the weakest −10.5 %
against the live −11.0 of its last minutes).

## The frames are spaced out, and it is not tidiness

**One frame leaves every 25 ms and never two together.** 0x600 at 0 ms, 0x601
at 25, 0x602 at 50, 0x603 at 75, 0x604 at 150 — slot 6, the first one
free of the two fast frames' pattern — 0x605 at 250 (slot 10), 0x606 at 350
and 0x607 at 450, with the trip record's EEPROM write in the slot at 550 ms
and the drive record's at 650, because those send nothing. Both fast frames are 10 Hz and the slow
ones 1 Hz.

**It is bought with a bench measurement, not with reasoning.** The frames used
to go out in two bursts, 0x600 and 0x601 back to back and 0x602 and 0x603
behind them once a second. At 500 kbps a frame is about 230 µs, so that is
three or four frames inside one millisecond from a single node. **Both USBtin
adapters lost whichever of ours came third on the wire** — silently, without
setting their own overrun flag, and on an otherwise empty bus, so it was not
throughput. Moving a frame out of the burst restored it to exactly its nominal
rate and moving a different one in broke that one instead: two directions, same
hardware.

⚠ **The converter was never at fault, and that is the part worth keeping.** The
ECAN module reported every one of those frames as successfully transmitted, and
DS39977C Register 27-5 is explicit that `TXREQ` is *"automatically cleared when
the message is successfully sent"* — which in CAN requires an acknowledgement
from another node. The frames were on the wire and something else dropped them.
So the spacing is insurance rather than a repair, and it is bought because the
MFD15 is a small device too and nothing can be instrumented once the dashboard
is closed.

⚠ **Which frame is third on the wire is not which send is third in the code.**
DS39977C §27.6.3: buffers of equal priority are transmitted **highest buffer
number first**, and all four of ours are priority 0, so the order depends on
which of TXB0–TXB2 happened to be free when each was queued. That is why the
symptom moved between 0x601, 0x602 and 0x603 as the surrounding code changed,
and why it cannot be predicted by reading the order of the `hal_can_send()`
calls. `src/config.h` carries the full argument next to the constants.

`test_never_two_frames_in_one_pass` in `test/test_scheduler.c` holds the rule
on the host; `tools/bench_test.py` measures the smallest gap between two of our
frames on real hardware. A regression looks exactly like the original symptom —
one frame's rate collapses and nothing else changes.

## FuelNow — dual unit

```
v <  4.0 km/h  ->  instantaneous flow in l/h
v >= 4.0 km/h  ->  consumption in l/100 km
```

**A single threshold, no hysteresis.** The jump when it switches is a
deliberate visual cue that it switched. A 0.5 km/h band can be added later if
the number flickers while crawling right around the threshold.

**Clamp at 999** (99.9 on the display). The TRI gauge tops out at 99.90 and a
higher value would behave unpredictably.

**Why 4 and not 3 km/h:** at 3 km/h a flow above 3 l/h already pushes the value
past 99.9, so it would be clipped on every normal pull-away. At 4 km/h that
boundary only arrives at 4 l/h.

The constants are `FUELNOW_LH_BELOW_MMH` and `FUELNOW_CLAMP_D` in `config.h`.

When speed is invalid (the gate in 0x1A0 b1, see `can-decoding.md`), l/h is
sent — without a trustworthy speed, l/100 km is meaningless.

---

## FuelAvg

Always l/100 km. Computed as a **ratio of accumulated microlitres and metres**,
not by integrating the instantaneous value — that way idling at a red light
does not ruin the average.

Below 100 m of distance it returns zero. Without that guard the division is by
an almost-zero distance; on `06_trip_reset.txt` it produced 21,395 l/100 km.

**And there is a cap at the other end.** Nothing clears the
accumulators except a detected refuelling, so a tank sender that fails — or
reads plausibly and never rises — leaves them growing until `total_mm` wraps at
4,295 km, silently, taking the average with it. Past **2,000 km or 400 l** the
trip resets itself. It is a safety net for a fault, not a feature: 2,000 km is
more than three tankfuls and an average over that distance means nothing
anyway. `TRIP_MAX_MM` in `config.h` argues the numbers and why it resets rather
than saturating.

The accumulators are written to EEPROM every 20 s, into a circular buffer
of 64 slots.

### ⚠ On a car that idles more than it moves, FuelAvg is enormous and correct

Read off the display in the vehicle, with the engine idling and 0.6 km on the
trip: **FuelAvg 51.0 l/100 km**, highlighted by the display because it is past
the 30.00 that `S-AQY.TRI` sets as that gauge's top of scale.

Nothing is wrong. l/100 km is litres divided by distance, and a car that spends
a quarter of an hour idling for every few hundred metres it covers really does
consume that much per 100 km — the guard at the other end is the 100 m floor,
which is about dividing by nearly zero, not about the answer being large. The
same drive read 33.4 l/100 km out of the EEPROM ring earlier in its life, on
150 m.

**So a huge FuelAvg on a car being shunted around a yard is arithmetic, not a
fault, and the yellow is a gauge scale rather than a warning.** Leave the
30.00: it is the right top of scale for a car that drives, and a display
configured for the yard would be wrong on the road. `install.md` step 10's
check — FuelNow against FuelCntRaw — is the one that separates a wrong number
from an unusual one.

---

## Range

```
litres remaining / (rolling consumption over the last kilometres) × 100
```

The rolling figure is a first-order filter over completed kilometres, one step
per kilometre with a time constant of sixteen. It behaves the way modern cars
do — after flooring it on the motorway the estimate falls gradually rather than
jumping.

**A flat average over thirty 1 km slots would be simpler**, which is
120 bytes of RAM summed ten times a second for a number that can only change
once a kilometre. The filter has a mean age of 16 km against the window's 15,
so the estimate is very nearly as steady; `docs/firmware/optimisation.md` §10 has the
arithmetic and the one detail that is not obvious, which is that the filter
carries four fractional bits so it cannot stall a long way from the truth.

**The basis is never zero and it has no special cases.** It opens at a
conservative 9 l/100 km on a device that has never driven, it is seeded from
the persisted trip average when the ignition comes on, it survives a
refuelling, and nothing else moves it by more than a sixteenth per kilometre.

⚠ **It used to be zeroed at both a refuelling and an ignition cycle, and a
zero basis meant the next completed kilometre became the whole estimate.**
That is the one fault this gauge has had in the car. Range read about 400 km
on the road, halved on pulling away from a filling station and crawled back
over the next fifty kilometres. The cause is a seam rather than a module:
`basis_q4` is not in `persist_record_t` and `total_mm` is, so every restart
restored a long trip beside an empty filter — and the kilometre that then
defined the number was the worst one available. `17_drive_property_z1` is
880 m of exactly that driving at **23.2 l/100 km**, because fuel burned
standing still goes into the segment while the segment's distance does not
move. `src/config.h` under `RANGE_SEGMENT_MM` has the reconstruction.

**The fix was not a shorter window**, which is the obvious thing to reach for
and would have tripled the weight of the offending kilometre.

**There is no longer a distance gate.** `RANGE_MIN_MM` used to be one, and
crossing it stepped Range from the default to whatever the first kilometres
had built — jumping, in the gauge whose whole purpose is not to. It now only
decides whether the persisted trip average is long enough to seed the filter
from at start-up.

An early display reading is kept because it is a good arithmetic check and it
predates the change: **7.6 l in the tank and Range 84 km**, which is
7.6 / 9.0 x 100 = 84.4 — the default basis exactly, on a device 0.6 km into
its life. **Range agreeing with the default to a kilometre is a check that the
arithmetic works, not evidence that the rolling figure has started.** On the
current firmware the same reading means the filter has not yet had a kilometre
to move, rather than that it is being ignored.

**"Litres remaining" is the damped level, not the raw one.**
it was the raw `0x320` b2, i.e. the float position with the slosh still in it.
Measured on `07_accel`, where the raw value swings across 10 L during a
pull-away, that is a range swinging over **111 km several times a second**,
while FuelTank — damped all along — sat still beside it. The two gauges read
the same tank and now agree about it. `compute_range_km()` takes no
`decode_state_t` at all any more, so it cannot regress to the raw value by
accident.

The settled at-rest level the refuelling rule watches would be steadier still,
but it only updates while the car is stationary, so it would leave the range
frozen for a whole motorway drive. The damped level tracks consumption, which
is the entire point of a range gauge.

---

## Torque and Power

```
torque [Nm] = (b7 - drag_b7(rpm)) x 1.06, by the rule, trimmed, filtered      power [kW] = torque x rpm / 9550
```

The MFD15 cannot compute power itself — per the manual, math channels exist
only on the MFD28/32.

### The scale, 1.06 Nm/bit — measured off the plateau

0x280 b7 is not Nm; it is a percentage of a reference torque held in the ECU's
calibration, and nobody here has the reference. What settles the scale is what
b7 reads when the engine makes its rated figures.

b7 is **indicated** torque: at 2940 rpm in neutral (`05_rev3000`) the crank
puts out nothing and b7 still reads 37. So a rating is what is left of b7
*after* the drag line below, and that line is held **in bytes**.

**Held full-throttle pulls in 4th, `19_postfix_drive_z1`**, median b7 in a
±150 rpm window:

| rating | rpm | b7 plateau | drag, bytes | scale |
|---|---|---|---|---|
| 170 Nm | 2400 | **185** | 24.74 | 170 / 160.26 = **1.061 Nm/bit** |
| 85 kW = 156.1 Nm | 5200 | **191** | 42.98 | 156.1 / 148.02 = **1.055 Nm/bit** |

**Two independent ratings and two independent readings agree to 0.6 %.** 1.06
is a decision inside that bracket; on a pull like that one it shows about
170 Nm at 2400 and 85.4 kW at 5200. `test_compute.c` pins both. The plateau
rises from 175 at 2000 rpm to a median peak of 198 at 4500 and falls back to
175 at 6000 with the pedal on the floor, relative load flat at 78–81 %
throughout. The afternoon's pulls on the new MAF (`24`) read 0–6 counts lower
band by band; neither drive logged its intake temperature (caveat below).

⚠ **Two caveats, stated rather than resolved.** The intake temperature was not
logged during the pulls, and b7 carries the ECU's charge normalisation, so a
hot day reads lower and a frosty one higher — physics, not an error in the
scale, and **not** something to chase with `TORQUE_TRIM_PCT`. And the car was
chipped when the scale was set, so its true ratings were not the stock ones;
the remap changed fuel and advance only at the highest load (less fuel, more
advance; [`docs/engine-health/open.md`](https://github.com/PoJD/aqyecu/blob/main/docs/engine-health/open.md) H14), which is the top of the plateau.
Returning the ECU to standard would make the premise true by construction, and
then wants one held pull to check the plateau. **It was returned on 3/11/2026**
(`42_stockmap_drive_z1`): in 3rd and 4th from 4000 rpm up the full-throttle
plateau reads within 2–5 counts of the remap's band by band (3rd, 4000 / 4500 /
5200 rpm: 185 / 189 / 187 against `40`'s 187 / 192 / 187), and VCDS 003 reads
the same advance and air at full load on both, so **the top end does not move
the scale**: 191 at 5200 gives 1.055 Nm/bit on the remap, 187 gives 1.08 on the
original, inside the scatter below. **The 2400 rpm point is not read yet** —
every 4th-gear pull started above 4500, and 3rd passed 2400 in a second. The
scale stays 1.06 until a held pull in 4th from below 2000 reads it.

**b7 moves with the air from one pull to the next, by more than the scale's
bracket.** On the same drive, in the same gear at 4100–4700 rpm with the pedal on
the floor, the burst median ran from **163–173** to **200–202**, and VCDS 003
followed it: about a tenth less air through the MAF than the first pulls in the
low ones, 5–11 % more in the high ones at the same advance; the load byte (b6)
read 37 throughout. Neither intake temperature nor
heat soak was logged. So one pull is not a calibration, and a scale is read off
the held median of several, which is how `19`'s was.

**The display's ranges hold it.** On the original map the largest the core
would have sent is about 179 Nm (b7 206 at 4280 rpm) and 89 kW (b7 183 at
5940 rpm), on the remap 171–180 Nm and 87–88 kW (`40`, `19`). `S-AQY.TRI` sets
Torque's upper limit at 200.0 and Power's at 100.0, and those columns are
warning and display limits, not a clamp (`mfd15/docs/tri-format.md`), so
neither needs to change.

**The obvious derivation is wrong**: b7 = 255 as the rated crank torque plus
drag gave 0.74 and read **30 % low** (`refuted.md` B12). The engine plateaus
at 185–206; 255 is a normalisation real air never reaches (below).

### What b7 is, and what it can see

**The ECU has no torque sensor and no torque measuring block**, so b7 is a
model output. Founded: charge is measured and is an input, so an air-path
problem moves b7; the single pre-catalyst sensor averages four cylinders, so
one rich cylinder against three lean ones can look fine to it. **Not
sourced**: that the model multiplies charge by lambda and ignition-angle
efficiencies with the *commanded* lambda — `mfd15/docs/sensors.md` §8 says only
"air mass per stroke with corrections for ignition advance and lambda", and no
Bosch document for this ECU is held here. Against "it cannot see combustion":
misfire detection works off crank speed per cylinder and demonstrably runs
([`docs/engine-health/open.md`](https://github.com/PoJD/aqyecu/blob/main/docs/engine-health/open.md), S3).

**Working conclusion, at the strength the evidence allows:** these channels are
much closer to an air meter dressed as a torque gauge than to a dynamometer,
and on an unhealthy engine they most likely over-read. That makes no difference
on a healthy one — it is the quantity the ECU steers the car with.

**Checked against the car's own acceleration, 12/11/2026** ([`python tools/drivescan.py
--pulls`](https://github.com/PoJD/aqyecu/blob/main/tools/drivescan.py)): 76 full-throttle pulls in 3rd and 4th
over fourteen drives, each second's acceleration turned into crank
torque against b7 less the drag line at 1.06 Nm/bit. The car's mass is
the registration certificate's mass in running order, 1,303 kg (with a
75 kg driver and the tank nine tenths full); the rest is **assumed** —
a drag area of 0.84 m², rolling resistance 0.012, a driveline
efficiency of 0.92, none of them read off this car. **The median pull
needs 0.95 of what b7 claims, half of them 0.89–1.04**; the spread is
the road's slope. Every 50 kg carried over the certificate is 3.5 %
more and the assumed resistances are worth about 5 % either way, so
this does not refine the scale: it says the scale is not a fifth out,
and that at full throttle the model is not over-reading by more than
about a tenth on this engine. The check is independent of how the
scale was set — that used the rated figures, this uses the road.

At **full load** specifically the lambda in the model cannot be a measured
one: enrichment there is open loop, and the pre-cat sensor is a switching one
(block 034's ageing test is a *period*, which only a switching sensor has),
which is hard over away from stoichiometric. That is an inference from block
034, not a part number read off the car.

**What `python tools/b7scan.py` prints, and nothing here is typed by hand:**

- cranking asks for b7 = 192 below 900 rpm with the throttle at rest — the
  rule's hard zero keeps it off the display;
- the largest b7 this engine has been seen to **make** is **206, at 4402 rpm
  in `19`**, 80.8 % of full scale; 198 in `24`; 206 again, at 4280 rpm, in
  `42` on the original map;
- **a maximum is not a plateau**: every pull before `19` was a low-gear sweep
  still climbing when the throttle closed, so earlier maxima compare with
  nothing;
- **b7 moves in steps of two counts**, not one — 88 of the 92 gaps between the
  95 values it takes are 2 — so its smallest visible change is about 2.1 Nm.
  One *count* is still 0.39 %, the unit `TORQUE_TRIM_PCT` steps by.

### What "load" is a percentage of — measured, not assumed

**The ECU's relative load is the measured air mass normalised to 0 °C and
1013 hPa**, where air weighs 1.293 g/l. Measured on 2026-09-10: grams per
second from the MAF (VCDS group 003), litres per second from engine speed and
displacement, and the ECU's own percentage (group 010); grams over litres over
51 steady samples above 70 % load has a median of **1.292 g/l**. Below about
70 % the relationship scatters, as expected at part load.

At full throttle that drive held **78.1 %, 75.3–81.9 %**, with the throttle at
its mechanical stop (85.1–85.5°). The engine breathes engine-bay air, not 0 °C
air, so that is filling times the density of the air it breathes over the
reference density:

```
rl  =  VE  x  rho(intake) / 1.293 g/l
```

The intake temperature during the pulls was not logged, so the filling is a
bracket and not a figure: **VE 84 % at a 20 °C intake, 93 % at 40 °C** —
every value in it a normally breathing engine. And **b7 = 255 would need
relative load near 100 %, i.e. intake air colder than about −20 °C**: out of
reach in any condition this car is driven in, which is why 255 cannot anchor
the scale.

### The owner's gain — `TORQUE_TRIM_PCT`, zero by default

**Out of the box this firmware reports the factory figures for a stock AQY and
claims nothing else.** `TORQUE_TRIM_PCT` in `config.h` is a whole-per-cent gain
on the displayed torque and power, shipped at zero, for somebody with a real
measurement of their own car — a dynamometer run, a remap with a known gain.

**It is a presentation knob and not a calibration.** A scale that is genuinely
wrong is fixed by changing the scale, which is what happened, 0.74 → 1.06, with
the trim left at zero. It is legitimate rather than a fudge because a factory
rating and a dynamometer printout are both already corrected to a standard air
condition; one more correction with its reasoning beside it is in keeping. It
has to be a constant because a live correction needs the intake air
temperature, which is **not on this bus** (0x420 b1–b2 read zero on this car;
the mirror console's outside temperature is ambient, not intake).

It applies to **net** torque, after the drag line, and power follows because
`compute_power_d()` is handed the trimmed torque. **The fuel figures are
untouched and this must never become a fuel trim.** One step is 0.39 %, one
count of b7.

### The drag line

**Drag torque** — friction, pumps, alternator — is subtracted from indicated
torque and modelled linearly against rpm. Least squares through the four warm
free-revving holds `13`–`16`, stationary in neutral so b7 *is* the drag:

```
drag_b7   = 9.11 + 0.006514 x rpm        residuals -0.9 to +1.8 counts
drag [Nm] = 9.66 + 0.00690  x rpm        at 1.06 Nm/bit
```

The constants live in `config.h` as `DRAG_TORQUE_BASE_CNM` and
`DRAG_TORQUE_SLOPE_Q16` — the slope scaled by 2**16 so dividing it out is a
free byte shift. **The calibration is in bytes, not Nm**: both constants are
the byte line times the scale, recomputed from the byte line whenever the scale
moves and never rescaled from their old values. It replaced a cold-oil line
that understated torque at part throttle; whether it needs a hot-oil refit is
`can-decoding.md` question 7, closed 15/10/2026: the holds were on hot oil.

**The idle point is excluded on purpose.** `11_idle_noac_z1` is b7 = 24.96 at
798 rpm, *above* the line — b7 falls to 18.81 by 1536 rpm before it rises,
because idle is a regulated state against a nearly shut throttle. No straight
line passes through both, so idle is **asserted rather than fitted** by the
gate below. Raising the intercept to hide the residual puts the line back
above all four holds and brings the understatement back.

Torque is clamped at zero rather than going negative on the overrun, and is
zero below 500 rpm, where the starter turns the engine and b7 reads 191–192.

### The rule of 2/12/2026 — what the display shows, and when

Set by the owner on 2/12/2026 and tuned in simulation before it went into
`src/` (`tools/torquesim.py`; the two pages are linked from `README.md`).
The pages are remade whenever a knob moves — and a knob moves in `config.h`
and in `torquesim.py`'s `FW` together: `python tools/torquesim.py
test/fixtures/50_queue_drive_z1.txt --start 690 --out
docs/firmware/torquesim/queue.html`, and `drive.html` from aqyecu's capture
`62` (not in this repository's frozen set) with `--start 1140`.
**The rule is a fixed requirement, not a calibration**; the tests that hold it
are fixed in the code (`test_compute.c`, *The rule of 2/12/2026*), never in the
test. `src/config.h`, *The driving gate*, carries every constant and why.

- **Standing or cranking is a hard zero**, at once and whatever the pedal
  does: speed at or below `STANDSTILL_MMH`, or engine speed under
  `TORQUE_MIN_RPM`. The filter is cleared with it, so pulling away starts
  from zero. In neutral the crank drives nothing, so a revving parked car has
  no output to show.
- **Moving with the pedal pressed**: the net torque, b7 less the drag line,
  **signed** — a light pedal downhill can read a little below zero, which is
  true.
- **Moving with the pedal at rest**: **engine braking only** — the net torque
  where it is below zero, faded out between `TORQUE_IDLE_LO_RPM` and the top
  of `TORQUE_IDLE_FADE_RPM`, never a positive figure. Near idle the governor
  lifts b7 over the drag line with nobody asking (the roll to a stop below),
  and the fade keeps that out. The pedal counts as at rest only once it has
  stayed there `PEDAL_REST_MS`: a light foot on the edge flips b5 every 220 ms
  at the median in `50`'s queue.
- **Filtered, then published on a grid**: a first-order filter, faster rising
  (`TORQUE_TAU_UP_MS`) than falling (`TORQUE_TAU_DOWN_MS`), on every 0x280;
  the shown value is taken from it every `TORQUE_PUBLISH_MS`, in whole units,
  and moves only when the filter has left the shown figure by
  `TORQUE_HYST_CNM` (Power `POWER_HYST_D`). Power is the filtered torque at
  the engine speed of the moment.

**Why it replaced the gate of 15/10/2026.** That gate showed zero the
instant the pedal reached rest, at any speed: in a crawling queue the display
jumped between zero and a real value several times a second, and the tenths,
ten times a second, read as noise. Over 300 s of `50`'s queue the simulation
counts the flips from zero while moving at 426 under the old gate and 31 under
this one, and steps of 10 Nm or more at 248 and 53. The figures are
`torquesim.py --summary`'s; they are a snapshot of the simulation, not a
specification.

#### The pedal — 0x601 b1

b5 between its rest on the throttle body fitted 2/10/2026 (`PEDAL_RAW_REST`,
35, 217,610 frames of `62`) and its full-throttle plateau (`PEDAL_RAW_FULL`,
218), as a percentage. **Its first step off rest is a jump**: b5 goes 35 →
45–46, 6 % in one frame, and a light foot flips it back and forth. The owner
did not want 0 ↔ 6 on the display (2/12), so the shown value crosses the band
up to `PEDAL_BAND_CP` slowly (`PEDAL_SLOW_CP_PER_MS`) and moves above it
fast (`PEDAL_FAST_CP_PER_MS`). The cost is lag on a tip-in, under a second
from rest to the floor, which he accepted.

#### The roll to a stop

Real frames out of one stop in `17_drive_property_z1`, the pedal at rest
throughout. High up the ECU cuts fuel and b7 sits below the drag line — the
engine braking this rule shows. Once engine speed drops onto the idle
governor, b7 climbs while the pedal never moves:

| speed | rpm | b7 | net, at 1.06 Nm/bit |
|---|---|---|---|
| 19.6 km/h | 1358 | 7 | below zero: braking, inside the fade |
| 13.5 km/h | 898 | 17 | 2.2 Nm |
| 8.0 km/h | 792 | 25 | 11.4 Nm |
| 3.8 km/h | 783 | 27 | 13.6 Nm |
| standing | 776 | 27 | hard zero |

The rows from 898 rpm down are the governor's lift and show zero: the pedal is
at rest and nothing positive shows then. The drag line is low at idle, 14
against a measured 25 in b7 at 800 rpm, so idle has to be asserted rather
than fitted.

⚠ **The b7 = 133 spike** at throttle 38 in `17` — 4522 rpm, mid-gearchange,
0x1A0 without a valid speed — is the pedal and the load byte disagreeing for
a few frames; with the pedal at rest nothing positive shows, so it does not
reach the display (`refuted.md` B9).

Both thresholds are measured, and neither is an equality: a stationary car
sends raw speed **1** (0.005 km/h), never 0, and the next value that ever
appears is above 40; b5 at rest is 38 on the original throttle body and 35 on
the one fitted 2/10/2026, with nothing between 36 and 44, so `THROTTLE_REST`
at 38 sits in the empty gap for both.

**The construction is not ours.** SAE J1979 carries *actual engine percent
torque* (PID 0x62) and *engine friction percent torque* (PID 0x8E) as separate
PIDs — indicated minus friction — and PID 0x64 gives five reference points of
which **the first is idle**, a datum of its own. Read off the [OBD-II PID
tables](https://en.wikipedia.org/wiki/OBD-II_PIDs) and [CSS
Electronics](https://www.csselectronics.com/pages/obd2-pid-table-on-board-diagnostics-j1979),
which agree; J1979 itself is paywalled and has not been read. Evidence, not a
specification — the rule stands on its own.

**The twin.** `tools/torquesim.py`'s `Firmware` is the integer twin of
`torque_step()`; `replay.py --host-build` holds the C core to it bit for bit
over every timestamped fixture (`tq_hash`, a hash of 0x601's three fields
after every 0x280). The holds a drag refit needs display zero, correctly; the
refit is done off the raw log.

### The gate of 15/10/2026, replaced

Torque and power were shown only while the car moved **and** the pedal was off
its rest, zero otherwise, in tenths every 100 ms. It was an OR of two zero
conditions, and before that an AND, which left the revving parked car and the
roll to a stop showing a number; that history is in `git log`. What it cost — over `17` the share of samples displaying zero
went from 28.4 % to 58.0 %, and the queue's flicker above — is what the rule
of 2/12/2026 answers.

---

## Corner cases

| Situation | Behaviour |
|---|---|
| flow is 0 | FuelNow 0.0 |
| data source lost for > 500 ms | every bus-derived value zero, VddConv unchanged; 0x604–0x607 "not known", zero on the wire |
| engine stopped (rpm 0 or counter 0) | flow zero, not frozen at its last reading |
| distance < 100 m | FuelAvg 0.0 |
| no kilometre completed yet | Range uses the 9 l/100 km the basis opens at |
| speed invalid | FuelNow in l/h |
| value over range | clamped to 999 |

**Why VddConv is the exception.** It is the one value here that does not come
off the bus — the PIC measures it on itself. A quiet bus is exactly the moment
somebody wants to know whether the converter is still being fed, so zeroing it
would throw away the only diagnosis available. Everything else goes to zero,
because a frozen last reading is a plausible number that is no longer true.

**Why the flow goes to zero when the engine stops.** The counter stops moving
and the restart rule takes over, so nothing new arrives to average. Left
alone, the sliding window would keep reporting whatever was burning at the
moment the ignition was switched off.
