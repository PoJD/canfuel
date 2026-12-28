# Frames transmitted by the converter

Eleven frames of our own on free IDs, 0x600 to 0x609 and 0x60B (0x60A, the
previous drive, until version 3.0). Every whole-bus log confirms that
nobody else uses 0x600–0x60B (`test_target_ids_are_free`). A twelfth,
**0x6B8**, is no figure but a command to the engine ECU, sent once when the
driver asks for it, the engine stopped: the fault memory cleared by the
accelerator, the ECU's trim switched by the brake (6.0), the last tooth's
law switched by the parking brake (9.0) (the three *0x6B8*, below).

**Everything is big endian**, unsigned but for Torque, Rough1–4 and Lambda. The car uses little endian, we use big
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
second whatever 0x601's own period (*Torque and Power*, below), which is
100 ms.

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
| 2 | RxLost | the passes since power-up in which the receive FIFO overflowed outside an EEPROM write, any identifier, saturating at 255 (layout 2, version 3.0; COMSTAT before it) |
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

⚠ **Nothing here is latched except `UNHEALTHY` and RxLost.** Both counters
are live state, and bus-off recovery resets the transmit counter — so a
converter that went bus-off and recovered reads clean on bytes 0–1.
**RxLost replaced COMSTAT in version 3.0**: COMSTAT's bits repeated the two
counters' thresholds, `UNHEALTHY` keeps what came and went, and what the
ECU's own frame made worth counting is a full FIFO — the converter takes
about a hundred frames a second more, and a lost one is a lost reading.
Bus-off while it lasts is no longer shown. An overflow during the EEPROM
write is expected (`timing.md`) and is not counted.
`DIAG_FLAG_UNHEALTHY` is the memory, and the two are meant to be read together.

`tools/bench_test.py` decodes this frame and turns it into a verdict;
`test/test_txframes.c` pins the byte offsets from the firmware side and
`tools/test_bench_test.py` from the reader's side. **The two decoders are twins
and a layout change belongs in both.**

**There is a third decoder now: the display.** `mfd15/tri/S-AQY.TRI` carried a
row per field, with the six flag bits split out under their own names rather
than shown as one number — so "is the CAN side healthy" can be read off the
dashboard with the jumper in, and no laptop. Since the file's cut to 63
rows it keeps the error counters, RxLost and Unhealthy (mfd15's
`docs/sensors.md`, *Overview*); Uptime's row went to CylConfig with
version 5.0. Every field is still sent, for a capture. Single bits are written there as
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

## Not known on 0x604 to 0x60B — zero on the wire, every figure one up

