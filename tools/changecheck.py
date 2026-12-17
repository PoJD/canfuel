#!/usr/bin/env python3
"""Every capture against every capture before it -- the reading after a change.

docs/engine-health/open.md S1, *Before and after each repair*, and
docs/engine-health/plan.md, *After a change*. Written 29/11/2026 at the
owner's request: until then a change on the car (the plugs, the gasket,
the probes' sockets) was read against the captures before it by hand and
mostly by `IdleHealth` alone; from now on every capture after a change is
run through every reading the tools make, and each figure is set against
the same figure of **every capture since 24/9** (the owner's choice).

Four commands
-------------

``add CAPTURE [--event-en .. --event-cs ..] [--until S]``
    Measure one capture (`measure`) and put its row into `DATA`
    (docs/engine-health/captures.csv), replacing an older row of the same
    capture. Old captures are not read again: the file keeps them. The
    capture's VCDS logs are the files `LOGS` names for it in
    test/fixtures/vcds; a new capture gets its entry there first. The
    event names the change the capture is the first after.
``check CAPTURE [--expect KEY+ KEY-@HYP KEY= ...] [--hyp H] [--before CAPS] [--record CHANGE]``
    Each figure two ways. **Against every earlier capture since 24/9**
    (the owner's choice): the median, the range, the rank, and whether the
    new one lies below the range, above it or inside. **Against the
    captures before the last change** (`recent`): their mean, and the
    shift in the figure's own drive-to-drive noise (`noise`, the spread
    between captures one after the other with no change between) -- the
    range of everything since 24/9 holds the old meter and the provider's
    gas, so for most figures it is too wide to leave; the shift is what a
    single capture can show. ``--expect`` names what the change was
    predicted to move (plan.md writes it down before the change): KEY+,
    KEY-, or KEY= for a figure that should not move, each with the
    hypothesis behind it after an @ (or ``--hyp`` for all); they are
    printed first and judged on the shift (`outcome`: as predicted,
    against, not shown). Anything else that shifts by `Z_MOVED` is only to
    be watched -- with some seventy figures one or two do so by chance on
    any drive. ``--before 58-66`` reads the shift against those captures
    instead, for a prediction written against them (`ecu7`'s, against the
    original's December stops, not the image before it). ``--record`` keeps the predictions and their outcome in
    `PREDICTIONS` (docs/engine-health/predictions.csv).
``score``
    Each hypothesis's record of predictions: as predicted, against, not
    shown.
``render [--lang cs] [--out FILE]``
    The figure (docs/engine-health/captures.svg): the figures that read a
    change best, capture by capture, the events under the axis.

What a row holds (`METRICS`)
----------------------------

**The circumstances**, so that a capture is read beside those like it:
the minutes of warm standing idle and the longest stop, the seconds of
high revs before it, the oil, the tank's level (0x320 b2, masked), whether
032 began at zero (adaptations fresh), and the session's date from its
VCDS logs' headers.

**The longest stop phase by phase**: minutes 2-10 (`EARLY_S`, 3's floor
as a rule) and 10-25 (`LATE_S`, where its swells come) -- the protocol's
25-minute stop read the same way every time.

**The idle**, over every warm (oil `IDLE_OIL_C` and over), A/C-off,
standing window of `swellscan.WINDOW_S` (`swellscan.floors`): the grade
on `IdleHealth`'s scale, on 3's floor and in its swells, the calmest
minute; 0x606's own figures as the display would give them for the drive
(`idledips.drive_summary`); the common part; the share of floor and swell
and the longest floor; 3's floor and deepest window; its swells -- each
from `swellscan.SWELL_FROM` back above `swellscan.FLOOR_FROM` -- an hour,
how deep, and minutes into the longest stop before the first; each
cylinder's level; weak strokes per 1000 on 3 and on the others; dips a
minute.

**The governor** (the bus, `weakcontext`): idle speed, b7, the injection
and the fuel counter's rate; the slow swing of engine speed and of the
injection, `HUNT_BAND` Hz, in minute windows (`hunt`); how a stroke follows
a strong one (`weakcontext.coupling`); the last cycle before 3's weak
strokes (`weakcontext.bus_profiles`).

**VCDS at the warm standing idle**, from every log set on the capture's
clock (`weakcontext.offsets`): the spark's gain (`weakcontext.spark_sums`),
the advance, the air, the throttle, the lambda controller and its swing,
055, 004's supply, 014's load and its misfires a minute and their share on
3 (`cylscan.misfires_014`); and 032's two cells, the session's first and
last reading.

**Cold and off idle**: the crank to first firing; 3 and 4 at a cold
standing idle (oil under `COLD_OIL_C`); the minutes to `WARMUP_OIL_C` of
oil; 3 less 2 and the scatter at a light pedal and under load
(`drivescan.report_cylinders`); the pulls -- the torque the acceleration
needs over what b7 claims (`drivescan.pulls`), the air a stroke at full
throttle from 003 (`WOT_RPM`), and **the air mass meter's state** -- b7 at
full throttle brought to one engine speed (`wot_b7`, `maf_state`), written
beside every drive (the owner, 9/12/2026): the meter reads in two states
(`open.md` H23, *Not one night*), and 014 counts a weak stroke of 3's
about twice as readily in the low one (S3). The drive's median is
weighted by seconds, so it is printed pull by pull as well (`wot_pulls`,
10/12): `66`'s median read low while its last eleven pulls were high.

**Temperatures at the warm stop**: the coolant's highest and lowest (the
radiator fan's cycle) and the oil's highest.

A figure the capture cannot give (no 003 logged, no stop long enough, no
pull) is left empty and compared with nothing.

    python changecheck.py add test/fixtures/56_..._z1.txt --event-en "8e rear probe" --event-cs "8e zadní sonda"
    python changecheck.py check 56 --expect a032_idle_after+@H11 grade=@H11 --record "8e rear probe"
    python changecheck.py score
    python changecheck.py render --lang cs --out /tmp/zmeny.svg
"""
from __future__ import annotations

import argparse
import bisect
import csv
import datetime
import io
import math
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import canlog  # noqa: E402
import cutscan  # noqa: E402
import cylscan  # noqa: E402
import drivescan  # noqa: E402
import idledips  # noqa: E402
import pairscan  # noqa: E402
import swellscan  # noqa: E402
import weakcontext  # noqa: E402

DATA = os.path.join(HERE, "..", "docs", "engine-health", "captures.csv")
FIXTURES = os.path.join(HERE, "..", "test", "fixtures")
VCDS_DIR = os.path.join(FIXTURES, "vcds")

#: The warm idle every idle figure is read at (swellscan's floors).
IDLE_OIL_C = swellscan.FLOORS_OIL_C
#: The slow swing, Hz, read over windows of this many seconds sampled this
#: often -- the band of open.md H23's table (the old meter's 60 % more).
HUNT_BAND = (0.5, 1.2)
HUNT_WINDOW_S = 60.0
HUNT_STEP_S = 0.05
#: A swell is counted only in a stop with at least this many warm minutes.
SWELL_STOP_MIN = 10.0
#: Cold: a standing idle run with the oil under this; a run at least this
#: long. The warm-up is read to this oil temperature.
COLD_OIL_C = 60.0
COLD_RUN_S = 60.0
WARMUP_OIL_C = 80.0
#: Full throttle in 003: the plate at least this, engine speed inside this,
#: two samples running.
WOT_DEG = 80.0
WOT_RPM = (3000.0, 4500.0)
#: drivescan's bands read off idle: a light pedal and a load, at the speed
#: of town driving.
LIGHT_BAND = "1600-2100, b7 10-27"
LOAD_BAND = "1600-2100, b7 55-70"
#: 032's first reading counts as "before" only this long before its last.
A032_SPAN_S = 600.0
#: VCDS samples this close to an injector cut are not read.
CUT_CLEAR_S = 5.0
#: 014 counts one misfire as this many at idle (misfshare.WEIGHT).
MISF_WEIGHT = 12.0
#: The fuel counter's count is a microlitre: counts a second to l/h.
UL_S_TO_LH = 3600.0 / 1e6

