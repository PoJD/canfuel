# How long everything takes

A worst-case budget for the scheduler, against the rates the device has to
hold. **None of it has run on a board.**

**This is static analysis of the code XC8 actually generated, not a
measurement.** That is a real limitation and the last section says how to close
it. What it is not is guesswork: every number below is counted out of the
assembly listing of the hex that gets flashed.

**The page answers two different questions and they are easy to confuse.**

- *Can one pass miss a deadline?* — worst case per call, stacked into the
  longest pass that can physically happen. That is *What each piece costs*,
  *The three budgets* and *The answer: where the margin is*, and it is what
  the FIFO and the transmit cadence care about.
- *How much of the machine is this using?* — the same costs multiplied by how
  often each thing really happens. That is *How often each of them runs*, and
  it is the question you ask before deciding something is too slow.

They point in opposite directions often enough to be worth separating: the
most expensive function here runs ten times a second, the cheapest runs a
thousand, and the change that mattered most to the CPU load in this project
did not make anything faster — it made it happen ten times less often.

---

## Method — and how to re-run it

```
make -C mplab            # writes build/canfuel.lst as well as the hex
python tools/cycles.py   # the table below, re-derived
python tools/cycles.py --check    # what CI runs
```

`mplab/Makefile` passes `-Wa,-a`, so pic-as writes `build/canfuel.lst` with
every generated instruction, its address and its encoding. `tools/cycles.py`
counts program words per function out of that listing and costs the loops by
finding the backward branches and multiplying the body by the trip count the C
source allows.

**The script is the executable half of this document.** This file explains and
argues; the script re-derives the numbers from whatever the compiler produced
today, so the two cannot drift. It also runs in the `firmware` CI job with
`--check`, which fails the build if a scheduler slot goes over a ceiling — see
the guard rail section at the end.

**The cycle model.** On the PIC18, at `FOSC/4` (DS39977C, CLKOUT in the pin
table), one instruction cycle is `Tcy = 250 ns` at 16 MHz — 4 MIPS. Single-word
instructions take 1 Tcy, two-word instructions (`movff`, `lfsr`, `call`,
`goto`) take 2, and a taken branch or a skip costs 1 more than an untaken one.
**Counting program words rather than instructions therefore gives the cycle
count directly for straight-line code, and understates it only by the taken
branches.** Everything below is in words and is rounded up generously where a
loop is involved.

Trip counts used, all from the source and all worst case:

| Loop | Trips | Why |
|---|---|---|
| `___lldiv` | 32 | one per bit of a 32-bit divisor |
| `compute_range_km` rotate | 4 | `RANGE_BASIS_Q4`, back to whole tenths |
| `flow_push` | 4 | `FLOW_BUCKETS`, summed when one closes |
| `persist_load` | 64 | `PERSIST_SLOTS`, start-up only |
| `hal_can_receive` | 8 | bytes in a frame |
| `compute_tick` km rollover | 1 | 1 km in one tick needs 3600 km/h |

---

## What each piece costs

⚠ **This table is from before 0x605 to 0x607 and the torque rule** and is
kept for the shape of the argument; `python tools/cycles.py` prints every
function's cost in the build as it stands, and the budgets that matter now —
one received frame, each slot, the worst pass — are in *The answer: where the
margin is* and *The budgets CI enforces*, which are current.

Worst case, including everything it calls. `___lldiv` appears in ten places and
is the single most expensive thing in the arithmetic — 1,026 cycles, 257 µs,
every time a 32-bit division is written in the core.

| Function | Cycles | Time |
|---|---|---|
| `txframes_gather` (seven getters; the trip totals moved to slot 2) | 7,511 | **1.88 ms** |
| `persist_load` (start-up only) | 6,199 | **1.55 ms** |
| `compute_range_km` | 1,201 | 300 µs |
| `persist_save` | 3,165 | 791 µs |
| `compute_on_fuel` | 2,073 | 518 µs |
| `compute_tick` (with the tank sample, a kilometre rollover and the trip caps) | 2,574 | 644 µs |
| `flow_push` (worst case: the pass that closes a bucket) | 1,676 | 419 µs |
| `persist_crc16` (10 bytes x 8 bits) | 2,119 | 530 µs |
| `tank_sample` | 886 | 222 µs |
| `hal_sys_vdd_c` (plus 22 us of A/D) | 1,112 | 278 µs |
| `___lldiv`, one 32-bit division by a *variable* | 1,026 | 256 µs |
| `hal_can_send` | 644 | 161 µs |
| `decode_frame` | 542 | 136 µs |
| `mulhi_u32`, one reciprocal multiply | 300 | 75 µs |
| `hal_can_receive` | 234 | 58 µs |
| `mul_u32_u16`, one wide multiply | 161 | 40 µs |
| `hal_sys_millis` | 25 | 6 µs |
| `hal_sys_isr` (the millisecond tick) | 14 | 4 µs |

**`txframes_gather` is seven divisions in a trench coat.** Nothing in it is
slow; the core simply divides in a lot of places and this is where most of them
get exercised. It is the largest single item by a wide margin. Three
places in the build still call `___lldiv` and every one of them divides by a
*variable*, where a reciprocal cannot help: `compute_range_km` (by the basis),
`hal_sys_vdd_c` (by the A/D code) and the shared `div_round`, reached from
FuelNow, FuelAvg and the flow window.

### The tank sample stopped being a sweep of anything

It was an insertion sort over a 25-slot ring — 15,068 cycles, **3.77 ms** — then
a sweep of a 128-bucket histogram, 2,453 cycles. There is no
median at all: the refuelling rule is a first-order filter and a counter of
consecutive samples, so `tank_sample` is 1,562 cycles with no loop in it and
`compute_tick`'s worst case fell 1.26 → 0.67 ms. **The 153 bytes of RAM the ring
and the buckets held came back too.**

What the three have in common is worth stating, because it is the only
generalisable thing here: each time, the win came from asking what the number
was actually *for*. The sort produced an ordering nobody wanted, only its middle
element. The histogram produced a median nobody wanted either — the rule only
ever asks whether the level is persistently higher than it was.
`docs/firmware/optimisation.md` §8 and `docs/firmware/refuel-reset.md` carry the argument that it
is the same answer.

---

## How often each of them runs — the other half of the budget

Everything above is worst case *per call*. That answers "can a single pass
miss a deadline", which is the question the scheduler cares about. It does not
answer "how much of the machine is this using", and the two can point in
opposite directions: the most expensive function in the table runs ten times a
second, while the cheapest runs a thousand.