**Since version 3.0 (the owner's decision, 18/12/2026) every unsigned figure
byte of 0x604 to 0x60A is sent one up, and "not known" is 0**; the TRI takes
the unit off again (initOffset one step down). So on the display **a figure
under the row's possible range is "not known"**: −1 on the counts, the
grades, the seconds and the cylinder numbers, −1.0 on the misfires a minute
(sent ten up), −0.02 on WeakBy, −0.75 °CA on the retards, −0.195 V on the
probes, −100.8 % on the adaptations. **A signed 16-bit figure** (Rough1–4,
Lambda) is not biased: "not known" is **0x8000**, the row's lowest figure
(−327.68, −100 %), and a reading is clamped at −32,767. A quiet bus is zero
in every unsigned byte of every frame. IdleSec and IdleMin are durations,
always known; WeakCyl in the flags byte of 0x609/0x60A is 1–4 and 0 when
not known; the flags are flags. Inside the firmware 255 is still "not
known" and the readings saturate at 254; `txframes.c` adds the bias as it
assembles a frame (`src/config.h`, `WIRE_BIAS`). **0x60B** (4.0) keeps the
same rule — its Spark the one byte sent inverted rather than one up, where
"not known" is 0 all the same (*0x60B*, below). **CylConfig** (5.0), the
word of 0x607 b5–b6, and **Learn** (9.0), the word of 0x609 b5–b6, are one up
as a word: 0 "not known", −1 on the display.
In the tables below the units are the readings', before the bias.

## The ECU's own frames, 0x6B4 to 0x6B6 — what 0x604 to 0x60B read

**The converter reads the engine ECU's own frames 0x6B4, 0x6B5 and 0x6B6**
(aqyecu's [`ecu/frames.md`](https://github.com/PoJD/aqyecu/blob/main/ecu/frames.md)
has them byte by byte; `src/config.h`, *the ECU's own frames*, the cells taken
here). An image whose recipe ends in `-tel9` sends them: 0x6B4 at every pass
of the ECU, 100 a second, the engine's cells; 0x6B5 at every pass, one
cylinder's; 0x6B6 every second pass, the rest by pages. **The ECU's raw
cells, each once.** Where they carry a figure the converter
used to estimate from 0x280's timing — each cylinder's roughness (VCDS 202),
its misfires (015/016), its knock retard (020) — the converter reads the
ECU's own, **named by the ECU**; and it shows what it never had: the lambda
controller (033.1), both probes (033.2, 036.1), the adaptations 032.1 and
032.2, the altitude factor (006.4), the load in VCDS's per cent, the
cells of 0x60B, from 8.0 whether the idle's air is learnt (055.2 and
055.3, page 2) and from 9.0 which setting of the idle's spark is in force
(page 9's b6; page 7's b2, the last request's number, is for *0x6B8* alone).
**Without them —
any other image — every figure of theirs reads "not known"**, and IdleHealth,
IdleSec and the drive's IdleMin and Health, which come from 0x280, read as
before.

**Versions 3.0 to 7.0 read the older 0x6B0 and 0x6B1** (images from `-tel2` to
`-tel8`), which are read no more (the owner, 23/12/2026: clean frames before
compatibility). **An image and a converter go together: a `-tel9` image with a
converter up to 7.0, or an older image with a later one, shows "not known"
from 0x604 to 0x60B.** What the display is sent is the same, byte for byte,
so its file does not change.

- **The figures are live for `TEL_TIMEOUT_MS`** (500 ms) after the last
  0x6B4; a frame the receiver never saw is counted by the ECU's own counter in
  its b0, and lost frames are simply missing from the sums — a mean over what
  came.
- **A second closes in slot 7** (`compute_tel_second()`; slot 6 of 25 ms
  until 4.0), before 0x604, so 0x604 to 0x607 and 0x609 read the same
  second. The lambda mean closes every 100 ms in the slots ≡ 3 mod 5,
  before 0x608; a tenth with no value
  keeps the last mean (an EEPROM write can take a whole one).
- **A counting second** is one in which both 0x6B4 and 0x6B5 came, every
  0x6B4 with b0 bit 6 clear (the ECU's misfire detection on, 014.4) and every
  0x6B5 with b0 bit 7 set (the
  crank wheel's band 1 learnt, 204.1): **MisfValid**, both. Misfires are
  read only in a counting second; the ECU's counters (0x6B5 b3, the low bytes
  of 015/016's cells) are differenced frame to frame, and a fall is the
  ECU's clear every 1,000 revolutions, read as the new value.
- **An idling second** is a counting-or-not second with band 1 learnt in
  which every 0x6B4 found the pedal at rest and 500–1,150 rpm
  (`TEL_IDLE_MIN_Q4`, `TEL_IDLE_MAX_Q4`) — the ECU's own idle, standing or
  crawling. The roughness window and the misfire window take idling seconds
  only; the drive's misfires take every counting second.

## 0x604 @ 1 s — the idle

**Not JP1-gated**, as nothing from here on is: for a closed dashboard.

| Byte | Name | Unit | Notes |
|---|---|---|---|
| 0 | IdleHealth | 0–200 | from 0x280 (*The idle grade*, below); 100 = the engine before the repair |
| 1 | IdleSec | s | settled idle this start, saturating at 254 |
| 2 | MisfIdle | count | the four cylinders' misfires in the last 60 idling seconds (`TEL_WINDOW_S`) that were counting ones; not known before the first, or while the last second was not a counting one |
| 3 | CylWeak | 1–4 | the roughest cylinder over the last 60 idling seconds with all four known (the highest mean of each second's own mean — never 0x605's five-second figure, so that the seconds stay independent; the first of equals); not known under `TEL_WEAK_MIN_S` (10) of them. **Computed in slot 10, so it is the second before's** |
| 4 | WeakBy | 0.02 | its mean less the four's, in the units of 0x605 |
| 5 | Load | % | the ECU's load as VCDS shows it (version 4.0): 100 × the load the maps read / its cap, 0x6B6's page 0, over the last second, at most 100; not known with the engine stopped, the cap 0 (`config.h`, `LOAD_PCT_MAX`). The raw `A6` until 4.0 |
| 6 | free | | 0 (Learn from 6.0 to 8.0, on 0x609 b5–b6 since: *Learn*, there) |
| 7 | flags, layout version | | bits 4–0 `HEALTH_FLAG_*`, bits 7–5 `HEALTH_LAYOUT_VERSION` (1) |

| Flag | Bit | Meaning |
|---|---|---|
| `IdleNow` | 0 | settled idle right now: the grade is being stepped |
| `Live` | 1 | frames are arriving; with it clear, every other byte reads "not known" |
| `Band1` | 2 | the last second: the ECU's crank wheel band 1 learnt, every 0x6B5 |
| `Counting` | 3 | the last second: misfire detection on, every 0x6B4 |
| `MisfValid` | 4 | both: the last second was a counting one |

**IdleHealth is a trend instrument, not a fault detector.** It moves when
the engine moves, so that plugs or an injector going off can be *seen* over
months; the cylinders now come from the ECU itself (0x605, 0x606), and the
diagnosis still lives in a capture.

### The idle's air learnt — Learn's hundreds (version 8.0; its units there)

**Whether the ECU's idle regulator has learnt its air** (the owner,
24/12/2026: "the correction under ±0.2 at the idle"). The ECU's idle
regulator (VCDS 055.2) adds to a learnt word (055.3) that is kept over the
key and **reset by every write of the ECU**, and by nothing else — clearing
the fault memory leaves it. The ECU learns it only at a warm standing idle,
the coolant at 85.5 °C and over and the idle 20 s old, and by no more than
0.28 g/s (512 counts) an idle; until then the regulator carries what the word
lacks, about −1.3 g/s on this engine after a write. Both come on 0x6B6's page
2 (b1–2 the regulator, b3–4 the word, 0x8000 nought, 0.00054 g/s a count; b5
bit 0 the A/C asked for), **read by the converter from 8.0**, a page every
360 ms from ECU release 11 (every 400 ms from release 16, whose 0x6B6 has a
page more: the rule counts pages, and its 20, 10 and 60 s are then 22, 11 and
67 s). The rule, `config.h`, *the idle's air learnt*
(`AIR_*`; `compute_on_tel()`):

- **A page counts at the converter's own idle** — standing, the pedal at
  rest, the engine turning, *The idle grade*'s gate — **with the A/C not
  asked for**: with it the ECU shows another learnt word and holds the
  regulator off nought for good. Any other page starts the idle's count
  anew and leaves the digit as it was.
- **The word at 0x8000 on the idle's second page or later: not learnt**, at
  once, cold or warm — the ECU after a write.
- Else nothing on the idle's first `AIR_WAIT` pages (20 s) or with the
  coolant under `AIR_WARM_C100`: the ECU's own two conditions.
- **Learnt** after `AIR_IN_PAGES` pages in a row (10 s) with the regulator
  within `AIR_IN` counts of nought — 370 counts, **the owner's ±0.20 g/s of
  055.2**.
- **Not learnt again** after `AIR_OUT_PAGES` pages in a row (60 s) with it
  more than `AIR_OUT` counts under nought (−0.55 g/s, two of the ECU's
  steps). **Under only**: a load — the fan, the lights, the steering, the
  clutch taking hold — asks for more air, never for less. Ten seconds
  inside to say learnt and a minute far outside to take it back: the digit
  does not flicker.
- **Before any of it the digit is 2, learnt** — at power-up, with the engine
  stopped, through a cold or a short drive, through one with the A/C on. A
  decision: the converter keeps nothing of it over the key (the EEPROM's
  layout is 7.4's), and 1 is said on evidence only; otherwise every drive
  without a warm standing idle would read "not learnt" from end to end.
  **What it costs: after a write, a later drive reads 2 until its first
  idle's second page if the word is still at 0x8000, and until a warm stop
  of 80 s if the word has moved and a step or more is still to learn.**
- **The pages are counted, not the clock.** ECU release 10 sends page 2
  every 320 ms, which makes the three times 18, 9 and 53 s.

**On aqyecu's captures `92` to `132`** (its `tools/idleair.py` holds the
same rule by the clock): after a write the regulator stands at −1.2 to
−1.6 g/s and the word takes it a step a warm stop; the digit turns 2 at the
third to the fifth warm stop of 30 s and more. In 14,000 s of warm idle
with the word learnt it never turned 1 by mistake — the regulator was more
than `AIR_OUT` under nought for 5 s at the most there, against 27 to 53 s
with a step or two still to learn; it was taken back once, rightly (`108`,
the word two steps short, learnt again 15 minutes later). **Not read on a
bench, and not yet in the car.** Held on the host by `test_compute.c`'s
five tests of it and `test_idledips.py`'s twins.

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
- **The grade belongs to one engine start.** It is cleared when the next start
  begins, not when the car drives off: a stop goes on from the figure the last one
  left. It is withheld (255) until `IDLE_FIRST_STEPS`, 128 steps (4.8 s of settled
  idle), have been graded **in one stop** — with nothing shown yet, there is no
  figure to go on from and the car's moving throws the steps away (since 7.5). Since 18/12 the grade starts as a
  plain mean and only then becomes its filter, so its first figure is already at
  the idle's level (`config.h`, *IDLE_FIRST_STEPS*).

**The engine's idle and nothing of the car's arriving or leaving** (version 7.5;
the owner, 24/12/2026: both were in the figure, and he had noticed). `config.h`,
*THE SETTLED IDLE*, has the measurements behind each line:

- **Settled means quiet, not elapsed**: 4 s (3 to version 7.4) in which no sample
  sat 20 rpm or more under the baseline — a fixed delay grades the tail of every
  descent from driving speed — **and the baseline never 40 rpm or more over the
  idle speed the ECU itself is holding** (0x288 b5): after an arrival the speed
  hangs there for up to 25 s and its strokes read 11 to 39 points rougher. At the
  latest 20 s after the car stood still it is settled whatever the engine does,
  so an engine too sick to be quiet reads what it is, never "not known" for good.
- **What is shown is the grade of two to four seconds ago.** When the car moves,
  the newest part has not been shown yet and is thrown away: the clutch takes
  hold while the car still stands, and the last second before it moves reads 20
  to 50 points rougher than the idle it ends. The last clean figure then stands
  through the drive and into the next stop, until that stop has been settled for
  two such ticks: 8 s after the car stood still at the best, on the car after a
  drive usually about 20 (`changelog.md`, *7.5*). A shorter stop leaves it as it
  was.
- **A fall of 80 rpm or more in a settled idle holds the figure for 12 s**: the
  clutch bitten with the car standing on. If it then leaves, nothing since the
  fall counts; if it stays, all of it does.

The first figure of an engine start comes after 12 quiet seconds of standing in one
piece (7 s to 7.4), and a real change of the idle shows two to four seconds later than it did. On
the ECU's releases 6 to 11 a warm standing engine was shown at 60 or over 3.9 %
of the time by the old rule and 2.7 % by this one, in the first minute of a stop
17 % and 8 %.

**100 is 2.00 rpm, and the old engine measured 2.12.** `IDLE_ROUGH_100` is 64
counts because 100/64 is a multiply by 25 and a shift where 100/68 is a
division; the 6 % that costs is inside the 13 % the anchor itself scatters
between 10 s windows (2.14 and 2.10 on its two recordings by the rule of 7.5: the
scale did not move). **0 is "no measurable step at all"**, which no engine
reaches, so the index never bottoms out and always has room to show an
improvement.

## 0x605 @ 1 s — each cylinder's roughness, the ECU's own

| Bytes | Name | Unit | Notes |
|---|---|---|---|
| 0–1 | Rough1 | 0.01 | cylinder 1's roughness evaluation (VCDS 202), the mean of the last 5 s (`TEL_SHOW_S`; the last second's until 5.1), signed, big endian |
| 2–3 | Rough2 | 0.01 | cylinder 2 |
| 4–5 | Rough3 | 0.01 | cylinder 3 |
| 6–7 | Rough4 | 0.01 | cylinder 4 |

**In the order 1, 2, 3, 4**, as 0x6B5 brings them, one a pass, each
cylinder every 40 ms. Each word is the ECU's evaluation
in 1/256; the converter means every word of the last five seconds and sends
hundredths, once a second.

**Five seconds, not one, since version 5.1** (the owner, 21/12/2026: the
second's mean jumped too much to read on the display, yet a few seconds of
one cylinder's weak strokes must still show). Measured on the warm stops
of aqyecu's 94, 98, 99, 100 and 101 (`config.h`, *ROUGHNESS* has the
figures): the shown value moves about a fifth as much from one second to
the next, and a cylinder raised by 1.0 for three seconds still stands clear
of the figure's own scatter nine times in ten (eight seconds: half the
time). It is a plain mean of the words over the window, not a filter: a
rise shows at its share of the five seconds and is gone five seconds after
it ended. A cylinder reads not known only when none of its words came in
the five seconds. **A single misfire barely moves even one second's
mean** — that is 0x606's. CylWeak and WeakBy (0x604) and the drive's
WeakCyl (0x609) still take each second's own mean.
**Read at any speed and load**, not only at idle — the window of 0x604 and
the drive's figure take idling seconds alone. **Higher is rougher.** Not
known (0x8000) for a cylinder no word of which came in the second.
**This replaced the stroke share of 0x605's layout 1** (22/11/2026 to 2.1):
the comparison with earlier drives on the display was given up (the owner);
the investigation keeps the stroke share from captures (aqyecu's
`cylscan.py`).

