# canfuel — converter firmware

A fuel consumption converter for VW PQ34 cars with the AQY engine (2.0 l /
85 kW), developed and verified on a 2.0 AQY. It reads the powertrain CAN bus
(500 kbps), computes consumption, range, torque and power, and sends them back
onto the bus in frames 0x600–0x607. A CANchecked MFD15 Gen2 display renders
them from its own TRI file (repo `mfd15`). MCU: PIC18F25K80, 16 MHz, XC8. The
board lives in the `kicad` repo.

This file holds **the rules and where things are**. The reasoning behind each
hardware decision lives next to the code it produced (`src/hal_can.c`,
`src/hal_sys.c`, `src/pic_config.h`, `src/config.h`) and in `docs/firmware/`;
when this file and those disagree on a detail, read the code and fix this file.

*Condensed 28/10/2026 at the maintainer's request; the full previous version
is `git show bfbdd8d:CLAUDE.md`.*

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
- ⚠ **The VCDS label file is deliberately not kept here** (Ross-Tech's,
  commercial). This project keeps its own summary of the blocks it uses, in
  `docs/engine-health/vcds.md`; the owner's copy (06A-906-018-AQY, Czech) is
  in his private artifact *VCDS label 06A-906-018-AQY* (find it with the
  Artifact tool's `action: "list"`), never copied here.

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
tools/            Python, standard library unless noted below
ecu/              the car's engine ECU (M5.9.2), not this firmware:
                  Stage Z's image tools; no image ever committed.
                  **`flash_m59.py` is run without `--exe`, and its default
                  ecuflash is never changed** (*the maintainer*, 15/12:
                  the release locks this ECU out; `ecu/README.md`)
test/fixtures/    recordings from the car; README.md documents every one
docs/firmware/    everything the converter needs
docs/engine-health/  the car's own engine
docs/audit/       the independent auditor's, read-only to Claude (below)
```

**The two `config` headers must not be confused**: `src/config.h` is the pure
core's and never sees `<xc.h>`; `src/pic_config.h` is the `#pragma config`
block, included only by `main.c`, `hal_can.c`, `hal_sys.c`. Constants belong in
`config.h`, not in code.

**`docs/` has two folders of Claude's and a document belongs to exactly
one** (the third, `docs/audit/`, is the auditor's — *Independent audit*).
Firmware documents may point at engine-health for context, never for a fact
they need; engine-health points at firmware freely.

- **`docs/firmware/`** — `install.md` (**the procedure**; it deliberately
  carries no progress — where the build is, is asked, not read),
  `can-decoding.md`, `frames.md` (all eight frames and the torque/driving-gate
  reasoning), `refuel-reset.md`, `timing.md`, `optimisation.md`,
  `flashing.md`, `changelog.md` (release notes, versions `MAJOR.MINOR` — MAJOR when the
  TRI must change with it — mapped to commits in its own table, **no git
  tags**; *Next*, which every change to the hex extends in the same commit),
  `fuel-check.md`, `refuted.md`, `open.md`, `ideas.md`
  (extensions proposed, built or declined), `datasheets/`.
- **`docs/engine-health/`** — see *Engine health* below.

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

/* every pass: distance, tank, refuelling */
compute_tick(&cp, &st, now_ms);

/* every 100 ms */
txframes_gather(&tx, &cp, &st, hal_sys_vdd_c(), now_ms);
txframes_fuel(&tx, buf);   hal_can_send(CAN_ID_TX_FUEL,   buf, TXFRAME_DLC);
txframes_engine(&tx, buf); hal_can_send(CAN_ID_TX_ENGINE, buf, TXFRAME_DLC);

/* every second */
txframes_gather_trip(&tx, &cp, now_ms);
txframes_trip(&tx, buf);   hal_can_send(CAN_ID_TX_TRIP, buf, TXFRAME_DLC);
if (hal_sys_debug_enabled()) {          /* 0x603 only with JP1 */
    txframes_gather_diag(&tx, hal_can_rx_errors(), hal_can_tx_errors(),
                         hal_can_status(), flags, hal_sys_reset_cause(),
                         tx_fail, uptime_s);
    txframes_diag(&tx, buf); hal_can_send(CAN_ID_TX_DIAG, buf, TXFRAME_DLC);
}
txframes_gather_health(&tx, &cp, now_ms);   /* 0x604 always */
txframes_health(&tx, buf); hal_can_send(CAN_ID_TX_HEALTH, buf, TXFRAME_DLC);
txframes_gather_cyl(&tx, &cp, now_ms);      /* 0x605 always */
txframes_cyl(&tx, buf);    hal_can_send(CAN_ID_TX_CYL, buf, TXFRAME_DLC);
txframes_gather_drive(&tx, &cp, now_ms);    /* 0x606 this drive */
txframes_hist(&tx, buf);   hal_can_send(CAN_ID_TX_DRIVE, buf, TXFRAME_DLC);
txframes_gather_prev(&tx, &cp, &prev, stored, now_ms);  /* 0x607 */
txframes_hist(&tx, buf);   hal_can_send(CAN_ID_TX_PREV, buf, TXFRAME_DLC);
compute_hist(&cp, &drv); hist_save(&hs, &drv, now_ms);  /* own slot */
persist_save(&ps, &rec, now_ms);            /* decides itself whether to write */
```

`persist_save()` carries the `PERSIST_INTERVAL_MS` rule (20 s, so at most
three times a minute), the only-on-change rule and the refusal to store an
empty record: call it every second and let it say no. `main.c` must **not**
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
- **Mode 2, an eight-deep FIFO, six hardware filters**, receive by polling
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
- **EEPROM**: the ring uses 0..767, the drive record (0x606/0x607) two
  slots from 768; D120's 100 K is the limit, **D124 is not
  a ceiling** (`config.h`, `persist.h`). **One deliberate deviation**:
  `hal_eeprom_write()` restores `GIE` the instant `WR` is set instead of
  holding it across the 4 ms poll (`hal_sys.c` argues why), and never clears
  the watchdog inside the poll.

**What is verified and what is not.** It compiles and links clean for the
real part; the configuration words are **read back out of the hex**
(`CONFIG3H = 0x89`, CANMX set); 500 kbps has run on the bench and on the
car's bus. **Compiling proves nothing about order, timing or value on
silicon.** The timing budget is counted out of the listing, not measured
(`timing.md`). **One frame leaves every 25 ms and never two together** — a
correctness rule (USBtin dropped the third of a burst); it is why the EEPROM
write sits in a slot that transmits nothing. **Distance is integrated on
`DIST_TICK_MS` with the remainder carried**, a correctness rule no fixture
can show (`optimisation.md` §6). **Neither multiplication nor division uses
XC8's helpers** (`fastmul.h`, `divconst.h`); **never add a divisor by hand** —
`tools/divconst.py` derives and proves it; a divisor should be one the
physics forces. **`docs/firmware/optimisation.md` is required reading before
changing any loop or arithmetic in `src/`.** `tools/cycles.py --check` gates
every backward branch.

---

## The coupling to `mfd15` and `kicad`

**The layout of all eight frames, 0x600–0x607**, defined in
`docs/firmware/frames.md` and read by `mfd15/tri/S-AQY.TRI`, **changes there in
the same breath as here** — a mismatch shows plausible wrong numbers, not an
error. `test/test_txframes.c` pins every offset against the TRI file. Every
field on the wire is coupled, 0x602 and 0x603 included. **0x603** (CAN
health) is sent only with JP1, so it reads zero in a closed dashboard by
design. **0x604** (idle grade, misfire estimate, the start) and **0x605**
(each cylinder's share at a standing idle, 22/11/2026) and **0x606/0x607**
(this drive's and the previous drive's warm idles) are **not** behind JP1,
and their "not known" is 255, never 0. The coupling to `kicad` is the pin table above,
one-way and frozen.

Useful check on the display: FuelCntRaw (the raw ECU counter) rising while
FuelNow is nonsense means the fault is in this firmware's arithmetic.

---

## Before touching the maths

**Read `docs/firmware/can-decoding.md`** — its traps: the speed validity gate
is `(b1 & 0x40) && !(b1 & 0x03)`, not an equality; the fuel counter resets at
ignition-off and its delta is `(new − old) mod 32768`; bit 15 is not constant;
FuelAvg is zero below 100 m; **a frame that never arrived is not a reading of
zero** (`tank_valid`); **0x280's engine speed changes once per 180° of crank**,
so anything counted over frames rather than changes is weighted by engine
speed — and it is not cylinder identification.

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
  time, or all of them when that code changed. **A new capture is
  registered with `python tools/fixturesummary.py --write`**, and the
  summary committed with it — `test_fixturesummary.py` fails until it is.
  CI sets `CANFUEL_FULL_CORPUS=1` and reads every fixture again against
  the summary; `fixturesummary.py --check` does the same by hand.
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

**Flashing is `tools/flash.py` / IPECMD**, never the IDE
(`docs/firmware/flashing.md`): **`-OL` on every programming command**;
**`-W4.5` only for a bare board on the desk**, never with another supply; the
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

## Engine health — `docs/engine-health/`

| file | what | lifetime |
|---|---|---|
| `open.md` | symptoms → hypotheses → tests, only what is unresolved; opens with *Where it stands* | ends |
| `refuted.md` | every hypothesis settled against, every symptom closed; nothing deleted | ends |
| `plan.md` | the planned fixes in order: **Part 1** bare instructions for the car, **Part 2** why and how it is read — never mixed; a new instruction and its reason land in the same commit (*the maintainer, 8/10*) | ends |
| `idle-log.md` | the diary of the idle investigation | permanent |
| `vehicle-history.md` | the service book: parts, dates, distances, nothing more | permanent |
| `vcds.md` | the VCDS blocks used, their specifications, how to record them | permanent |
| `lambda-adaptation.md` | 032's negative idle cell: every reading, what the data say, its causes ranked; opens with *Where it stands* | ends |
| `roi-plan.md` | the next steps for S1 and S3 ordered by cost against what they settle — a review (10/12/2026), **a proposal, never the plan**; a step done or declined leaves it | ends |
| `audit-responses.md` | the response to every finding of the independent audit (`docs/audit/engine-health/`), by its ID: accepted, disputed or open, the evidence, where it was applied | permanent |

### Independent audit — `docs/audit/engine-health/` (*the maintainer*, 15/12/2026)

An independent auditor (OpenAI Codex, which the maintainer runs in
parallel through ChatGPT) reviews the engine-health investigation. The
rules are standing:

1. **`docs/audit/engine-health/` belongs to the auditor alone.** Claude
   only reads it: never edits, deletes, moves, renames or rewrites
   anything in it, its scripts included, nor creates the directory or
   a file in it (`.claude/settings.json` denies the edits). Its scripts
   are run read-only (from the repository root, `python3 -I`, output
   to the scratchpad if any).
2. **At the start of any engine-health work, and before the final
   reading of a new drive**: `git fetch origin main`, bring the working
   tree to it, and read `docs/audit/engine-health/latest.md` when it
   exists, then every review it names that has no response yet.
3. **Every new review and its scripts are verified independently** —
   re-derived from the data and the project's own tools (the real
   `changecheck.py`, `cylscan.py` …, never only the auditor's script),
   its numbers reproduced, its reading of the code checked against the
   code at the revision it names and at `main`. The auditor can be
   wrong; agreement is never automatic.
4. **Every finding gets a verdict — accepted, disputed or open — with
   its reasoning on data**: what was run, what it gave, why that
   settles it or what would.
5. **An accepted finding is applied by the project's usual rules**: the
   document, the tool and the test it touches, the currency pass, the
   owner's page if the ranking or a test changes — in the same commit
   as its response.
6. **The responses live outside `docs/audit/`**, in
   `docs/engine-health/audit-responses.md`, under the review's ID and
   the finding's (`A001.1`), so the auditor finds them on the next
   review; the commit message cites the same IDs.
7. **Disagreement is kept, with its reasons**: Claude keeps its own
   expert view and says why; the maintainer decides. A review never
   authorises a change to the car, the experiment or its predictions
   by itself.
8. **The auditor changes no main documentation, firmware, ECU images or
   maps, nor Claude's tools.** Claude stays the project's primary
   maintainer; a change the auditor wants made reaches the tree only
   through a finding Claude accepted, or the maintainer's word.

### Keeping it current — every time, unasked (*the maintainer, 28/10/2026*)

**Every change under `docs/engine-health/` — and every report from the
maintainer about the car — ends with a currency pass over the whole folder,
in the same commit.** He must never have to ask for it. The pass:

1. **`open.md` *Where it stands***: its date, the closed and open lists, the
   ranking line and **Next** match the rest of the folder.
2. **`plan.md`**: a step that is done — by anyone, the maintainer on his own
   included — leaves **both parts**; Part 1 says what is really next; no
   "postponed", "booked", "current item" that is no longer true.
3. **`idle-log.md`**: every completed step or repair has its entry.
4. **`vehicle-history.md`**: everything fitted, changed, topped up or added
   (fuel cleaners, oil, adjustments) has its row; the odometer table has any
   new reading. **Fuel fills are not recorded** (*the maintainer*, 14/11:
   he keeps them himself; OMV MaxxMotion 100plus unless he says otherwise).
5. **Every symptom and hypothesis the change touches**: no "the next
   reading will…", "not yet", "tonight", "until X" that has since happened —
   replace it with what happened; superseded figures corrected where they
   stand; a settled item moved to `refuted.md`.
6. **`lambda-adaptation.md`** (*the maintainer*, 28/11/2026): **whenever
   anything touches the lambda adaptation** — a 032 reading, a reset, a
   repair or test bearing on the mixture, a P0171/P0172, a change to
   H7, H11, H22, H23 or S19 — its readings table, the evidence of every cause
   it touches, *Where it stands* and the ranking are updated in the
   same commit, unasked; a ranking change is agreed with him.
7. Then `grep -n -i "not yet\|next \|tonight\|postpon\|waits\|until"` over
   the folder and read each hit.
8. **The owner's private page *Pořadí hypotéz volnoběhu*** (Czech; find it
   with the Artifact tool's `action: "list"`, `read` it, update and publish
   to the same URL): whenever the ranking, a hypothesis's for and against,
   its test or `plan.md`'s order of tests changes, the page is republished
   in the same session, with its "stav k" date (*the maintainer, 4/11/2026*).
   **Its header carries only the latest change** — one dated line of what
   this republish changed, replacing the one before, never a running log
   (*the maintainer*, 17/11); older states are the page's version history.
   A hypothesis or test that leaves the page is deleted from it, not hidden.
   It mirrors `open.md`, *The idle's candidates, ranked*, and `plan.md`; it
   is never the source. **Updating it needs no prompt** (*the maintainer*,
   10/11): `.claude/settings.json` allows reading artifacts and
   `edit_version`; use them for this page, not for anything else.

**The pass applies to its own edits**: what it changes is checked the same
way before the commit. A commit that leaves the folder inconsistent with
itself is not finished.

### The rules for its content

- **`idle-log.md` entries**: a `##` heading with the date and a short title,
  then three lines in this order — **Repairs** (changed, fitted, adjusted,
  added), **Tests** (only tested, read, recorded), **Changes after** (split
  *measured*, *felt*, *not known*) — an empty line left out; then a short
  detail, no procedure. Analysis and questions that only re-read earlier data
  are not entries; their findings go to the symptom in `open.md` (*28/10*).
- **`open.md`**: a new measurement goes into the evidence of the symptom and
  of every hypothesis it touches, not into a dated section. Mark *owner*,
  *general* (engine knowledge), *reasoned* (inference). **When the symptom
  list changes, every hypothesis's fit table gains or loses that column in
  the same commit and the ranking is re-read**; a symptom left out of the
  tables says why, once. A ranking change is agreed with the maintainer.
- **A change is judged on the data first** (*the maintainer*, 16/12):
  the seat — what he feels — enters a rule or a reading only when he
  says outright that he dislikes it or that it got much worse; it is
  not asked for and is otherwise not weighed.
- **Every new observation the maintainer reports** — a sound, a smell, a
  leak, a reading — **is flagged: could it be a new symptom, or change one,
  and why; then ask. He decides**; never add a symptom unasked, never let one
  pass without asking.
- **A photograph of the part on the car, or anything he reads directly off
  it, outranks everything in the repository.** The document is corrected in
  the same commit and says what it used to say.
- **Idle smoothness is always on the `IdleHealth` scale** — `idledips
  --roughness`'s mean step × 50 — never the raw rpm grade (*12/10*);
  **lower is calmer**. **A warm-stop reading is in the everyday state**
  (blower 1, one seat heater on 2, lights; *23/10*, the seat heater's
  setting corrected *8/11*), the only one since
  *28/10*: the two states (every load off, every load on; *19/10*) were
  dropped; never ask for a stop made only to read the display (a
  five-minute stop on a captured drive may be asked for, *12/11 night*,
  *Sessions at the car*). Idling itself is
  not limited for the converter (*6/11*: tens of kelvin at most, `open.md`
  S3). A figure without a state is in it.
- **The repository is public: nothing that identifies the car or owner** —
  not the full VIN, not a plate, not an address; photos cropped first
  (*12/10*). The full VIN is in his private claude.ai artifact *New Beetle
  VIN*; **the photo album** (Google Photos, every repair since 6/2026) is in
  the private artifact *New Beetle Photo Album* with how to page it from a
  cloud session — find both with the Artifact tool's `action: "list"`, never
  copy either into a file here. **Whenever he says something is in the
  album, look at it at once, unasked** — every frame of that series, by its
  time — and report what the photos show (*the maintainer*, 26/11). **The ECU's two whole flash images** (the
  original calibration and the 2018 remap, 256 KB each, from the tuner
  3/11) are in the private artifact *Beetle AQY ECU flashes*, base64 with
  their SHA-256 and how to fetch them into the scratchpad; the comparison
  is *Beetle AQY remap diff*. **Never commit either image** (VW/Bosch
  software, and the repository is public).
- The dated log before `open.md` lives only in git
  (`git show 7c69883:docs/engine-health.md`); nothing cites it.

### Sessions at the car — who runs what

**Find out where you are running first.** The maintainer's Windows laptop has
VCDS and the USBtin; a cloud container has neither, and then he is usually on
his phone. Check the platform and for a VCDS install; if unclear, ask once.

- **On the laptop**, propose every time: **you run `usbtin_capture.py`**,
  started before the ignition, to engine off; **you run
  `tools/minutetable.py CAPTURE VCDS_OUT --lang cs`** as a monitor from the
  capture's start — **never plain `livewatch.py`** — and **send him its
  table every minute as it prints it**: transposed, every row, the stop's
  length first at a standstill, the idle rows left out while driving (*the
  maintainer*, 12/11, 26/11, 15/12: asked for again and again); **you run `tools/vcds_log.py`**
  (`--groups 014 001 003`, or the groups `plan.md` Part 1 names for
  the drive, `--out "C:/Users/Luboš/Downloads/<name> 14-1-3
  YY-MM-DD.CSV"` with the groups in the name, in the background). One run does the session: fault memory
  before, the log (reconnecting into `-2`, `-3` … when the ECU drops), fault
  memory after, then closes VCDS. He clicks nothing. **On a drive after a
  change the session follows `plan.md`'s protocol** (*The protocol after
  every change*) and **only times it, unasked**: says when the oil
  reaches 90 °C that the pulls are due, and from the bus when the warm
  stop has run its 25 minutes — no reading of the figures there.