So: the same costs, multiplied by the rate each thing really happens at. The
frame rates are **the bus's, not a capture's** (recounted 23/12/2026): the
adapter misses three quarters of 0x480 and a fifth of 0x288
(`can-decoding.md`, *Frame periods* and question 1), and the 357 accepted
frames a second that stood here were what it caught of 479. The rest are the
scheduler's own constants.

| accepted | a second |
|---|---|
| 0x1A0 | 142.5 |
| 0x280, 0x288, 0x480 | 100 each |
| 0x320, 0x420 | 31, 5 |
| **the car's own six** | **479** |
| 0x6B4, 0x6B5 — one each in every pass of the ECU, on an image that sends them (`-tel9`) | 100 each |
| 0x6B6 — every second pass | 50 |
| 0x6B2 | 6.25 |
| **with all of the ECU's own** | **735** |

| Work | cycles each | per second | cycles/s | % of 4 MIPS |
|---|---|---|---|---|
| a CAN frame accepted: `hal_can_receive` + `decode_frame`, every arm of its switch but the status of 0x6B2, **upper bound** | 1,080 | 479 | 517,320 | 12.93 % |
| the distance step, `DIST_TICK_MS` | 1,684 | 100 | 168,400 | 4.21 % |
| the A/D, the gather and 0x600 | 9,617 | 10 | 96,170 | 2.40 % |
| 0x601 | 771 | 10 | 7,710 | 0.19 % |
| 0x480 on top of the frame: counter, totals, flow bucket | 2,077 | 100 | 207,700 | 5.19 % |
| 0x280 on top of the frame: the idle grade, the misfire window, the start watch, the 0x605 stroke count and the drive's warm sums, **upper bound** | 4,589 | 100 | 458,900 | 11.47 % |
| the millisecond ISR | 34 | 1,000 | 34,000 | 0.85 % |
| the trip totals and 0x602 | 1,582 | 1 | 1,582 | 0.04 % |
| the health gather and 0x604 | 3,325 | 1 | 3,325 | 0.08 % |
| a figure and 0x605, **upper bound** (a figure is made at most once a second, once in 64 idling strokes) | 9,800 | 1 | 9,800 | 0.25 % |
| the drive's figures and 0x606 | 5,124 | 1 | 5,124 | 0.13 % |
| 0x607 | 947 | 1 | 947 | 0.02 % |
| `persist_save` deciding not to write | 625 | 1 | 625 | 0.02 % |
| the EEPROM write, amortised over its interval | 192,000 | 1 per 20 s | 9,600 | 0.24 % |
| the knock figures on every 0x280 (version 3.0): `knock_step()`, its state copied in and out and the detector between, **upper bound** | 237 | 100 | 23,700 | 0.59 % |
| the tank sample | 890 | 1 | 890 | 0.02 % |
| the range basis, one completed km at 100 km/h | 553 | 1 per 36 s | 15 | 0.00 % |
| 0x6B4, 0x6B5, 0x6B6 accepted (after 7.0; 0x6B0 and 0x6B1 before), with `compute_on_tel()`: a frame's 1,080 and the function whole, 934, though each runs one arm of it — **upper bound** | 2,014 | 250 | 503,500 | 12.59 % |
| 0x60B (version 4.0) | 1,080 | 10 | 10,800 | 0.27 % |
| the three gestures (versions 4.0, 6.0, 9.0), **upper bound** | about 570 | 10 | 5,700 | 0.14 % |
| 0x6B2 accepted (version 5.0): any frame's and its status, 953 — the CRC, the digits, the comparison, the copy once two agree, **upper bound**; the ECU sends it every 160 ms | 1,737 | 6.25 | 10,856 | 0.27 % |
| **total** | | | **2,077,467** | **51.9 %** |

**Half of the machine is idle, by bounds that no frame reaches** — it was four fifths before
0x605 to 0x607, whose stroke count on every 0x280 is most of the difference —
and the shape of what is left is worth reading twice:

- **The 0x280 row is an upper bound, and a loose one.** `cycles.py` sums every
  branch of a function, and `compute_on_engine()` has two that run once per
  engine start and never again: the coolant conversion, a reciprocal multiply,
  and the crank time's rotate. The grade itself, `idle_grade()` with the misfire
  window (layout 2), was 924 of the 1,939 before 0x605; the stroke count and
  the drive's warm sums took the bound to 4,589. It is costed at the bound
  anyway, because a bound is what this table is for, and even there it is
  under twelve per cent -- the price of following every change of the speed
  field rather than a timer.

- **The most expensive thing in the firmware is receiving frames**, not
  arithmetic. Nine per cent of the CPU, thirteen with the ECU's own frames, is `hal_can_receive` and
  `decode_frame`, and most of `hal_can_receive` is the `ECANCON` access-bank
  window — a hardware protocol to be followed, not a calculation to be
  improved. That is a healthy place to have ended up: what is left is what
  cannot be optimised away.
- **The distance step takes 4.2 %**, and it used to be **fourteen**.
  Not because the arithmetic changed but because it now runs a hundred times a
  second instead of a thousand — `DIST_TICK_MS`, which exists for correctness
  and bought this as a side effect.
- **Slot 0 takes 2.4 %**, and 41 % of it is three `___lldiv` calls that
  divide by a variable. That is the only large item left with an obvious
  shape, and it is deliberately not being chased: `docs/firmware/optimisation.md`
  explains why a run-time reciprocal costs more than the division.
- **The EEPROM write is 0.24 % of the CPU** and half of this document. That is
  the right ratio for something that blocks for 48 ms: it is not a load
  problem, it is a latency problem, and latency is what the rest of the page
  is about.

### How fast the loop actually goes

The passes-per-second figure follows from the table rather than being measured:
whatever the work above does not consume is spent going round doing nothing, so

```
passes/s = (4,000,000 - 1,587,283) / (cycles per idle pass)
```

The idle pass is the floor of the loop — `hal_sys_watchdog_clear` (2),
`hal_sys_millis` (29), `hal_can_receive` returning on an empty FIFO (13,
measured as nine words to its first `return`), `compute_tick` finding neither
step elapsed (~100), and the two 32-bit slot comparisons (~20). About **165
cycles**, which gives **about 14,600 passes a second, one every 68 µs**.