#: The VCDS logs of each capture: file names in test/fixtures/vcds that
#: start with "vcds-" and one of these. A new capture gets its line here
#: before `add` (CLAUDE.md, *Sessions at the car*).
LOGS = {
    "19": ("postfix-drive-",), "24": ("mafswap-",), "25": ("sessionA-",),
    "26": ("sessionA-",), "27": ("sessionA2-",), "28": ("sessionA2-",),
    "29": ("sessionB-",), "30": ("step2b-", "step2c-"),
    "31": ("step4-", "step5-"), "32": ("step3-1-",),
    "33": ("step3-2-gauge-cold-",), "34": ("step3-2-gauge-2500-",),
    "35": ("item5-drive-",), "36": ("item5-drive-014-001-003-2",),
    "37": ("item5-drive3-",), "38": ("item5-gauge-",), "39": ("drive-home-",),
    "40": ("step6b-",), "41": ("step6d-",), "42": ("step5a-",),
    "43": ("step5b-",), "44": ("step8-home", "step8-wait", "step8-pre"),
    "45": ("step8-clean",), "46": ("step8-after", "step8-post", "step8-end"),
    "47": ("step8d-",), "48": ("step8d-end",), "49": ("step6w-",),
    "50": ("step6q-",), "51": ("step8a-",), "52": ("step8a2-",),
    "53": ("step8h-",), "54": ("step8z-",), "55": ("step8ad-",),
    # 8e's drive to 8ah's pull (read with --until): 032 warm before the clear
    # is the new probe's reading; 8ah's 003 and the logs after it are not 8e's
    "56": ("step8e-start", "step8e-drive", "step8ah-warm"),
    # 8f's second and third drives since 8ah's clear; 59, the last five
    # minutes of 58's stop and the start home, is not read on its own
    "57": ("step8f-football",), "58": ("step8f-home",),
    # 8ae's drive: the warm stop on the first log, the house's stop on the
    # second, after a key-off the capture's clock is a minute short over;
    # 61, its second drive, short stops only and no warm stop at the end;
    # 62, its third, to work: pulls, two standing sweeps, a ten-minute stop
    "60": ("step8ae-start", "step8ae-drive-", "step8ae-end"),
    "61": ("step8ae-drive2",), "62": ("step8ae-work",),
    # Step 1's drive after the belt, the pump and the alternator (read with
    # --until: the blips, the loads and the A/C after its warm stop are not
    # the reading); 64, the drive home after it, a short stop at its end
    "63": ("stepbelt-start", "stepbelt-drive", "stepbelt-stop-end"),
    "64": ("stepbelt-home",),
    # the first of the three captured drives with nothing changed (plan.md,
    # *First*), the first after the throttle body's plug was cleaned
    "65": ("first1-",),
    # Step 2's captured drive after the earth point by the ECU (the ECU
    # unplugged, so every adaptation fresh), with first2's groups 014 003
    # 004; after the warm stop a restart, a calm drive and a short stop
    "66": ("step2-",),
    # ecu2's captured drive, the first on Stage Z at 4 steps (the flash
    # reset every adaptation); 68, the warm idle in the garage after it,
    # 055 relearnt with blips, not a reading of the change
    "67": ("stagez4-014-001-003", "stagez4-end"),
    "68": ("stagez4-garage-",),
    # ecu2b: Stage Z 4's second captured drive, nothing changed since 67
    "69": ("stagez4-drive2-014-001-003", "stagez4-drive2-end"),
    # the spark series' night, 13-14/12, one image a drive, each flash
    # resetting the adaptations: ecu3 (idle rows only, 8 later; its 032
    # before the write is Stage Z 4's and is left out), then every row 8
    # later, 8 earlier and 10 later. 71's 032 at zero after the write;
    # 73's 032 read after the capture had stopped.
    "70": ("stagez8idle-014-001-003", "stagez8idle-warmstop"),
    "71": ("stagez8-after-write", "stagez8-014-001-003", "stagez8-relearn",
           "stagez8-drive2"),
    "72": ("advance8-",),
    "73": ("stagez10-",),
    # ecu7: steep.bin (the idle's base spark tilted about 760 rpm) over
    # stagez-10.bin, the adaptations reset by the flash; no 032 before the
    # write, 032 at the end read while driving off
    "74": ("steep-",),
    # ecu8: idle860-z10.bin (stagez-10.bin's spark, the warm idle at 860
    # rpm) over steep.bin, the adaptations reset by the flash; a restart
    # at about 18:02 (key off under a minute), 055 relearnt at 18:06
    "75": ("idle860-", "idle860b-"),
    # fuel3: fuel3.bin (the original, the per-cylinder fuel factor on 3
    # alone, +15.6 % at 800-1,000 rpm) over idle860-z10.bin, the
    # adaptations reset by the flash; the warm stop's 014 003 from 02:24
    # (the first minutes of the stop read 032 055 033)
    "76": ("fuel3-",),
    # fuel13.bin (the factor on 1 and 3, 138 at 800-1,000 rpm) over
    # fuel3.bin; no motorway, two pulls; the warm stop's 014 033 003 from
    # 04:06 (its first minutes read 032 055 033)
    "77": ("fuel13-",),
    # fuel34.bin (the factor on 3 and 4, 138 at 800-1,000 rpm) over
    # fuel13.bin; 014 033 003 throughout, the warm stop on its second part;
    # 032 055 read at the end after the capture had stopped
    "78": ("fuel34-",),
    # fuel134.bin (the factor on 1, 3 and 4, 138 at 800-1,000 rpm) over
    # fuel34.bin; 014 033 003 throughout in one part; at the end of the
    # warm stop injector 4 cut for about 40 s (the cut's samples are not
    # read); 032 055 at the end with the engine still idling, after the cut
    # (named in full: "fuel134-" alone would take fuel134-adv8's logs too)
    "79": ("fuel134-014-", "fuel134-adaptations-"),
    # fuel134b.bin (134 on 1, 3 and 4) over fuel134.bin; 014 033 003
    # throughout in one part (a 14 s gap at the owner's restart); injector 4
    # cut for about 54 s at the end of the warm stop; 032 055 after the cut
    "80": ("fuel134b-",),
    # fuel134-adv8.bin (138 on 1, 3 and 4, the spark 8 steps earlier) over
    # fuel134b.bin; 014 033 003 in two parts (the unit dropped at the start);
    # injector 4 cut for about 47 s at the end of the warm stop; 032 055
    # after the cut, the engine idling
    "81": ("fuel134-adv8-",),
    # alt1: nothing changed, fuel134-adv8.bin's second captured drive, the
    # fault memory cleared by the owner that morning (032 at zero before the
    # start); 014 006 003 throughout in one part; a 56-minute warm stop,
    # injector 4 cut for about 48 s at its minute 53; 032 055 006 before
    # the start (engine off) and at the end while driving
    "82": ("alt1-",),
    # alt2: nothing changed, fuel134-adv8.bin's third captured drive, about
    # 23 minutes with no stop and no cut; 014 033 003 in two parts (the
    # first only to the start); 032 055 006 before the start and at the end
    "83": ("alt2-",),
    # alt3: the way back the same night, nothing changed; a 10-minute
    # standing idle from cold first, 014 033 003 in one part; 032 055 006
    # before (engine off) and at the end while driving; the capture closed
    # still driving
    "84": ("alt3-",),
    # image: fuel134-adv8-swing6-throttle.bin (the lambda gains at 6 / 20,
    # the throttle model read at the body's own angles) over
    # fuel134-adv8.bin, the adaptations reset by the flash; 014 033 003 in
    # two parts (the owner's restart at about minute 30, 014 counting
    # nothing: the crank wheel not yet relearnt after the write); the warm
    # stop on the second, then 033 alone for three minutes and injector 4
    # cut for about 44 s; 032 055 006 before the start and after the cut;
    # 202 203 204, then 014 203 204 and 004 014 204 on the way home, 032
    # 055 at the end while driving
    "85": ("image-",),
}
#: Captures whose warm stop 014 could not count on: the write had forgotten
#: the crank wheel's adaptation and the drive before the stop had not
#: relearnt it (block 204 field 1 at 00000000 after the stop), so the
#: roughness threshold was the coarse map's and a dead cylinder itself read
#: under it (`ecu/README.md`, *Misfire detection*). Their `misf014` is not
#: a zero and is left out; `cover014`, what 014.4 showed, stays.
WHEEL_UNLEARNT = ("85",)
#: The first capture read: the owner's choice, every capture since 24/9.
FIRST = 19