- **A laptop session ends fast and does no desk work** (*the maintainer*,
  12/11 night, after waiting nearly ten minutes at the laptop). On the
  laptop Claude **only runs the tools and gets the recordings to GitHub**:
  **no tests, no analysis, no fixes, no documents, no currency pass — not
  even when CI will be red.** All of that is a cloud session's, from what
  the laptop pushed.
  - **He says "konec"** — typically at the last idle before home, up to
    about five minutes before the garage — **and everything closes at
    once**: `<out>.stop` (the tool reads the fault memory, ~30 s; the codes
    to him), 032 055 for 20 s, VCDS closed, the capture stopped (`C\r`).
    **The capture need not reach engine off**; the last minutes home go
    unrecorded.
  - **While he drives on**: the raw upload and its checksum, the filtered
    fixture, the VCDS logs, **one commit and one push**. The commit message
    carries what only that session knows — the clock time of every log and
    phase, what he reported and when, the fault codes, 032/055 — because
    the cloud session has nothing else to go by.
  - **When he parks, the session is done**, or says in one line what is
    still uploading. Nothing waits for him, and nothing is asked of him.
- **In the cloud**: hand him the commands and read what he uploads. **A
  cloud session that finds a capture pushed and unread does the rest
  unasked**: `FILTERED` in `tools/test_canlog.py`, the row in
  `test/fixtures/README.md`, the count in `tools/test_coastscan.py`,
  `fixturesummary.py --write`, any test the capture breaks, then the lamp, the cylinders, the cylinder
  figure, **the capture against every capture since 24/9
  (`changecheck.py`)**, the reading and the currency pass (below) — all
  of it **in the cloud, never on the laptop unless he says so**
  (*the maintainer*, 29/11), and never waiting to be asked: he does not
  mention it at a repair or a capture.
