# Release notes — the converter firmware

## Versions

**The firmware is numbered `MAJOR.MINOR`** (*the owner*, 2/12/2026). Each
version has a section here, newest first. **No git tags**: a cloud session
cannot push them, so the mapping lives in the table below and Claude keeps
it.

| Version | Firmware commit | mfd15 TRI commit | In the car |
|---|---|---|---|
| 10.0 | `365b0d2` | `c02a7c7` | 31/12/2026 |
| 9.1 | `d8d94ff` | `79baf6d` | 26/12/2026 |
| 9.0 | `0bb4d78` | `79baf6d` | 25/12/2026 |
| 8.0 | `19e7a5b` | `cb0fd07` | 25/12/2026 |
| 7.5 | `ebd0911` | `c230796` | never (8.0 in its place) |
| 7.4 | `73ec742` | `c230796` | 24/12/2026 |
| 7.3 | `ae29001` | `c230796` | 24/12/2026 |
| 7.2 | `ebf2e2d` | `c230796` | 24/12/2026 |
| 7.1 | `b348b99` | `c230796` | 23/12/2026 |
| 7.0 | `fd04f27` | `c230796` | 23/12/2026 |
| 6.1 | `104b864` | `139c174` | 23/12/2026 |
| 6.0 | `8bb74b2` | `139c174` | 22/12/2026 |
| 5.1 | `4bad404` | `2d7f712` | never (6.0 in its place) |
| 5.0 | `456b0db` | `2d7f712` | 21/12/2026 |
| 4.0 | `e8bf9c0` | `55d3637` | 19/12/2026 |
| 3.0 | `3be0b4a` | `763c5c0` | 19/12/2026 |
| 2.1 | `596597a` | `06bbba3` | 18/12/2026 |
| 2.0 | `25226b7` | `06bbba3` | 2/12/2026 |
| 1.2 | `32a8ff4` | `cb390a1` | 22/11/2026 |
| 1.1 | `5ace55a` | — | 4/11/2026 |
| 1.0 | `efe8573` | — | 24/9/2026 |

- **The firmware commit** is the commit whose `src/` and `mplab/Makefile` are
  the version. Later commits that touch only documents or tools leave it the
  same version. `tools/flash.py` reads this table: its `flashed:` line names
  the version whose firmware matches the tree (`version 2.0`), and says
  `+changes` when the tree differs from the newest one.
- **The mfd15 TRI commit** is the `tri/S-AQY.TRI` that goes with the
  version. It is given only from 1.2 on; the TRIs of 1.0 and 1.1 were not
  recorded.
- **MAJOR goes up when the display's TRI file must change with the firmware**
  (a frame's layout, a new field). The two are then flashed and uploaded
  together.
- **MINOR goes up for everything else**: a fix, a constant, a rule that
  leaves every frame's layout as it was.
- **The three flashes before numbering began are 1.0, 1.1 and 1.2**,
  numbered afterwards. By the rule above two of them would have been
  majors; the rule applies from 2.0 on.

**A version is cut when its code is ready to flash.** Its row goes into the
table, its section gets the number, and a new, empty *Next* section opens
above it. A change to `src/` or `mplab/Makefile` after that is a new
version; a cut version's commit never moves.

**Every change to anything that ends up in the hex adds a line under *Next*,
in the commit that makes it.** To check that nothing is missing:
`git log <the newest version's commit>.. -- src mplab/Makefile`.

**3.0 was cut three times, at the owner's word**: twice on 18/12/2026 (one
"not known" on 0x604–0x607 and no EEPROM write in a pull went into it before
it had been flashed; `1ed1c07` / `0c4e18a`, then `1790789` / `bb6454c`), and
again on 19/12/2026 with the ECU's own frame 0x6B0 in place of the
estimates from 0x280 (its specification, now *3.0* below; "it stays version
3.0", the owner, 18/12 night: neither earlier cut went into the car or the
MFD). A version that is in the car is never re-cut.

**When a version goes into the car**, its row gets the date, and its section
the hex hash from the `flashed:` line, the same line as the row in
`flashing.md`'s table.

---

## Next — not cut yet

Nothing.

---

## 10.0 — flashed 31/12/2026

Hex SHA-256 `7927452234764cf8254c17c14633c75909483b556056c205e162e0b91c021228`.