## 0x606 @ 1 s — the misfires, by cylinder

| Byte | Name | Notes |
|---|---|---|
| 0–3 | Misf1–Misf4 | each cylinder's misfires in the last 60 idling seconds that were counting ones, as 0x604's MisfIdle |
| 4–7 | DrvMisf1–DrvMisf4 | each cylinder's misfires through the drive, every counting second (idle or not), saturating at 254 on the wire; not known before the first counting second |

The ECU counts a misfire where its roughness evaluation crosses a threshold
(015/016); the converter differences its counters from one 0x6B5 of the
cylinder to its next, so a lost frame loses nothing but the moment.

## 0x607 @ 1 s — the knock control's retard and the knocks

| Byte | Name | Unit | Notes |
|---|---|---|---|
| 0 | PullRetard | 0.75 °CA | the largest retard of any cylinder through the pull running or the last one |
| 1 | PullCyl | 1–4 | which cylinder |
| 2 | DrvRetard | 0.75 °CA | the same, the largest of the drive's pulls |
| 3 | DrvRetCyl | 1–4 | which cylinder |
| 4 | Knocks | count | the drive's knocks: every step of the ECU's on any cylinder's retard, pull or not; a stored value put back is none (since the version after 6.0) |
| 5–6 | CylConfig | a number, 1111–9999 | which four idle bytes the ECU says it uses, a digit a cylinder: its step from the image's own byte, 5 is that byte (*CylConfig*, below; version 5.0, free and 0 until then; steps since 6.0, from the own four the ECU says since 7.3) |
| 7 | flags, layout version | | bit 0 PullNow (a pull is being read), bit 1 Live |