- **A queue crawls, it seldom stands** (*the maintainer*, 12/11 night; `50`:
  23 standing idles of 10–58 s in an hour). **On a captured drive Claude
  may ask for one stop of about five minutes** — he pulls in at a petrol
  station — when a reading needs a standing idle the traffic will not give.
- **The fault memory is read after every session with VCDS connected**,
  without asking (never after a plain drive), saved beside the logs, the codes
  given to him with their status; **he clears it, by hand**. **Before he
  clears anything, read the adaptations** (`--groups 032 055 --seconds 20`,
  saved as `test/fixtures/vcds/vcds-<step>-adaptations-032-055.csv`):
  clearing resets 032.
- **After every captured session, without asking** (the laptop: up to the
  filtered fixture and the logs, committed; the cloud: the rest): the
  capture to its next free `test/fixtures/NN_<name>_z1.txt`; **the whole capture uploaded
  unfiltered to the GitHub release `raw-captures`** — gzip a copy outside the
  repo as `YYYY-MM-DD_<name>_unfiltered_z1.txt.gz`, `gh release upload`,
  download it back and compare the decompressed `sha256sum`, **filter nothing
  until it matches**, delete the `.gz`; then filter the fixture to
  `grep -E '^t(1A0|280|288|320|420|480|520)'` (0x520, the odometer, kept
  since 10/11), add it to `FILTERED` in
  `tools/test_canlog.py`, a row in `test/fixtures/README.md`, its count in
  `tools/test_coastscan.py` and its entry in `test/fixtures/summary.json`
  (`tools/fixturesummary.py --write`). VCDS logs go to
  `test/fixtures/vcds/vcds-<step>-<groups>.csv`. A capture stopped early leaves
  the adapter open: send `C\r`. **Never commit an unfiltered capture** (size:
  git keeps it for good); fetch one on demand into a temp dir (the scratchpad
  in the cloud) from
  `https://github.com/PoJD/canfuel/releases/download/raw-captures/<file>.gz`
  and delete it after.
