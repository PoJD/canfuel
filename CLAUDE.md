# canfuel — converter firmware

A fuel consumption converter for VW PQ34 cars with the AQY engine (2.0 l /
85 kW), developed and verified on a 2.0 AQY. It reads the powertrain CAN bus
(500 kbps), computes consumption, range, torque and power, and sends them back
onto the bus in frames 0x600–0x609 and 0x60B. A CANchecked MFD15 Gen2 display renders
them from its own TRI file (repo `mfd15`). MCU: PIC18F25K80, 16 MHz, XC8. The
board lives in the `kicad` repo.

This file holds **the rules and where things are**. The reasoning behind each
hardware decision lives next to the code it produced (`src/hal_can.c`,
`src/hal_sys.c`, `src/pic_config.h`, `src/config.h`) and in `docs/firmware/`;
when this file and those disagree on a detail, read the code and fix this file.

*Condensed 28/10/2026 at the maintainer's request; the full previous version
is `git show bfbdd8d:CLAUDE.md`.*

**The car's own engine is not here** (*the maintainer*, 17/12/2026): the
idle investigation, the engine ECU's image tools, the tools that record and
read a drive, the corpus of captures and VCDS logs, the raw-captures release
and the independent audit are in [`aqyecu`](https://github.com/PoJD/aqyecu),
with every rule about them. **This repository is the firmware alone**;
engine-health work is done in a session on aqyecu, never here. A path of
aqyecu's is a link into it in a document and "aqyecu's …" in a comment;
keep new ones so. The rules as they stood before the split: `git show
9eff23b:CLAUDE.md`.

---

## Language and address

**Everything in this repository is written in English** — code, identifiers,
comments, CLI help, documentation, commit messages, file names. Nothing
written to disk is ever in Czech.

**Every message to the maintainer is in Czech** — the final answer and
every short line between tool calls ("teď stahuju video…") alike, in every
session, from the first message on, whatever language the files, tools or
this file are in (*the maintainer*, 3/12/2026, after interim lines and once
a whole answer had slipped into English).

**The maintainer is a man and is addressed informally**: in Czech *tykání*
and masculine forms throughout (*udělal jsi*, *naměřil jsi*).

**Cylinders are named and listed 1, 2, 3, 4** (*the maintainer*,
22/12/2026) — in every message to him, every analysis, table and figure
and in what a tool prints. **The firing order, 1-3-4-2, does not change and
is written only where it is the subject** — a frame's bytes on the bus,
the firmware's own arithmetic — and then it is said. A bare row of four in text from before that day may stand in
the firing order: it is put in the natural order whenever it is quoted.

---

## Sourcing hardware facts — manufacturer datasheets only

**Every register name, configuration bit, timing, endurance figure and
electrical limit comes from the manufacturer's datasheet for the exact part,
and from nothing else** — not forums, not application notes from memory, not
code from a previous project, not anybody's recollection, the model's
included.

- **Quote the source** next to every hardware constant: `DS39977C §2.7`,
  `DS39977C Table 31-1 D122`.
- The datasheets are in `docs/firmware/datasheets/`: `pic18f25k80-datasheet.pdf`
  (DS39977C) and `mcp2562-datasheet.pdf` (DS20005167C).
  `pdftotext -layout <pdf> -` makes them greppable.
- **Register tables outrank prose** (the CANMX case below). **Absolute
  Maximum Ratings outrank DC characteristics**, and both outrank what a part
  is seen to tolerate. **Typical is not guaranteed**: a *typ* with no min/max
  cannot be designed against — say so and what it costs.
- **Where the datasheet is deliberately not followed**, say so and why, next
  to the citation.
- **Where the datasheet does not settle it, decide and write the decision
  down as a decision** — what was chosen, over what, why. Never a plausible
  number dressed as a fact, and **do not queue questions for the
  maintainer**. If it genuinely needs information nobody has yet, say so in
  one line and carry on.

Facts about the *car* (signal table, frame periods, the bus already
terminated) are settled by measurement and marked as measured in
`docs/firmware/can-decoding.md`; the rule above is about parts.

**Working code from the sibling repos is evidence, not a source.**
`github.com/PoJD/can` (`CanSwitch.X`, `CanRelay.X`) and `github.com/PoJD/piclib`
run the same PIC18F25K80 at the same 16 MHz and are the right place to start a
register question — but they were bench-tested at **50 kbps**, ten times
slower, so their bit timing proves nothing at ours, and they carry deviations
that must not propagate: `CanSwitch.X/config.h` sets `CANMX = PORTC` (wrong
here), `can_initRcPortsForCan()` uses the same wrong pins, `piclib/can.c` never
writes `CIOCON.CLKSEL`. ⚠ **Check the caller before concluding a sibling got
something wrong** (`piclib/dao.c`'s GIE bracket is in `dao_saveDataItem()`).
Read them, check against the PDF, cite the PDF. Neither is a submodule;
**`piclib` was evaluated and not used** (Mode 0 only, a house-protocol API,
wrong pins, globals defined in a header).

---

## What this is, and where everything lives

**A complete firmware that builds clean**: `make -C mplab` →
`mplab/build/canfuel.hex` under XC8 v4.00, no warnings. Byte counts are not
quoted here; `README.md` carries a generated block.

```
src/
  config.h        every constant and switch           PURE
  decode.c/.h     frame parsing                       PURE
  compute.c/.h    maths                               PURE
  txframes.c/.h   frame assembly                      PURE
  persist.c/.h    EEPROM circular buffer              PURE
  divconst.h      division by a constant              PURE  (optimisation.md)
  fastmul.h       wide multiplication                 PURE  (optimisation.md)
  hal_can.c/.h    ECAN + MCP2562
  hal_sys.c/.h    Timer2 ms clock, band-gap A/D, LEDs, DBG_EN, EEPROM
  pic_config.h    the #pragma config bits, each cited
  main.c          the cooperative scheduler and nothing else
test/             tt.h, logread.h, replay_core.h, sched.h (header-only on
                  purpose), test_*.c (globbed), replay_host.c, xc8stub/xc.h
mplab/            Makefile (the authoritative device build, what CI runs),
                  canfuel.X (IDE), README.md (toolchain traps, JP2)
tools/            Python, standard library (`usbtin_capture.py` needs
                  `pyserial`); **aqyecu imports `canlog.py`, `idledips.py`,
                  `replay.py`, `torquesim.py`, `usbtin_capture.py`,
                  `coastscan.py`, `fixturesummary.py` and `fixturecache.py`
                  from here** (below)
test/fixtures/    the frozen set of recordings the tests and docs name;
                  README.md documents every one. The corpus is aqyecu's
docs/firmware/    everything the converter needs
```

**The two `config` headers must not be confused**: `src/config.h` is the pure
core's and never sees `<xc.h>`; `src/pic_config.h` is the `#pragma config`
block, included only by `main.c`, `hal_can.c`, `hal_sys.c`. Constants belong in
`config.h`, not in code.

**`docs/firmware/` is the documentation**; it may point at aqyecu's
`docs/engine-health/` for context, never for a fact it needs.

- **`docs/firmware/`** — `install.md` (**the procedure**; it deliberately
  carries no progress — where the build is, is asked, not read),
  `can-decoding.md`, `frames.md` (all eight frames and the torque/driving-gate
  reasoning), `refuel-reset.md`, `timing.md`, `optimisation.md`,
  `flashing.md`, `changelog.md` (release notes, versions `MAJOR.MINOR` — MAJOR when the
  TRI must change with it — mapped to commits in its own table, **no git
  tags**; *Next*, which every change to the hex extends in the same commit),
  `fuel-check.md`, `refuted.md`, `open.md`, `datasheets/`.
- **What could be built next is not kept here** (*the maintainer*,
  18/12/2026): `ideas.md` was merged into aqyecu's
  [`docs/proposals.md`](https://github.com/PoJD/aqyecu/blob/main/docs/proposals.md),
  the one list for the car, the ECU, the tools, this firmware and the
  board. **A new idea for the converter goes there, never into a file
  here**; what was built is in `changelog.md` and `frames.md`, what was
  settled against in `refuted.md`. The file as it stood: `git show
  696e748:docs/firmware/ideas.md`.

A one-shot procedure that has been followed is deleted; `git log` keeps it.

---

## Non-negotiable rule: a pure C core

`decode.c`, `compute.c`, `txframes.c` and `persist.c` **never include
`<xc.h>`**; `make -C test check-pure` enforces it. They take bytes and a
millisecond time and return numbers; `persist.c` reaches the EEPROM through
`persist_backend_t`. The whole core compiles with gcc and is tested against
real logs with no hardware. Hardware belongs only in `hal_can.c` and
`hal_sys.c`.

**No floating point anywhere in the core.** Every quantity is a scaled
integer named by its scale: `_UL` µl, `_MM` mm, `_MMH` 0.001 km/h, `_CNM`
0.01 Nm, `_D` tenths, `_C` hundredths. One µl per metre is exactly
0.1 l/100 km; v [0.001 km/h] × t [ms] ÷ 3600 = s [mm].

### The core's API — what `main.c` calls

```c
decode_state_t st; compute_t cp; persist_t ps; tx_values_t tx;

/* start-up */
decode_init(&st); compute_init(&cp);
persist_record_t rec;
if (persist_load(&ps, &hal_eeprom_backend, &rec))
    compute_restore(&cp, rec.total_ul, rec.total_mm,
                    rec.tank_stable_l, rec.tank_stable_valid);
/* a virgin EEPROM returns false: correct, not an error */

/* every received frame */
decode_frame(&st, id, data, dlc);
if (id == CAN_ID_FUEL)        compute_on_fuel(&cp, &st, now_ms);
else if (id == CAN_ID_ENGINE) compute_on_engine(&cp, &st, now_ms);
else if (id >= CAN_ID_TEL_FAST) compute_on_tel(&cp, &st, id, now_ms); /* 0x6B4-0x6B6 */
else if (id == CAN_ID_CYL)    decode_cyl_seen(&st, now_ms);       /* 0x6B2 (5.0) */
/* 0x60B's six cells of 0x6B4 and 0x6B6: decode_frame() keeps them */

/* every pass: distance, tank, refuelling */
compute_tick(&cp, &st, now_ms);

/* every 100 ms */
txframes_gather(&tx, &cp, &st, hal_sys_vdd_c(), now_ms);
txframes_fuel(&tx, buf);   hal_can_send(CAN_ID_TX_FUEL,   buf, TXFRAME_DLC);
/* each 20 ms slot of the tenth its own (TX_SUBS): 0x601, then 0x608, 0x60B (4.0) */
txframes_engine(&tx, buf); hal_can_send(CAN_ID_TX_ENGINE, buf, TXFRAME_DLC);
txframes_air(&cp, &st, now_ms, buf); hal_can_send(CAN_ID_TX_AIR, buf, TXFRAME_DLC);

/* every second */
txframes_gather_trip(&tx, &cp, now_ms);
txframes_trip(&tx, buf);   hal_can_send(CAN_ID_TX_TRIP, buf, TXFRAME_DLC);
if (hal_sys_debug_enabled()) {          /* 0x603 only with JP1 */
    txframes_gather_diag(&tx, hal_can_rx_errors(), hal_can_tx_errors(),
                         rx_lost, flags, hal_sys_reset_cause(),
                         tx_fail, uptime_s);
    txframes_diag(&tx, buf); hal_can_send(CAN_ID_TX_DIAG, buf, TXFRAME_DLC);
}
compute_tel_second(&cp, &st);               /* slot 7: the ECU's second */
txframes_gather_health(&tx, &cp, now_ms);   /* 0x604 always */
txframes_health(&tx, buf); hal_can_send(CAN_ID_TX_HEALTH, buf, TXFRAME_DLC);
compute_tel_weak(&cp);                      /* slot 12 */
txframes_gather_rough(&tx, &cp, now_ms);    /* 0x605 */
txframes_rough(&tx, buf);  hal_can_send(CAN_ID_TX_ROUGH, buf, TXFRAME_DLC);
/* 0x606 misf alike; 0x608 every 100 ms after compute_tel_lambda(&cp) */
txframes_gather_knock(&tx, &cp, now_ms);    /* 0x607 */
decode_cyl_age(&st, now_ms);                /* CylConfig's status, its age (5.0) */
txframes_knock(&tx, &st, buf); hal_can_send(CAN_ID_TX_KNOCK, buf, TXFRAME_DLC);
txframes_gather_drive(&tx, &cp, &st, now_ms); /* 0x609 this drive, Learn */
txframes_hist(&tx, buf);   hal_can_send(CAN_ID_TX_DRIVE, buf, TXFRAME_DLC);
if (!PULL_RUNNING())                        /* no EEPROM write in a pull */
    persist_save(&ps, &rec, now_ms);        /* decides itself whether to write */
/* 0x60A, the previous drive from the EEPROM, until 3.0; gone with 4.0 */
```

`persist_save()` carries the `PERSIST_INTERVAL_MS` rule (20 s, so at most
three times a minute), the only-on-change rule and the refusal to store an
empty record: call it every second and let it say no — except during a
full-throttle pull (`PULL_RUNNING()`, `main.c`), when it does not run, so
the blocking write cannot lose the knock figures' pages (version 3.0). `main.c` must **not**
clear the trip on refuelling, zero values on a quiet bus, or clamp to the
display's range — the core does all three. `now_ms` is free-running and may
wrap; never reset or clamp it. Read `hal_sys_millis()` once per pass and hand
that value to every call.

---

## The board — frozen

Sourced from `kicad/canfuel/docs/implementation-plan.md` §4.2, which wins on
any disagreement.

| Signal | Pin | Notes |
| --- | --- | --- |
| `CAN_TX` / `CAN_RX` | **RB2** (23) / **RB3** (24) | to MCP2562 pins 1 / 4 |
| `LED_PWR` / `LED_CAN` | **RC0** (11) / **RC1** (12) | 1 kΩ to an LED to ground, active high |
| `DBG_EN` | **RA0** (2) | JP1 to +5 V, 10 kΩ pull-down |
| `PGC` / `PGD` | RB6 / RB7 | ICSP header J3 (5 pins, no LVP) |
| MCLR | 1 | R6 470 Ω, C8 100 nF behind JP2 |
| OSC1 / OSC2 | 9 / 10 | 16 MHz crystal, HS, **no PLL** |

Firmware obligations that follow:

1. **The fourteen unused pins are driven low at start-up** (RA1–3, RA5,
   RC2–7, RB0, RB1, RB4, RB5; DS39977C §2.7) — there are no resistors.
2. **`CANMX` = 1 (RB2/RB3).** Moving the module now means soldering under
   the socket.
3. **`DBG_EN` gates the LEDs and the 0x603 frame**; RA0 is AN0 and must be
   made digital before it is read. It is not the CAN mode switch.
4. The MCP2562's STBY is hard-wired to ground, VIO to VDD — nothing to drive.
5. **The 120 Ω terminator is not fitted** (R5 DNF): the car's bus is
   terminated (60.1 Ω measured). A bench needs an external one.
6. **JP2 off before programming, back on after.**
7. Pin 6 is VCAP; the 28-pin K80 has no RA4 and no ENVREG.

Port A sources only 2 mA; anything that drives current comes from B or C.

## The decisions behind the HAL — an index

Each is argued, with citations, in a comment beside the code it produced.
Anything without a citation is a **decision** and says so; do not promote it
to a specification without opening the PDF.

- **`CANMX` is 1, and DS39977C §27.1's prose says the opposite** — Register
  28-5 and the pin-table footnote win. **The ECAN chapter is §27, not §22.**
  Take `#pragma config` spellings from the XC8 device header.
- **RB2 idles high** (`LATB = 0x04`): TXD is active low, so a low RB2 asks
  the transceiver to jam the bus until `hal_can_init()`; in Loopback LATB2 is
  all that keeps a fitted transceiver quiet.
- **500 kbps: BRP = 0, SYNC 1 + PROP 7 + PS1 5 + PS2 3, SJW 2**,
  `BRGCON1/2/3 = 0x40/0xA6/0x82` — Prop_Seg widened for the 1.4 m
  unterminated stub. Ran on the bench and in the car with both error counters
  at zero.
- **Mode 2, an eight-deep FIFO, ten hardware filters** (six until 3.0), receive by polling
  every pass. **Every function touching an `RXB0*` name sets `EWIN` first**
  (`ECANCON = 0x90`). Only identifiers something consumes are accepted;
  0x5A0 deliberately is not.
- **Three modes at build time**: `make -C mplab CAN_MODE=LISTEN_ONLY` /
  `LOOPBACK`; `hal_can_send()` refuses in Listen Only; `LED_PWR` blinks slowly
  in either silent mode. Not the jumper.
- **Configuration bits** differ from `CanSwitch.X` in `CANMX = PORTB`,
  `WDTEN = ON` with `WDTPS = 512` (2.048 s), `BORV = 0` (3.0 V: the A/D is
  specified only above), `BOREN = ON`, `RETEN = OFF`. **`SOSCSEL = DIG` must
  not be lost** (RC0/RC1 are the LEDs). `FOSC = HS1` — use Register 28-2,
  Table 3-1 is misaligned. `T3CKMX`/`T0CKMX` deliberately absent.
- **VddConv = 1.024 × 4096 / code** — twelve bits, **never the ten-bit
  1023**; the 1.024 V reference has no tolerance, so it is calibrated per unit
  (`VDD_NUMERATOR_C`); read a mean, never one frame.
- **Timer2 makes the millisecond** with no remainder; the clock is read
  atomically, restoring rather than forcing `GIE`.
- **EEPROM**: the ring uses 0..767 and nothing else is written since 4.0
  (the drive record of 0x60A was two slots from 768); D120's 100 K is the limit, **D124 is not
  a ceiling** (`config.h`, `persist.h`). **One deliberate deviation**:
  `hal_eeprom_write()` restores `GIE` the instant `WR` is set instead of
  holding it across the 4 ms poll (`hal_sys.c` argues why), and never clears
  the watchdog inside the poll.

**What is verified and what is not.** It compiles and links clean for the
real part; the configuration words are **read back out of the hex**
(`CONFIG3H = 0x89`, CANMX set); 500 kbps has run on the bench and on the
car's bus. **Compiling proves nothing about order, timing or value on
silicon.** The timing budget is counted out of the listing, not measured
(`timing.md`). **One frame leaves every 20 ms (25 ms to 3.0) and never two together** — a
correctness rule (USBtin dropped the third of a burst); it is why the EEPROM
write sits in a slot that transmits nothing. **Distance is integrated on
`DIST_TICK_MS` with the remainder carried**, a correctness rule no fixture
can show (`optimisation.md` §6). **Program memory is all but full**
(`README.md`'s generated block): state reached through a pointer costs
bytes, and a tracker that touches its state many times works on a
file-static copy (`optimisation.md` §12). **Neither multiplication nor
division uses XC8's helpers** (`fastmul.h`, `divconst.h`); **never add a divisor by hand** —
`tools/divconst.py` derives and proves it; a divisor should be one the
physics forces. **`docs/firmware/optimisation.md` is required reading before
changing any loop or arithmetic in `src/`.** `tools/cycles.py --check` gates
every backward branch.

---

## The coupling to `mfd15` and `kicad`

**The layout of all eleven frames, 0x600–0x609 and 0x60B**, defined in
`docs/firmware/frames.md` and read by `mfd15/tri/S-AQY.TRI`, **changes there in
the same breath as here** — a mismatch shows plausible wrong numbers, not an
error. `test/test_txframes.c` pins every offset against the TRI file, and
mfd15's `tools/test_validate_tri.py` the same table from its side. Every
field on the wire is coupled, 0x602 and 0x603 included. **0x603** (CAN
health, b2 RxLost since 3.0) is sent only with JP1, so it reads zero in a
closed dashboard by design. **0x604 to 0x60B read the
engine ECU's own frames 0x6B4, 0x6B5 and 0x6B6** (sent by an ECU image ending
in `-tel9`; to 7.0 the older 0x6B0 and 0x6B1, read no more; *The ECU's own
frames* in `frames.md`; aqyecu's `ecu/frames.md` has them byte by byte): **0x604** the idle (IdleHealth from
0x280, the ECU's misfires and roughest cylinder), **0x605** each cylinder's
roughness (VCDS 202, the last five seconds' mean since 5.1), **0x606** the misfires by cylinder, **0x607** the
knock control's retard in a pull and the knocks — **and, since 5.0,
CylConfig: which four idle bytes the ECU says it uses, from its status
0x6B2** (an image ending in `-tel6`; two statuses that hold and agree,
the number before standing until they do, none older than 500 ms; `frames.md`, *CylConfig*) — **0x608** lambda, the
probes and 032 ten times a second, **0x609** this drive's warm idles
and, since 7.0, every misfire of the whole drive (b3), **since 9.0 Learn
(b5–b6)**
(0x60A the previous drive's until 3.0); **since 4.0 0x60B carries the ECU's
cells as they are**: the air, the plate, the
spark, the intake air, a fault's code and the ECU's supply voltage, ten
a second. None is behind JP1; "not known" is 0 on the
wire, every unsigned figure sent one up, 0x8000 on the signed words
(`config.h` `WIRE_BIAS`): the display reads a figure under the row's
range; never a reading of 0. Without 0x6B4 every figure of the three is "not
known". The coupling to `kicad` is the pin table above, one-way and frozen.

**0x6B8 is the one identifier that commands another unit**, once, on a
driver's gesture alone: the engine ECU's fault memory cleared by the
accelerator (4.0; `config.h`, `CLEAR_*`), and since 6.0 its idle trim
switched by the brake — a FIX while it trims, a RESTORE while it is saved
off, only on an image that trims (release 4, `-tel8`; `config.h`,
`TRIM_*`) — and since 9.0 the last tooth's law switched by the parking
brake, 3.5 s after the key at the soonest (the cluster sends that bit as 0
for its first 3 s), only on release 12 or later (`LAW_*`), **"on" being the
setting the image runs by itself, asked for as a RESTORE from release 13
and never by its value** (9.1; *the maintainer*, 26/12/2026: no new
converter for an image's new default — release 12, which has no RESTORE, is
the one image named, by a STAND of 1).
`frames.md`, the
three *0x6B8* sections. **Since 6.0 CylConfig's
digits are each cylinder's step from set B** (5555 is B; from 7.3 from the
image's own four, which the ECU says from its release 11), **and since 9.1
a byte further than four steps reads 1 or 9**, where to 9.0 the number was
"not known" (*the maintainer*, 26/12/2026: the ECU's release 13 trims six
steps; `frames.md`, *CylConfig*). **Learn is four
digits from 9.0, each 1 or 2, on 0x609 b5–b6** (*the maintainer*,
25/12/2026): the thousands band 1 learnt, the hundreds the idle's air learnt
(0x6B6's page 2), the tens the trim running, the units the last tooth's law
in force (page 9); 2222 is all four, and there is no fifth digit
(`frames.md`, *Learn*, with the older layouts on 0x604 b6).

The display has 63 rows at most, so not every field sent has one (mfd15's
`docs/sensors.md`, *Overview*). Useful check: the raw ECU counter (0x480 b2–3,
in a capture) rising while FuelNow is nonsense means the fault is in this firmware's arithmetic.

---

## Before touching the maths

**Read `docs/firmware/can-decoding.md`** — its traps: the speed validity gate
is `(b1 & 0x40) && !(b1 & 0x03)`, not an equality; the fuel counter resets at
ignition-off and its delta is `(new − old) mod 32768`; bit 15 is not constant;
FuelAvg is zero below 100 m; **a frame that never arrived is not a reading of
zero** (`tank_valid`); **0x280's engine speed changes once per 180° of crank**,
so anything counted over frames rather than changes is weighted by engine
speed — and no byte identifies the cylinder (**the frames' timing does**:
*The camshaft's mark*, which names 0x605's cylinders); **the knock control's
retard is b4 − b1 of 0x280 standing over both neighbouring frames, never its
mean** (*The knock control's retard on 0x280*; the mean had it declined for a
morning).

**The torque calibration** (`frames.md`, `can-decoding.md` questions 7–8,
`config.h`): `TORQUE_CNM_PER_BIT` (1.06) and the drag line are **one
calibration — never move one alone**; the drag line is fitted on warm oil and
**idle is asserted, not fitted**; b7 is *indicated* torque and **b7 = 255 is
not full scale**. **The torque rule of 2/12/2026 is a fixed requirement, not
a calibration** (*the maintainer*): standing or cranking a hard zero; moving
with the pedal pressed the signed net torque; the pedal at rest only engine
braking, faded out towards idle, never a positive figure; filtered, whole Nm
and kW at four a second (`torque_step()`, `frames.md`); the tests that hold
it are fixed in the code, never in the test. Its constants live in
`config.h` and in `tools/torquesim.py`'s `FW` together — `replay.py
--host-build` holds the two to the bit. `TORQUE_TRIM_PCT` stays 0. The tank
calibration is closed as a decision; do not reopen it.

**`docs/firmware/refuted.md`** — read before reintroducing a good idea; only
settled-against things go in, nothing is ever deleted. The firmware's
questions sort four ways: `refuted.md` (settled "no"), `can-decoding.md`
*Resolved questions* (answered), *Never resolved but not required* (do not
work on these), `docs/firmware/open.md` (genuinely open: none since 21/11/2026).

---

## Testing — and what a test proves

```
make -C test test           # the whole C suite          make -C test check-pure
make -C test check-hal      # HAL compiles vs a stub     make -C test sanitize (CI)
python tools/replay.py --host-build test/fixtures/*.txt  # Python vs C
python -m unittest discover -s tools -p "test_*.py"
python tools/checkdocs.py --check                         # prose vs config.h
python tools/cycles.py --check                            # needs a build
```

- **In a cloud container, never run the Python suite in one process**:
  `unittest discover` over `tools/` was killed for memory (exit 137,
  *the maintainer*, 14/12: it has happened several times). Run it file
  by file, in the background:
  `cd tools && for t in test_*.py; do echo "$t: $(python3 -m unittest
  ${t%.py} 2>&1 | tail -1)"; done`.
- **The corpus-wide tests read `test/fixtures/summary.json`, not the
  corpus** (*the maintainer*, 15/12: the suite had outgrown the time and
  the memory). `tools/fixturesummary.py` keeps each fixture's facts under
  its size and SHA-256 and a fingerprint of the code that read them; a
  test reads afresh only a fixture that is new or changed, one file at a
  time, or all of them when that code changed. **The set here is frozen**
  (`test/fixtures/README.md`): a new capture is aqyecu's, registered
  there. CI sets `CANFUEL_FULL_CORPUS=1` and reads every fixture again
  against the summary; `fixturesummary.py --check` does the same by hand.
- **Fixtures are real logs; never edit them.** Only the `_z1` logs have
  trustworthy time; `06`/`07` carry host time wrong by about ×2;
  `02_idle_60s` holds its recording twice and is corrected at read time.
  `test/fixtures/README.md` documents every one and the measured values.
- `tools/test_replay.py` and `test/test_compute.c` are twins: **a change to
  the maths belongs in both.** But **twins do not catch a fault they share**,
  and fixtures tick the core off 0x480 while `main.c` ticks it every pass —
  hence `test_scheduler.c` (drives the core as `main.c` does, the EEPROM
  write as a blocking gap) and `test_props.c` (invariants, fuzzing **reachable
  states only**).
- **A verification is only as wide as the call chain it ran.** Do not
  hand-build a struct another module produces when the question is what the
  device does; drive `decode_frame()` → `compute_*()` → the consumer
  (`test_a_silent_bus_reaches_the_eeprom_not_at_all` is the shape). Report
  the scope that actually ran.
- `test/xc8stub/xc.h` agrees with the code by construction and proves nothing
  about the hardware.
- Adding a `test_*.c` needs no Makefile change.

### Numbers in prose — `checkdocs.py` enforces both rules

What rots here is figures inside correct arguments.
1. **A number a command prints is generated or not written down.**
   `README.md`'s build-size block is filled by `checkdocs.py --write` from
   XC8's own summary; **never edit it by hand**.
2. **A number derived from a constant is derived in one place**; everywhere
   else says what it means and cites it.

Repeat reasoning freely; cross-reference by name (symbol, heading, register),
never by line number. Datasheet numbers may be repeated.

---

## Building, flashing, committing

**`make -C mplab` is the build** (XC8 v4.00 + `PIC18F-K_DFP 1.13.292`, pack
path pure ASCII, `TMP` derived under MSYS); `mplab/README.md` has every trap.
`ipecmd` must be on `PATH`. The pack IPECMD uses is not the compiler's, on
purpose.

**Before any `tools/flash.py` run, `--identify` included, ask the
maintainer to confirm three things and wait for his answer** — the PICkit
is connected to the board in the car, JP2 is off, the ignition is off —
even when he has just said "jdeme na flash" (*the maintainer*,
21/12/2026, after a flash was started unasked; as in aqyecu). The board's
state cannot be decided from here, only confirmed, so this is the one
question *decide, don't ask* does not cover.

**After every flash of the converter in the car, its display is looked at before the
session ends, every time** (*the maintainer*, 24/12/2026: 7.1 to 7.3 never
received 0x6B6 and every test was green; the host tests reach neither the
chip nor the wires). The flash's `PASS` says only that the memory took. Once
the MFD is in, ask him to turn the ignition on, the engine stopped, and to go
through every page: each figure a real one, none at "not known" (−1, EcuVolt
−0.1, IAT −50) but those that need the engine; then the same with the engine
at the idle. Name to him the figures the version touches and what each should
read. A new or moved identifier: at least one figure of it seen alive.
**Until he has said so the version is flashed, not checked**, and is called
that; without an MFD at hand the check stays open, in aqyecu's `plan.md`.

**Flashing is `tools/flash.py` / IPECMD**, never the IDE
(`docs/firmware/flashing.md`): **`-OL` on every programming command**;
**the PICkit powers the board (`-W4.5`) and that is the default**
(*the maintainer*, 18/12/2026): in the car with the ignition off, or bare on
the desk — never while another supply feeds it. **The board is in the car
when it is flashed, unless he says otherwise** (*the maintainer*,
19/12/2026): record it so in `flashing.md`'s table, without asking. The
command is
`python tools/flash.py --power-from-programmer --preserve-eeprom`; a run that
reports the board unpowered gets `--power-from-programmer`, not a request to
power it. The
EEPROM is erased by default and **`--preserve-eeprom` is the opt-in that also
proves it**, while `canfuel.X` preserves — know which is in your hand;
**never branch on IPECMD's exit code**. Build and flash are one step so a hex
cannot be flashed in the wrong mode.

**Work directly on `main`** — no branches, no pull requests; if a harness
hands you a branch, merge it into `main` and push `main`. CI is the review.

**One commit per problem, committed as each is finished**; but when edits
have mixed, **do not split them by hand** — a tree where code, tests and docs
agree beats a tidy log.

**Before committing anything that touches the core**: the test commands
above. **If anything that ends up in the hex changes** (`src/`,
`mplab/Makefile`), **install XC8 first and run the `firmware` job's gates
locally** — nothing else catches a stale size block. Take both versions from
`.github/workflows/ci.yml`'s `env:`:

```sh
XC8=4.00; DFP=1.13.292          # <- from .github/workflows/ci.yml
curl -fSL -o /tmp/xc8.run "https://ww1.microchip.com/downloads/aemDocuments/documents/DEV/ProductDocuments/SoftwareTools/xc8-v$XC8-full-install-linux-x64-installer.run"
chmod +x /tmp/xc8.run && /tmp/xc8.run --mode unattended --unattendedmodeui none
curl -fSL -o /tmp/dfp.atpack "https://packs.download.microchip.com/Microchip.PIC18F-K_DFP.$DFP.atpack"
mkdir -p "$HOME/packs/PIC18F-K_DFP/$DFP" && unzip -q /tmp/dfp.atpack -d "$HOME/packs/PIC18F-K_DFP/$DFP"
export PATH="/opt/microchip/xc8/v$XC8/bin:$PATH"
make -C mplab DFP="$HOME/packs/PIC18F-K_DFP/$DFP/xc8"
python tools/cycles.py --check && python tools/checkdocs.py --check
```

Then `checkdocs.py --write` and commit the README change with the code. A
session that changes only documents, tools or tests does not install it. If
CI is already red, copy XC8's summary from the job log into
`mplab/build/memory.txt` and run `--write`.

---

## What aqyecu takes from here

`github.com/PoJD/aqyecu` holds no copy of the tools it shares with the
firmware (*the maintainer*, 17/12/2026): its `tools/sibling.py` compiles
them from a checkout of this repository beside its own. **Eight modules are
that interface** — `canlog.py` (the parser, `--states`), `idledips.py` (the
oracle of IdleHealth and the drive's warm idle, the `IdleHealth` scale, and since 3.0 `tel_summary()`, the twin of what 0x604–0x60B read from the ECU's own frames), `replay.py` and
`torquesim.py`, `usbtin_capture.py`, `coastscan.py`, `fixturesummary.py`,
`fixturecache.py`. Consequences here:

- **A change to one of the eight is a change to aqyecu's tools**: its names,
  its return shapes and its command line are used there. aqyecu's CI checks
  this repository's `main` out and runs its own suite over the whole corpus;
  after such a change, look at that run, or run aqyecu's tests against the
  working tree (`CANFUEL=$PWD` in its `tools/`).
- **A module's `FIXTURES` is replaced by aqyecu's own directory** when it is
  loaded there, so nothing in the eight may freeze a path derived from
  `FIXTURES` at import other than `fixturesummary.SUMMARY`.
- **Each of the eight that is a command ends in `if __name__ ==
  "__main__":` calling `main()` and nothing else** — aqyecu runs the source
  under its module name and calls `main()` itself, after the directory.
- `tools/test_canlog.py`, `test_coastscan.py` and `test_fixturesummary.py`
  exist in both repositories: here over the frozen set, there over the
  corpus, where each capture adds its line. `idledips.py`'s cylinder
  constants are held against `cylscan.py` by aqyecu's
  `tools/test_idledips_cylscan.py`.

## Tools

`pyserial` (for `usbtin_capture.py`) is the only third-party dependency;
there is no `requirements.txt` because CI does not need it.

```
python tools/usbtin_capture.py --seconds 60 --out idle_z1.txt
python tools/canlog.py FILE          # per-ID summary; --dump --id 0x480; --states
python tools/replay.py --every 100 FILE
python tools/idledips.py --roughness FILE
python tools/torquesim.py FILE --start S --out X.html   # 0x601's Torque, Power and Pedal, the old gate against the rule's tuning model, a page to play; --summary, every knob an option
python tools/flash.py --mode loopback | --preserve-eeprom | --identify | --dry-run
```