`timing.md` used to quote 450 cycles and ~8,800 passes for the same thing, and
that figure is kept as the conservative end rather than deleted: it is what the
loop costs if every pass finds a frame waiting. **The truth is between 7,400
and 14,600 passes a second depending on the traffic**, and nothing in the
design depends on which — the FIFO is drained every pass either way, against
frames arriving at 479 a second, 735 with the ECU's own.

---

## Every ceiling in one place

The budgets below are about time. These are the other limits — the ones that
are not deadlines but walls, where the failure is a wrong number or lost data
rather than a late frame.

| What | Limit | Where we are | Margin |
|---|---|---|---|
| **ECAN receive FIFO** | 8 buffers = 16.7 ms of the car's first six; 10.9 ms with the ECU's own four; **9.1 ms** with the wheels' 0x4A0 too (version 10.0) | worst ordinary pass 8.6 ms, 10.8 ms at the limit of what can coincide (*The answer: where the margin is*) | **1.06×; past it at the limit, by 1.7 ms** |
| **watchdog** (`WDTPS` 512) | 2.048 s | longest possible pass ~58 ms | 35× |
| **fuel counter**, mod 32768 µl | 0.68 l/s during any blind gap | ~0.003 l/s at full throttle | 200× |
| **flow bucket** (`uint16` µl and ms) | 65,535 each | ≤ 1,250 ms and ~3,750 µl | 17× |
| **`total_mm`** | wraps at 4,295 km | reset at `TRIP_MAX_MM` = 2,000 km | 2.1× |
| **`total_ul`** | wraps at 4,295 l | reset at `TRIP_MAX_UL` = 400 l | 10.7× |
| **EEPROM endurance** (D120, 100 K min) | 64 slots × 100 K = 6.4 M writes | 3 writes/min | **4.1 years of engine-on time**, ~97 calendar at 1 h/day |
| **transmit buffers** | 3 | 2 frames per 100 ms, ~230 µs each | 200× |
| **program memory** | 32,768 B | `README.md`'s generated block | all but full: the wall that matters now |
| **RAM** | 3,649 B | `README.md`'s generated block | about a fifth used |
| **`now_ms`** | wraps after 49.7 days | unreachable: the board is on switched 12 V | — |

Two of those rows are not margins but decisions, and both were taken on
The trip caps exist because nothing else clears the accumulators
but a detected refuelling, and a failed tank sender would otherwise walk
`total_mm` into its wrap. `config.h` argues them.

---

## The three budgets

### Every pass of the loop

| | Cycles | Time |
|---|---|---|
| `hal_sys_watchdog_clear` + `hal_sys_millis` | 26 | 7 µs |
| FIFO drain, 8 frames: two 0x280, one 0x480, one 0x6B2, four of the ECU's own | 25,900 | 6.48 ms |
| FIFO drain as an ordinary worst pass finds it: one 0x280, one 0x480, one 0x6B2, the ECU's own three | 16,700 | 4.16 ms |
| `compute_tick`, moving, no tank sample | 1,684 | 421 µs |
| `compute_tick`, standing, with the tank sample | 2,574 | 0.64 ms |

A **typical** pass is none of that: the FIFO is empty, the distance step has
not elapsed and `compute_tick` returns almost immediately. **How fast the loop
actually goes is worked out above**, in *How often each of them runs* — between
7,400 and 14,600 passes a second depending on how much traffic each pass finds,
which is one every 68 to 134 µs.

That number matters twice. The FIFO is drained 8,800 times a second against
frames arriving at 479 to 735 a second, twelve times and more, the margin
`CLAUDE.md` claims for polling over interrupts, now counted rather than
asserted. And **88 passes out of 89 skip the distance arithmetic entirely**,
because `compute_tick` integrates on `DIST_TICK_MS` = 10 ms rather than on
whatever delta it happens to be handed.

⚠ **That gate is not a cycle count, it is the correctness of the distance**,
and the two are easy to confuse from here. Integrating on every pass means a
one-millisecond delta, and `v × 1 ms / 3600` truncated to whole millimetres
loses 6.4 % of the distance at 50 km/h and all of it below 3.6 km/h. The
remainder is carried across steps so nothing is lost at all. `config.h`
carries the arithmetic and `docs/firmware/optimisation.md` §6 the story; the cycles
below are a side effect of a fix, not the reason for it.

The side effect is still the largest single one in the firmware. The path used
to run about 1,000 times a second at ~550 cycles — **14 % of the CPU** — and
now runs 100 times a second at ~700, which is 1.8 %. Computing the remainder
costs a multiply, so `compute_tick`'s *worst case* went **up** on its own
account (1.21 → 1.26 ms) and only came down again when the tank median went;
that is the honest way round, because the table above is per call and what
changed here is how often the call does anything.

### The transmit slots