- **Then, every time, the engine lamp from the bus** (`canlog.py
  --states`, 0x480 b1 bit 3; *the maintainer*, 10/11): every time it lit
  with the engine running, reported to him with the times and set
  against the fault memory read — a lamp lit with no injector cut is
  said at once, and its time dates the fault the memory does not.
- **Then, every time, each cylinder by name** (*the maintainer*,
  12/11; `cutscan.py --shares` did this until then, on a stroke count
  that slipped, and was removed): `tools/cylscan.py --minutes` on the
  capture — cylinder 3's
  deficit and weak strokes minute by minute against the others' — and
  `--vcds` with the session's 014 log, 014's rises by cylinder;
  reported to him and added to `open.md` S1, *Every stroke named*, and
  S3, *What 014 counts, by cylinder*. **No injector cut is asked for to
  name cylinders**: the strongest slot names them, and a cut ends a
  swell of cylinder 3's. **On an image that moves the fuel factor
  between cylinders** the strongest slot is not 2: there **two
  minutes of VCDS 202 203 204 in the warm stop name them**
  (`tools/name202.py`; *the maintainer*, 17/12: no reaching into the
  engine for a diagnosis), and a cut of 4 (*the maintainer*, 15/12)
  is asked for only where 202 names nothing. **`name202.py --bind`
  comes before anything is read by cylinder**: its line goes into
  `cylscan.NAMED_202`, and from capture `76` on a run with neither
  that nor a cut has no names (`cylscan.RULE_UNTIL`; the audit's
  A011.1) — never fall back on the strongest slot.