#: (key, English, Czech, unit, which way is better: -1 lower, +1 higher,
#: 0 neither, digits). The order is the order printed.
METRICS = (
    ("--", "Circumstances", "Okolnosti"),
    ("idle_min", "minutes of warm standing idle", "minut teplého stání", "min", 0, 1),
    ("stop_min", "the longest stop", "nejdelší stání", "min", 0, 1),
    ("high_s", "s above 4,000 rpm in 15 min before it", "s nad 4 000 ot. 15 min před ním", "s", 0, 0),
    ("oil_idle", "oil at the warm idle", "olej na teplém stání", "C", 0, 0),
    ("tank", "fuel in the tank at the stop", "palivo v nádrži na stání", "l", 0, 0),
    ("adapt_fresh", "032 at zero at the start (adaptations fresh)", "032 na nule na začátku (čerstvé adaptace)", "", 0, 0),
    ("--", "The idle, warm, standing, A/C off", "Volnoběh, teplý, stání, bez klimatizace"),
    ("grade", "grade (IdleHealth scale)", "známka (stupnice IdleHealth)", "", -1, 0),
    ("floor_grade", "grade on 3's floor", "známka na dně trojky", "", -1, 0),
    ("swell_grade", "grade in 3's swells", "známka ve vlnách trojky", "", -1, 0),
    ("calmest", "the calmest minute", "nejklidnější minuta", "", -1, 0),
    ("health606", "0x606 health", "0x606 health", "", -1, 0),
    ("misf606", "0x606 misfires a minute", "0x606 výpadky za minutu", "/min", -1, 1),
    ("common", "common part", "společná část", "rpm rms", -1, 2),
    ("common_all", "all four's scatter, median", "rozptyl všech čtyř, medián", "rpm rms", -1, 2),
    ("e1", "1's scatter", "rozptyl jedničky", "rpm rms", -1, 2),
    ("e3", "3's scatter", "rozptyl trojky", "rpm rms", -1, 2),
    ("e4", "4's scatter", "rozptyl čtyřky", "rpm rms", -1, 2),
    ("e2", "2's scatter (the common part's cylinder)", "rozptyl dvojky (válec společné části)", "rpm rms", -1, 2),
    ("dips", "dips a minute", "propady za minutu", "/min", -1, 1),
    ("--", "The longest stop, minutes 2-10 and 10-25", "Nejdelší stání, minuty 2–10 a 10–25"),
    ("grade_e", "grade, minutes 2-10", "známka, minuty 2–10", "", -1, 0),
    ("d3_e", "3's level, minutes 2-10", "úroveň trojky, minuty 2–10", "%", 1, 1),
    ("common_e", "common part, minutes 2-10", "společná část, minuty 2–10", "rpm rms", -1, 2),
    ("weak3_e", "3's weak strokes per 1000, minutes 2-10", "slabé takty trojky na 1000, minuty 2–10", "", -1, 1),
    ("grade_l", "grade, minutes 10-25", "známka, minuty 10–25", "", -1, 0),
    ("d3_l", "3's level, minutes 10-25", "úroveň trojky, minuty 10–25", "%", 1, 1),
    ("swell_l", "time in 3's swells, minutes 10-25", "čas ve vlnách, minuty 10–25", "%", -1, 0),
    ("--", "Cylinder 3 and the others", "Trojka a ostatní"),
    ("floor_share", "time on 3's floor", "čas na dně trojky", "%", 1, 0),
    ("swell_share", "time in 3's swells", "čas ve vlnách", "%", -1, 0),
    ("longest_floor", "longest unbroken floor", "nejdelší nepřerušené dno", "min", 1, 1),
    ("floor_d3", "3's floor", "dno trojky", "%", 1, 1),
    ("deepest", "3's deepest half minute", "nejhlubší půlminuta trojky", "%", 1, 1),
    ("swells_h", "3's swells an hour", "vlny trojky za hodinu", "/h", -1, 1),
    ("swell_depth", "3's swells, deepest each, mean", "hloubka vln, průměr", "%", 1, 1),
    ("first_swell", "first swell, minutes into the longest stop", "první vlna, minut od začátku stání", "min", 1, 1),
    ("d3", "3's level", "úroveň trojky", "%", 1, 1),
    ("d1", "1's level", "úroveň jedničky", "%", 0, 1),
    ("d4", "4's level", "úroveň čtyřky", "%", 0, 1),
    ("d2", "2's level", "úroveň dvojky", "%", 0, 1),
    ("weak3", "3's weak strokes per 1000", "slabé takty trojky na 1000", "", -1, 1),
    ("weak_others", "the others' weak strokes per 1000", "slabé takty ostatních na 1000", "", -1, 1),
    ("weak_all", "all four's weak strokes per 1000", "slabé takty všech čtyř na 1000", "", -1, 1),
    ("--", "The pairs, by the crank wheel (no names)", "Páry podle kola (bez jmen)"),
    ("weak14", "pair 1/4's weak strokes per 1000", "slabé takty páru 1/4 na 1000", "", -1, 1),
    ("weak23", "pair 2/3's weak strokes per 1000", "slabé takty páru 2/3 na 1000", "", -1, 1),
    ("pairs_settled", "the pairs the same at every tracker setting", "páry stejné při každém nastavení", "", 0, 0),
    ("--", "The governor, on the bus", "Regulace, ze sběrnice"),
    ("rpm", "idle speed", "otáčky volnoběhu", "rpm", 0, 0),
    ("b7", "b7, the torque asked", "b7, žádaný moment", "", 0, 1),
    ("inj", "injection time (0x288 b6)", "doba vstřiku (0x288 b6)", "", 0, 1),
    ("fuel_lh", "fuel at idle", "spotřeba na volnoběhu", "l/h", 0, 2),
    ("hunt_rpm", "slow swing of engine speed, 0.5-1.2 Hz", "pomalé kývání otáček, 0,5–1,2 Hz", "rpm rms", -1, 2),
    ("hunt_inj", "slow swing of the injection", "pomalé kývání vstřiku", "%", 0, 2),
    ("couple_k4", "a stroke against the one a cycle before", "takt proti taktu o cyklus dřív", "r", 0, 2),
    ("after_strong", "3 weak after a strong stroke, against after a weak one", "slabá trojka po silném taktu proti po slabém", "x", 0, 1),
    ("pre_speed", "engine speed 0.1 s before 3's weak strokes", "otáčky 0,1 s před slabým taktem trojky", "rpm", 0, 1),
    ("--", "VCDS at the warm standing idle", "VCDS na teplém stání"),
    ("spark_gain", "the spark's gain (advance per rpm)", "zisk předstihu (° na ot/min)", "deg/rpm", 0, 3),
    ("advance", "advance (003)", "předstih (003)", "deg", 0, 1),
    ("air", "air (003)", "vzduch (003)", "g/s", 0, 2),
    ("throttle", "throttle plate (003)", "klapka (003)", "deg", 0, 2),
    ("lambda", "lambda controller (001, 033)", "lambda regulace (001, 033)", "%", 0, 2),
    ("lambda_sd", "its swing, sd", "její rozkmit, sd", "%", 0, 2),
    ("front_v", "front probe, mean (033)", "přední sonda, průměr (033)", "V", 0, 3),
    ("rear_v", "rear probe, mean (036)", "zadní sonda, průměr (036)", "V", 0, 3),
    ("idle_reg", "idle regulator (055)", "regulátor volnoběhu (055)", "g/s", 0, 2),
    ("learnt_air", "learnt idle air (055)", "naučený vzduch (055)", "g/s", 0, 2),
    ("supply", "supply (004)", "napájení (004)", "V", 1, 2),
    ("load014", "load (014)", "zátěž (014)", "%", 0, 1),
    ("misf014", "014's misfires a minute", "výpadky 014 za minutu", "/min", -1, 2),
    ("misf014_3", "their share on 3", "z toho na trojce", "%", 0, 0),
    ("cover014", "014's recognition on, share of its warm-idle time", "rozpoznávání 014 zapnuto, podíl času na stání", "%", 0, 0),
    ("--", "032, the session's first and last reading", "032, první a poslední čtení"),
    ("a032_idle_before", "idle cell, first", "buňka volnoběhu, první", "%", 0, 1),
    ("a032_idle_after", "idle cell, last", "buňka volnoběhu, poslední", "%", 0, 1),
    ("a032_part_before", "part-load cell, first", "částečná zátěž, první", "%", 0, 1),
    ("a032_part_after", "part-load cell, last", "částečná zátěž, poslední", "%", 0, 1),
    ("--", "Cold, and off idle", "Za studena a mimo volnoběh"),
    ("crank_ms", "crank to first firing", "startování do prvního zážehu", "ms", -1, 0),
    ("cold_d3", "3 at a cold standing idle", "trojka na studeném stání", "%", 1, 1),
    ("cold_d4", "4 at a cold standing idle", "čtyřka na studeném stání", "%", 1, 1),
    ("warmup_min", "minutes to oil 80 C", "minut do oleje 80 °C", "min", 0, 1),
    ("light_32", "3 less 2 at a light pedal", "trojka minus dvojka, mírný plyn", "%", 1, 1),
    ("load_32", "3 less 2 under load", "trojka minus dvojka, v zátěži", "%", 1, 1),
    ("light_scatter", "scatter at a light pedal", "rozptyl při mírném plynu", "%", -1, 0),
    ("load_scatter", "scatter under load", "rozptyl v zátěži", "%", -1, 0),
    ("pulls", "full-throttle pulls", "tahy na plný plyn", "", 0, 0),
    ("pull_ratio", "torque the pulls need over b7's", "moment potřebný na tah proti b7", "", 0, 2),
    ("wot_mg", "air a stroke at full throttle, 3,000-4,500 rpm", "vzduch na zdvih na plný plyn, 3 000–4 500 ot.", "mg", 1, 0),
    ("wot_b7", "b7 at full throttle, at 4,500 rpm (the meter's state)", "b7 na plný plyn, při 4 500 ot. (stav měřáku)", "", 0, 0),
    ("--", "Temperatures at the warm stop", "Teploty na teplém stání"),
    ("cool_max", "coolant, highest", "chladicí kapalina, nejvýš", "C", 0, 1),
    ("cool_min", "coolant, lowest", "chladicí kapalina, nejníž", "C", 0, 1),
    ("oil_max", "oil, highest", "olej, nejvýš", "C", 0, 0),
)
KEYS = tuple(m[0] for m in METRICS if m[0] != "--")
#: The circumstances: read beside the rest, never flagged as a move.
CIRCUMSTANCES = ("idle_min", "stop_min", "high_s", "oil_idle", "tank",
                 "adapt_fresh", "pulls", "wot_b7", "pairs_settled",
                 "cover014")
#: The air mass meter's state (`open.md` H23, *Not one night*; the owner,
#: 9/12/2026: written beside every drive). b7 at full throttle in 3rd and
#: 4th at `WOT_B7_RPM`, each second of a pull brought to `WOT_B7_AT` at
#: `WOT_B7_SLOPE` bits a 1,000 rpm (the median slope within the 22 drives
#: with pulls, 2.4) -- the drive's median, with `WOT_B7_MIN_S` seconds at
#: least. On every drive to 8/12: high 183-194 (the remap's nine all
#: there), low 153-172, `53` and `54` 176-177 between; the edges are set
#: in the gaps.
WOT_B7_RPM = (3500.0, 5300.0)
WOT_B7_AT = 4500.0
WOT_B7_SLOPE = 2.5
WOT_B7_MIN_S = 5
MAF_LOW_BELOW = 174.0
MAF_HIGH_FROM = 180.0
#: The state pull by pull (`wot_pulls`): a pull is read with this many of
#: its seconds at `WOT_B7_RPM` in 3rd or 4th. The drive's median above is
#: weighted by seconds, so long pulls outvote short ones: `66` (10/12)
#: read 157, low, while its first nine pulls were low and its last
#: eleven high (the owner saw 80+ g/s on 003 at the end).
WOT_B7_PULL_S = 2
PULL_LETTERS = {"low": "L", "high": "H", "between": "b"}
SPEC = {m[0]: m for m in METRICS if m[0] != "--"}
#: 014's rises put to each cylinder (`cylscan.misfires_014`), kept so that
#: the share can be pooled over any span (`share014`), not compared.
RISES = tuple(f"rises014_{c}" for c in (1, 3, 4, 2))
FIELDS = ("cap", "date") + KEYS + RISES + ("wot_pulls", "event_en", "event_cs")
#: The share quoted in the documents: every capture of the last this many
#: days, pooled (the owner, 29/11).
SHARE_DAYS = 30
#: The phases of the longest stop, seconds into it: the floor's minutes
#: and the swells' (the protocol's stop is 25 minutes), and the share of
#: a phase's windows that must be read for it to count.
EARLY_S = (120.0, 600.0)
LATE_S = (600.0, 1500.0)
PHASE_READ = 0.5


# --- measuring one capture ----------------------------------------------------