One frame leaves every `TX_SLOT_MS` = 20 ms (25 ms until version 4.0) and
never two together, for the reason `src/config.h` gives: a receiver with two
buffers loses whichever of ours lands third on the wire. So every frame has
a slot of its own to cost — the slots ≡ 0 mod 5 (0x600 with the A/D and the
gather), ≡ 1 (0x601 with the tyres' tenth, version 10.0), ≡ 3 (0x608 with the tenth's lambda, version 3.0),
≡ 4 (0x60B, version 4.0), and of the ten ≡ 2: 2 (0x602 with the trip
divisions), 7 (the ECU frame's second and 0x604), 12 (0x605), 17 (0x606), 22 (0x607), 27 (`persist_save`), which transmits
nothing, and 42 (0x609); 32, 37 and 47 are free (the drive record's
write until 4.0, 0x603 until 10.0, 0x60A until 4.0) — and **each is measured against the same 20
ms**.

**Their costs are *The budgets CI enforces*, below**, generated by
`python tools/cycles.py` from the build; a hand-written copy here went stale
with 0x605 to 0x607 and was dropped (18/12/2026). The dearest is slot 7,
where the ECU frame's second closes (version 3.0). Every slot is a small fraction of its 20 ms. **The EEPROM
write is the exception that is not a slot's arithmetic**: about 48 ms for
the trip record in slot 27, at most three times a minute, never in the
middle of a full-throttle pull (version 3.0). Until version 4.0 the drive
record wrote too, about 40 ms in a slot of its own at most once in five
minutes. A write now outlasts two slots instead of one: the slots after it
are late, never sent together (`main.c`: missed, not caught up).

Two things follow from the arrangement rather than from the arithmetic:

- **The trip divisions are in slot 2 and not slot 0.** They are computed once
  a second for a frame that goes out once a second, rather than ten times for
  nine throwings-away.
- **The EEPROM write is in a slot that transmits nothing**, which is slot 27
  at 540 ms. Wherever it sat it would block for 48 ms; in a slot that had just
  queued a frame it would also push the next one onto the heels of the one
  after, which is the whole thing this schedule exists to prevent.

---

## The answer: where the margin is

Stacking every worst case that can genuinely land in the same pass
(recounted 30/12/2026 on version 10.0's tree, from `tools/cycles.py` on its
build, which prints both lines):

```
                                 ordinary     at the limit
FIFO drain                        5.12 ms       7.36 ms   (below)
compute_tick, with the tank       0.66 ms       0.66 ms
the worst single slot (slot 7)    2.80 ms       2.80 ms
                                 --------      --------
worst pass without an EEPROM write  8.6 ms       10.8 ms
the EEPROM pass (slot 27's write)                ~58 ms
```

**The drain**: ordinary, one 0x280 (1.91 ms, the torque rule's bound), the
ECU's 0x6B4, 0x6B5 and 0x6B6 (1.35 ms the three: each runs its own arm of
`compute_on_tel()`, the tool counts the function whole), one 0x480 (0.89 ms),
one 0x6B2 (0.63 ms) and **one 0x4A0 (0.34 ms), the wheels' of version 10.0**; at the
limit a full FIFO of the dearest: two 0x280, one 0x480, one 0x6B2 and four of
the ECU's own. **7.0 stood at 8.0 and 11.5 ms** (the same tool on its build): 0x6B0's page held four
cylinders at once, so the function had two loops, and it is cheaper now
though the frames are a quarter more.

**10.0 reads the wheels, 143 frames a second more, and pays for them here.** The
FIFO holds 9.1 ms of the traffic now, not 10.9: the ordinary worst pass (8.6 ms)
still fits, and its ceiling is set just under that, at 9.0. **At the limit it does
not** — the dearest slot, the tank's sample and two of each dearest frame in one
pass, every branch of every function counted — and up to two frames can then be
lost, where 9.1 stood 0.4 ms inside on an average spacing. Accepted: a lost frame
of the wheels' is nothing at all (one is read in fourteen), one of the ECU's a
moment missing from a mean, a lost 0x480 nothing (its counter is a difference),
and the bench and the scheduler's tests on recorded drives show none.

**Version 3.0's specification asked for under 6 ms at the limit, and this
build does not meet it** (10.8 ms; 10.7 then). The stroke count left the 0x280 path
(3.35 ms a frame to 1.76), but the ECU's frame came into it and its second
closes in slot 7: four 32-bit divisions for the cylinders' means, now the
dearest slot. What it would cost: by the specification's own figures
(aqyecu's `proposals.md`, F2), nine frames arrive inside 9.0 ms in one
moment in a hundred, so a pass at the limit — itself a coincidence of the
dearest slot with two of each dearest frame — can lose one. **A lost frame
shows** as `LED_CAN` blinking for 1.5 s (JP1; it was counted on 0x603 until
10.0), and by 0x6B4's own counter;
a lost frame of the ECU's own is a moment missing from a mean, a lost 0x280 a step
of the idle grade. Read both in the car before deciding whether the slot
should be split (the means in slot 7, the window in another) — a
decision, not a requirement met.

**Superseded — 3.0 as first cut (18/12/2026), with the stroke count:**

```
                                 ordinary     at the limit
FIFO drain                        4.49 ms       8.45 ms   (1 or 2 x 0x280, each 3.35 ms bound)
compute_tick, with the tank       0.66 ms       0.66 ms
the worst single slot (slot 10)   2.57 ms       2.57 ms
                                 --------      --------
worst pass without an EEPROM write  7.7 ms       11.7 ms
```

**Only one slot can land in a pass, and that is why this got shorter rather
than longer.** The fast and slow slots used to coincide once a second and
their costs stacked; now the scheduler runs at most one of five branches per
pass. Spacing the frames out for the receiver's sake took the worst pass from
6.52 ms to 5.13 ms as a side effect, before the receive path grew.

Every figure here comes from `tools/cycles.py` against a real build. **The same
pass measured 18.72 ms before the optimisation work**, all of it on
all measured with this tool, so the two compare like with
like:

| | worst pass |
|---|---|
| before any of it | 18.72 ms |
| tank median: sort -> histogram | 13.72 ms |
| constant division: `___lldiv` -> reciprocal | 11.67 ms |
| multiplication: `___lmul` -> byte products | 8.21 ms |
| the distance step, and two gathers moved | 8.02 ms |
| the tank median -> a filter and a counter | 7.43 ms |
| the flow ring -> four buckets | 7.18 ms |
| the 30 km range window -> a filter | 6.73 ms |
| two of our own divisors -> shifts | 6.50 ms |
| the trip caps, two compares per step | 6.52 ms |
| one slot a pass | 5.13 ms |
| 0x605 to 0x607, the torque rule, the mark, the knock figures (version 3.0 as first cut) | 7.7 ms (11.7 at the limit) |
| the ECU's own frame in place of the stroke count (version 3.0, 19/12/2026) | 7.4 ms (10.7 at the limit) |
| the status of 0x6B2, the gestures, the knocks as steps (4.0 to 7.0) | 8.0 ms (11.5 at the limit) |
| the frames 0x6B4 to 0x6B6, a cylinder a frame (after 7.0) | 7.7 ms (10.1 at the limit) |
| the settled idle (7.5) and the idle's air, 0x6B6's page 2 (8.0) | 7.8 ms (10.2 at the limit); 8.0 and 10.4 with `memset()` counted |
| the third gesture and Learn's four digits (9.0) | **8.1 ms** (10.5 at the limit) |

What changed and why is `docs/firmware/optimisation.md`.

Against the two deadlines:

- **The 100 ms transmit cadence.** An 8.1 ms pass leaves a **12× margin**
  (9.5× at the limit), where before the optimisation it left 5.3×. The
  EEPROM pass leaves 1.7×, so 0x600 and 0x601 arrive up to 58 ms late three
  times a minute and the
  display sees a gap of about 156 ms instead of 100 ms. Nothing reads a period,
  so this is invisible.
- **`RX_POLL_MS`, the 10 ms the FIFO must not fall behind by.** The worst
  ordinary pass is **8.6 ms and fits inside it**; at the limit, 10.8 ms, it
  does not, as it did not before the optimisation — it was 18.72 ms, then
  11.67, then 8.21, then 6.52. That was always survivable, because
  the constant is a conservative statement of intent and the FIFO's depth is
  the real limit: eight buffers against 8.8 frames per 10 ms is **9.1 ms of
  blindness before anything is lost** (16.7 without the ECU's own frames and
  the wheels'). It is simply no longer a number that
  needs explaining away. The EEPROM write does overflow the FIFO, which is
  analysed in `main.c` and is harmless: the fuel delta is modulo-32768 so a gap
  costs nothing, and distance is integrated against the clock rather than
  against frame arrivals.

The millisecond ISR is 3.5 µs every 1 ms — **0.35 % of the CPU** — and it is
the only interrupt in the firmware.

**Nothing here needs changing.** The arithmetic is three orders of magnitude
away from the clock rate; the only thing on this page that is measured in
milliseconds rather than microseconds is the EEPROM, and that was designed for
in `main.c` before this analysis existed.

---

## What actually happens to the bus during a long pass

Worth being precise about, because "the MCU is busy for 48 ms" sounds like it
should be much worse than it is.

**The CPU is not what receives frames.** The ECAN module has its own protocol
engine: it clocks bits off the wire, matches them against the six hardware
filters, acknowledges what it accepts and writes it into the FIFO, all with no
software involved at all. While `hal_eeprom_write()` sits polling `WR`, the
module carries on doing exactly that. Nothing about a busy CPU is visible on
the bus.

So the sequence is:

1. **The first eight accepted frames are buffered.** The FIFO is eight deep
   (Mode 2, §27.4.3), and our first six identifiers arrive at **479 a second**,
   one every 2.1 ms, with the ECU's own at 735, and with the wheels' (version
   10.0) at **878**, one every 1.1 ms (*How often each of them runs*). Eight
   buffers is therefore 16.7 ms of storage, 10.9, or **9.1**.
2. **After that, further frames are dropped.** Not queued anywhere: each buffer
   has an `RXFUL` bit, and DS39977C is explicit — *"As long as RXFUL is set, no
   new message will be loaded and the buffer will be considered full."* The
   module sets `RXBnOVFL` in `COMSTAT` and the message is simply lost.
3. **The bus does not notice.** A full receive buffer is not one of the five
   error conditions in §27.14 — bit, acknowledge, form, CRC and stuff — so no
   error frame is generated, and the frame is still acknowledged. The overflow
   is a local status bit and nothing more. **We lose data; the car does not.**
4. **The FIFO refills from empty** the moment the loop comes round again and
   `hal_can_receive()` drains it, which takes 59 µs a frame.

### What is actually lost, and when

Two cases, and only one of them loses anything. Both are the current code;
the columns beside them are the same arithmetic against the code as it stood
before the optimisation work, measured with this same tool so
the two are comparable.

| | before | now | the FIFO holds |
|---|---|---|---|
| worst pass, no EEPROM write | 18.72 ms | **8.6 ms** (10.8 at the limit) | 16.7 ms then, 9.1 ms now |
| headroom before anything is dropped | none (−2.0 ms) | **0.5 ms** (none at the limit, −1.7) | |
| worst pass **with** the write | 66.72 ms | **~58 ms** | |

**Outside the EEPROM write, nothing is dropped now in an ordinary worst pass**
— on an average spacing: the ECU's frames come in a burst, so one that meets a
burst can lose a frame, and a pass at the limit up to two (*The answer: where
the margin is*, *The drain*). The code before the optimisation
could overflow in an unlucky pass. **Until 23/12/2026 this section reckoned
with 22 ms and 14.7 ms of headroom**, on the adapter's count of the bus.

**During the write, both versions drop frames**, because the ~48 ms of D122
dominates everything the CPU does. In the ~56 ms the loop is away, less the
eight the FIFO holds, shared out by rate:

| Frame | per second | the car's six alone | with the ECU's own |
|---|---|---|---|
| 0x1A0 speed | 142.5 | 5.7 | **6.4** |
| 0x280 engine | 100 | 4.0 | **4.5** |
| 0x288 coolant | 100 | 4.0 | **4.5** |
| 0x480 fuel counter | 100 | 4.0 | **4.5** |
| 0x320 tank | 31 | 1.2 | **1.4** |
| 0x420 oil | 5 | 0.2 | **0.2** |
| 0x6B4, 0x6B5 | 100 each | — | **4.5** each |
| 0x6B6 | 50 | — | **2.3** |
| 0x6B2 | 6.25 | — | **0.3** |
| **total** | **479 / 735** | **~19** | **~33** |

The loss is dominated by the EEPROM and no amount of arithmetic will change
that.

### One EEPROM write since version 4.0

From 22/11/2026 to version 3.0 there were two records: the trip record in
slot 22 and the drive record of the previous drive (0x60A) in slot 26, ten
bytes, ~40 ms, at most once in five minutes; they could not run back to
back, since `main.c` serves one slot a pass and misses rather than catches
up, so each was its own gap with the FIFO empty at its start. **Version
4.0 dropped the drive record with 0x60A** (`changelog.md`): the trip
record's gap, tabled above, is the only one.

⚠ **4 ms a byte is D122's typical, and D122 has no maximum** (DS39977C
Table 31-1: "—, 4, —"). Every gap on this page is typical, not guaranteed; a
part that writes slower loses proportionally more frames in the same
slot, and nothing else.

None of that costs anything, which is the analysis already written out in
`main.c` and is worth repeating here because this is where the numbers are:

- **the fuel counter** delta is `(new − old) mod 32768`, so a gap costs
  *nothing at all* — the next 0x480 accounts for every microlitre burned during
  the write, including any frames that never arrived;
- **distance** is integrated from speed against the millisecond clock in
  `compute_tick()`, not against frame arrivals, and that clock keeps running
  because `hal_eeprom_write()` restores `GIE` the instant the unlock sequence
  is over;
- **everything else** — rpm, tank, temperatures — is a last-known-value that is
  48 ms stale, against a tank float that sloshes by nine litres and a coolant
  temperature that moves in minutes; the torque filter steps on the time since
  the last 0x280, so a gap is a longer step, not a wrong one;
- **the knock figures would not have been free**, and so they are not
  exposed: they take neighbouring 0x280 frames for neighbours, and a frame lost
  inside a pull can lose a knock or make one. Simulated on seven drives of
  aqyecu's corpus with the writes at 80 phases each, a drive read one knock
  more or fewer at a few phases and DrvRetard once two bits high. **Since
  version 3.0 neither record is written while the pedal is on the floor**
  (`main.c`, `PULL_RUNNING`): the save waits for the lift, a few seconds at
  most, and `test_scheduler.c` holds the figures under the writes to the
  replay's, bit for bit;
- **the idle's figures** (IdleHealth, Misfires, the cylinders) do see the
  gap at a standing idle, where the writes are not held: a lost 0x280 is at
  worst a stroke filled with a step of zero, and `test_scheduler.c` holds the
  cylinder frame within two per cent of a stroke of the uninterrupted replay.

`main.c` then clears the overflow flag, because an overflow we caused
deliberately, three times a minute, is not a fault worth putting on an LED.

The **ordinary** worst pass, 8.1 ms, and the worst at the limit, 10.5 ms, are
inside the 9.1 ms the FIFO holds on an average spacing, so outside the EEPROM
write a frame is lost only where the limit meets a burst; the ordinary one is also inside `RX_POLL_MS`.

---

## How much of the bus the converter takes

**A sixth of the bus is the car's, and the converter adds about one
percentage point to it** (version 4.0). Measured, not estimated, by `tools/busload.py`
on the two `_z1` captures that carry every identifier on the bus:

```
python tools/busload.py test/fixtures/09_idle_60s_z1.txt
python tools/busload.py test/fixtures/17_drive_property_z1.txt
```

| | frames/s | warm idle, `09` | driving, `17` |
|---|---|---|---|
| the car alone, as the adapter caught it (the bus itself: about 910 and 21.6 %, below) | about 700 | about 16.2 % | about 17.0 % |
| + 0x600–0x602, 0x604 (to 21/11/2026) | 22 | + about 0.5 % | + about 0.5 % |
| + 0x600–0x602, 0x604–0x607 (from 22/11/2026) | 25 | + about 0.6 % | + about 0.6 % |
| + 0x600–0x602, 0x604–0x609, 0x60B (version 4.0; 0x600, 0x601, 0x608, 0x60B ten a second) | 46 | + about 1.1 % | + about 1.1 % |
| the worst stuffing an 8-byte frame can carry, all 46 | 46 | under 1.3 % | the same |

0x605, 0x606 and 0x607 (22/11/2026) added three frames a second to
twenty-two, so about a tenth of a percentage point. Version 3.0 added 0x608
ten a second and 0x609 and 0x60A once; 4.0 dropped 0x60A and added 0x60B ten
a second: the converter is about one frame in sixteen on the bus.

**How it is counted.** Every captured frame is put on the wire bit by bit —
its header, data and CRC-15, the stuff bit after every five equal bits,
delimiters, EOF and intermission — and the total over the capture's span
is the load against 500 kbps. The car's traffic is about seven hundred
frames a second, its heaviest identifiers 0x1A0 and 0x4A0. **The
converter's frames are not in any capture** — the MFD and the USBtin are
one or the other — so they are added from the schedule above (*The
transmit slots*): 0x600, 0x601, 0x608 and 0x60B ten times a second, 0x602,
0x604 to 0x607 and 0x609 once, each 8 bytes, stuffed
like the capture's own 8-byte frames. Even at the worst stuffing an 8-byte
frame can carry, the converter's share stays under 1.3 %.

**What it means.** Load is not what hurts a CAN bus — arbitration
serialises any load into delay — but a bus far from full keeps every
frame's wait short, and this one is about four-fifths idle. The converter
does not move that. What it could hurt is a receiver, not the bus: hence
one frame per slot, never a burst (*The transmit slots*).

**Two limits, honestly.** The capture is a floor: a frame the USBtin
missed is load the car still carried. And the converter's identifiers,
0x600 to 0x60B, are higher than every identifier in the captures, so on
arbitration the lower identifier wins and the converter loses to every
frame of the car's: it waits for the car, never the other way.

### Inside the average — silences and bursts

```
python tools/busload.py --bursts test/fixtures/17_drive_property_z1.txt
```

At the adapter's one-millisecond resolution, on `09`, `11` and `17` alike:

- **The bus is never quiet for long**: the longest gap between two frames
  is about 7 ms, though about half of all milliseconds hold no frame at
  all. The car's fastest frames come about every 10 ms and nothing lets
  the bus rest longer.
- **The densest moments**: at most three frames in one millisecond, about
  two-thirds of it; no millisecond in six minutes of driving over 80 %.
  Over longer windows the peak falls fast — about half over 2 ms, about
  two-fifths over 5 ms, about a third over 10 ms, about a quarter over
  25 ms, to the average over 100 ms, a sixth of the bus by the capture.
- **What one of our frames does there.** A frame on the wire is never
  interrupted, so a car frame that becomes ready while ours is being sent
  waits for its end: at most one frame time, about a quarter of a
  millisecond at the worst stuffing, and at most once per transmit slot,
  since the converter never sends two together. Landed in the car's
  densest millisecond, the worst-case frame still fits it. That wait is
  the same the car's own frames impose on each other whenever two or three
  share a millisecond, which they do in about a fifth of all milliseconds — so
  the converter adds jitter of the size already there, to under one car
  frame in eighty (the share of the time ours are on the wire), and no load the bus could feel.
- **The worst wait, counted.** An 8-byte frame is 44 + 64 bits, at most
  24 stuff bits, and 3 of intermission: 135 bits, 270 µs at 500 kbps
  (`busload.py` prints it). Ours lose every arbitration (*Two limits*
  above), so a frame of ours that fails — an error, a lost arbitration —
  is retried only behind every car frame already waiting: no car frame
  waits for two of ours. A bus error during ours adds at most an error
  frame, 6 to 12 bits of flag, 8 of delimiter and 3 of intermission, about
  46 µs; the same error in a car frame costs the car the same.
- **A converter gone wrong** cannot hold the bus: the MCP2562 disables
  its drivers on a TXD held low (DS20005167C §1.5, *Permanent Dominant
  Detection*), after tPDT, given only as 1.25 ms **typical** (§2.3 *AC
  Characteristics*, parameter 11) — so not a guaranteed bound, only the designed one; and a
  node whose transmissions keep failing takes itself off the bus by CAN's
  own fault confinement.

**These are floors, and the densest milliseconds most of all.** The
adapter's MCP2515 has two receive buffers and lost the third frame of a
fast burst on the bench (`src/config.h`, *timing*), so the moments that
matter here are the ones most likely undercounted. A frame more in the
densest millisecond would not change the conclusion: one quarter-
millisecond wait, once per slot.

**How much is undercounted** (`busload.py --catch`, 23/12/2026): of the ECU's
burst the adapter took in 94 to 96 % of 0x280, 76 to 84 % of 0x288, 63 to
75 % of 0x488 and 18 to 26 % of 0x480, and 91 to 92 % of 0x1A0. By the
periods of `can-decoding.md` the car sends about 910 frames a second, not 700
to 730, so its true load is about 21.6 % where the table says 16 to 17
(*reasoned*: the same bits a frame, by the frames missing), and the burst of
four in a millisecond is the rule, not the exception.

---

## The one number that is not bounded

The 48 ms above is **twelve bytes at the 4 ms of DS39977C Table 31-1, D122**,
and D122 reads `-- 4 --` ms. It is a typical with **no maximum at all**.
Section 8.4's prose says the write time "will vary with voltage and
temperature, as well as from chip-to-chip" and refers the reader to "Parameter
D122 ... for exact limits" — and D122 has none.

So 48 ms is what to expect and not what to design against. What makes that
tolerable is that nothing downstream of it is a deadline: the watchdog is
2.048 s, forty times the typical write; the FIFO overflow it causes is
harmless; and a late frame is invisible to the display. If a part ever wrote
slowly enough to trip the watchdog, the record would have to take sixteen times
its typical time.

---

## The guard rail

`python tools/cycles.py --check` runs in the `firmware` CI job, which is the
only one with XC8 and therefore the only one that can. It fails the build if
any of these goes over its ceiling:

| Budget | Now | Ceiling |
|---|---|---|
| one received frame, decoded and accumulated | 1.91 ms | 3.6 ms |
| `compute_tick`, worst case | 0.66 ms | 1.0 ms |
| slots ≡ 0 mod 5: the A/D, the gather and 0x600 | 2.42 ms | 3.6 ms |
| slots ≡ 1 mod 5: the tyres' tenth and 0x601 | 0.42 ms | 0.8 ms |
| slots ≡ 3 mod 5: the tenth's lambda and 0x608 | 0.98 ms | 1.5 ms |
| slots ≡ 4 mod 5: the four gestures and 0x60B (or 0x6B8) | 0.60 ms | 0.9 ms |
| slot 2: the trip totals and 0x602 | 0.40 ms | 1.2 ms |
| slot 7: the ECU frame's second and 0x604 | 2.80 ms | 4.0 ms |
| slot 12: 0x605 | 0.71 ms | 1.2 ms |
| slot 17: 0x606 | 0.50 ms | 1.5 ms |
| slot 22: 0x607 | 0.39 ms | 1.0 ms |
| slot 27: `persist_save`, excluding the EEPROM write | 0.81 ms | 1.2 ms |
| slot 42: the drive's figures and 0x609 | 1.62 ms | 2.0 ms |
| the worst ordinary pass, no EEPROM write | 8.57 ms | 9.0 ms |
| the worst pass at the limit, no EEPROM write | 10.81 ms | 12.0 ms |

**The tyres (version 10.0) raised two ceilings, and that is intended**: 0x601's
slot from 0.5 to 0.8 ms, for the tenth of a second's sums of the four wheels
stand in it, the cheapest slot there was; the ordinary pass from 8.5 to 9.0, for
the frame that brings the wheels, 0x4A0, is counted in it. The knocks counted by
the ECU, the window of 0x604 gone and 0x603 with it took more than the rest
added. Slot 27 writes the tyres' eight bytes, about 32 ms, in the trip record's
place whenever they changed: a window's end, every 4.7 km while they are taught,
and later only as a verdict turns.

(Version 9.0's tree, 25/12/2026, stood at 8.10 and 10.50 ms; the paragraph
below. Version 8.0's, the
same day, 7.83 and 10.21 ms: the idle's air, 0x6B6's page 2, is 0.05 and 0.09 ms of the two passes, which stood at 7.78 and 10.12 ms on 7.5's and at 7.74 and 10.06 on the tree that first read 0x6B4 to 0x6B6, 23/12/2026. Before that: version 4.0 as cut last on 19/12/2026, with the clearing gesture, the
working copies of `optimisation.md`, section 13, which took the
received frame from 1.84 ms and the two passes from 7.90 and 11.51 to 7.75
and 11.22, and the status of 0x6B2 (below), which put 0.17 and 0.19 ms of
them back; and 0x605's five seconds (version 5.1, below), which took
0.09 ms out of slot 7 and put 0.42 ms into slot 12;
`python tools/cycles.py` prints the same from
the build. The paragraphs below are the history of the receive ceiling:
the stroke count they argue for left with version 3.0, and the receive
path is now the torque rule's and the ECU frame's.)

**The third gesture and Learn's four digits (version 9.0) raised two
ceilings, and that is intended.** The gestures' slot went from 0.5 to
0.9 ms: it carried two, now three, and the frame a gesture sends is the
dearer of the two it can end in. The ordinary pass went from 8.0 to 8.5,
and most of what took it there is not new work: **`memset()` stood among
the branches that are no loops and was counted as one trip**, about 4 µs a
byte left out — found because 9.0 uses more of it. Counted, 8.0's own tree
is 7.98 and 10.36 ms (the gestures' slot 0.51, over its own ceiling); 9.0
adds 0.12 and 0.14 to that: 0.06 in slot 7, where 0x604's bytes are copied
by a `memcpy()` that costs time and gives room (`optimisation.md`, section
14), the rest three bytes more read in `decode_frame()`, which the tool
counts on every frame of the pass. The limit that matters stands clear of
both: the FIFO's 10.9 ms.

**0x605's window (version 5.1) is moved in slot 7 and averaged in slot
12.** Slot 7, where the second closes, stores the second's sums of words
and their counts in a ring of `TEL_SHOW_S` rows; `compute_tel_rough()`,
called four times by 0x605's gather in slot 12, sums the window's rows and
divides — four divisions a second in the slot that sends the figure, not
in the dearest one. The second's own mean (the windows of 0x604 and 0x609)
goes through the same `rough_mean()` with its input file-static
(`optimisation.md`, section 12); written out in slot 7 instead it was
0.1 ms cheaper there and some 380 bytes dearer, and through two arguments
it was 0.2 ms dearer and over the ordinary pass's ceiling. The ceilings
did not move.

**The status of 0x6B2 (version 5.0) is a fourth kind of frame, and the
dearest of those the core only decodes**: 0.24 ms of `cyl_status()` on top
of any frame's 0.27 — the CRC over its eight bytes, four bytes into their
digits, the comparison with the status before, and since E13 (after 6.0)
the copy of the four two agreed on, 0.08 ms of it at the tool's bound of
eight trips a `memcpy()`; 0.15 ms before. It comes once in 160 ms and
nothing follows it (no `compute_on_*`), so the bound of one received frame
is still 0x280's; in the two passes it takes the place of one of the
frames that were only decoded, the one the limit holds as well. **The CRC
is computed a byte at a time with no loop over its bits** (`decode.c`):
bit by bit the same count gives 0.43 ms a status, and the ordinary pass
8.2 ms, over its ceiling. The ceilings did not move.

**The knocks as the ECU's steps (after 6.0) put 0.05 ms into the ordinary
pass, to its ceiling: 8.00 ms** (7.95 before; 11.55 ms at the limit).
`compute_on_tel()`'s switch is costed four times over, so each word of
page 2's rule counts four cycles: a counter of page 0s at the load, a
wait of a second before a step counts (190 bytes more than the program
memory had), the rule in a function of its own and the pull's largest
found once after the loop were each tried and were dearer or no
cheaper; what stands is one test on the rise's size, a bit a page 0 for
the load, and no test of `rhave` (Knocks is "not known", over its most,
until the first page 2). The ceilings did not move — **and the next
word in that switch needs one taken out of it**.

**The whole drive's misfires (version 7.0) are added up in slot 7, and the
ordinary pass came down to 7.97 ms** (11.52 at the limit; slot 7 3.00). As
written first, with `sat_u8()`, it was 8.02 and over. What paid for it is
the same loop's saturating sum of each cylinder's drive count, which read
the cell through the pointer three times and now reads it once
(`compute_tel_second()`). Adding the four up in slot 42 instead, out of
0x606's getter, did not fit the program memory. The ceilings did not move.

**The cylinder frame (22/11/2026) raised the receive ceiling from 1.0 to
1.5 ms, and that is intended.** 0x605's stroke count has to run on every
0x280 — a change of engine speed is a stroke, and a stroke skipped is a
cylinder misnamed — so it sits in the receive path, where the tool counts
every instruction of `cyl_track()`, both arms of each `if`, and all three
commits a frame can make. Since 18/12/2026 it also carries the camshaft's
mark (a subtraction and an addition a stroke, a round's decision once in
256 strokes) and folds a sub-block into the running mean once in 64 idling
strokes. That is an upper bound on a path that is far shorter on almost
every frame. The one expensive piece, making four sums into four
deviations, is **not** in the receive path: `compute_cyl_update()` does it
in slot 10, at most once a second.
The drive summary of 0x606/0x607 added a little more to the same path —
a warm second's `IdleHealth` sample (one every two seconds since 7.5) and three sums — and its divisions run
in slot 34, once a second. **The drive record's EEPROM write** — ten bytes,
40 ms of blocked receive, at most once in five minutes in slot 26 — went
with 0x60A in version 4.0.

**The torque rule of 2/12/2026 raised the receive ceiling from 1.5 to
3.6 ms, and that is intended.** Its filter has to see every 0x280 — the
filter's step is the time since the last one — so `torque_step()` sits in the
receive path, and the tool counts all of it on every frame: the pedal, the
target with every arm, the filter, **and the publish**, which runs once in 250
ms (`TORQUE_PUBLISH_MS`), one 0x280 in 25, and carries the three constant
divisions (Nm, the power, kW). The frames that do publish are moving-car
frames, on which the idle grade and the start watch, the other two large
pieces of the same path, return at their gates; so the figure is an upper
bound twice over. Against the FIFO it is still small: 2.55 ms against
the 16.7 ms eight buffers held of the traffic of that day (10.9 ms with the
ECU's own frames since). The ceiling
followed the rule below, about 1.4x over the count as it then stood.

**The camshaft's mark (18/12/2026) and the knock figures (version 3.0, the
same day) used that margin up, and the ceiling was not raised**: the bound
is 3.35 ms of the 3.6. The knock figures are `knock_step()` on every 0x280 —
the nine bytes of its state copied to a working copy and back, and between
them a detector of a few compares, 237 cycles with every arm counted
(`optimisation.md`, *State through a pointer*, for why the copy). The bound
is now over one frame of traffic, which it may be: it is paid on 0x280
alone, 100 of the 479 frames a second, the others cost 0.2 ms,
and no frame takes every arm at once. **The next thing added to this path
has to make room in it or argue for a higher ceiling here.**

**The ceilings sit about 1.5x above what the code costs today**, and they have
come down as the algorithms underneath them got cheaper: 1.4 -> 1.0, 1.7 -> 1.0
and 5.2 -> 3.6. A ceiling that can never be hit is not a gate, so they follow
the code down. **The four slot budgets are also a check on the schedule and not
only on the cost**: a slot that suddenly needs a bigger ceiling has usually
grown a second job, which is exactly what one frame per slot forbids. The hardware has far more headroom
than this — the numbers above in *The answer: where the margin is* are the real
limits — but these are a regression alarm, and an alarm set beyond anything
that can happen is decoration.

There is enough room for an honest change and not enough to hide a millisecond
arriving by accident. If a cost is intended, raise the ceiling in
`tools/cycles.py` and say why here. That is the whole protocol.

**What the script cannot do**, and it says so in its own header: it is not a
sound WCET analyser, and it has never been checked against a stopwatch. It
cannot see how often a branch is really taken, and it costs a nested loop as
outer x inner, which overstates a triangular one.

**What it will not do any more is measure the past.** Loop bodies come out of
the listing, trip counts name a `config.h` constant, and every backward branch
in the build has to appear in one of its three tables — `LOOPS`,
`HARDWARE_WAITS` or `NOT_LOOPS` — or the tool stops instead of guessing. A
change of algorithm therefore cannot pass silently. `docs/firmware/optimisation.md` is
where that mechanism is explained, and it is required reading before changing
any loop in the core.

---

## How to close the gap between this and reality

This is a count of instructions, not a stopwatch. Three things it cannot see:
how often branches are actually taken, what the compiler does to the stack
frame on entry, and whether any of the HAL's busy-waits take longer on real
silicon than the datasheet says.

On the board, with `DBG_EN` fitted, the cheap check is to drive `LED_CAN`
(RC1) high at the top of the loop and low at the bottom and put a scope on it:
the mark-space ratio is the duty cycle, and the widest pulse is the worst pass.
Doing the same around `persist_save()` measures the EEPROM write directly,
which is the one figure the datasheet declines to bound. Both are a two-line
change and neither belongs in the committed firmware.