- **Then, every time, the cylinder figure** (*the maintainer*, 18/11):
  `tools/cylshare.py add` on the new capture only (`--event-en` /
  `--event-cs` when something was changed since the last capture),
  `cylshare.py render` for `cylinders-share.svg`, and `render --lang cs`
  into the scratchpad for the owner's page, whose *Válec po válci*
  figure is replaced with it. The old captures are not read again:
  `docs/engine-health/cylinders-share.csv` keeps their rows.
- **Then, every time, the capture against every capture since 24/9**
  (*the maintainer*, 29/11): its line in `tools/changecheck.py`'s
  `LOGS`, `changecheck.py add` (with `--event-en` / `--event-cs` when
  something was changed, `--until` where the end of the session changed
  the car), `check NN` — **after a change with the `--expect` that
  `plan.md` Part 2, *After a change*, wrote down before it, and
  `--record` with the change's name** — reported to him, the predicted
  figures first, read on the shift against the captures before the
  change; `score` beside the ranking whenever it is re-read; `render` for
  `docs/engine-health/captures.svg` and `render --lang cs` into the
  scratchpad for the owner's page, whose *Před a po změnách* figure is
  replaced with it. **`check` prints the air mass meter's state** (b7
  at full throttle, `wot_b7`): it is reported with every drive (*the
  maintainer*, 9/12), since 014 reads differently in its two states —
  **pull by pull** (`wot_pulls`) when the drive read both, never the
  median alone (`66`, 10/12: the median said low, the last eleven
  pulls were high). **014's share by cylinder is quoted as the last 30
  days pooled** (`share014`, *the maintainer*, 29/11), with its end date,
  and every current statement of it — `open.md` *Where it stands*,
  `idle-log.md`'s picture, the owner's page — is brought to it at each
  capture; a figure in a dated reading stays as it was. **A change is read on its prediction**; a figure
  nobody predicted that leaves its range is only watched until a second
  drive repeats it. **Every change on the car gets one captured drive by
  `plan.md`'s protocol** (*The protocol after every change*: the pulls, a
  25-minute warm stop). **A change is predicted before it is made, unasked**: whenever a
  change enters `plan.md` — or he reports one done that had none — its
  `--expect` and why go into Part 2, *After a change*, in the same commit,
  and its Part 1 step ends in a captured drive by the protocol; a change
  he made on his own is read on what the hypotheses it touches predict,
  written down before the capture is read. The `--event-en` / `--event-cs`
  of the first capture after it name the change, from `idle-log.md`.