def logs_of(name, vcds_dir=VCDS_DIR):
    """The capture's VCDS logs, by `LOGS`."""
    pre = LOGS.get(name, ())
    try:
        files = sorted(os.listdir(vcds_dir))
    except OSError:
        return []
    return [os.path.join(vcds_dir, f) for f in files
            if f.endswith(".csv") and any(f.startswith("vcds-" + p) for p in pre)]


def _mean(v):
    return sum(v) / len(v) if v else None


def _num(x):
    return None if x is None or x != x else x


#: The figures that need cylinder names (cylscan's strongest slot).
BY_NAME = ("floor_grade", "swell_grade", "common", "floor_share",
           "swell_share", "longest_floor", "floor_d3", "deepest", "weak3",
           "weak_others", "d1", "d3", "d4", "d2", "swells_h", "swell_depth",
           "first_swell", "d3_e", "common_e", "weak3_e", "d3_l", "swell_l",
           "e1", "e3", "e4", "e2")
#: A decision (15/12/2026, `77`): where the named windows are less than
#: this share of the warm idle, the figures by name come from the short
#: stops around an unnamed long one and would read it wrong (`77`'s
#: 3.5 named minutes of 28), so none is written.
NAMED_SHARE = 0.5


def idle_part(scap):
    """The idle's figures from swellscan's windows."""
    st = swellscan.stops(scap)
    fr = swellscan.floor_rows(st)
    f = swellscan.floors(fr)
    out = {}
    if f is None:
        return out
    out.update(idle_min=f["minutes"], grade=f["grade"],
               floor_grade=f["floor_grade"], swell_grade=f["swell_grade"],
               common=f["common"], common_all=f["common_all"],
               dips=f["dips"],
               floor_share=f["floor_share"], swell_share=f["swell_share"],
               longest_floor=f["longest_floor_min"], floor_d3=f["floor_d3"],
               deepest=f["deepest"], weak3=f["weak3"],
               weak_others=f["weak_others"], weak_all=f["weak_all"])
    for c in (1, 3, 4, 2):
        out[f"d{c}"] = f[f"d{c}"]
        out[f"e{c}"] = f[f"e{c}"]
    by_name = f["named_minutes"] >= NAMED_SHARE * f["minutes"]
    calm, stops, swells, depths = [], [], 0, []
    swell_min = 0.0
    for (run, rows), warm in zip(st, fr):
        for a, b in zip(warm, warm[1:]):
            if a is not None and b is not None:
                calm.append((a["grade"] + b["grade"]) / 2.0)
        read = [r for r in warm if r is not None]
        if not read:
            continue
        stops.append((len(read), read, warm, run.named))
        # 3's swells need names: an unnamed stop counts neither a swell
        # nor the minutes it was looked for in
        if (len(read) * swellscan.WINDOW_S / 60.0 < SWELL_STOP_MIN
                or not run.named):
            continue
        swell_min += len(read) * swellscan.WINDOW_S / 60.0
        inside, deepest = False, 0.0
        for r in warm:
            if r is None:
                continue
            if not inside and swellscan.is_swell(r):
                inside, deepest = True, r["d3"]
                swells += 1
            elif inside:
                deepest = min(deepest, r["d3"])
                if r["d3"] > swellscan.FLOOR_FROM:
                    inside = False
                    depths.append(deepest)
        if inside:
            depths.append(deepest)
    out["calmest"] = min(calm) if calm else None
    if swell_min:
        out["swells_h"] = 60.0 * swells / swell_min
        out["swell_depth"] = _mean(depths)
    oils = [r["oil"] for rows_ in fr for r in rows_ if r is not None
            and r["oil"] == r["oil"]]
    if oils:
        out["oil_idle"] = _mean(oils)
    if stops:
        n, read, warm, named = max(stops, key=lambda s: s[0])
        out["stop_min"] = n * swellscan.WINDOW_S / 60.0
        out["high_s"] = read[0]["high"]
        out.update(phases(read))
        tank = [v & 0x7F for t, v in scap.sig["tank"]
                if read[0]["t"] <= t <= read[-1]["t"] + swellscan.WINDOW_S]
        if tank:
            out["tank"] = statistics.median(tank)
        if named and n * swellscan.WINDOW_S / 60.0 >= SWELL_STOP_MIN:
            first = next((r for r in read if swellscan.is_swell(r)), None)
            # no swell in the stop: the stop's length, a floor at least that long
            out["first_swell"] = ((first["into"] if first else read[-1]["into"])
                                  / 60.0)
        cools = [r["cool"] for r in read if r["cool"] == r["cool"]]
        if cools:
            out["cool_max"], out["cool_min"] = max(cools), min(cools)
        oils = [r["oil"] for r in read if r["oil"] == r["oil"]]
        if oils:
            out["oil_max"] = max(oils)
        for k, key in (("rpm", "rpm"), ("b7", "b7"), ("inj", "inj")):
            v = [r[k] for rows_ in fr for r in rows_ if r is not None
                 and r[k] == r[k]]
            out[key] = _mean(v)
        fuel = [r["fuel"] for rows_ in fr for r in rows_ if r is not None
                and r["fuel"] == r["fuel"]]
        if fuel:
            out["fuel_lh"] = _mean(fuel) * UL_S_TO_LH
    if not by_name:
        for k in BY_NAME:
            out.pop(k, None)
    return out


def pair_part(data):
    """Pair 1/4's and 2/3's weak strokes per 1000 over the longest stop, by
    the crank wheel on the overrun before it (`pairscan.rates`): no names
    needed; a stop that ends in an injector cut is read up to it. Empty
    where the pairs cannot be read (no clean overrun before the stop, a
    gap) -- unless the owner's injector cut names the stop, when the pairs
    are taken from its names (`pairscan.rates_by_cut`, `80`) and
    `pairs_settled` is left blank."""
    try:
        r = pairscan.rates(data, before_cut=True)
    except pairscan.Unreadable:
        try:
            r = pairscan.rates_by_cut(data)
        except pairscan.Unreadable:
            return {}
        return {"weak14": r.get("1/4"), "weak23": r.get("2/3")}
    return {"weak14": r.get("1/4"), "weak23": r.get("2/3"),
            "pairs_settled": float(r["settled"])}


def phases(read):
    """The longest stop's warm windows, minutes 2-10 and 10-25 (`EARLY_S`,
    `LATE_S`): each phase counted where `PHASE_READ` of its windows read."""
    out = {}
    for (a, b), keys in ((EARLY_S, "e"), (LATE_S, "l")):
        part = [r for r in read if a <= r["into"] < b]
        if len(part) < PHASE_READ * (b - a) / swellscan.WINDOW_S:
            continue
        out[f"grade_{keys}"] = _mean([r["grade"] for r in part
                                      if r["grade"] == r["grade"]])
        out[f"d3_{keys}"] = _mean([r["d3"] for r in part])
        if keys == "e":
            out["common_e"] = _mean([r["common"] for r in part
                                     if r["common"] == r["common"]])
            out["weak3_e"] = swellscan.weak_per_1000(part)
        else:
            out["swell_l"] = 100.0 * sum(1 for r in part if swellscan.is_swell(r)) / len(part)
    return out


def _band_rms(x, dt, band):
    """rms of x's part inside `band` Hz, by the discrete Fourier sum over the
    band's bins alone; x's mean taken out."""
    n = len(x)
    m = sum(x) / n
    x = [v - m for v in x]
    span = n * dt
    k0, k1 = int(math.ceil(band[0] * span)), int(math.floor(band[1] * span))
    power = 0.0
    for k in range(k0, k1 + 1):
        w = 2.0 * math.pi * k / n
        re = sum(v * math.cos(w * j) for j, v in enumerate(x))
        im = sum(v * math.sin(w * j) for j, v in enumerate(x))
        power += 2.0 * (re * re + im * im) / (n * n)
    return math.sqrt(power)


def hunt(wcap):
    """(engine speed's rms in `HUNT_BAND`, the injection's, per cent of its
    level): medians over minute windows of warm, A/C-off standing idle."""
    sp, ij = [], []
    n = int(round(HUNT_WINDOW_S / HUNT_STEP_S))
    for run in wcap.all_runs:
        t = run.T[1]
        while t + HUNT_WINDOW_S <= run.T[-1]:
            t0, t = t, t + HUNT_WINDOW_S
            i0, i1 = run.span(t0, t)
            if any(run.cut[i0:i1]) or wcap.ac_between(t0, t):
                continue
            oil = wcap.oil.at(t0)
            if oil is None or oil < IDLE_OIL_C:
                continue
            xs = [wcap.speed(t0 + j * HUNT_STEP_S) for j in range(n)]
            js = [wcap.ch["inj"].at(t0 + j * HUNT_STEP_S) for j in range(n)]
            if None in xs or None in js:
                continue
            sp.append(_band_rms(xs, HUNT_STEP_S, HUNT_BAND))
            level = sum(js) / n
            if level:
                ij.append(100.0 * _band_rms(js, HUNT_STEP_S, HUNT_BAND) / level)
    return (statistics.median(sp) if sp else None,
            statistics.median(ij) if ij else None)


def governor_part(wcap):
    """The bus's figures of `weakcontext`."""
    out = {}
    out["hunt_rpm"], out["hunt_inj"] = hunt(wcap)
    if not wcap.moments():
        return out
    corr, rates, _ = weakcontext.coupling([wcap])
    k4 = [corr[c][3] for c in (1, 3, 4, 2) if corr[c][3] is not None]
    out["couple_k4"] = _mean(k4)
    q = rates.get("3") or []
    if len(q) == 5 and q[0][1] > 0:
        out["after_strong"] = q[4][1] / q[0][1]
    acc = weakcontext.bus_profiles([wcap])
    k = weakcontext.OFFSETS.index(-0.1)
    a, c = acc["3"]["speed rpm"], acc["control"]["speed rpm"]
    if a.events >= 5 and a.mean(k) is not None and c.mean(k) is not None:
        out["pre_speed"] = a.mean(k) - c.mean(k)
    return out


def _f(fields, k):
    try:
        return float(fields[k].replace(",", "."))
    except (ValueError, IndexError, AttributeError):
        return None