Changes since 9.1. **Major: the TRI changes, and two of the display's pages** —
so **the converter is flashed and the file and the pages uploaded together**
(mfd15's `python tools/odss.py all`). One without the other shows plausible
wrong numbers on pages 1 and 5. The flash is the usual one, `python tools/flash.py
--power-from-programmer --preserve-eeprom`, the display unplugged first; the
trip record survives it. The ECU's image stays: the knocks need release 19,
which is in it. **Not read on a bench; checked in the
car 31/12/2026** (the owner: everything in order on the display, the file and the
pages of `c02a7c7` uploaded and read back the same night); the knocks he confirms
once more on a drive. **The tyres' rule was measured once more
before the flash** (31/12/2026): all four had stood over their pressures through every
drive it was made on, and the owner let them down. On half an hour's drive since,
`test/tyre_scan.c` reads +0.05 and 0.00 % for the limit of 0.2, Tire 0: **it holds, and
10.0 is flashed as it is** (aqyecu's plan). From aqyecu's proposals
E6, E7, E12, E13, E14 and E16 (the owner, 30/12/2026).

**On the display after the flash and the upload**: page 1 has **Tire** (−1, not
learnt) and **Knocks** (0) in the place of Unhealthy and RxLost; page 5
**Knock1–Knock4** (0 with the engine on for two seconds), DrvRetard and
DrvRetCyl (PullCyl, Knocks and Load leave it; PullRetard stays on page 8). Every other page as it was. Tire turns to 0 after about 19 km over
50 km/h, no gesture needed for the first time. With JP1 on, `LED_CAN` steady.

- **Knock1 to Knock4: the knocks of the pull running or the last one, by
  cylinder, as the ECU's knock control decided them** (0x604 b1–b4, from
  0x6B6's page 11; ECU release 19 on). A stored retard put back is none. **Knocks
  is now the same count through all the drive's pulls** (0x607 b4), and no
  longer the converter's guess from the retards' rises through the whole drive:
  the knocks off the pulls, cylinder 2's at 2,000–2,700 rpm as the car pulls
  away, are no longer in it. **A Knocks photographed on 9.1 is not to be compared
  with one of 10.0.** With an earlier ECU both read "not known".
- **Tire: the one tyre softer than it was learnt**, from the four wheels' speeds
  (0x4A0), nothing fitted to the car: 0 none, 1 front left, 2 front right, 3 rear
  right, 4 rear left (0x604 b6). Some 19 km over 50 km/h to learn, then a verdict
  after two windows of 4.7 km that agree; kept over the key. **A new gesture
  learns them anew**: the ignition on, the engine stopped, the accelerator held
  to the floor and the brake pressed three times. Nothing goes on the bus.
- **Misf1 to Misf4 count standing and moving** (0x606), the last sixty seconds
  the ECU counted in; at the idle alone to 9.1. DrvMisfIdle stays the warm
  idle's.
- **Learn's hundreds know what a write of ECU release 18 and later leaves**: the
  idle's air at 0x7800 reads "not learnt" from the start, where 9.1 said learnt;
  and a word that an idle has borne out is learnt though it never moved. Its
  seconds are again 20, 10 and 60 on release 19's pages.
- **CylConfig's 500 ms age is held where the gestures look**, ten times a second,
  not once (aqyecu's audit, A020 K01.3).
- **0x603, the diagnostic frame, is sent no more**, nor 0x604's IdleSec, MisfIdle,
  CylWeak and WeakBy. JP1 lights the LEDs as before. The layout is kept in
  `config.h`; `bench_test.py` goes by the other frames and `LED_CAN`.
- **The worst pass stands closer to the receive FIFO**: the wheels are 143 frames
  a second more, so it holds 9.1 ms and no longer 10.9; the ordinary worst pass is
  8.6 (`timing.md`, *The answer: where the margin is*).

Of program memory 214 bytes are left, of RAM two thirds.

---

## 9.1 — flashed 26/12/2026

Hex SHA-256 `4de1eaa018cb640391a44d5169c67952bb13e6374d547d4bf4975e7f8230833d`.

Changes since 9.0. **Minor: no frame's layout changes, the display's file
stays** (mfd15's `79baf6d`). For the ECU's release 13 (aqyecu's
`ecu/changelog.md`); right on release 12 as well. **Flashed after release
13 is written and driven** (*the owner's* order, 26/12/2026 night; aqyecu's
`docs/engine-health/plan.md`, *Then — the converter's 9.1*). The flash is
the usual one, `python tools/flash.py --power-from-programmer
--preserve-eeprom`, the display unplugged first as for 9.0 (`flashing.md`);
the trip record survives it. **Not read on a bench; checked in the car
27/12/2026** (the owner: both gestures tried, everything in order), and
after that night's drive every page a real figure, **Learn 2222 and
CylConfig 8158** photographed — a 1 for cylinder 2, six steps under the
image's own, the digits adding to 22 (aqyecu's
`docs/engine-health/display.csv`). What the display cannot show, that "on"
was a RESTORE, is still the next capture's to say (below).

**On the display after the flash, on release 13**, the ignition on and the
engine stopped: every page a real figure; **CylConfig a number again** where
9.0 said "not known" with a cylinder five or six steps out — a 1 or a 9 for
four steps and more, the four digits adding to 20 while the trim runs — and
**Learn as it was**, 2222 with everything learnt, the trim running and the
law in force. **Then the gestures, which are tried here** (his, the same
night):
- **the parking brake**, about four seconds after the key at the soonest:
  three pulls within seven seconds, released between — Learn's last digit 1
  (the law off, and release 13's earlier injection with it); three more — 2,
  the image's own setting back, by the RESTORE;
- **the brake pedal**, two seconds after the key at the soonest: three
  presses — Learn's third digit 1 and CylConfig 5555 (the trim off); three
  more — 2 (the trim on, from the image's own four).

Learn's digit says a request was taken, not which: that "on" was a RESTORE
is read at the next capture, where the ECU says nothing is kept (aqyecu's
`tools/ecutry.py --expect tooth48+early30 --release 13`). **On release 12**
every figure and both gestures are as on 9.0.

- **CylConfig: a byte further than four steps from the image's own reads 1
  or 9** (the owner, 26/12/2026: release 13's trim reaches six steps either
  way, "the four digits stay"). To 9.0 such a byte had no digit and the
  whole number read "not known", which a trim past its fourth step would
  have been all the time. Each of 1 and 9 now stands for four steps and for
  more; **the digits add to 20 while the trim runs**, and what is missing
  from 20, or over it, is how far past its digit a cylinder stands. Only for
  a byte the ECU takes, 124 to 140: any other that far out is still "not
  known". Up to four steps every digit is what it was (`frames.md`,
  *CylConfig*).
- **The parking brake's gesture turns the law on with a RESTORE, and no
  longer names a setting** (the owner, 26/12/2026: the converter not rebuilt
  at every change of an image's default). From ECU release 13 "on" is one
  request that drops whatever setting the ECU keeps, so that the image's own
  is in force at once and at every later start — `tooth48+early30` on
  release 13, and on a later image whatever that one runs by itself. On
  release 12, which has no such request, it is `tooth48` asked for by name,
  as in 9.0. A converter to 9.0 would ask release 13 for `tooth48` alone and
  so move the idle's injection end back, for every later start. Off is a
  setting of 0 as before (`frames.md`, *0x6B8 … the parking brake*).

60 bytes of program memory; 168 are left.

---

## 9.0 — flashed 25/12/2026

Hex SHA-256 `2d0a3fae56f94747596fbb967d66a3103535d9512c62235e5279a36feecdaae7`.

Changes since 8.0. **Major: the TRI changes** — Learn's row moves to another
frame, mfd15's `79baf6d` — so **the converter is flashed and the file
uploaded together** (mfd15's `python tools/odss.py tri`; the pages stay).
One without the other reads −1 in Learn's tile and nothing else is touched.
The flash is the usual one, `python tools/flash.py --power-from-programmer
--preserve-eeprom`; the trip record survives it. The ECU's image stays as it
is; the law's digit and its switch need release 12. **Not read on a bench;
checked in the car** the same day, with mfd15's file on the display (the
owner: "all ok and works"), against the list below; the figures themselves
were not noted down.

**On the display after the flash** (page 4's Learn), the ignition on and the
engine stopped: **2222** — band 1 learnt, the idle's air at its default, the
trim running, the last tooth's law in force, as release 12 stands in the car
(`tooth48`); 2221 if the law was switched off from the laptop. Then the new
gesture, **about four seconds after the key at the soonest: the parking
brake pulled three times within seven seconds, released between — 2221; the
same again — 2222**. On a slope in gear, or a foot on the brake. The brake
pedal's gesture moves the third digit, 2222 ↔ 2212. After a write of the ECU
2122, or 1122 until band 1 is learnt, and the hundreds go to 2 as 8.0's
units did (below). Every other figure is 8.0's.

- **Learn is four digits, each 1 or 2, 1111 to 2222** (the owner,
  25/12/2026; aqyecu's proposal E15): the thousands the crank wheel's band
  1, the hundreds the idle's air, both the ECU's own learning; then ours,
  the tens the idle trim running and **the units the last tooth's law in
  force, which is new** (ECU release 12; read from 0x6B6's page 9, b6). 2222
  is all four, 2221 the law switched off, 2122 or 1122 the usual after a
  write of the ECU. What read 222 reads 2222 or 2221, what read 221 reads
  212x. **It is over a byte, so it leaves 0x604 b6 for 0x609 b5–b6**, a word
  one up; 0x604 b6 is 0 (`frames.md`, *Learn*).
- **The last tooth's law switched by the parking brake** (the owner, the
  same day: "with the converter alone"). The ignition on, the engine
  stopped, **about four seconds after the key: the parking brake pulled
  three times** within seven seconds, released between. One request on 0x6B8
  turns the law off (setting 0) or back on (setting 1, tooth48), kept by the
  ECU for every later start; Learn's last digit is the acknowledgement.
  Nothing goes to an ECU before release 12, on a state not known or while
  the laptop's order of two settings runs (`frames.md`, *0x6B8 … the parking
  brake*).
- **Why four seconds**: the cluster sends the parking brake as released for
  the first 3 s of every key-on, brake on or not (measured on 19 key-ons,
  `can-decoding.md`, *The parking brake at the key*), which would have
  counted as a pull nobody made. The converter does not look at it for the
  first 3.5 s of the bus.
- **Nothing else on the bus moves**: the other two gestures and every other
  byte are 8.0's, and the EEPROM's layout is 7.4's. 228 bytes of program
  memory left; what made the room is `optimisation.md`, section 14, and the
  worst pass, 8.1 ms, `timing.md`, *The guard rail*.

---

## 8.0 — flashed 25/12/2026

Hex SHA-256 `e7b6045bb78c519861e2e25816f4d4c79b46cb67186e3a2d29c82c27cd8c04a6`.

Changes since 7.5, which was never flashed: **8.0 carries all of 7.5** (below),
and the check on the display after the flash is both versions'. **Major: the
TRI changes** — one column of Learn's row, mfd15's `cb0fd07` — so **the
converter is flashed and the file uploaded together** (mfd15's `python
tools/odss.py tri`; the pages stay). The ECU's image stays as it is: page 2
of 0x6B6 is sent by release 10 and 11 alike. The flash is the usual one,
`python tools/flash.py --power-from-programmer --preserve-eeprom`; the trip
record survives it. **Not read on a bench; read in the car** the
same day, with mfd15's file on the display (the owner): every page in order,
Learn 222, IdleHealth down to 23 during a cold start. Learn at 221 is not
seen yet.

**On the display after the flash** (page 4's Learn): **222 with the engine
stopped and at the start of every drive** — band 1 learnt, the trim running,
and the idle's air at its default. Release 11's idle stood one step learnt
and three short at the end of aqyecu's capture `132` (24/12), the regulator
at −0.98 g/s: **if it is still short, the first warm standing stop of 80 s
with the A/C off takes Learn to 221**, and it is 222 again once the
regulator has stood within ±0.20 g/s of nought for 10 s at a warm stop — by
the captures two to four warm stops of half a minute and longer after a
write. If the idle has learnt since `132`, Learn stays at 222. **After a
write of the ECU it reads 221 within a second of the first standing idle.**
The brake's gesture moves the middle digit, 222 ↔ 212.

- **Learn is three digits, each 1 or 2** (the owner, 24/12/2026: "111-222" —
  a nought in front would not show): the hundreds the crank wheel's band 1,
  2 learnt; the tens the ECU's idle trim, 2 running; **the units the idle's
  air, 2 learnt, which is new**. 222 is all three and 111 none; what read
  11 reads 22x, 10 reads 21x, 1 reads 12x and 0 reads 11x. "Not known"
  (−1 on the display) is what it was: no 0x6B4. **The display's row changes
  with it** — its Max, 223 for 12 — so the version this goes into is a
  major (`frames.md`, *0x604*; `config.h`, `LEARN_*`).
- **The idle's air learnt** (the owner, 24/12/2026: whether the ECU's idle
  regulator has learnt, "the correction under ±0.2 at the idle"). The
  converter reads 0x6B6's page 2 for the first time: the idle regulator
  (VCDS 055.2), its learnt word (055.3) and the A/C's bit. The ECU resets
  the word at every write of it and learns it back at warm standing idles,
  0.28 g/s a stop at the most; until then the regulator carries the rest,
  about −1.3 g/s. The rule (`frames.md`, *The idle's air learnt*;
  `config.h`, `AIR_*`), at the converter's own idle — standing, the pedal at
  rest, the engine turning — with the A/C off:
  - **1 at once** where the learnt word stands at its reset value, on an
    idle's second page (under a second after the engine starts);
  - **2** after 10 s with the regulator within ±0.20 g/s of nought (370
    counts), the idle 20 s old and the coolant at 85.5 °C or over — the
    ECU's own two conditions for learning;
  - **1 again** only after 60 s of one idle with it more than 0.55 g/s
    under nought; never for a regulator over nought, which is a load;
  - **2 before any of it**, at every power-up: nothing is kept over the
    key, and 1 is said on evidence only. After a write whose first steps
    are learnt, a later drive reads 2 until a warm stop of 80 s.
- **What it gives** (aqyecu's captures `92` to `132`, the same rule by the
  clock in its `tools/idleair.py`): after a write 2 comes at the third to
  the fifth warm stop of 30 s and more; in 14,000 s of warm idle with the
  word learnt, never 1 by mistake; taken back once, rightly. With the A/C
  on nothing is read — the ECU then shows another word and holds the
  regulator at about −1 g/s for good.
- **Nothing else moves, and the EEPROM's layout is 7.4's and 7.5's**:
  nothing of the new digit is stored. 388 bytes of program memory, 254
  left (`optimisation.md`, *What the idle's air cost*); the worst pass 7.83
  ms for 7.78, 10.21 for 10.12 at the limit (`timing.md`).
- For the host: `reframed()` and `log_reframe()` give a capture with the
  older 0x6B0 a page 2 with the A/C asked for, so that no idle's air is
  read from noughts; `tel_summary()`'s hash takes the digit in every
  second, and `replay.py --host-build` compares it at the end
  (`air_learnt`).

---

## 7.5 — cut 24/12/2026, never flashed: 8.0 went in its place

Changes since 7.4. **Minor: the TRI is unchanged**, mfd15's file stays at 7.0's
commit, and the ECU's image stays as it is, release 10 or 11: the byte of 0x288
read anew is the factory's own. The flash is the usual one, `python
tools/flash.py --power-from-programmer --preserve-eeprom`; the trip record
survives it. **Not read on a bench.**

- **IdleHealth is the engine's settled idle and nothing of the car's arriving or
  leaving** (the owner, 24/12/2026: both moved the figure, and he had noticed).
  The scale and the arithmetic of the grade are as they were; which seconds are
  graded and when they are shown is new (`frames.md`, *The idle grade*;
  `config.h`, *THE SETTLED IDLE*):
  - **the figure shown is two to four seconds old**, and what has not been shown
    when the car moves is thrown away: the clutch taking hold no longer stands
    on the display through the drive and into the next stop;
  - **a fall of 80 rpm or more holds the figure for 12 s**, the clutch bitten with
    the car still standing;
  - **a stop is graded after 4 quiet seconds, not 3, and not while the speed
    hangs 40 rpm or more over the ECU's own target** (0x288 b5, read by the
    converter for the first time);
  - **after 20 s of standing it is graded whatever the engine does**: pulled up
    with a cylinder dead it read "not known" for good, now 200 after 28 s.
- **What it changes on the display.**
  - **At a stop the last clean figure stands until the stop has one of its own**:
    after 8 s at the best, **after a drive usually about 20**. On aqyecu's captures
    `94` to `132` the twelve stops of 26 s and longer had theirs after 17 to 24 s
    (7.4: 3 to 30, half of them under 13): the engine hangs 40 rpm and more over
    its target that long while the ECU has its idle's air to learn anew after a
    write. On the three stops where it had learnt it: 8, 13 and 18 s. A shorter
    stop does not move the figure; IdleNow comes on some 4 s before a new one.
  - **After an engine start the first figure needs 12 quiet seconds in one piece**,
    not 7: driving off before that leaves "not known" until the first stop that
    has them. On 84 recorded drives, taken as if the car had driven off at once,
    13 got it 2 to 28 minutes later than by 7.4, or not at all.
  - A real change of the idle shows two to four seconds later, a cylinder that dies
    at a stand 3 to 13 (the first fall of the speed may start the 12 s above).
  - On the ECU's releases 6 to 11 a warm standing engine reads 60 or over 2.7 % of
    the time where it read 3.9 %, in a stop's first minute 8 % for 17 %.
- **DrvHealth** is the mean of the same figure, a sample every 2 s of warm
  settled idle for one a second. **It is not quite the series of 7.4**: over 94
  captures 0.8 lower on average, on drives with under ten minutes of warm idle
  1.6 and up to 10. IdleSec, IdleMin and IdleNow start with the settled idle, a
  second later at a calm stop. No other figure is touched.
- **Read by an independent reviewer before the flash** (24/12/2026): the hex run
  on a model of the PIC18F25K80 gives the host build's state byte for byte over
  2.9 million calls on captures and made-up logs and 3.2 million with extreme
  states; over 125 captures nothing but IdleHealth, IdleSec, IdleMin, IdleNow and
  DrvHealth differs from 7.4; what 7.4 left in the EEPROM is read, and the
  other way round.
- 288 bytes of program memory shorter: the grade's clocks are 16 bits and the
  index is computed in one place.

---

## 7.4 — flashed 24/12/2026

Hex SHA-256 `be96a81da8efaae6a63bcd8691811d76c58419e9f71ae1f4431abc2e3a4b25f6`.

Changes since 7.3. **Minor: the TRI is unchanged**, mfd15's file stays at 7.0's
commit, and the ECU's image stays as it is, release 10 or 11. The flash is the
usual one, `python tools/flash.py --power-from-programmer --preserve-eeprom`;
the trip record survives it. **Not read on a bench.**

- **0x6B6 is received** — on 7.1 to 7.3 it never was. The list of identifiers
  grew to ten and the filters stayed nine: the tenth had no case in
  `can_set_filter()` and no enable bit in `RXFCON1`, so the hardware dropped
  the frame and nothing said so. **What it cost on the display** (the owner,
  24/12/2026, the first time an MFD hung on any of the three): EcuVolt −0.1, IAT
  −50, Adapt1 and Adapt2, the fault code, the altitude factor, the load and the
  rear probe not known; with ECU release 11 CylConfig −1 and Learn's units 0,
  though the trim runs; knocks that rise from nought not counted; the brake's
  gesture for the trim without effect. The consumption, the range, the
  torque, the roughness, the misfires, the air, the plate and the spark come on
  other frames and were right.
- An identifier without a filter now stops the build, and
  `tools/test_rxfilters.py` runs `hal_can_init()` and reads every filter back.
  The host tests hand frames to `decode_frame()` and never passed the filters.

---

## 7.3 — flashed 24/12/2026

Hex SHA-256 `cdf079dbde5a4ddd1d4c758d0f4edc2f48b655040f527e2115525152073d761d`.

Cut at the owner's word on 24/12/2026. Changes since 7.2. **Minor: the TRI is
unchanged**, mfd15's file stays at 7.0's commit. It goes with the ECU's release
11 and reads release 10 as 7.2 does; **neither waits for the other**. The flash
is the usual one, `python tools/flash.py --power-from-programmer
--preserve-eeprom`; the trip record survives it. **Not read on a bench.**

- **CylConfig counts from the image's own four, which the ECU says** (the
  owner, 24/12/2026: does 5555 always mean the same; `frames.md`,
  *CylConfig*): from ECU release 11 they come on 0x6B6's page 9, and 5555 is
  those, whatever they are; "not known" until the page came (360 ms after the
  frames begin). Releases to 10 send no such page and are counted from 128 /
  128 / 138 / 134 as before. To 7.2 release 11's own four read 8435. 196 bytes
  of program memory.
- A fault code stands 3.2 s on the display with release 11 for 2.9 with
  release 10: the ECU's fault page comes every 360 ms for 320.

---

## 7.2 — flashed 24/12/2026

Hex SHA-256 `51866610463e865cae8be000c91eef0ff04ca32b18318267f53146f3642f893b`.

Cut at the owner's word on 23/12/2026. Changes since 7.1. **Minor: the TRI is
unchanged**, mfd15's file stays at 7.0's commit, and the ECU's image stays
release 10. The flash is the usual one, `python tools/flash.py
--power-from-programmer --preserve-eeprom`; the trip record survives it. **Not
read on a bench.**

- **Air shows the whole air** (0x60B b0–b1): 7.1 halved the meter's word on
  the way to the row's scale, taking it for twice the register behind VCDS's
  003.2, and showed half of it. The two are of one size (`frames.md`, *The air's
  scale*; aqyecu's `119`, 23/12/2026, where the word makes 1.007 of the load the
  ECU used). Nothing else was made of it: consumption, range, torque and power
  were right.

---

## 7.1 — flashed 23/12/2026

Hex SHA-256 `ff2fb318631fd2167f814c57b20c984cc9dbb550ec975dc2ba6cf100e86e0cf4`.

Cut at the owner's word on 23/12/2026. Changes since 7.0. **Minor: the TRI is
unchanged** — what the display is sent is laid out as before, mfd15's file
stays at 7.0's commit. **Goes into the car with the ECU image that sends the
new frames** (aqyecu's release 10, `…-tel9`), the same day: with either one
alone 0x604 to 0x60B read "not known". The flash is the usual one, `python
tools/flash.py --power-from-programmer --preserve-eeprom`; the trip record
survives it. **Not read on a bench.**

- **The ECU's own figures come from its new frames 0x6B4, 0x6B5 and 0x6B6**
  (*the owner*, 23/12/2026: the frames designed clean, the ECU's raw values,
  nothing sent twice; `frames.md`, *The ECU's own frames*). **0x6B0 and
  0x6B1 are read no more**: with an image up to release 9 in the ECU every
  figure from 0x604 to 0x60B is "not known".
- **Air is the air mass meter's own** (0x60B b0–b1, halved by mistake: half of
  what it is, put right in 7.2), at every pass of the ECU, where 0x6B1 sent the load turned back
  into air: at a steady pedal the same figure, in a quick change and under the
  load's cap the air that really came in.
- **A fault's code comes a little slower**: the fault page every 320 ms
  instead of 80, so with two faults each stands 2.9 s and with three 3.8.
- **The pedal's gesture clears with no fault in the memory too** (*the
  owner*, 23/12/2026): three times to the floor, the ignition on, the engine
  stopped, and the frame goes out; to 7.0 only with a fault stored. With the
  memory empty the answer on the display is Adapt1 and Adapt2 going to 0.
  `frames.md`, *0x6B8*.
- A second is an idling one when every 0x6B4 of it found the pedal at rest
  (100 looks, 25 before); lambda is the mean of ten values a tenth, five
  before.
- The program is 374 bytes shorter and the worst pass 7.7 ms for 8.0 (10.1
  for 11.5 at the limit): a frame brings one cylinder and no loop is left on
  the receive path (`timing.md`).
- Comments: 0x480 is sent every 10 ms and not "with no fixed period"
  (`config.h`, `compute.h`), and the six identifiers arrive at 479 a second,
  735 with the ECU's own, not 357 (`hal_can.c`, `config.h`).

---

## 7.0 — flashed 23/12/2026

Hex SHA-256 `c95f99ade6dc88803599be8a0dafa844e701af92b09e1af6aaf9a888d291a10b`.

Cut at the owner's word on 23/12/2026. Changes since 6.1. **Major: the TRI
changes with it** — mfd15's `tri/S-AQY.TRI` and `tri/pages.json` (the commit
in *Versions*), pages 4 and 7. **The two go in together**: with only one of
them in, DrvMisf reads the knocks (the new file on 6.1). The flash is the
usual one, `python tools/flash.py --power-from-programmer
--preserve-eeprom`; the trip record survives it. **Not read on a bench.**

- **0x609 b3 is Misf, every misfire of the whole drive** (*the owner*,
  23/12/2026): the four cylinders together, idle and load, cold and warm,
  a count saturating at 254 — the display's new **DrvMisf**, on page 4 in
  MisfIdle's place (its row in IdleNow's). `frames.md`, *0x609*.
- **0x609 b2, the misfires a minute of warm idle, is MisfIdle**, on the
  display **DrvMisfIdle**: the name alone, the figure drives are compared
  by is as it was. **A DrvMisf photographed before this version is today's
  DrvMisfIdle.**
- **0x609's copies of Knocks, Adapt1 and Adapt2 are gone** (b3, b5, b6):
  0x607 and 0x608 send the same, and nothing read them here.
- The saturating sum of each cylinder's drive count reads its cell once,
  with the same result: the program memory and the worst pass both came
  out below 6.1's (`timing.md`).

---

## 6.1 — flashed 23/12/2026

Hex SHA-256 `5d5c9f6be3da8bf2a04395b2f896f52c55ae5bd5f5e83acbd78d5a477d62c8de`.

Cut at the owner's word on 22/12/2026. Changes since 6.0. **Minor: the TRI
is unchanged** — mfd15's file stays at 6.0's commit. The flash is the usual
one, `python tools/flash.py --power-from-programmer --preserve-eeprom`; the
trip record survives it. **Not read on a bench**.

- **CylConfig and Learn stay through a step of the ECU's trim** (aqyecu's
  `docs/proposals.md` E13; `frames.md`, *CylConfig*): the last number two
  statuses agreed on is shown until two agree on the next, where 6.0 sent
  "not known" (−1 on the display, Learn 11 reading 10) while the new one
  waited for its second. "Not known" is left for a status that does not
  hold, for a second that differs again and for none fresh in 500 ms —
  the last is the other way to the same −1 and stays: on aqyecu's `108`
  most of the −1s are statuses missing for over 500 ms, not steps.
  Replayed over it at every phase of 0x607's second: 12.6 "not known" in
  2,475 frames before, 10.7 after. The brake's gesture still asks for the
  last two to agree.
- **Knocks counts the ECU's steps, not every rise of a retard** (*the
  owner*, 22/12/2026; `frames.md`, *0x607*; `config.h`, the knock frame):
  a stored retard the ECU puts back on entering a region of its knock
  map — the whole value at once, or a step as the load passes the
  control's gate — was a knock on the display each time (aqyecu's `103`:
  forty-nine rises for a handful of knocks; six by the new rule). A
  rise counts when it is a step or less (six counts), and from nought
  four counts or more with the load `A6` at 50 and over for 0.32 s
  before it. PullRetard, DrvRetard and their cylinders are as they
  were. 0.05 ms into the worst ordinary pass, which stands at its
  ceiling, 8.00 ms (`timing.md`).

---

## 6.0 — flashed 22/12/2026

Hex SHA-256 `ed9f50da7b12758e372913a915b11a1bdb8744d229662c3406bd590d4501d1a3`.

Cut at the owner's word on 21/12/2026, the evening of aqyecu's `…-tel8`
(release 4), whose ECU trims the idle's four bytes itself. Changes since
5.1, which goes into the car never: **6.0 is the flash after 5.0**
and carries 5.1's 0x605 with it (*5.1*, below). **Major: the TRI changes
with it** — mfd15's `tri/S-AQY.TRI` (the commit in *Versions*):
CylConfig's Max over 9999, and **Learn in Band1's row 40** (0x604 b6),
page 4's sixth tile. **The two go in together.** The flash is the usual
one, `python tools/flash.py --power-from-programmer --preserve-eeprom`;
the trip record survived it. **Not read on a bench; read in the car** the
same day, with mfd15's file on the display (the owner): CylConfig 5555,
Learn 11, and the brake's gesture took Learn to 10 and, made again, back
to 11.

- **CylConfig's digits are each cylinder's step from set B** (the owner,
  21/12/2026, aqyecu's `docs/proposals.md` E11; `frames.md`,
  *CylConfig*): 5 is B's byte, 1 to 9 four steps either side, odd bytes
  included — the `-tel8` trim steps by one byte within four of the
  image's own, so every four it reaches has a number. **B reads 5555**
  (5.0 showed it as 1164). The owner's 124–140 in steps of two would have
  left a trim's odd bytes "not known"; steps from B is the decision.
- **Learn, 0x604 b6** (the owner, 21/12/2026: one figure for both, read
  as two digits): the tens band 1 learnt, the units **the trim running**
  (the ECU's own four on a release from 4) — 0, 1, 10, 11; the byte was
  free.
- **The brake's gesture switches the trim** (the owner, 21/12/2026,
  aqyecu's `docs/proposals.md` E10; `frames.md`, *0x6B8 … the ECU's trim
  switched by the brake*): the ignition on, the engine stopped, the brake
  three times within seven seconds — **a FIX while the ECU trims** (set B
  saved, the trim off), **a RESTORE while it is saved off** (the trim on
  again), one request on 0x6B8 in a 0x60B's place, the number after
  0x6B2's, its CRC-8. Nothing on TEMP or FALLBACK, nothing on a release
  before 4. The brake bit pressed with the engine stopped was not
  measured when 6.0 was cut; it is since aqyecu's `114` (22/12/2026: three
  presses, each seen). The two gestures
  share one step (`gesture_step()`) and the CRC one function
  (`decode_crc8()`). 558 bytes for the three.

---

## 5.1 — cut 21/12/2026, never flashed: 6.0 went in its place

Cut at the owner's word on 21/12/2026; **never to be flashed** (the owner, the same evening: the car goes from 5.0 to 6.0, which carries this change). Changes since 5.0. **Minor: the
TRI is unchanged** — 0x605's layout is as it was; only what the figure
averages over changed, so mfd15's file stays at 5.0's commit. The flash is
the usual one, `python tools/flash.py --power-from-programmer
--preserve-eeprom`; the trip record survives it. **Not flashed, not read on
a bench**.

- **0x605's Rough1–Rough4 are the mean of the last five seconds**
  (`TEL_SHOW_S`), not of the last second (the owner, 21/12/2026: the
  second's figure jumped too much to read). Measured on aqyecu's 94, 98,
  99, 100 and 101 before the change: the shown value moved 0.33 a second
  with one second's mean and 0.07 with five, and a cylinder raised by 1.0
  for three seconds still stood clear of its scatter in 90 % of trials
  (98 % with one second, 51 % with eight); `config.h`, *ROUGHNESS*.
  0x604's CylWeak and WeakBy and 0x609's WeakCyl take each second's own
  mean as before. `idledips.TelTrack.rshow` is the twin.

---

## 5.0 — flashed 21/12/2026

Hex SHA-256 `4e12c16778e733ea2423475ad96693b2465f403aff93c449ade0094ce5c82fd4`.

Cut at the owner's word on 20/12/2026, the night the ECU image `…-tel6`
was first written (it sent no 0x6B2 before the start, and was being put
right at the desk). Changes since 4.0. **Major: the TRI changes with it**
— mfd15's `tri/S-AQY.TRI` (the commit in *Versions*): `CylConfig` in the
row of `Uptime`, 32; the pages in mfd15's `docs/pages.md`, *With converter
firmware 5.0* — CylConfig on page 3, in CylWeak's place. **The two go in
together.** **CylConfig needs an ECU image whose recipe ends in `-tel6`**
and that sends 0x6B2: on any other it reads "not known" (−1), and
everything else is as in 4.0. The flash is the usual one, `python
tools/flash.py --power-from-programmer --preserve-eeprom`; the trip
record survives it. Written on a branch (the owner, 20/12/2026) and on
`main` the same night; **not flashed, not read on a bench**.

- **CylConfig: which four idle bytes the ECU says it uses, 0x607 b5–b6**
  (20/12/2026; `frames.md`, *CylConfig*; the contract is aqyecu's
  `docs/audit/engine-health/AQY-tel6-CylConfig.md`, section 3). The
  converter accepts the ECU's status **0x6B2**, a ninth identifier and
  hardware filter, and puts its four factor bytes on the display as one
  number, a digit a cylinder: 128 is 1 … 140 is 7, the image's own 2154.
  Known only after two statuses in a row that hold (eight bytes, the
  CRC-8, format 6, a release) and agree; "not known" at once on anything
  else and 500 ms after the last, by the age measured on reception and
  before 0x607 leaves. A word one up, 0 "not known"; the two bytes were
  free and 0, and nothing else of 0x607 moves. No new frame, no new slot,
  nothing kept in the EEPROM, nothing sent to the ECU. 674 bytes.
- **A remote frame, or one whose length code is above 8, is dropped at the
  receive boundary** (`hal_can_receive()`, DS39977C Register 27-19), with
  the extended frame that already was. Until now a code above 8 was
  clamped to 8 and a remote frame handed on as data. Neither occurs on
  this bus; the status's contract asks for it.
- **0x603's Uptime has no row on the display** from this version (its row
  is CylConfig's). The field is still sent with JP1, for a capture.
- **1,418 bytes of program memory back, no figure moved** (20/12/2026;
  `optimisation.md`, section 13): the road speed's product written out in
  `decode.c` (`mul_u32_u16()` was linked twice for it), one `send()` for
  the eleven slots of `main.c`, and the torque rule and the idle grade on
  file-static working copies of their state. Every output bit for bit
  (the C suite, `replay.py --host-build`); the received frame's bound
  1.84 → 1.82 ms. 372 bytes were free before, 1,790 after.

---

## 4.0 — flashed 19/12/2026

Hex SHA-256 `be5faaee999076b69b4edf9afd44c7543cd1dc119639fb6f16981864112f9f7c`.

Cut at the owner's word on 19/12/2026, the evening the ECU image `…-tel3`
went into the car (aqyecu's `92`–`94`), and re-cut the same evening
with the fault code in the count's place, then at his word with the
clearing gesture (first pushed as 4.1), before anything was flashed.
Changes since 3.0. **Major: the TRI
changes with it** — mfd15's `tri/S-AQY.TRI` (the commit in *Versions*), seven rows in the
places of seven (Air, Plate, Spark, IAT, Fault, EcuVolt on 0x60B; the
display's own GearCalc) and Lambda and Front at one decimal; the pages in
mfd15's `docs/pages.md`, *With converter firmware 4.0*. **The two go in
together**, and **the ECU must run an image that sends 0x6B1 too**
(`…-tel3`): on `…-tel2`, 0x60B and Load read "not known", the rest as in
3.0. The flash is the usual one, `python tools/flash.py
--power-from-programmer --preserve-eeprom`; the trip record survives it.

### The ECU's second frame, 0x6B1, onto the display as 0x60B (19/12/2026)

The owner wants the MAF's air mass on the display, with the throttle plate,
the spark, the intake air, the fault memory and the ECU's own supply voltage
of the ECU's second frame (aqyecu's `…-tel3`). The display cannot read 0x6B1
itself — it is paged by b0 — so the converter takes six cells by page and sends them as **0x60B**
(`frames.md`, *0x60B*):

- **0x6B1 accepted in hardware**, an eighth filter (DS39977C Register 27-45,
  `RXFCON0 = 0xFF`); `decode_frame()` keeps the six cells already as the
  wire wants them — the air one up as a word, the plate and the
  supply one up, the intake air `>> 1` and one up, **the spark inverted** — and
  `txframes_air()` sends them, all "not known" while 0x6B0 is not live.
  No mean: the last received, ten a second.
- **The transmit slot is 20 ms, fifty a second, from this version** (25 ms,
  forty, before): every slot of the old schedule was taken, and the owner
  chose a narrower slot (19/12/2026) over sending 0x601 and 0x60B by turns
  at five a second each. 0x600, 0x601, 0x608 and 0x60B each go ten times a
  second in a fifth of the slots (`TX_SUBS`); the once-a-second frames
  keep their order in the fifth that is left, 0x604 at 140 ms instead of
  150. Still one frame a slot, never two.
- **0x60A, the previous drive, is sent no more, and its EEPROM record is
  gone** (`hist_load()`, `hist_save()`, the old slot 26's write): the display had no
  row for it after the 63-row cut, and the frame and the record together
  are what paid for this in program memory — the build had 126 bytes free,
  and 0x6B1 and 0x60B alone cost about 640 before they were made smaller.
  0x609, this drive, is unchanged; its flags' bit 0 (Stored) is now always
  0. The EEPROM holds the trip ring alone; the old record's sixteen bytes
  at 768 are left as they are and never read.

### The fault code on the display, 0x60B b5–b6 (19/12/2026)

The owner wants to see which fault the ECU has filed without connecting
VCDS: the record count told only that there was one. **0x60B's b5–b6 carry
a record's P-code as a number without its P** (P0300 is 300, P1240 1240; 0
the memory empty; "not known" 0 on the wire), each record's in turn for
3.0 s (`FAULT_HOLD_PAGES`) when there are several (`frames.md`, *0x60B*).
The count is gone with it, and so is the frame's flags byte: b7 is the
supply now, and every byte of 0x60B is 0 while not known. The code is
taken in `decode_frame()` and made a number in `txframes_air()`, off the
receive path: there the worst ordinary pass came to 8.12 ms over its
8.0 ms ceiling, here 7.90 (`timing.md`). The TRI's Faults row became
Fault, a word at b5, its warning and pop-up as before; EcuVolt moved to b7.

### The fault memory cleared by the pedal, 0x6B8 (19/12/2026)

The owner wants a fault cleared without connecting VCDS. **With the ignition
on, the engine stopped and a fault in the memory, the accelerator to the
floor three times within seven seconds** sends one frame, "CLRFAULT" on
**0x6B8**, on which the ECU image `…-tel3` runs its own clearing — the lambda
adaptations, the readiness and the misfire counters with the faults
(`frames.md`, *0x6B8*). `compute_clear_step()` reads the pedal once a tenth
in 0x60B's slot and the frame goes out in the place of one 0x60B: still one
frame a slot, the schedule unchanged.

- **The thresholds are measured**: 221 at the floor, 35 at rest, the engine
  stopped, 4.3 s for three presses without hurry (aqyecu, 19/12/2026).
- **With the memory empty nothing is sent** (a decision): the gesture would
  only reset 032.
- About 480 bytes of program memory.

### The ECU's load in VCDS's per cent, 0x604 b5 (19/12/2026)

The owner, at the car on the first drive with `…-tel3`: `Load` (0x604 b5)
is the ECU's raw `A6`, 29–30 at a warm idle, where VCDS shows the same load
as 20 %, the figure he knows. **Built for 4.0 in b5, in A6's place** (the
owner: the display's row stays where it is, A6 stays in the captures):

- **The rule**: 100 × `A6` / D, D = floor(cap / 100), never above 100 (the
  ECU's own field is 256 × `A6` / D, 255 from `A6` = D up: aqyecu's
  `tools/loadaxis.py`). **The cap** (`0xCA92`) is a word, low byte first, in
  b1–b2 of 0x6B1's **page 1**, the page the intake air and the supply are
  already taken from. It moves with the air's density, so no constant stands
  in for it.
- **To check the build against**: that drive's warm stop, cap 14,894 and
  `A6` 29 → 20 %, beside VCDS 037.2 at 19.9–21.4 %. The minute table has the
  same rule (`ecu_load()` in aqyecu's `tools/minutetable.py`).
- **Not known** while the cap is 0 (the engine stopped) or has not come:
  an image that sends 0x6B0 alone has no per cent.
- **As built** (`config.h`, `LOAD_PCT_MAX`; `compute_tel_second()`): over
  the second, 100 × the sum of `A6` / (D × the frames), rounded; the cap
  `decode_state_t.tel2_cap`, the last of page 1. `idledips.py`'s twin
  holds it to the bit (`replay.py --host-build`, aqyecu's `92`–`94` too).
  On `94` the warm idle reads 19–21 %, 20 the most often, beside VCDS's
  20 %; the drive's highest 84 %. 214 bytes. mfd15's row needs no change:
  one up, offset −1, Max 100 already.

---

## 3.0 — flashed 19/12/2026

Hex SHA-256 `ee2110cd26fe11f20aff00a2ff5b0f3c37b5bcadbd30f6b951c99a13794a476b`.
Cut 18/12/2026, re-cut the same day and on 19/12/2026.

Changes since 2.1. **Major: the TRI changes with it, laid out anew** (81
rows in a logical order: the car, the display, then 0x600 to 0x60A in
order; the owner redraws the pages; mfd15's `tri/S-AQY.TRI`). **The two go
in together**, and **the ECU must run an image that sends 0x6B0 with the
engine running** (`…-tel2`, in the car since 19/12/2026): on any other,
everything 0x6B0 feeds reads "not known". The flash is the usual one,
`python tools/flash.py --power-from-programmer --preserve-eeprom`; the trip
record survives it, the previous drive does not (below).

### The ECU's own frame, 0x6B0, in place of the estimates from 0x280 (19/12/2026)

The owner's specification (`docs/firmware/spec-3.0.md` of 18/12/2026,
deleted with this cut; `git log -- docs/firmware/spec-3.0.md` finds it): where the engine ECU sends a
figure the converter estimated, read the ECU's. `frames.md`, *The ECU's own
frame, 0x6B0*, and the sections of every frame below it.

- **A seventh receive filter, 0x6B0**, about a hundred frames a second
  more. Its counter counts the frames this receiver never saw.
- **0x604, the idle**: IdleHealth and IdleSec as before; **MisfIdle** (the
  ECU's misfires, the last 60 idling seconds), **CylWeak** and **WeakBy**
  (the roughest cylinder over them, by the ECU's roughness), **Load**
  (`A6`), and the flags Band1, Counting, MisfValid.
- **0x605**: **Rough1–Rough4**, each cylinder's roughness evaluation (VCDS
  202), the last second's mean, signed hundredths, in the order 1–4.
- **0x606**: **Misf1–Misf4** (the last 60 idling seconds) and
  **DrvMisf1–DrvMisf4** (the drive), by cylinder.
- **0x607**: **PullRetard, PullCyl, DrvRetard, DrvRetCyl** — the knock
  control's largest retard in a pull, by cylinder, 0.75 °CA a step — and
  **Knocks**, every rise of a cylinder's retard through the drive.
- **0x608, new, ten a second**: the lambda controller (the mean of its
  last 100 ms), both probes, 032.1, 032.2, the altitude factor.
- **0x609 and 0x60A, new IDs** for this drive and the previous one: IdleMin,
  Health, Misf (the ECU's misfires a minute of warm idle), Knocks, WeakBy,
  032.1 and 032.2 at the drive's end, WeakCyl in the flags byte.
- **0x603 byte 2 is RxLost** in place of COMSTAT: the passes in which the
  receive FIFO overflowed outside an EEPROM write. Layout version 2.
- **What left**: the stroke share and its whole tracker, the camshaft's
  mark, the start (StartCrank, StartDip, StartClt, StartSeen), the dips as
  misfires (Misfires, MisfAvg, the drive's Misf from dips), the retard
  from 0x280's b4 − b1, CylBlocks, CylNamed.
- **The schedule**: 0x603 moves to slot 30; 0x608 takes the slots ≡ 3 mod
  4; 0x609 slot 34, 0x60A slot 38. All forty slots are used.
- **The drive record in the EEPROM is twelve bytes**, and the record of
  2.x is not read: **after this flash the previous-drive rows read "not
  known" until the first drive on 3.0 has written its record**.
- **Program memory stays all but full** (`README.md`'s block): the code
  out was about as large as the code in. **The worst pass outside an
  EEPROM write is 7.4 ms ordinary and 10.7 ms at the limit** by
  `tools/cycles.py`, against 7.7 and 11.7 for 3.0 as first cut; **the
  specification asked for under 6 ms at the limit, and this build is not
  there** (`timing.md`, *The answer*). A frame lost to it is counted
  (RxLost; 0x6B0's own counter).
- Verified on aqyecu's `91`, copied into the frozen set: 13 knocks, the
  drive's largest retard 4.5 °CA on cylinder 2, as VCDS 020 had it.

### No EEPROM write while the pedal is on the floor (18/12/2026)

The owner's request. Either record blocks the loop for 40–48 ms and the
receive FIFO loses frames behind it; a page of 0x6B0 lost inside a pull
could lose a knock. Both writes wait for the pedal to lift, a few seconds
at most; `main.c`, `PULL_RUNNING`.

### One "not known" on 0x604 to 0x60A (18/12/2026)

The owner's request: the display had 255 for "not known" on most rows —
too many to keep in the head. **Every unsigned figure byte of 0x604 to
0x60A is sent one up, and 0 is "not known"**; the TRI takes the unit off
again. On the display a figure under the row's range is "not known"; the
signed words read 0x8000, their lowest figure. `frames.md`, *Not known on
0x604 to 0x60A*; `config.h`, `WIRE_BIAS`.

---

## 2.1 — flashed 18/12/2026

The hex hash is in `flashing.md`.

Changes since 2.0. **Minor: the TRI is unchanged**; every byte of 0x605 to
0x607 is where it was, and means what it meant but for how a cylinder is
named.

### IdleHealth from about 5 s of idle, not 30 (18/12/2026)

The owner's request: the first stop of a start showed IdleHealth only after
half a minute. `config.h`, *IDLE_FIRST_STEPS*, explains it.

- **The grade starts as a plain mean**: its first 128 steps are summed,
  the next to 256 go through the filter of half the length, then its own
  filter as before. It reads the idle's level from its first known step,
  where the filter from zero read healthy and was withheld 30 s.
- **IdleHealth and 0x606's DrvHealth samples are known from 128 steps**,
  about 4.8 s of warm idle. Measured over 128 warm stops of aqyecu's
  corpus: the first figure is a median 9 points off the stop's minute (30 s
  ago 5), the same as before from about 40 s.
- `IDLE_CONVERGE_S` is gone; `replay.py --host-build` gains `idle_steps`.

### The cylinders named by the camshaft's mark, at every idling stroke (18/12/2026)

The owner's request: name the cylinders from the bus alone, now that the
fuel-factor images made "the strongest slot is cylinder 2" untrue, and
show them in a queue, not only at a stop. `frames.md`, *0x605*, explains it.

- **Cyl1–Cyl4 are real names.** The ECU sends the two 0x280 frames after
  cylinder 4's change of engine speed late (`can-decoding.md`, *The
  camshaft's mark*); the converter finds that slot and names the four from
  it. `CylNamed` now says the mark holds a name **now**; without one no
  figure is made, so a figure is never sent under a guessed name.
- **A figure at every idling stroke, the car standing or crawling**: the
  pedal at rest and engine speed at or under 1150 rpm, at any road speed.
  The first comes about 2.5 s into an idle and then one about every 2.5 s,
  a running mean that settles over about 20 s. Before, one block per 19 s
  of a settled standing idle.
- **CylBlocks counts figures**, so it climbs about eight times as fast and
  saturates at 254 within a drive.
- **0x606's Weak and WeakCyl** are taken over every warm figure, the
  crawling ones included.
- **IdleHealth and Misfires are unchanged**: a standing idle only.

---

## 2.0 — flashed 2/12/2026

The hex hash is in `flashing.md`.

Changes since 1.2. **Major: needs mfd15's `S-AQY.TRI` of `06bbba3` uploaded
at the same time.** The old TRI
reads the new 0x601 as nonsense, and the new TRI reads the old 0x601 as
nonsense.

### Torque and Power as a driver reads them (2/12/2026, `25226b7`)

These are the owner's requests, tuned in simulation (`tools/torquesim.py`)
before the firmware changed. `frames.md`, *The rule of 2/12/2026*, explains
the rule.

- **No hard zero while driving.** Lifting off the pedal no longer drops
  Torque and Power to zero:
  - with the pedal at rest, only **engine braking** shows, **below zero**;
  - near idle this fades out, so the idle governor's lift never shows as a
    positive figure;
  - the pedal counts as at rest only after `PEDAL_REST_MS`.
- **A standing car, or the engine cranking, is still a hard zero**, at once,
  whatever the pedal does.
- **Whole Nm and kW, at most four changes a second.** The values are
  filtered (`TORQUE_TAU_UP_MS` rising, `TORQUE_TAU_DOWN_MS` falling) and
  published every `TORQUE_PUBLISH_MS`, with a hysteresis. Before, they were
  tenths, ten times a second.
- **A new sensor, `Pedal`**, 0–100 % of the accelerator's travel. It
  crosses its first 6 % slowly, so the display shows no 0 ↔ 6 jump, and
  follows fast above that.
- **0x601's new layout**:

  | Byte | Value |
  |---|---|
  | 0 | Power, kW + 64 |
  | 1 | Pedal, % |
  | 2–3 | Torque, Nm, signed |
  | 4–7 | Flow and VddConv, unchanged |

  In the TRI file, Torque and Power keep their positions, and Pedal is
  appended as row 60.
- **Engineering changes that come with it:**
  - the drag line's `>> 16` no longer compiles to a sixteen-step loop;
  - the worst-case receive time rose (`timing.md`, *The guard rail*);
  - program memory went from 85.5 % to 93.9 %.

### The previous drive's summary is kept (2/12/2026, `6ac7cff`)

- **The drive record (0x606/0x607) is written only after at least
  `HIST_MIN_IDLE_S` of warm idle with a converged grade.**
- Before, a short drive (on 30/11, the drive home) overwrote the previous
  drive's record with "not known". 0x607 then showed 255 / 0.0 even though a
  good drive had preceded it.

---

## 1.2 — flashed 22/11/2026

The hex hash is in `flashing.md`.

- **0x605**: each cylinder's share of a standing idle.
- **0x606/0x607**: this drive's and the previous drive's warm idles, kept in
  the EEPROM.
- Board 2's `VDD_NUMERATOR_C`.

## 1.1 — flashed 4/11/2026

- **0x604 layout 2**: `Misfires` and `MisfAvg` in place of `IdleRough` and
  `StartHealth`.

## 1.0 — flashed 24/9/2026

`efe8573` changed no firmware; its firmware is its parent's.

- The first flash with `REFUEL_RISE_L` = 4 and 0x604, the engine-health
  frame.
- Earlier flashes were not recorded.