- **The display's drives, every cloud session, unasked** (*the
  maintainer*, 29/11): he photographs the MFD after each drive into a
  shared album of its own (three pages; the summary page — DrvHealth,
  DrvMisf, DrvWeak and the previous drive's — is the one read). Its link
  is the owner's and **never goes into the repository**; it is in the
  private artifact *New Beetle Photo Album*. `tools/displaylog.py fetch
  LINK --out <scratchpad>` downloads the photographs not yet read; each is
  looked at and its drive written with `add` (a figure that does not read
  is left out, never guessed; DrvIdleMin from the live page); `compare`
  beside every `changecheck.py check` after a change, the drives before
  against the drives after.
- **When Claude drives VCDS, it may only read**: measuring blocks, logging,
  reading the fault memory and saving it. **Nothing that writes to a control
  unit, ever** — no clearing, coding, adaptation, basic settings, output tests
  or resets. Scripts click only an allow-list and stop on anything unknown. If
  a step seems to need a write, stop and ask.
- **The A/C, the parking brake, the brake pedal, the lights, the
  engine lamp and the driver's door are on the bus**, and the odometer
  in an unfiltered capture (`tools/canlog.py --states`;
  `docs/firmware/can-decoding.md`, *The bus byte by byte*): read them
  from the capture, never ask him for them (*the maintainer*, 10/11).
  He reports only what the bus lacks — the blower, the seat heater, the
  hazard lights.
- **A VCDS log taken wholly at a standing idle is set by its header's
  clock**, not by engine speed (`docs/engine-health/vcds.md`, *Recording
  VCDS and the CAN bus together*; `50`'s 003 fitted 5½ minutes late):
  the capture's start comes from a driving log of the same session.
- **A capture's clock loses whole minutes over a key-off longer than a
  minute** (the adapter's timestamp wraps in the silence; `51` reads
  240 s short after its fill): every VCDS log of a session gets its own
  offset, and a clock time after such a gap is corrected
  (`docs/engine-health/vcds.md`, the same section).
- **You cannot hear him.** A reading at the car reaches you as text (phone
  dictation works); align it to the capture by an event it records, never by
  when the message arrived.
- **The MFD and the CAN capture are one or the other, and the converter goes
  with the MFD**: a capture never contains 0x600–0x607. Everything from a
  captured session is computed from the ECU's raw frames — `IdleHealth`,
  `Misfires`, the start, the cylinders and the drive by `tools/idledips.py`'s
  `health_summary()`, the oracle 0x604 to 0x606 are diffed against. Never ask him to read the display during a capture.

### Tools for the car

`pyserial` (for `usbtin_capture.py`) and `pywinauto` (for `vcds_log.py`,
Windows) are the only third-party dependencies (`injscope.py` calls
`sigrok-cli`, a program, not a Python package); there is no
`requirements.txt` because CI needs neither.

```
python tools/usbtin_capture.py --seconds 60 --out idle_z1.txt
python tools/minutetable.py idle_z1.txt "C:/.../name 14-33-3 YY-MM-DD.CSV" --lang cs   # the minute table sent to him at the car
python tools/livewatch.py idle_z1.txt   # a line a minute: temperatures; IdleHealth, Misfires at a stop; --maf: 8ah's two minutes, from the bus
python tools/canlog.py FILE          # per-ID summary; --dump --id 0x480; --states
python tools/replay.py --every 100 FILE
python tools/idledips.py --roughness FILE
python tools/afterpull.py FILE       # the warm idle after high revs
python tools/cylscan.py --minutes FILE   # every stroke on its cylinder; --vcds LOG: 014 by cylinder (--offset S: a standing log, by its header)
python tools/name202.py FILE LOG --base S [--bind]   # a VCDS log of 202 beside the capture names the stop's cylinders, no cut; --bind: the line for cylscan.NAMED_202
python tools/cylshare.py add FILE --event-en ".." --event-cs ".."; render [--lang cs --out X]   # the cylinder figure, one capture at a time
python tools/drivescan.py FILE          # the same through a whole drive: 3 less 2, 1 less 4 by speed and load; --weak, --vcds LOG, --count, --pulls
python tools/swellscan.py --series --falls FILE   # cylinder 3's swell and the common part; --corr over many
python tools/swellscan.py --floors FILE...   # floor and swell: shares, the longest floor, grade, dips, weak strokes; a pooled line
python tools/misfshare.py LOG...     # 014 at a standing idle, log by log: share, episodes, the longest silence
python tools/dipshape.py FILE...     # one weak firing per dip or several
python tools/changecheck.py add FILE [--event-en .. --event-cs .. --until S]; check NN [--expect KEY+@H KEY-@H KEY=@H --record CHANGE]; score; share014; render [--lang cs --out X]   # every capture against every one since 24/9, ~60 figures
python tools/displaylog.py fetch LINK --out DIR; add --time T --drv-health H --drv-misf M --drv-weak W --drv-min N; compare [--at DATE]   # the display's drive summaries from his photographs
python tools/weakcontext.py --bus FILE...   # 6 s before to 4 s after every weak stroke, 3's and the others', less random moments; --strokes, --coupling, --split CH, --vcds (the logs SESSIONS lists, set and trimmed on the idle), --spark (003's advance against engine speed), --phase (the strokes against the lambda loop's swing), --svg OUT [--lang cs]
python tools/swingscan.py shape LOG... | dose NN... [--pairs] | phase NN...   # the lambda loop's swing: its shape, weak strokes by its value (scenarios only), 2 and 3 apart by phase, state and load
python tools/loadaxis.py LOG [--air]   # a VCDS 006 log: the lambda gain maps' load A6 by window, D rebuilt from 006.4 and 006.3; --air: A6 against 003's air a revolution
python tools/altfactor.py LOG... [--image original.bin]   # the ECU's cap on the load (014.2 at 99.5 % at full throttle), its altitude factor rebuilt, the air against the throttle model by angle; --direct: on a log with 006, the rebuild against 006.4 and 006.3, by stable minutes; --fit [--hold NAME]: the throttle model fitted to the logs' air as one angle curve (`m59img.py`'s `THROTTLE_REMAP`), drives held out read against it
python tools/vcds_log.py --faults FILE
python tools/injscope.py cal --volts V | capture --label X --out-dir D | read FILE...   # the LHT00SU1 under sigrok (6r), Windows
python tools/torquesim.py FILE --start S --out X.html   # 0x601's Torque, Power and Pedal, the old gate against the rule's tuning model, a page to play; --summary, every knob an option
python tools/flash.py --mode loopback | --preserve-eeprom | --identify | --dry-run
```