**The ECU's four retards** (page 2, 020.1–4, by cylinder, 0.75 °CA a step;
cylinders 1, 3, 4, 2 on the wire, named here). **A pull** is as since 3.0
was first cut: the pedal at `KNOCK_PULL_THROTTLE` and over, held
`KNOCK_HOLD_FRAMES` 0x280 frames; **the retard figures are read only in a
pull, the knocks through the whole drive** (the owner, 18/12 night). A
knock is one step of the ECU's (3.0 or 4.5 °CA, four or six counts) — a
rise of a cylinder's retard from one page 2 to the next; Knocks is not
known before the first page 2. **A step, not every rise** (*the owner*,
22/12/2026, after aqyecu's `103`: three or four knocks at part throttle
left 10.5 °CA stored, and the ECU put it back at every return over the
control's load for three minutes — forty-nine rises on the display's
count for those few knocks): a rise counts when it is six counts or
less, and from nought four or more with the ECU's load `A6` (page 0) at
`KNOCK_LOAD` and over on each of the last eight page 0s, 0.32 s
(aqyecu's `ecu/README.md`, *Knock control*: a knock is one step, and a
region's stored value comes back whole on entering it, or as the load
passes the control's gate). **Not told
apart**: a knock in the first 0.32 s over that load and two knocks on
one cylinder between two page 2s are taken for a value put back; a
cell that holds just one step, or a step the ECU gives back within a
second, is taken for a knock — aqyecu's `tools/ecuframe.py --knocks`
knows the last by the clock, which there was no program memory for
here. Replayed over aqyecu's captures, the display's count against
that tool's: `91` 13 for 12, `94` 4 for 3, `99` 3 for 2, `100` 4 for 4,
`101` 17 for 17, `103` 6 for 7 (49 rises), `107` 1 for 0, `109` 2 for 2.
**This replaced the retard from 0x280's
b4 − b1** (version 3.0 as first cut, never flashed). **No EEPROM write in a
pull** stays (`main.c`, `PULL_RUNNING`): a page lost behind it would lose a
knock.

## 0x608 @ 100 ms — lambda

| Bytes | Name | Unit | Notes |
|---|---|---|---|
| 0–1 | Lambda | % × 327.68 | the controller's word less 0x8000 (033.1: `100 × (v − 0x8000) / 0x8000` %), signed, big endian; the mean of its values in the last 100 ms (one every 10 ms) |
| 2 | Front | raw | the front probe, `0.005 × (v − 38)` V (033.2), the last received |
| 3 | Rear | raw | the rear probe, the same scale (036.1) |
| 4 | Adapt1 | raw + 128 | 032.1, the ECU's signed byte plus 128: `100 × (v − 128) / 128` % |
| 5 | Adapt2 | raw | 032.2, `100 × (v − 128) / 128` % |
| 6 | Altitude | 1/128 | the altitude factor (006.4), 128 = 1.0 |
| 7 | flags, layout version | | bit 1 Live |

**Ten a second, in the slots ≡ 3 mod 5** — live, but no livelier than the
fuel figures (the owner). Raw ECU units; the TRI scales them.

## 0x609 @ 1 s — this drive

0x609 is this drive so far, from nought at every power-up. **Until version
3.0 0x60A carried the drive before it in the same layout**, read from the
EEPROM at power-up; the display had no row for it after the 63-row cut
(mfd15's `docs/sensors.md`), and **4.0 sends it no more and keeps no record**
— the record's code paid for 0x6B1 and 0x60B in a program memory that was
all but full (`changelog.md`, 4.0).

| Byte | Name | Unit | Notes |
|---|---|---|---|
| 0 | IdleMin | min | warm settled idle, whole minutes, not biased (a duration is always known), saturating at 255 |
| 1 | Health | 0–200 | the mean of IdleHealth, the figure shown, one sample every 2 s of warm settled idle (every second to 7.4) |
| 2 | MisfIdle | 0.1 / min | (Misf until 7.0; the display's **DrvMisfIdle**) the warm idling counting seconds' misfires a minute, the four together; not known under `HIST_MIN_IDLE_S` (60) of them. Sent ten up |
| 3 | Misf | count | (7.0; the display's **DrvMisf**) every misfire of the drive, the four cylinders together: 0x606's DrvMisf1–4 added up, so every counting second, idle or load, cold or warm; saturating at 254, not known before the first counting second |
| 4 | WeakBy | 0.02 | the drive's roughest cylinder over its warm idling seconds, its mean less the four's |
| 5–6 | Learn | 1111–2222 | (9.0) not of the drive: *Learn*, below. A word, one up; free and 0 from 7.0 to 8.0 |
| 7 | flags | | bit 0 0 (0x60A's Stored until 3.0), bit 1 Live, **bits 4–2 WeakCyl** (1–4, 0 not known), bits 7–5 `HIST_LAYOUT_VERSION` (1) |

**Warm** is oil at `HIST_WARM_OIL_C100` and over, as before.

**b3, b5 and b6 carried Knocks, Adapt1 and Adapt2 until version 7.0**, the
same variables as 0x607 b4 and 0x608 b4–b5 send; nothing read them here (the
display has no row for them, aqyecu's `displaylog.py` takes them off the
pages fed by 0x607 and 0x608), and their room went to Misf (the owner,
23/12/2026). **`HIST_LAYOUT_VERSION` stays 1**: in a capture, b5 and b6 tell
the two apart — 0 from 7.0 on, never both 0 before it once the ECU's frame
had been received.

### Learn — what the ECU has learnt and what runs, in four digits (version 9.0)

**One number read digit by digit, each digit 1 or 2** (the owner, 25/12/2026,
aqyecu's proposal E15: the ECU's own learning first, ours behind it):

| Digit | 2 | 1 | From |
|---|---|---|---|
| thousands | the crank wheel's band 1 learnt | not, or a second without it | 0x604's own bit 2 |
| hundreds | the idle's air learnt | not learnt | 0x6B6 page 2; *The idle's air learnt*, under 0x604 |
| tens | the ECU's idle trim running | held off, or an image without it | 0x6B2; *Trim*, under *CylConfig* |
| units | the last tooth's law in force | off, or an image without it | 0x6B6 page 9 b6, bits 1–0 |

**2222 is all four, the usual reading.** 2221: the law switched off (*0x6B8*,
below). 2122 or 1122: after a write of the ECU, the air and the band to be
learnt again. 1111 none of the four. **Not known** (0 on the wire, −1 on the
display) without 0x6B4 or on a quiet bus.

- **The units say what is in force, not what is kept** (a decision, E15):
  the setting an ECU keeps is not taken when its checks do not hold, and
  then the digit has to say 1. They are the gain on the last tooth and
  nothing else of the setting (0–63; aqyecu's
  [`ecu/README.md`](https://github.com/PoJD/aqyecu/blob/main/ecu/README.md),
  *The idle's settings, tried against each other*): the laptop's orders of
  two settings show in it as they alternate.
- **A digit whose own page or status has not come reads 1**, the air's alone
  2 (its own rule). Page 9 comes every 360 ms (400 from ECU release 16), so after a key-on the number
  is whole within a second.
- **A word, for four digits are over a byte's 255**, which is why it left
  0x604 b6; 0x609 had the two bytes free. 0x604 b7 still carries Band1's own
  bit. A number and not bits, because a TRI row is one multiplier over a
  masked field and cannot weigh one bit 1000 and the other 10.
- **There is no fifth digit** (a decision, E15): the next learning puts one
  out.

| Version | Where | Learn |
|---|---|---|
| 6.0 to 7.5 | 0x604 b6 | two digits, 0, 1, 10, 11: band 1, the trim |
| 8.0 | 0x604 b6 | three, 111–222: band 1, the trim, the air |
| **9.0** | **0x609 b5–b6** | **four, 1111–2222: band 1, the air, the trim, the law** |

**Read in the car**: the digits and the parking brake's gesture checked by
the owner on 9.0 (25/12/2026) and on 9.1 (27/12/2026), 2222 photographed
after a drive on ECU release 13 (aqyecu's `docs/engine-health/display.csv`).
Held on the host by `test_cylconfig.c`
(`test_learn_is_four_digits`, `test_learns_units_are_the_law_in_force`,
`test_learn_runs_from_1111_to_2222`).

### CylConfig — the ECU's status 0x6B2, the idle's four bytes (version 5.0)

**From version 5.0 the converter reads a third frame of the ECU's, 0x6B2**
(an image whose recipe ends in `-tel6`; aqyecu's
[`ecu/README.md`](https://github.com/PoJD/aqyecu/blob/main/ecu/README.md),
*The idle's four bytes saved*, and `status6` in aqyecu's `ecu/m59tel.py`;
the contract is aqyecu's
[`docs/audit/engine-health/AQY-tel6-CylConfig.md`](https://github.com/PoJD/aqyecu/blob/main/docs/audit/engine-health/AQY-tel6-CylConfig.md)).
The ECU sends it every 160 ms, before the start and with the engine
running: which four low-speed fuel factors it uses, and whose they are.

| 0x6B2 | |
|---|---|
| b0 | the high nibble the format, 6; bits 1–0 whose the four are (the image's, a request's for this key cycle, saved, the image's after a record that did not hold); bit 2 locked; bit 3 the last request refused |
| b1 | the ECU image's release, 1–255 |
| b2–b5 | the four factor bytes, cylinders **1, 3, 4, 2** |
| b6 | the last request's number |
| b7 | CRC-8 over b0–b6: polynomial 0x07, from 0, not reflected |

**CylConfig is one number of four digits, cylinders 1, 2, 3, 4 from the
left, a digit for each byte: its step from the image's own byte, 5 being
that byte.** 6 is one
byte richer, 9 four **and more**; 4 one leaner, 1 four **and more** (9.1,
below). **5555 is always the image's own
four** (the owner, 24/12/2026):

- **from ECU release 11 the ECU says them** — 0x6B6's page 9, b1–b4, cylinders
  1, 3, 4, 2 (aqyecu's
  [`ecu/frames.md`](https://github.com/PoJD/aqyecu/blob/main/ecu/frames.md)),
  every 360 ms (400 from release 16) — and the converter counts from what it heard (version 7.3;
  `CYL_OWN_RELEASE`). Until the page came, or where a byte of it is 0, the
  number is "not known": never counted from a guess;
- **an earlier release sends no such page**: from set B, 128 / 128 / 138 / 134 on
  1 / 2 / 3 / 4, which releases 4 to 10 bake in (`CYL_B_1`–`CYL_B_4`).

A converter to 7.2 counts every release from B and passes the page over:
release 11's own 131 / 127 / 136 / 134 read **8435** on it. Odd and even
bytes alike: the trim of a `-tel8` image steps by one byte, and to ECU
release 12 never further than `CYL_REACH`, four, from the image's own
(aqyecu's
[`ecu/README.md`](https://github.com/PoJD/aqyecu/blob/main/ecu/README.md),
*The idle's bytes trimmed by the ECU*), so every four it could reach had a
number of its own.

**Further than four steps is 1 or 9** (version 9.1; the owner, 26/12/2026:
ECU release 13 trims six steps either way, and the number stays the four
digits it is). A byte more than four under the image's own reads **1**, one
more than four over **9**: each of the two stands for four steps *and for
more*, and which, the digit alone does not say. **The digits' sum does**:
the trim moves one byte up as it moves another down, so its four steps add
to nought and the four digits to **20**; where they add to less, a cylinder
at 9 is that many steps further out, and where to more, one at 1 — 9225
(18) is +6 −3 −3, 8158 (22) is +3 −6 0 +3. **Only with one digit at 1 or 9,
though**: where a 9 and a 1 stand together both can be further out by the
same step and the sum is 20 all the same — 9515 is +4 −4 and also +5 −5 or
+6 −6. On release 13 (six steps, the four's sum kept) the trim can stand on
1,045 fours, which have 798 numbers: 648 fours have one of their own, 397
share one, 9911 and 9119 standing for nineteen each (aqyecu's audit, A020
K01.1; its `m59tel.display_fours()` lists the fours of a number). The
bytes themselves are 0x6B2's, on a capture. After a SAVE or a SET
the sum is whatever those four give, and says nothing. Only for **a byte
the ECU takes, 124 to 140** (`CYL_BYTE_LOW`, `CYL_BYTE_HIGH`; the bounds of
a request and of the trim itself): one outside them and further than four
steps has no digit, and the whole number is then "not known", as is every
status that does not hold. **To 9.0 every byte further than four steps had
none**, and the number was "not known" with it: of the 17⁴ fours the ECU
takes, 5,103 had a number with B for the own four (cylinder 3's is 138, two
from the top of the range); from 9.1 all of them have, 5,103 different
ones. **It is a label of what the ECU says it uses**: nothing is
computed from it.

**Version 5.0's number was another** (the owner, 21/12/2026, aqyecu's
`docs/proposals.md` E11: "the four corrections, as they move"): a digit for
the even bytes 128–140 alone, 128 being 1, so B read 1164 — and a trim,
standing on odd bytes most of the time, would have read "not known" most
of the time. The owner's first thought, 124–140 in steps of two for
digits 1–9, would have kept that; steps from B is the decision (the same
day). Its price was one constant a cylinder, wrong for an image with other
four of its own; from 7.3 the ECU's page takes their place.

The table is for set B's four as the image's own:

| Cylinders 1 2 3 4 | 0x6B2 b2–b5 | CylConfig | 0x607 b5 b6 |
|---|---|---|---|
| 128 128 138 134 (B) | 80 8A 86 80 | 5555 | 15 B4 |
| 130 128 136 134 (release 2's own) | 82 88 86 80 | 7535 | 1D 70 |
| 129 127 137 133 (a trim's) | 81 89 85 7F | 6444 | 19 2D |
| 124 128 136 134 | 7C 88 86 80 | 1535 | 06 00 |
| 124 124 134 130 (B less the reach) | 7C 86 82 7C | 1111 | 04 58 |
| 132 132 140 138 | 84 8C 8A 84 | 9979 | 26 FC |
| 133 128 138 134 | 85 8A 86 80 | not known | 00 00 |

**Trim, Learn's tens** (6.0; its units to 7.5): the number known, a release from 4
(`CYL_TRIM_RELEASE`) and the four the ECU's own (0x6B2's source 0) — the
trim running, the digit 2. A SET's TEMP, a SAVE's or a FIX's SAVED and FALLBACK hold the
trim off and read 1, and so does every release before 4, whose source 0 is
the image's fixed four. It is what the brake's gesture switches (*0x6B8*,
below) and its acknowledgement; where the digit goes is *Learn*, under
0x609.

**On the wire it is a word, the number one up, 0 "not known"**, as every
figure from 0x604 on; the two bytes were free and 0 before 5.0, so an older TRI
reads the frame as it did, and 0x607's other six bytes are what they were.
6.0's numbers reach 9999, over 5.0's row's Max of 7778: mfd15's row moves
with it.

**When it is known** (`decode.c`, `cyl_status()`; `config.h`, *the idle's
four bytes*):

- the frame is a data frame of eight bytes with a standard identifier
  (`hal_can_receive()` drops an extended one, a remote one and a length
  code above 8 before the core sees them; `decode_frame()` asks for
  exactly 8), its CRC holds (`decode_crc8()`), the format is 6, the
  release is not 0 and every byte has a digit;
- **and two such in a row agree** in the format, whose the four are, the
  release and the four. The lock and the request's outcome and number may
  differ: the lock coming on at the start does not unsettle it.
- **The number stays while another waits for its second** (after 6.0;
  aqyecu's `docs/proposals.md` E13): a status that holds by itself and
  differs — a step of the ECU's trim — leaves the last number agreed on,
  and Learn's tens, where they are for the next status to agree with it
  (`CYL_WAITING`); one that differs again and it is "not known", so that
  fours taking turns never hold an old number up. Nothing unconfirmed is shown; the number before stays
  160 ms longer. To 6.0 it was "not known" for those 160 ms, and 0x607
  leaving once a second showed about one step in six as −1 for a second.
  The brake's gesture (*0x6B8*, below) does not go by a number held so.
- **A status that does not hold by itself and it is "not known" at once** —
  a wrong CRC, a byte without a digit, `-tel5`'s status in its own format —
  and two fresh ones are needed again, though they match what was shown.
- **A status older than 500 ms is none** (`CYL_AGE_MS`). The age is
  measured twice: when a status arrives, where one that follows a gap
  longer than that begins a new run of two, and when 0x607 is put together
  (`decode_cyl_seen()`, `decode_cyl_age()`). The ECU's period is 160 ms,
  so two lost in a row are ridden out and three are not. The time is the
  pass's: a status that waited in the FIFO behind an EEPROM write (48 ms)
  is taken as that much younger than it is.
- **Nothing is kept**: after a reset of the converter it is "not known"
  until the ECU's next two statuses. It depends on neither JP1, the EEPROM
  nor 0x6B4, and without 0x6B2 — any image before `-tel6` — it reads "not
  known", −1 on the display.

**5.0's number was read in the car on 21/12/2026: 1164, set B** (mfd15's
`docs/sensors.md`). **6.0's is not yet read in the car or on a bench.** The
rule is held on the host: `test/test_cylconfig.c` (the contract's own
frames, every four of 124–140, every turned bit, Trim by source and
release, the age to the millisecond across the clock's wrap) and
`test/test_scheduler.c` (the contract's frames put among a recorded drive's,
through the EEPROM writes). What the display draws for 9999 is mfd15's to
check.

## 0x60B @ 100 ms — the ECU's cells as they are: air, plate, spark, intake, fault code, supply

**From version 4.0**, of 0x6B1 until 7.0 and of 0x6B4 and 0x6B6 since (*The
ECU's own frames*, above). The converter sends six cells on and computes only
the fault code (`config.h`, *the cells of 0x60B* and *Fault*; `decode.c`,
`txframes_air()`): the slow ones come by pages, which **the display cannot
read itself** — a TRI row has no way to pick a page.

| Byte | Name | From | On the wire | The TRI |
|---|---|---|---|---|
| 0–1 | Air | 0x6B4 b1–b2: the air by the air mass meter (003.2) | the word, one up | × 0.06938 g/s, offset −0.06938 |
| 2 | Plate | 0x6B4 b3: the throttle plate (003.3) | one up | × 0.434 °, offset −0.434 |
| 3 | Spark | 0x6B4 b4: the last cylinder's spark (003.4) | **inverted**, 255 − v | × 0.75 °BTDC, offset −119.25 |
| 4 | IAT | 0x6B6 page 1 b2: the intake air (004.4) | **v >> 1**, one up | × 1.5 °C, offset −49.5 |
| 5–6 | Fault | 0x6B6 page 6: a record's P-code (part 0's b3–b4, BCD), as the number without its P — P0300 is 300, P1240 1240; 0 with the memory empty; with more than one record each in turn, about 3 s | the word one up | offset −1 |
| 7 | EcuVolt | 0x6B6 page 1 b3: the ECU's supply voltage (004.2) | one up | × 0.07 V, offset −0.07 |

**No flags byte** (unlike 0x604 to 0x609): all eight bytes are cells, and
every one is 0 while not known, so a Live bit would say nothing more.

**Fault** (the owner, 19/12/2026: which fault, without VCDS): the display
shows numbers, and every one of the 99 codes this ECU can file is P0 or P1
and four decimal digits (aqyecu's `tools/faultwords.py` puts each into
words). The ECU sends its fault memory record by record on page 6, each in
three parts (aqyecu's `ecu/frames.md`); the converter takes the
code of one record, holds it `FAULT_HOLD_PAGES` fault pages (2.9 s; 3.2 from ECU release 11) from
the frame that brought it, then waits for the next record's and so round
— two faults come round in six seconds, three in twelve; the page comes
every 320 ms where 0x6B1 had it every 80, so with more the wait grows
(`config.h`, *Fault*). How many there are is read by watching them go
round; the count of 3.0's Faults went with it. On aqyecu's `92` it shows
1240, 300 and 304 in turn (P1240, P0300, P0304).

- **Every cell is the last received**: the ECU sends the air, the plate and
  the spark every 10 ms, the intake air, the supply and the fault pages every
  320 ms (360 from ECU release 11); ten a
  second is what the display shows, like 0x600 and 0x608 (a decision, not a
  mean: a tile too restless to
  read is the reason to revisit it — the TRI's decimals first, as Lambda
  and Front went to one place, 19/12/2026).
- **Not known** is 0, as everywhere from 0x604 on: a cell before its page
  first came, and every byte while 0x6B4 is not live (`TEL_TIMEOUT_MS`).
- **The spark goes out inverted and the intake air halved, by decision**, so
  that the display needs a positive multiplier alone (no file of
  CANchecked's shows a negative one): the ECU's 0.75 × (96 − v) °BTDC falls
  as its byte rises, and inverted, "not known" (255) is 0 by itself; the
  intake air's ECU step is v >> 1, which the TRI's shift cannot take after
  the bias. A cell at 255 reads not known; none can
  reach it.
- **EcuVolt is the voltage the ECU itself measures** (004.2; the owner,
  19/12/2026, for page 1 in DisplayVolt's place): the ECU's supply behind
  its own fuse and wiring, where the display measures its plug B.
- **The air's scale**: in a steady state the meter's own word is equal to
  the register behind VCDS's 003.2 (`config.h`, *the cells of 0x60B*), so it goes
  out as it comes and the row's figures stay (7.1 halved it and showed half the
  air); under the load's cap and in a quick change
  the two part, and this is the air that came in. The row: that register × 25 / 2 as a KWP word, its high byte ×
  1.421 g/s and its low over 182 (aqyecu's `m59tel.SCALE2`), 0.06938 g/s a
  count within a third of a per cent from 3 g/s up — what VCDS's 003.2
  shows.

## 0x6B8, once — the fault memory cleared by the pedal

**From version 4.0** (the owner, 19/12/2026: a fault cleared without
VCDS). **With the ignition on and the engine stopped, the accelerator to
the floor three times, released between, within seven seconds**: the
converter sends one frame, `43 4C 52 46 41 55 4C 54` ("CLRFAULT"), in the
place of one 0x60B, and an ECU image from `-tel3` on runs its
own clearing on it (aqyecu's
[`ecu/README.md`](https://github.com/PoJD/aqyecu/blob/main/ecu/README.md),
*The fault memory cleared over CAN*).

⚠ **It clears what VCDS's 05 clears: the lambda adaptations (Adapt1 and
Adapt2 to 0), the readiness and the misfire counters with the faults.**
Read Adapt1 and Adapt2 off the display first.

- **Verified in the car** (the owner, 20/12/2026): the gesture cleared the
  fault memory.
- **The acknowledgement is `Fault` going to 0**, and with the memory empty
  Adapt1 and Adapt2 going to 0. Nothing is repeated by
  itself; if they stand, the gesture is made again.
- **It is sent whether a fault is in the memory or not** (7.1; *the owner*,
  23/12/2026: the adaptations put back to nought when he wants it, without a
  fault made for it). To 7.0 an empty memory sent nothing. **So the gesture
  always throws Adapt1 and Adapt2 away.** Not without 0x6B4 arriving, nor at
  any engine speed but 0 — and the ECU itself looks at the
  frame only before the start.
- **Pressed is 0x280 b5 at 200 or above, released 45 or below**
  (`CLEAR_PEDAL_DOWN`, `CLEAR_PEDAL_UP`): a pedal hovering between is one
  press, and one already down when the conditions come true is none.
  Measured with the engine stopped (aqyecu, 19/12/2026): the floor reads
  221, the rest 35, and three presses without hurry take 4.3 s.
- The pedal is looked at ten times a second (`compute_clear_step()`), so a
  press has to stay on the floor for a tenth of a second.

## 0x6B8, once — the ECU's trim switched by the brake (version 6.0)

**The owner's, 21/12/2026** (aqyecu's `docs/proposals.md` E10). **With
the ignition on and the engine stopped, the brake pedal pressed three times,
released between, within seven seconds** (`CLEAR_PRESSES`,
`CLEAR_WINDOW_TICKS`, the accelerator's own counts): the converter sends
one request on 0x6B8, in the place of one 0x60B, that turns the ECU's trim
the other way (aqyecu's
[`ecu/README.md`](https://github.com/PoJD/aqyecu/blob/main/ecu/README.md),
*The idle's bytes trimmed by the ECU*, *The switch over CAN*):

| Trim (0x6B2's source) | the request | after it, at every start |
|---|---|---|
| running (0, the ECU's own) | **FIX**, `46 64 00 00 00 00 n crc` | SAVED, the image's own four (B): **the trim off** |
| saved off (2, a SAVE or a FIX) | **RESTORE**, `46 63 00 00 00 00 n crc` | the ECU's own from the image's four: **the trim on**, what it had learnt forgotten |
| TEMP (1, a SET), FALLBACK (3) | nothing (a decision: the laptop's states, read at the laptop) | — |

`n` is the number after the one 0x6B2's b6 says was processed last (1 after
255, never 0), `crc` the CRC-8 over b0–b6 (`decode_crc8()`); the bytes are
`m59tel.request6()`'s to the bit (`test/test_compute.c`).

- **Sent only on an image that trims and with its status known**: 0x6B2
  held (the last two agree, none older than 500 ms, every byte with a digit:
  *CylConfig*, above), its release 4 or later, the engine speed 0 and the
  bus live. **A FIX on release 3, which is in the car, would be refused,
  and a RESTORE would put release 3's own four (not B) in**, so nothing
  goes out before release 4.
- **The acknowledgement is Trim** (Learn's tens, 2 for 1 or 1 for 2 on the display) going over, with the
  next two statuses. The ECU refuses while it is locked — the first 2 s of
  a key-on after a drive — and the status says so (bit 3); nothing is
  repeated by itself, the gesture is made again.
- **The brake and not the accelerator**, so that it can never be the
  fault memory's gesture; the three are looked at in the same tenth, each
  with its own count (`compute_clear_step()`, `gesture_step()`).
- **Pressed is 0x1A0 b1 bit 3** (`TRIM_BRAKE_BIT`, `BR1_Lichtschalt`,
  `can-decoding.md`). 0x1A0 is measured arriving with the ignition alone
  (`01_ign_only`, `08_ign_only_z1`); **the bit pressed with the engine
  stopped is measured** on aqyecu's `114_tel8r6c14b6_z1` (22/12/2026): the
  ignition on, the engine stopped, three presses in 4.7 s, each seen
  (1.1–1.5 s down, 0.5–0.6 s between). A press has to stay down a tenth of a second.
- **Verified in the car** (the owner, 22/12/2026, read on the display):
  three presses took Learn from 11 to 10, three more back to 11 (6.0's two
  digits; from 9.0 xx2x to xx1x and back) — the FIX
  and the RESTORE both taken by the ECU. Held on the host by
  `test_three_brakes_switch_the_trim_once` and
  `test_nothing_else_switches_the_trim`.

## 0x6B8, once — the last tooth's law switched by the parking brake (version 9.0)

**The owner's, 25/12/2026** (aqyecu's proposal E15: "Learn, and a switch, so
that I can turn it on and off with the converter alone"). **With the ignition
on and the engine stopped, about four seconds after the key, the parking
brake pulled three times, released between, within seven seconds**
(`CLEAR_PRESSES`, `CLEAR_WINDOW_TICKS`, as the other two): the converter
sends one request on 0x6B8, in the place of one 0x60B, that turns the law of
the idle's spark on the crank's last tooth the other way (aqyecu's
[`ecu/README.md`](https://github.com/PoJD/aqyecu/blob/main/ecu/README.md),
*The idle's settings, tried against each other*). **The brake may be on when
he starts, as in a parked car**: then it is released first, and the third
pull leaves it on again.

| Learn's units (page 9 b6, bits 1–0) | the request, STAND | after it, at every start |
|---|---|---|
| 2, a gain in force | `54 75 00 00 00 00 n crc` | setting 0, no law: release 11's idle |
| 1, none, from release 13 (9.1) | `54 76 00 00 00 00 n crc`, a RESTORE | the image's own setting, whatever it is: the kept one dropped |
| 1, none, on release 12 | `54 75 01 00 00 00 n crc` | `LAW_SETTING`, tooth48, that release's own, asked for by name |

`n` is the number after the last request's in the ECU's tuning record,
**0x6B6 page 7 b2** (1 after 255, never 0; the record starts from 0 at every
key), **not 0x6B2's**: the ECU ignores a request whose number is the one it
took last. `crc` is the CRC-8 over b0–b6; the bytes are aqyecu's
`m59tune.request()`'s to the bit (`test/test_compute.c`).

**"On" is the image's own setting, and this firmware does not know it**
(version 9.1; the owner, 26/12/2026: "anything, so that the converter is not
rebuilt at every change of a default"). **From ECU release 13 the request is
a RESTORE**, operation `76` with noughts behind it (`LAW_OP_RESTORE`,
`LAW_RESTORE_RELEASE`; aqyecu's `m59try.OP_RESTORE`): the ECU drops whatever
setting is kept and runs the one its image has by itself, at once and at
every later start — as its RESTORE of the idle's four gives the image's own
four. Release 13's own is `tooth48+early30`; an image after it may run
another, with another injection end, spark law or probe threshold in it, and
this request is the same eight bytes. **Release 12 has no RESTORE** — it
refuses the operation — and is asked for its own by name, a STAND of 1: the
one setting of an image left in this firmware, and of an image that is
written and done. A converter to 9.0 would ask release 13 for that tooth48
alone, the injection's end back where release 12 had it, for every later
start. "Off" is a STAND of 0 on every release: no law, and from release 13
the injection's end at the factory's too. Whatever is in force with a gain
on the last tooth counts as on — a `tooth48` kept on release 13 from the
laptop among them, so the gesture twice brings that image to its own.

**What still assumes something of the image**: Learn's units and the
gesture's direction go by the last tooth's gain in the setting in force
(page 9 b6, bits 1–0). An image whose own setting had no such gain would
read 1 with its own in force and be asked for a RESTORE again and again;
none is planned, and it is this paragraph's to change then.

- **Sent only to an ECU of release 12 or later** (`LAW_RELEASE`), its status
  known (0x6B2's last two agree), no order of two settings running (page 9
  b6 bit 7), the engine speed 0 and the bus live. On a state not known,
  nothing. The status being known says the setting is: its number is counted
  from page 9's own four, so page 9 came.
- **The acknowledgement is Learn's units** going over, 2222 to 2221 or back,
  within about a second. Nothing is repeated by itself; if the digit stands,
  the gesture is made again.
- ⚠ **Not in the first 3.5 s of the key** (`LAW_WAIT_TICKS`), and it is what
  the measurement asked for: **the cluster sends the parking brake as
  released for its first 3 s, brake on or not** (`can-decoding.md`, *The
  parking brake at the key*), then as it is — a pull nobody made, at every
  key-on of a parked car. Two pulls made behind it would have been three.
  The wait is counted from the first 0x480 the converter sees, and starts
  again if the bus goes quiet or the engine turns.
- **A quick pull shows**: 0x320 comes every 32 ms with the engine stopped as
  with it running, and the bit was seen on for 159 ms and off for 97. The
  converter looks ten times a second, so a pull and a release each have to
  last a tenth of a second.
- **On a slope: in gear, or a foot on the brake.** The foot held on is no
  press of the brake's gesture, and three presses of it are never this one.
- **Not at the standing idle**, where the ECU would take it as well (E15,
  left out): the parking brake is used there every day.
- **Not yet made in the car.** Held on the host by
  `test_three_pulls_switch_the_law_once`, `test_the_law_goes_off_and_on_again`,
  `test_nothing_else_switches_the_law` (the key with the brake on among
  them) and `test_the_three_gestures_keep_apart`.

## The frames are spaced out, and it is not tidiness

**One frame leaves every 20 ms and never two together** (25 ms until
version 4.0). Fifty slots a second, counted in fives (`TX_SUBS`): 0x600 in
every slot ≡ 0 mod 5, 0x601 in ≡ 1, 0x608 (version 3.0) in ≡ 3 and 0x60B
(4.0) in ≡ 4, all four at 10 Hz. The ten slots ≡ 2 mod 5 carry the
once-a-second frames and the EEPROM write: 0x602 at 40 ms (slot 2),
0x604 at 140 (7), 0x605 at 240 (12), 0x606 at 340 (17), 0x607 at 440 (22),
the trip record's write at 540 (27), which sends nothing, 0x603 at 740
(37) and 0x609 at 840 (42). Slots 32 and 47 are free (the drive record's
write and 0x60A until 4.0). The slot went from 25 to 20 ms so that 0x60B
could have ten a second without slowing 0x601 (the owner, 19/12/2026);
twenty milliseconds is still some eighty frames' time between two of
ours.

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
check — FuelNow against the raw counter — is the one that separates a wrong number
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
| data source lost for > 500 ms | every bus-derived value zero, VddConv unchanged; 0x604–0x609 and 0x60B "not known", zero on the wire (0x8000 on the signed words) |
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
