# Version 3.0, re-cut — the converter reads the ECU's own frame: the specification

*Written 18/12/2026 night at the owner's request, from his answers the
same night (aqyecu's
[`docs/proposals.md`](https://github.com/PoJD/aqyecu/blob/main/docs/proposals.md),
E9, has the discussion and the measurements). **Nothing is built yet**:
the build starts at his word, once the ECU's frame is confirmed on the
car and a captured drive with it has answered the open questions below.
When it is built, its content moves into `frames.md`, `changelog.md`
and `config.h`, and this file is deleted.*

## What changes, in one paragraph

From the image `fuel34b-adv8-swing6-throttle-gate-wot3-tel` on, the
engine ECU sends a frame of its own, **0x6B0** (aqyecu's
[`ecu/README.md`](https://github.com/PoJD/aqyecu/blob/main/ecu/README.md),
*The ECU's own figures on the bus*; its layout is `LAYOUT` in aqyecu's
`ecu/m59tel.py`). Where it carries a figure the converter now estimates
from 0x280's timing, the converter reads the ECU's figure instead: **each
cylinder's roughness (VCDS 202), its misfires, its knock retard, named
by the ECU itself**; and it shows what it never had: **the lambda
controller, both probes and the adaptations 032.1 and 032.2**. What
nothing reads any more leaves. Frames, TRI and EEPROM record change
together. **It stays version 3.0** (the owner, 18/12 night): 3.0 as cut
on 18/12 (`changelog.md`) has gone neither into the car nor into the
MFD, so it is cut again with this content and its TRI in `mfd15`, the
sensors laid out anew in a logical order (the owner redraws the pages).
What 3.0 brought and stays: the one "not known" (`WIRE_BIAS`) and no
EEPROM write in a pull; its retard from b4 − b1 is replaced (§1).

⚠ **Precondition**: 0x6B0 as written on 18/12 is sent only with the
engine stopped (aqyecu's `89_wot3tel`). **Its fix is built, `…-wot3-tel2`**
(aqyecu's `ecu/README.md`, *The fix*; its write a step of aqyecu's
`plan.md`): **the layout unchanged**; with the engine running the frame
is sent at the start of the ECU's next 10 ms pass — about 4.5 ms after
the burst at an idle, right behind the burst above about 5,500 rpm —
and page 0's last byte then reads 0, or 192 and over in a pass the ECU
started early. Where the frame stands against the burst is nothing to
this receiver (§2). This specification follows `m59tel.LAYOUT`, not the
other way round.

---

## 1. What leaves the firmware

| out | why | program memory, about |
|---|---|---|
| the stroke share and its whole tracker: `cyl_track`, `cyl_finish`, `cyl_fold`, `cyl_out`, `cyl_commit`, the camshaft's mark (`cyl_mark_round`, `cyl_mark_add`) and the rest of `cyl_*` | Cyl1–Cyl4 are the ECU's roughness now (the owner: the comparison with earlier drives on the display is given up; the investigation keeps the stroke share from captures, `cylscan.py`) | −5.4 KB |
| the start: StartCrank, StartDip, StartClt, `StartSeen` (`start_watch`) | S7 closed 26/9; nobody reads it (the owner) | −1.1 KB |
| the dips as misfires: Misfires, MisfAvg, the drive's Misf from dips (`idle_grade`'s window, `compute_misf_avg`, `misf_clear`) | the ECU's own counts by cylinder | −1.0 KB |
| the retard from 0x280's b4 − b1 (`knock_frame`, `knock_step`) | the ECU's four retards by cylinder | −0.4 KB |
| CylBlocks, CylNamed | no blocks, no naming any more | — |
| `FuelCntRaw` | a TRI row reading 0x480 itself; no firmware byte | 0 |

**Stays as it is**: 0x600, 0x601 (VddConv included), 0x602, 0x603 (the
owner reads both), **IdleHealth** and its gate, the torque rule, the
refuelling reset, the trip ring, "no EEPROM write in a pull", the fast
arithmetic (`divconst.h`, `fastmul.h`: not needed, below).

Sizes are function sizes from the map of the 3.0 build (`02e5e1a`, XC8
v4.00, 32,594 of 32,768 bytes): an estimate within some tens of bytes.

## 2. Receiving 0x6B0

- **A seventh hardware filter**, 0x6B0 (`k_rx_ids`; Mode 2 has sixteen).
  About 100 frames a second more into the FIFO. **The traffic is
  counted on the bus, not on the captures** (aqyecu's `proposals.md`,
  F2, 18/12 night): `timing.md`'s 357 a second and 22.4 ms are the
  captures' rates, and the USBtin drops three quarters of 0x480 and a
  fifth of 0x288, which the ECU sends with every 0x280. Rebuilt on
  aqyecu's `88`: **about 445 to 470 accepted frames a second today, the
  eight buffers 17 to 18 ms; with 0x6B0 about 540 to 570, 14 to 15 ms**
  (*this section had 457 and 17.5*). What loses a frame is nine
  arriving inside one pass: with 0x6B0 within 6.2 ms at the least,
  within 7.5 ms in one moment in a thousand, within 9.0 ms in one in a
  hundred. **So the requirement on the build: the worst pass outside an
  EEPROM write, at the limit of what can coincide, under 6 ms**
  (3.0's are 7.7 ms ordinary and 11.7 ms at the limit; at 11.7 ms a
  frame would go from 16 to 27 % of the moments such a pass could
  start at). The pass shrinks with this version, since 0x280 no longer
  drives the stroke tracker; **`timing.md`'s rates, its FIFO row and
  its table of what a write loses are recounted on the bus's traffic,
  and `cycles.py`'s budgets on the build** — if the limit pass does
  not come under, what is cut to get there is decided before the
  seventh filter goes in.
- **A burst costs nothing**: the module fills the FIFO in hardware
  whatever the loop is doing (`timing.md`, *What is actually lost, and
  when*), so the ECU's three accepted frames back to back and 0x6B0
  behind them are four of eight. "The third of a burst lost" is the
  USBtin's (`frames.md`, *The frames are spaced out*), not this
  receiver's.
- **An EEPROM write loses three or four frames of 0x6B0**, about one of
  each page (the loop stands 40–48 ms, the FIFO holds 14 to 15): the
  trip record at most three times a minute, the drive record every
  five minutes, neither in a pull. Every figure must take that gap:
  the roughness's one-second mean and the lambda's 100 ms mean are
  made of the frames that came (never of an assumed count), the misfire
  counts and the retards are states, read from the next frame.
- **Decoding** (`decode.c`, pure): b0 the ECU's burst counter, 0–15; its
  two low bits the page. Page 0: roughness of cylinders 1 and 3 (signed
  words, low byte first), the status byte (bits 1–0 the cylinder
  counter, 5–3 the batch, 6 the crank wheel's band 1 learnt, 7 misfire
  detection **not** counting — 014.4 "deaktiv.", corrected on `89`),
  the load `A6`, the time in the pass. Page 1:
  roughness of 4 and 2, the altitude factor, 032.1, 032.2. Page 2: the
  retards of cylinders 1, 3, 4, 2, the lambda controller (word), the
  front probe. Page 3: the misfire counts of 1, 3, 4, 2 (low bytes), the
  lambda controller, the rear probe. **The fields are named by
  `m59tel.LAYOUT`'s cylinder, never by position.**
- **A lost frame** is a step of b0 other than one mod 16; counted (a
  debug figure, below), never filled in. **It is the first count of
  what this receiver loses that the car has ever given**: apart from
  the writes' three or four it should stand still, and a step outside
  a write is the FIFO overflowing in an ordinary pass.
- **What is put on the display is wider than this frame** (*the
  maintainer*, 18/12/2026: a count of lost frames on the diagnostic
  page, and of the ECU's existing frames too). None of 0x280, 0x320 and
  0x420 carries a counter, 0x288's and 0x480's b0 only turn through four
  values nobody has named, and 0x1A0's b7 is a counter by the dbc alone
  (`can-decoding.md`) — but the receiver itself knows: the FIFO's
  overflow flag (`hal_can_overflow()`, read every pass) is set when a
  frame of **any** accepted identifier found no buffer. **0x603's
  RxLost counts those passes** since power-up, saturating at 255,
  **outside an EEPROM write only** — a write overflows by design, up to
  three times a minute, and would fill the byte in a drive. It counts
  passes, not frames: one overflow may have cost several. It should
  read 0 for good; any other figure is a finding. 0x6B0's own steps
  stay a count inside the decoder, the check of this one at the desk
  (`replay.py`), not a second figure on the wire.
- **Not known**: no 0x6B0 for `TEL_TIMEOUT_MS` (500 ms, a decision: a
  page is due every 40 ms) makes every figure from it "not known" — the
  engine off, an ECU without the frame, bus-off. Nothing falls back on
  the old estimates.

## 3. The figures, and how each is made

**Roughness** — the ECU's scale: the word / 256, units of the misfire
threshold (4–5 at a warm idle with the wheel learnt). Sent in
**hundredths, signed 16 bits** (a value of 2.34 is 234).

- **Live, at every engine speed** (the owner: "measured always, so I can
  watch it always"): each cylinder the **mean of every value received
  in the last second**, sent every second. No longer window, no delay
  beyond the second itself. A second with no value for a cylinder:
  "not known".
- *Reasoned, to be read off the drive (Q4)*: about six evaluations a
  second at 800 rpm, one scattering about 0.9 of a unit, so a one-second
  figure wanders about ±0.4 — the four stood within about 1 at `86` and
  `87`. The summaries below sort them.

**The summaries — at idle only, each cylinder by its own mean** (the
owner; this is aqyecu's proposal E3):

- *Idle* is today's 0x605 gate: pedal at rest, engine speed at or under
  1,150 rpm, standing or crawling; **and band 1 learnt** (status bit 6;
  Q5 decides whether the condition stays). **Not** bit 7, detection
  counting: the roughness means the same whether the ECU counts or not
  (the owner, 18/12 night: "only the learnt crank wheel"; unless Q5 shows the ECU stops
  evaluating it with detection off).
- **CylWeak** (live): over the last 60 s of idle, each cylinder's mean
  roughness; the cylinder with the highest is the weakest. **WeakBy**:
  its mean less the four's, 0.02 a step (0–5.08).
- **The drive's WeakCyl and WeakBy**: the same over the drive's **warm**
  idle (oil ≥ 85 °C, `HIST_WARM_OIL_C100`) — four sums and a count, no
  values kept.

**Misfires** — the ECU's own counts, page 3: each byte is the low byte
of a counter the ECU clears every 1,000 crank revolutions. A rise is
`new − old`; **a fall is a clear, and the rise is `new`** (a decision: a
cylinder misfiring 256 times between two frames 40 ms apart is not
possible; a dead cylinder's counter wrapping inside 1,000 revolutions
undercounts, and the lamp says so anyway). A lost frame loses nothing:
the counter carries it.

**Counted only while the ECU really counts — "not known" otherwise**
(the owner, 18/12 night: "0 is really 0, −1 means the ECU does not
count yet, and those seconds are not in any mean"). A second is a
**counting second** when every page 0 of it had **bit 7 clear —
detection counting (014.4); the bit set says "not counting" — and bit 6, band 1 of the crank wheel learnt**: with
the band unlearnt the ECU's idle threshold is 10 instead of 4–5 (aqyecu's
`ecu/README.md`, *Misfire detection*), so it counts in name only: a
dead cylinder reads about 7 at a warm idle, under that threshold — `85`'s
cut of injector 4 stored P1240 alone, no P0300 and no P0304. Only counting seconds enter a window, a
sum or a mean; the rest are left out, not counted as zero.

- **Live**: each cylinder's misfires **in its last 60 counting seconds
  of idle** (a sliding window, as Misfires is today); **−1 while the
  second now is not a counting one**, so a figure on the display is
  always one the ECU is counting under at that moment. 0x604's MisfIdle
  the same for the four.
- **The drive**: each cylinder's sum over the drive's counting seconds,
  pull or idle or anything between; −1 until the drive's first counting
  second, then the sum, held while the ECU does not count.
- **The drive's record**: misfires a minute of **counting** warm idle,
  all four, 0.1 a minute (`MisfAvg`'s arithmetic); −1 with under a
  minute of it.
- *Measured, and why the −1 will be seen* (aqyecu's `open.md` S3): on
  the images with the load gate (`72`–`85`) detection counted for only
  31–74 % of a warm stop — it stops counting when the idle's load
  falls under the gate (`A6` 30 at 800 rpm); the gate goes to 26 in the
  next image. And every write of the flash forgets band 1 until the
  overruns teach it again (Q5).

**Knock retard** — the ECU's four, page 2, 0.75 °CA a step, by cylinder.

- **PullRetard and PullCyl**: the largest retard of any cylinder through
  the pull running or the last one, and which cylinder; a pull as since
  3.0 (`KNOCK_PULL_THROTTLE`).
- **DrvRetard and DrvRetCyl**: the same, the largest of the drive's
  pulls — **the retard figures are read only in a pull** (the owner,
  18/12 night).
- **Knocks**: the drive's knocks — a rise of any cylinder's retard is
  one knock (one step of the ECU: 3.0 or 4.5 °CA, four or six counts),
  **counted through the whole drive**, pull or not (the owner, 18/12
  night).

**Lambda** (the owner: live, but not livelier than the fuel figures — 10
a second): the controller's word as the mean of its values in the last
100 ms (a value every 20 ms: about five); the front and the rear probe,
032.1 and 032.2 as last received. Raw ECU units; the TRI scales them
(`m59tel.SCALE`: the controller `100 × (v − 0x8000) / 0x8000` %, the
probes `0.005 × (v − 38)` V, 032 `100 × (v − 128) / 128` %).

**032 at the drive's end**: the last 032.1 and 032.2 received go into
the drive record (written at most every five minutes, so they can be
that old; 032 moves slowly).

## 4. The frames

Every frame eight bytes. **Not known** as since 3.0: on an unsigned
byte 0 on the wire and every figure one up (`WIRE_BIAS`), saturating at
254; on a signed 16-bit field **0x8000** (the row's lowest figure on the
display). 16-bit fields big endian, as 0x601's Torque. Flags byte: bits
4–0 flags, bits 7–5 the layout version (1 for every new layout).

| frame | period, slot | bytes |
|---|---|---|
| **0x600** fuel | 100 ms, slots ≡ 0 mod 4 | unchanged |
| **0x601** engine | 100 ms, ≡ 1 | unchanged |
| **0x602** trip | 1 s, slot 2 | unchanged |
| **0x603** diagnostics, JP1 only | 1 s, **slot 30** (was 3) | unchanged but **byte 2: RxLost in place of ComStat** — the passes since power-up in which the receive FIFO overflowed outside an EEPROM write, any identifier, saturating at 255. ComStat's bits repeat the two error counters' thresholds, and `UNHEALTHY` keeps what came and went; bus-off while it lasts is no longer shown. The TRI's ComStat row becomes RxLost |
| **0x604** idle | 1 s, slot 6 | b0 IdleHealth · b1 IdleSec · b2 MisfIdle, the four's misfires in the last 60 s of idle · b3 CylWeak 1–4 · b4 WeakBy, 0.02 · b5 Load, `A6`, the last second's mean · b6 free · b7 flags: IdleNow, Live, Band1 (the wheel learnt), Counting (detection on), MisfValid (a counting second: both) |
| **0x605** roughness | 1 s, slot 10 | b0–1 Rough1 · b2–3 Rough2 · b4–5 Rough3 · b6–7 Rough4: hundredths, signed, the last second's mean — **in the order 1, 2, 3, 4** |
| **0x606** misfires | 1 s, slot 14 | b0–3 Misf1–Misf4 in the last 60 s of idle · b4–7 DrvMisf1–4, the drive's sums |
| **0x607** knock | 1 s, slot 18 | b0 PullRetard (0.75 °CA) · b1 PullCyl · b2 DrvRetard · b3 DrvRetCyl · b4 Knocks · b5–6 free · b7 flags: PullNow, Live |
| **0x608** lambda | **100 ms, slots ≡ 3 mod 4** | b0–1 Lambda (signed, the controller's word less 0x8000) · b2 Front · b3 Rear · b4 Adapt1 (032.1) · b5 Adapt2 (032.2) · b6 Altitude (006.4, 128 = 1.0) · b7 flags: Live |
| **0x609** this drive | 1 s, slot 34 | b0 IdleMin, warm idle in minutes · b1 Health · b2 Misf, 0.1 a minute of warm idle · b3 Knocks, the drive's · b4 WeakBy · b5 Adapt1 · b6 Adapt2 at the drive's end · b7: bits 1–0 Stored, Live, **bits 4–2 WeakCyl** (1–4, 0 not known), bits 7–5 the layout version |
| **0x60A** previous drive | 1 s, slot 38 | 0x609's layout, from EEPROM |
| — EEPROM writes | slots 22 and 26 | unchanged |

**The schedule**: forty slots of 25 ms, one frame each, never two
together (`config.h`'s rule). Slots ≡ 0, 1, 3 mod 4 carry the three
100 ms frames; the ten slots ≡ 2 mod 4 carry the eight 1 s frames and
the two EEPROM writes — all ten used. Bus load ~38 frames a second.
No unit on the bus sends 0x608–0x60A (aqyecu's identifier list).

**The EEPROM drive record**: IdleS (2), Health, Misf, Knocks, WeakCyl,
WeakBy, 032.1, 032.2 — nine bytes under the CRC, in the slots of 16 at 768.
The first power-up on 3.0 finds no previous drive: the 2.x record does not pass the new check, as 3.0 already decided.

## 5. Program memory

Out about 7.9 KB (§1), in about 2.5–3 KB (the decoder, the second's
means, the 60 s windows, the drive's sums, the lambda frame, the new
layouts): **about 5 KB free** of 32 KB. **The fast arithmetic stays**;
plain `/` and `*` would free 1,230 bytes more (*measured*) at the cost
of a division at about 1,030 cycles against 300 and a multiplication at
850 against 140 — the 0x600 gather about 6.5 ms instead of 3 of its
25 ms slot — kept as a reserve. The 64 KB PIC18F26K80 (aqyecu's E1)
would make it moot.

## 6. Verification

- The Python oracle (`replay.py`) computes every new figure from the
  captures and `replay.py --host-build` holds the C to it, as today.
  `idledips.py` keeps its stroke and dip functions for aqyecu's tools;
  only what the firmware still computes is diffed.
- **canfuel's frozen fixtures gain one capture with 0x6B0** — the drive
  below — and synthetic frames for the corner cases (a lost frame, a
  clear of the misfire counter, no frame, the band unlearnt).
- `test_txframes.c` pins every offset against the new TRI.
- On the car: each figure beside VCDS once (202, 014, 020, 033, 036,
  032), the 0x603 lost count with JP1.

## 7. Open questions — and what the drive must give

**Settled with the owner, 18/12 night** (nothing open without a drive)

- WeakCyl in the flags byte of 0x609 and 0x60A, bits 4–2, so that b3
  carries the drive's Knocks on both — the previous drive's knocks kept
  (the owner: "splitting the bytes is fine").
- The altitude factor and `A6` stay in the frames (0x608 b6,
  0x604 b5), nobody watching them yet (the owner, 18/12 night); knocks
  through the whole drive, the retard figures only in a pull (above).

**Open until a captured drive with the frame running** (Q*n*: what it
settles, and the part of the drive it needs)

| | the question | what settles it | the part of the drive |
|---|---|---|---|
| Q1 | the frame is sent with the engine running at all — at idle, driving, at 5,500 rpm | `ecuframe.py` on the capture | all of it |
| Q2 | the scales: is VCDS's 202 the word / 256 × 1.8? 033, 036, 032, 006 as `m59tel.SCALE` says? | `ecuframe.py --vcds` | the standing check, plan Part 1 step 6 (202 033 036, then 006 032 204) |
| Q3 | how many frames are lost in the pulls, when the ECU's pass runs over 10 ms | `ecuframe.py` | **the pulls**: three to five in 3rd or 4th to ~5,500 rpm |
| Q4 | the one-second roughness: its scatter at a warm idle; what idle, a crawl, driving and the overrun look like — the display's ranges | the capture | a **warm stop of five minutes or more**, oil ≥ 85 °C; ordinary driving; overruns |
| Q5 | band 1: how soon after the flash it is learnt, the roughness before and after — whether the summaries need the bit | status bit 6 against the roughness; and whether the roughness still changes while bit 7 is clear | **the first overruns** from about 2,500 rpm in 3rd or 4th, slowing gently, early in the drive |
| Q6 | the misfire counts against 014, by cylinder; the clear every 1,000 revolutions as read | the counts' rises against 014's | the warm stop with **014** |
| Q7 | the four retards against 020 and `knockbus.py`; a knock's step in counts | `ecuframe.py --vcds`, `knockbus.py` | **the pulls with 020** |
| Q9 | what this receiver loses: nothing outside the EEPROM writes, three or four frames at each | 0x603's RxLost with JP1, photographed at the end of a drive on the MFD: 0, `UNHEALTHY` clear; the writes' frames from 0x6B0's steps at the desk | any drive on the converter, the capture not needed |
| Q8 | the lambda controller at 20 ms: is a 100 ms mean the right smoothing | the capture | any warm driving and the stop |

**So the drive is the protocol drive** (aqyecu's `plan.md`, *The
protocol after every change*) — which the new image needs anyway for the
investigation — with: the standing check of `plan.md`'s step 6 if not
already done; **VCDS 014 003 020 while driving** (020 for the pulls);
**the pulls at oil 90 °C**; **the warm stop with 014 202 032**. Only the
first five minutes of the warm stop are this specification's; the rest
of the 25 is the investigation's. Without the protocol, the least that
answers everything: the standing check, twenty minutes to oil 90 °C
with overruns and three pulls under 014 003 020, and five minutes warm
standing under 014 202 032.

**Not answerable by a drive before the build**: what the converter's own
receiver loses — 0x603's RxLost with JP1, after the build.