def vcds_part(wcap, logs):
    """VCDS's figures at the warm standing idle, and 032's first and last."""
    out = {}
    if not logs:
        return out
    offs, vcs = weakcontext.offsets(wcap, logs)
    sums = {lag: [0, 0.0, 0.0, 0.0, 0.0, 0.0] for lag in weakcontext.SPARK_LAGS}
    if weakcontext.spark_sums(wcap, offs, vcs, sums) >= 30:
        rows = weakcontext.spark_rows(sums)
        at0 = [s for lag, _, s in rows if lag == 0.0]
        if at0:
            out["spark_gain"] = at0[0]

    def warm_idle(tc):
        """Inside a standing run, warm, the A/C off, and no injector
        cut within `CUT_CLEAR_S` (a dead cylinder is what 014 counts then)."""
        run = next((r for r in wcap.all_runs if r.T[0] <= tc <= r.T[-1]),
                   None)
        if run is None:
            return False
        i0, i1 = run.span(tc - CUT_CLEAR_S, tc + CUT_CLEAR_S)
        return (not any(run.cut[i0:i1])
                and (wcap.oil.at(tc) or 0.0) >= IDLE_OIL_C
                and not wcap.ac_between(tc - 1.0, tc + 1.0))

    vals = {k: [] for k in ("advance", "air", "throttle", "lambda", "idle_reg",
                            "learnt_air", "supply", "load014", "front_v",
                            "rear_v")}
    picks = {"003": ((3, "advance"), (1, "air"), (2, "throttle")),
             "001": ((2, "lambda"),), "033": ((0, "lambda"), (1, "front_v")),
             "036": ((0, "rear_v"),),
             "055": ((1, "idle_reg"), (2, "learnt_air")),
             "004": ((1, "supply"),), "014": ((1, "load014"),)}
    mis = idle = sampled = 0.0
    rises = []
    for p, _, _, off, r in offs:
        if off is None or r is None or r < weakcontext.TRIM_MIN_R:
            continue
        vc = vcs[p]
        for g, fields in picks.items():
            for t, f in vc.get(g, ()):
                if not warm_idle(t + off):
                    continue
                for k, key in fields:
                    v = _f(f, k)
                    if v is not None:
                        vals[key].append(v)
        g14 = vc.get("014", ())
        for (t0, f0), (t1, f1) in zip(g14, g14[1:]):
            if not (0.0 < t1 - t0 <= 2.5 and warm_idle(t0 + off)
                    and warm_idle(t1 + off)):
                continue
            if len(f0) > 3 and len(f1) > 3:
                sampled += t1 - t0
            if not (len(f0) > 3 and len(f1) > 3 and f0[3].startswith("aktiv")
                    and f1[3].startswith("aktiv")):
                continue
            m0, m1 = _f(f0, 2), _f(f1, 2)
            if m0 is None or m1 is None:
                continue
            idle += t1 - t0
            if m1 > m0:
                mis += (m1 - m0) / MISF_WEIGHT
        if g14:
            for t, cyl, _, rise in cylscan.misfires_014(
                    p, wcap.data, wcap.runs, offset=off,
                    keep=lambda a, b: (0.0 < b - a <= 2.5 and warm_idle(a)
                                       and warm_idle(b))):
                rises.append((cyl, rise))
    for key, v in vals.items():
        if len(v) >= 10:
            out[key] = _mean(v)
    if len(vals["lambda"]) >= 10:
        out["lambda_sd"] = statistics.pstdev(vals["lambda"])
    if idle >= 60.0:
        out["misf014"] = 60.0 * mis / idle
    # misf014 is a rate over the time recognition was on; how much of the
    # warm idle that was (A005.1): 98-100 % on every capture but the two
    # images with the idle spark 8 steps earlier, 72 and 81 (31, 43 %).
    if sampled >= 60.0:
        out["cover014"] = 100.0 * idle / sampled
    total = sum(r for _, r in rises)
    if rises:
        for c in (1, 3, 4, 2):
            out[f"rises014_{c}"] = float(sum(r for k, r in rises if k == c))
    if total >= 3:
        out["misf014_3"] = 100.0 * sum(r for c, r in rises if c == 3) / total
    a032 = []
    for p in logs:
        h = header_seconds(p)
        if h is None:
            continue
        for t, f in vcs[p].get("032", ()):
            a, b = _f(f, 0), _f(f, 1)
            if a is not None and b is not None:
                a032.append((h + t, a, b))
    if a032:
        a032.sort()
        out["a032_idle_after"], out["a032_part_after"] = a032[-1][1:]
        # one reading, or readings close together, is the session's last,
        # not a reading before it
        if a032[-1][0] - a032[0][0] >= A032_SPAN_S:
            out["a032_idle_before"], out["a032_part_before"] = a032[0][1:]
    wot = []
    for p in logs:
        g3 = vcs.get(p, {}).get("003", ())
        for (_, f0), (_, f1) in zip(g3, g3[1:]):
            r0, r1, th0, th1, air = (_f(f0, 0), _f(f1, 0), _f(f0, 2),
                                     _f(f1, 2), _f(f1, 1))
            if None in (r0, r1, th0, th1, air):
                continue
            if (th0 >= WOT_DEG and th1 >= WOT_DEG
                    and WOT_RPM[0] <= r1 <= WOT_RPM[1]):
                wot.append(air * 1000.0 * 30.0 / r1)
    if len(wot) >= 3:
        out["wot_mg"] = statistics.median(wot)
    return out


def cold_part(wcap, frames):
    out = {}
    crank, _, _ = idledips.start_fields(frames)
    if crank != idledips.START_INVALID:
        out["crank_ms"] = crank << idledips.START_CRANK_SHIFT
    d3, d4, w = 0.0, 0.0, 0.0
    for run in wcap.runs:
        mid = run.T[len(run) // 2]
        oil = wcap.oil.at(mid)
        if oil is None or oil >= COLD_OIL_C or run.T[-1] - run.T[0] < COLD_RUN_S:
            continue
        dev = cylscan.deviation(run)
        if dev is None:
            continue
        n = run.T[-1] - run.T[0]
        d3 += dev[3] * n
        d4 += dev[4] * n
        w += n
    if w:
        out["cold_d3"], out["cold_d4"] = d3 / w, d4 / w
    e = wcap.data["e"]
    start = next((t for t, r, _, _ in e if r >= 400.0), None)
    warm = next((t for t, v in wcap.data["oil"] if v >= WARMUP_OIL_C), None)
    first_oil = wcap.data["oil"][0][1] if wcap.data["oil"] else None
    if (start is not None and warm is not None and first_oil is not None
            and first_oil < COLD_OIL_C and warm > start):
        out["warmup_min"] = (warm - start) / 60.0
    return out


def drive_part(path, frames):
    out = {}
    data = drivescan.read(path, frames)
    try:
        d = drivescan.Drive(data)
        ws = drivescan.windows(d)
        got = drivescan.report_cylinders([(d, ws)], out=io.StringIO())
    except (ValueError, ZeroDivisionError, IndexError, TypeError):
        got = {}
    for band, lv_key, sc_key in ((LIGHT_BAND, "light_32", "light_scatter"),
                                 (LOAD_BAND, "load_32", "load_scatter")):
        if band in got:
            _, _, level, scat, _ = got[band]
            if level[3] is not None and level[2] is not None:
                out[lv_key] = level[3] - level[2]
            out[sc_key] = _mean([scat[c] for c in (1, 2, 3, 4)])
    rows = drivescan.pulls(data)
    out["pulls"] = len({r[0] for r in rows})
    b7 = wot_b7(rows)
    if b7 is not None:
        out["wot_b7"] = b7
    seq = wot_pulls(rows)
    if seq:
        out["wot_pulls"] = seq
    if rows:
        ratio = drivescan.report_pulls([("x", rows)], out=io.StringIO())
        if ratio is not None:
            out["pull_ratio"] = ratio
    return out


def wot_b7(rows):
    """The drive's b7 at full throttle at `WOT_B7_AT` from
    `drivescan.pulls()`'s seconds, or None with too few of them."""
    sel = []
    for _, rpm, kph, _, _, byte in rows:
        gear = 1 + bisect.bisect_right(drivescan.GEAR_EDGES, kph)
        if gear in (3, 4) and WOT_B7_RPM[0] <= rpm < WOT_B7_RPM[1]:
            sel.append(byte - WOT_B7_SLOPE * (rpm - WOT_B7_AT) / 1000.0)
    return statistics.median(sel) if len(sel) >= WOT_B7_MIN_S else None


def wot_pulls(rows):
    """The meter's state pull by pull, in order, one letter each
    (`PULL_LETTERS`): each pull's own median of `wot_b7()`'s seconds,
    read with `WOT_B7_PULL_S` of them at least; '' with none."""
    by = {}
    for number, rpm, kph, _, _, byte in rows:
        gear = 1 + bisect.bisect_right(drivescan.GEAR_EDGES, kph)
        if gear in (3, 4) and WOT_B7_RPM[0] <= rpm < WOT_B7_RPM[1]:
            by.setdefault(number, []).append(
                byte - WOT_B7_SLOPE * (rpm - WOT_B7_AT) / 1000.0)
    return "".join(PULL_LETTERS[maf_state(statistics.median(v))]
                   for _, v in sorted(by.items()) if len(v) >= WOT_B7_PULL_S)


def maf_switched(seq):
    """True when a drive's pulls read both low and high (`wot_pulls`)."""
    return bool(seq) and "L" in seq and "H" in seq


def maf_state(b7):
    """'low', 'high' or 'between' for `wot_b7`; None for none."""
    if b7 is None or b7 == "":
        return None
    b7 = float(b7)
    if b7 < MAF_LOW_BELOW:
        return "low"
    return "high" if b7 >= MAF_HIGH_FROM else "between"


def measure(path, vcds_dir=VCDS_DIR, logs=None, until=None):
    """One capture's row, without its events. `logs`: its VCDS logs, by
    default `LOGS`'s. `until`: seconds of capture time after which nothing
    is read -- what was done to the car after the reading (8ah's meter
    unplugged at the end of 8e's stop)."""
    name = os.path.basename(path).split("_")[0]
    frames = canlog.parse_file(path)
    if not frames or frames[0].ts_ms is None:
        raise SystemExit(f"{path}: no adapter timestamps (_z1 logs only)")
    if until is not None:
        t0 = frames[0].ts_ms
        frames = [f for f in frames if f.ts_ms - t0 <= until * 1000.0]
    row = {"cap": name}
    # unnamed runs too: a stop cylscan cannot name (77, the fuel moved
    # between cylinders) still gives every figure that needs no names
    scap = swellscan.Capture(path, frames, unnamed=True)
    row.update(idle_part(scap))
    row.update(pair_part(scap.data))
    s = idledips.drive_summary(frames)
    if s[1] != 255:
        row["health606"] = s[1]
    if s[2] != 255:
        row["misf606"] = s[2] / 10.0
    wcap = weakcontext.Capture(path, frames)
    row.update(governor_part(wcap))
    if "idle_min" in row and "d3" not in row:
        # 3's figures on the governor's side come from the named short
        # stops alone (`NAMED_SHARE`)
        for k in ("after_strong", "pre_speed"):
            row.pop(k, None)
    logs = logs_of(name, vcds_dir) if logs is None else logs
    row["date"] = session_date(logs)
    row.update(vcds_part(wcap, logs))
    if name in WHEEL_UNLEARNT:
        row.pop("misf014", None)
    if row.get("a032_idle_before") is not None:
        row["adapt_fresh"] = float(row["a032_idle_before"] == 0.0
                                   and row.get("a032_part_before") == 0.0)
    row.update(cold_part(wcap, frames))
    row.update(drive_part(path, frames))
    return {k: (_num(v) if k not in ("cap", "date", "wot_pulls") else v)
            for k, v in row.items()}


#: A VCDS header's month, in Czech, by the start of its name; July before
#: June, whose name begins July's.
_MONTHS = (("led", 1), ("úno", 2), ("bře", 3), ("dub", 4), ("kvě", 5),
           ("červenec", 7), ("červen", 6), ("srp", 8), ("zář", 9),
           ("říj", 10), ("lis", 11), ("pro", 12))


def _header_day(path):
    """(year, month, day) of a VCDS log's header, or None."""
    try:
        with open(path, encoding="cp1250") as fh:
            h = fh.readline().split(",")
        month = h[2].strip().lower()
        m = next((n for pre, n in _MONTHS if month.startswith(pre)), None)
        return None if m is None else (int(h[3]), m, int(h[1]))
    except (OSError, IndexError, ValueError):
        return None


def header_seconds(path):
    """A log's start in seconds, its header's date and clock together, so
    that a session over midnight keeps its order (65: 032 at 23:02 before
    the start, again at 00:01 on the way home); the clock alone without a
    date in the header, None without a clock."""
    try:
        clock = weakcontext.header_clock(path)
    except (OSError, SystemExit):
        return None
    day = _header_day(path)
    if day is None:
        return float(clock)
    return datetime.date(*day).toordinal() * 86400.0 + clock


def session_date(logs):
    """'YYYY-MM-DD' of the earliest log's header, or None."""
    got = [(day, header_seconds(p)) for p in logs
           for day in (_header_day(p),) if day is not None]
    if not got:
        return None
    (y, m, d), _ = min(got)
    return f"{y:04d}-{m:02d}-{d:02d}"


# --- the data file ----------------------------------------------------------------

def load(path=DATA):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def save(rows, path=DATA):
    rows = sorted(rows, key=lambda r: int(r["cap"]))
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, FIELDS, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: _fmt(k, r.get(k)) for k in FIELDS})


def _fmt(key, v):
    if v is None or v == "":
        return ""
    if key in SPEC and not isinstance(v, str):
        return f"{v:.{SPEC[key][5] + 1}f}"
    return v


def upsert(rows, rec):
    """rows with rec in place of the row of its capture; the events kept
    when rec brings none."""
    old = next((r for r in rows if r["cap"] == rec["cap"]), None)
    if old is not None:
        for k in ("event_en", "event_cs"):
            if not rec.get(k):
                rec[k] = old.get(k, "")
    return [r for r in rows if r["cap"] != rec["cap"]] + [rec]


def value(row, key):
    v = row.get(key)
    if v is None or v == "":
        return None
    try:
        return float(v)
    except ValueError:
        return None


# --- the check ------------------------------------------------------------------

#: A figure has moved when it lies this many of its drive-to-drive noise
#: away from the captures before the last change (`noise`, `recent`).
Z_MOVED = 2.0
#: The noise wants this many pairs of captures with no change between.
NOISE_PAIRS = 5
PREDICTIONS = os.path.join(HERE, "..", "docs", "engine-health", "predictions.csv")
PRED_FIELDS = ("change", "cap", "date", "hyp", "key", "expect", "new",
               "before", "z", "outcome")


def _sorted(rows):
    return sorted(rows, key=lambda r: int(r["cap"]))


def events(rows):
    """The captures that come first after a change, in order."""
    return [r["cap"] for r in _sorted(rows) if r.get("event_en")]


def noise(rows, key):
    """The drive-to-drive spread of one capture's figure: from the
    differences between captures one after the other with no change
    between them, robustly (1.4826 x the median absolute difference, over
    the square root of two, one capture's own). None with too few pairs."""
    diffs, last = [], None
    for r in _sorted(rows):
        v = value(r, key)
        if r.get("event_en"):
            last = None             # a change: no pair across it
        if v is None:
            continue
        if last is not None:
            diffs.append(abs(v - last))
        last = v
    if len(diffs) < NOISE_PAIRS:
        return None
    sd = 1.4826 * statistics.median(diffs) / math.sqrt(2.0)
    return sd if sd > 0 else None


def recent(rows, cap):
    """The captures before the last change up to `cap`: from the change
    before it (or the first capture) to the capture before that change."""
    ev = [int(c) for c in events(rows) if int(c) <= int(cap)]
    if not ev:
        return []
    last = ev[-1]
    start = ev[-2] if len(ev) > 1 else FIRST
    return [r for r in rows if start <= int(r["cap"]) < last]


def compare(rows, cap, key, base=None):
    """{new, median, lo, hi, n, rank, verdict} against every earlier
    capture since `FIRST` -- verdict "below", "above", "inside" or None --
    and {before, n_before, z} against the captures before the last change
    (or `base`, a list of captures, when the prediction was written
    against others), z in drive-to-drive noise."""
    new_row = next((r for r in rows if r["cap"] == cap), None)
    if new_row is None:
        raise SystemExit(f"capture {cap} is not in {DATA}; add it first")
    new = value(new_row, key)
    ref = [value(r, key) for r in rows if int(r["cap"]) < int(cap)]
    ref = [v for v in ref if v is not None]
    out = {"new": new, "median": None, "lo": None, "hi": None, "n": len(ref),
           "rank": None, "verdict": None, "before": None, "n_before": 0,
           "z": None}
    if new is None:
        return out
    if len(ref) >= 3:
        out.update(median=statistics.median(ref), lo=min(ref), hi=max(ref),
                   rank=1 + sum(1 for v in ref if v < new),
                   verdict="below" if new < min(ref) else
                   "above" if new > max(ref) else "inside")
    ref_rows = recent(rows, cap) if base is None else \
        [r for r in rows if r["cap"] in base]
    before = [value(r, key) for r in ref_rows]
    before = [v for v in before if v is not None]
    if before:
        m = sum(before) / len(before)
        out.update(before=m, n_before=len(before))
        sd = noise(rows, key)
        if sd:
            out["z"] = (new - m) / (sd * math.sqrt(1.0 + 1.0 / len(before)))
    return out


#: Figures that cannot read below zero -- rates and spreads. A predicted
#: fall of one of them whose move would have to pass a value under zero
#: cannot be shown by any drive, and `check` says so (the audit's A008.2:
#: against `81` alone, no weak strokes at all would read "not shown").
NEVER_NEGATIVE = ("weak3", "weak_others", "weak_all", "weak14", "weak23",
                  "swells_h", "hunt_rpm", "lambda_sd", "misf014")


def needs(rows, c, key, expect):
    """The value a predicted move (+1 up, -1 down) has to pass to count as
    one: the reference of `c` (a `compare()` result) plus or less `Z_MOVED`
    in the noise of a difference against its captures. None where there
    is no reference, no noise, or the prediction is "unmoved"."""
    sd = noise(rows, key)
    if not expect or not sd or c["before"] is None:
        return None
    return c["before"] + expect * Z_MOVED * sd * math.sqrt(
        1.0 + 1.0 / c["n_before"])


def outcome(expect, z):
    """"hit", "miss" or "not shown" of a prediction (+1, -1, 0) on z."""
    if z is None:
        return "not read"
    moved = 0 if abs(z) < Z_MOVED else (1 if z > 0 else -1)
    if expect == 0:
        return "hit" if moved == 0 else "miss"
    if moved == 0:
        return "not shown"
    return "hit" if moved == expect else "miss"


WORDS = {
    "en": {"below": "below the range", "above": "above the range",
           "inside": "inside", None: "not read", "better": "better",
           "worse": "worse", "hit": "as predicted", "miss": "AGAINST the prediction",
           "not shown": "not shown by this drive", "not read": "not read",
           "watch": "moved -- to watch",
           "needs": "a move needs {op} {v}",
           "unreachable": "OUT OF REACH, zero itself would not show it: "
                          "read the counts",
           "head": ("figure", "new", "before", "shift", "all since 24/9", "range",
                    "rank", "verdict"),
           "pred": "Predicted", "rest": "Everything else", "of": "of",
           "base": "the shift read against those captures (--before), not "
                   "the last change's",
           "title": "capture {cap} ({date}); before the last change: {before}; "
                    "days since that change: {days}",
           "shift": "shift: in drive-to-drive noise against the captures before "
                    "the last change; {z} or more is a move",
           "maf": "the air mass meter's state: {state} (b7 at full throttle "
                  "{b7} at 4,500 rpm; high 180 and above, low under 174)",
           "low": "LOW", "high": "high", "between": "between",
           "no_state": "not known -- no pull in 3rd or 4th",
           "pulls": "  pull by pull: {seq} (L low, H high, b between)",
           "switched": " -- BOTH STATES in one drive: read each pull's, not the median"},
    "cs": {"below": "pod rozsahem", "above": "nad rozsahem",
           "inside": "v rozsahu", None: "nelze", "better": "lepší",
           "worse": "horší", "hit": "podle předpovědi", "miss": "PROTI předpovědi",
           "not shown": "tato jízda neukázala", "not read": "nelze",
           "watch": "posun -- sledovat",
           "needs": "posun vyžaduje {op} {v}",
           "unreachable": "MIMO DOSAH, neukázala by ho ani nula: "
                          "číst počty",
           "head": ("ukazatel", "nová", "před", "posun", "vše od 24/9", "rozsah",
                    "pořadí", "verdikt"),
           "pred": "Předpovězené", "rest": "Ostatní", "of": "z",
           "base": "posun čten proti těmto nahrávkám (--before), ne proti "
                   "poslední změně",
           "title": "nahrávka {cap} ({date}); před poslední změnou: {before}; "
                    "dní od té změny: {days}",
           "shift": "posun: v šumu mezi jízdami proti nahrávkám před poslední "
                    "změnou; od {z} je to pohyb",
           "maf": "stav měřáku vzduchu: {state} (b7 na plný plyn {b7} při "
                  "4 500 ot.; vysoký od 180, nízký pod 174)",
           "low": "NÍZKÝ", "high": "vysoký", "between": "mezi",
           "no_state": "neznámý -- žádný tah ve 3. ani 4.",
           "pulls": "  tah po tahu: {seq} (L nízký, H vysoký, b mezi)",
           "switched": " -- OBA STAVY v jedné jízdě: číst po tazích, ne medián"},
}


#: Units in Czech; an empty one is said in the label already.
UNITS_CS = {"rpm rms": "ot/min rms", "rpm": "ot/min", "deg/rpm": "",
            "deg": "°", "C": "°C", "x": "×"}


def unit(spec, lang):
    u = spec[3]
    return UNITS_CS.get(u, u) if lang == "cs" else u


def _fmtv(v, digits, lang):
    if v is None:
        return "-"
    s = f"{v:.{digits}f}"
    return s.replace(".", ",") if lang == "cs" else s


def parse_expect(expect, hyp=""):
    """[(key, +1/-1/0, hypothesis)] from ["KEY+", "KEY-@H11", "KEY=", ...]."""
    out = []
    for e in expect:
        item, _, h = e.partition("@")
        key, sign = item[:-1], item[-1:]
        if key not in SPEC or sign not in ("+", "-", "="):
            raise SystemExit(f"--expect {e}: KEY+, KEY- or KEY= (not to move), "
                             f"@HYP optional, KEY one of {', '.join(KEYS)}")
        out.append((key, {"+": 1, "-": -1, "=": 0}[sign], h or hyp))
    return out


def _days(a, b):
    try:
        d0 = datetime.date.fromisoformat(a)
        d1 = datetime.date.fromisoformat(b)
    except (TypeError, ValueError):
        return None
    return (d1 - d0).days


def parse_base(text):
    """`--before`'s captures: "58-66" or "58,60,61", ranges and lists
    mixed; a capture with no row is simply not found."""
    caps = set()
    for part in text.replace(" ", ",").split(","):
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-")
            caps.update(str(i) for i in range(int(a), int(b) + 1))
        else:
            caps.add(str(int(part)))
    return caps


def check(rows, cap, expect=(), lang="en", out=sys.stdout, hyp="",
          base=None):
    """Print the capture against the ones before it. `expect`: see
    `parse_expect`. `base`: the captures the shift is read against, when
    not those before the last change (`parse_base`). Returns ({key: compare()}, [(key, expect, hyp,
    outcome)])."""
    tx = WORDS[lang]
    li = 1 if lang == "en" else 2
    pred = parse_expect(expect, hyp)
    pkeys = {k for k, _, _ in pred}
    got, outcomes = {}, []
    row = next((r for r in rows if r["cap"] == cap), None)
    if row is None:
        raise SystemExit(f"capture {cap} is not in {DATA}; add it first")
    before = [r["cap"] for r in _sorted(
        recent(rows, cap) if base is None
        else [r for r in rows if r["cap"] in base])]
    ev = [c for c in events(rows) if int(c) <= int(cap)]
    ev_row = next((r for r in rows if ev and r["cap"] == ev[-1]), None)
    days = _days(ev_row.get("date") if ev_row else None, row.get("date"))

    def line(key, exp=None):
        spec = SPEC[key]
        c = compare(rows, cap, key, base)
        got[key] = c
        d = spec[5]
        word = tx[c["verdict"]]
        if c["verdict"] in ("below", "above") and spec[4]:
            moved = -1 if c["verdict"] == "below" else 1
            word += f", {tx['better'] if moved == spec[4] else tx['worse']}"
        z = c["z"]
        if exp is not None:
            word += f" -- {tx[outcome(exp, z)]}"
            need = needs(rows, c, key, exp)
            if need is not None:
                word += " (" + tx["needs"].format(
                    op="<=" if exp < 0 else ">=",
                    v=_fmtv(need, d + 1, lang))
                if exp < 0 and need < 0 and key in NEVER_NEGATIVE:
                    word += "; " + tx["unreachable"]
                word += ")"
        elif z is not None and abs(z) >= Z_MOVED and key not in CIRCUMSTANCES:
            better = ""
            if spec[4]:
                better = f", {tx['better'] if (z > 0) == (spec[4] > 0) else tx['worse']}"
            word += f" -- {tx['watch']}{better}"
        rng = ("-" if c["lo"] is None else
               f"{_fmtv(c['lo'], d, lang)}..{_fmtv(c['hi'], d, lang)}")
        rk = "-" if c["rank"] is None else f"{c['rank']} {tx['of']} {c['n'] + 1}"
        zs = "-" if z is None else f"{z:+.1f}".replace(".", "," if lang == "cs" else ".")
        bf = ("-" if c["before"] is None else
              f"{_fmtv(c['before'], d, lang)} ({c['n_before']})")
        label = f"{spec[li]}" + (f" ({unit(spec, lang)})" if unit(spec, lang) else "")
        print(f"  {label[:50]:50} {_fmtv(c['new'], d, lang):>8} {bf:>12} {zs:>6} "
              f"{_fmtv(c['median'], d, lang):>8} {rng:>16} {rk:>9}  {word}",
              file=out)

    h = tx["head"]
    title = tx["title"].format(cap=cap, date=row.get("date") or "-",
                               before=", ".join(before) or "-",
                               days="-" if days is None else days)
    if base is not None:
        title += "; " + tx["base"]
    print(title, file=out)
    print(tx["shift"].format(z=Z_MOVED), file=out)
    state = maf_state(row.get("wot_b7"))
    print(tx["maf"].format(state=tx[state], b7=_fmtv(float(row["wot_b7"]), 0, lang))
          if state else tx["maf"].split(" (")[0].format(state=tx["no_state"]),
          file=out)
    seq = row.get("wot_pulls") or ""
    if seq:
        print(tx["pulls"].format(seq=seq)
              + (tx["switched"] if maf_switched(seq) else ""), file=out)
    print(f"  {h[0]:50} {h[1]:>8} {h[2]:>12} {h[3]:>6} {h[4]:>8} {h[5]:>16} "
          f"{h[6]:>9}  {h[7]}", file=out)
    if pred:
        print(f"{tx['pred']}:", file=out)
        for key, exp, hy in pred:
            line(key, exp)
            outcomes.append((key, exp, hy, outcome(exp, got[key]["z"])))
        print(f"{tx['rest']}:", file=out)
    for m in METRICS:
        if m[0] == "--":
            print(f"-- {m[li]}", file=out)
        elif m[0] not in pkeys:
            line(m[0])
    return got, outcomes


def share014(rows, to=None, days=SHARE_DAYS):
    """({cylinder: per cent of 014's standing rises}, rises, captures, first
    date, last date) pooled over the captures dated within `days` up to `to`
    (the latest capture's date by default)."""
    dated = [r for r in rows if r.get("date")]
    if not dated:
        return None
    to = to or max(r["date"] for r in dated)
    sums, caps, dates = {c: 0.0 for c in (1, 3, 4, 2)}, [], []
    for r in dated:
        d = _days(r["date"], to)
        if d is None or not 0 <= d < days:
            continue
        got = [value(r, f"rises014_{c}") for c in (1, 3, 4, 2)]
        if all(v is None for v in got):
            continue
        for c, v in zip((1, 3, 4, 2), got):
            sums[c] += v or 0.0
        caps.append(r["cap"])
        dates.append(r["date"])
    total = sum(sums.values())
    if not total:
        return None
    return ({c: 100.0 * v / total for c, v in sums.items()}, total, caps,
            min(dates), max(dates))


# --- the predictions' record ----------------------------------------------------

def load_predictions(path=PREDICTIONS):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def record(change, rows, cap, got, outcomes, path=PREDICTIONS):
    """Put one change's predictions and what came of them into `path`,
    replacing the same change's rows on the same capture."""
    old = [r for r in load_predictions(path)
           if not (r["change"] == change and r["cap"] == cap)]
    date = next((r.get("date") or "" for r in rows if r["cap"] == cap), "")
    sign = {1: "+", -1: "-", 0: "="}
    for key, exp, hy, oc in outcomes:
        c = got[key]
        old.append({"change": change, "cap": cap, "date": date, "hyp": hy,
                    "key": key, "expect": sign[exp],
                    "new": _fmt(key, c["new"]),
                    "before": _fmt(key, c["before"]),
                    "z": "" if c["z"] is None else f"{c['z']:.2f}",
                    "outcome": oc})
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, PRED_FIELDS, lineterminator="\n")
        w.writeheader()
        for r in sorted(old, key=lambda r: (int(r["cap"]), r["change"], r["key"])):
            w.writerow(r)


def score(path=PREDICTIONS, out=sys.stdout):
    """Each hypothesis: its predictions that came true, went against it,
    or were not shown. Returns {hyp: {outcome: n}}."""
    tab = {}
    for r in load_predictions(path):
        h = r["hyp"] or "-"
        tab.setdefault(h, {}).setdefault(r["outcome"], 0)
        tab[h][r["outcome"]] += 1
    print("hypothesis   as predicted  against  not shown  not read", file=out)
    for h in sorted(tab):
        t = tab[h]
        print(f"  {h:10} {t.get('hit', 0):12d} {t.get('miss', 0):8d} "
              f"{t.get('not shown', 0):10d} {t.get('not read', 0):9d}", file=out)
    return tab


# --- the figure ---------------------------------------------------------------------

#: The panels of the figure: the figures that read a change best.
FIGURE = ("grade", "common", "floor_d3", "swell_share", "weak3", "misf014",
          "hunt_rpm", "b7", "spark_gain", "a032_idle_after", "wot_mg",
          "light_scatter")


def render(rows, lang="en"):
    """Small multiples, capture by capture, the events under the axis; a
    light card, no script."""
    li = 1 if lang == "en" else 2
    rows = sorted(rows, key=lambda r: int(r["cap"]))
    caps = [r["cap"] for r in rows]
    cols, pw, ph, gx, gy, left, top = 2, 340, 92, 84, 58, 46, 92
    w = left + cols * pw + (cols - 1) * gx + 48
    nrow = (len(FIGURE) + cols - 1) // cols
    events = [(i, r.get(f"event_{lang}") or "") for i, r in enumerate(rows)
              if r.get(f"event_{lang}")]
    h = top + nrow * (ph + gy) + 40 + 14 * len(events)
    title = {"en": "Every capture since 24/9, figure by figure",
             "cs": "Každá nahrávka od 24/9, ukazatel po ukazateli"}[lang]
    sub = {"en": "Warm standing idle unless the panel says otherwise; a grey line where something was changed (numbered below).",
           "cs": "Teplé stání, pokud panel neříká jinak; šedá čára tam, kde se něco změnilo (očíslováno dole)."}[lang]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" '
           f'style="max-width:{w}px" font-family="system-ui,-apple-system,Segoe UI,'
           f'Helvetica,Arial,sans-serif" role="img" aria-label="{title}">',
           f'<rect width="{w}" height="{h}" fill="#fcfcfb"/>',
           f'<text x="20" y="30" font-size="17" font-weight="600" fill="#111">{title}</text>',
           f'<text x="20" y="50" font-size="12" fill="#555">{sub}</text>']

    def fmt(v, d):
        s = f"{v:.{d}f}".replace("-", "−")
        return s.replace(".", ",") if lang == "cs" else s

    for n, key in enumerate(FIGURE):
        spec = SPEC[key]
        cx = left + (n % cols) * (pw + gx)
        cy = top + (n // cols) * (ph + gy)
        pts = [(i, value(r, key)) for i, r in enumerate(rows)]
        pts = [(i, v) for i, v in pts if v is not None]
        label = spec[li] + (f" ({unit(spec, lang)})" if unit(spec, lang) else "")
        out.append(f'<text x="{cx}" y="{cy - 10}" font-size="11.5" fill="#111">'
                   f'{label}</text>')
        if not pts:
            continue
        vs = [v for _, v in pts]
        lo, hi = min(vs), max(vs)
        if hi - lo < 1e-9:
            lo, hi = lo - 1, hi + 1
        pad = 0.08 * (hi - lo)
        lo, hi = lo - pad, hi + pad

        def x(i, cx=cx):
            return cx + (i + 0.5) / len(rows) * pw

        def y(v, cy=cy, lo=lo, hi=hi):
            return cy + ph - (v - lo) / (hi - lo) * ph

        for frac in (0.0, 0.5, 1.0):
            tv = lo + pad + frac * (hi - lo - 2 * pad)
            out.append(f'<line x1="{cx}" x2="{cx + pw}" y1="{y(tv):.1f}" '
                       f'y2="{y(tv):.1f}" stroke="#e7e7e7"/>')
            out.append(f'<text x="{cx - 5}" y="{y(tv) + 3.5:.1f}" font-size="9.5" '
                       f'fill="#555" text-anchor="end">{fmt(tv, spec[5])}</text>')
        prev = None
        for k, (i, _) in enumerate(events):
            ex = x(i) - 0.5 * pw / len(rows)
            ey = cy + (19 if prev is not None and i - prev <= 1 else 9)
            prev = i
            out.append(f'<line x1="{ex:.1f}" x2="{ex:.1f}" y1="{cy}" '
                       f'y2="{cy + ph}" stroke="#c9c9c9"/>')
            out.append(f'<text x="{ex + 2:.1f}" y="{ey}" font-size="8.5" '
                       f'fill="#777">{k + 1}</text>')
        # a line joins two captures only where none between them was read
        # without this figure; a gap is drawn as one
        segs, seg = [], [pts[0]]
        for (i0, v0), (i1, v1) in zip(pts, pts[1:]):
            if any(value(rows[j], "grade") is not None for j in range(i0 + 1, i1)):
                segs.append(seg)
                seg = []
            seg.append((i1, v1))
        segs.append(seg)
        for seg in segs:
            if len(seg) > 1:
                line = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in seg)
                out.append(f'<polyline points="{line}" fill="none" '
                           'stroke="#257de0" stroke-width="2" '
                           'stroke-linejoin="round"/>')
        for i, v in pts:
            out.append(f'<circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="3" fill="#257de0" '
                       'stroke="#fcfcfb" stroke-width="1.5"/>')
        last_i, last_v = pts[-1]
        out.append(f'<text x="{x(last_i) + 6:.1f}" y="{y(last_v) + 3.5:.1f}" '
                   f'font-size="9.5" fill="#111">{fmt(last_v, spec[5])}</text>')
        for i in range(0, len(rows), max(1, len(rows) // 9)):
            out.append(f'<text x="{x(i):.1f}" y="{cy + ph + 12}" font-size="8.5" '
                       f'fill="#777" text-anchor="middle">{caps[i]}</text>')
    ey = top + nrow * (ph + gy) + 8
    for k, (i, text) in enumerate(events):
        out.append(f'<text x="20" y="{ey + 14 * k}" font-size="10.5" fill="#444">'
                   f'{k + 1} · {caps[i]} · {_esc(text)}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# --- main -------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add", help="measure a capture into the data file")
    a.add_argument("captures", nargs="+")
    a.add_argument("--event-en", default="")
    a.add_argument("--event-cs", default="")
    a.add_argument("--until", type=float, metavar="S",
                   help="read the capture only to this many seconds")
    c = sub.add_parser("check", help="a capture against every one before it")
    c.add_argument("cap")
    c.add_argument("--expect", nargs="*", default=[])
    c.add_argument("--lang", choices=sorted(WORDS), default="en")
    c.add_argument("--hyp", default="",
                   help="the hypothesis an --expect without @HYP belongs to")
    c.add_argument("--before", metavar="CAPS",
                   help="read the shift against these captures (58-66, "
                        "73) instead of those before the last change: "
                        "for a prediction plan.md wrote against others")
    c.add_argument("--record", metavar="CHANGE",
                   help="keep the predictions and their outcome in "
                        "docs/engine-health/predictions.csv under this change")
    sub.add_parser("score", help="each hypothesis's predictions so far")
    sh = sub.add_parser("share014", help="014's rises by cylinder, the last "
                        f"{SHARE_DAYS} days pooled")
    sh.add_argument("--to", help="YYYY-MM-DD; the latest capture's date by default")
    sh.add_argument("--days", type=int, default=SHARE_DAYS)
    r = sub.add_parser("render", help="the figure")
    r.add_argument("--lang", choices=("en", "cs"), default="en")
    r.add_argument("--out", default=os.path.join(HERE, "..", "docs",
                                                  "engine-health", "captures.svg"))
    args = ap.parse_args(argv)
    if args.cmd == "add":
        rows = load()
        for p in args.captures:
            rec = measure(p, until=args.until)
            if len(args.captures) == 1:
                rec["event_en"], rec["event_cs"] = args.event_en, args.event_cs
            rows = upsert(rows, rec)
            save(rows)
            print(f"{rec['cap']}: {sum(1 for k in KEYS if rec.get(k) is not None)} "
                  f"of {len(KEYS)} figures")
        return 0
    if args.cmd == "check":
        rows = load()
        cap = args.cap.split("_")[0]
        base = parse_base(args.before) if args.before else None
        got, outcomes = check(rows, cap, args.expect, args.lang, hyp=args.hyp,
                              base=base)
        if args.record:
            if not outcomes:
                raise SystemExit("--record wants --expect")
            record(args.record, rows, cap, got, outcomes)
        return 0
    if args.cmd == "score":
        score()
        return 0
    if args.cmd == "share014":
        got = share014(load(), args.to, args.days)
        if got is None:
            raise SystemExit("no 014 rises in that span")
        pct, total, caps, d0, d1 = got
        print(f"014 standing rises, {d0} to {d1} ({args.days} days; captures "
              f"{', '.join(caps)}): {total:g} counts; "
              + ", ".join(f"{c} {pct[c]:.0f} %" for c in (3, 4, 1, 2)))
        return 0
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render(load(), args.lang))
    return 0


if __name__ == "__main__":
    sys.exit(main())
