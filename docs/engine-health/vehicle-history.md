# The vehicle — what it is, what it has done, and what has been changed on it

**The car's service book and nothing more**: what was replaced or
serviced, when, at what distance, with what part. How the idle was
investigated — what each job found and each test showed — is
`idle-log.md`; what is still open is `open.md`, what is settled
`refuted.md`. **A permanent document**: it outlives `open.md`.

The full previous version, with the reasoning since moved out:
`git show d327332:docs/engine-health/vehicle-history.md`.

⚠ **Provenance.** Distances and service dates are the **owner's
records**, not measurements by this project; anything derived here is
marked *(derived)*. The fuel bought at the pump is
`docs/firmware/fuel-check.md`.

---

## The vehicle

| | |
|---|---|
| Model | VW New Beetle |
| VIN | `WVWZZZ9CZYM……` — **the serial deliberately left out** of this public repository (*owner's decision*, 12/10/2026). `9C` New Beetle, `Y` model year 2000, `M` Puebla (ISO 3779 structure, a reading rather than a document) |
| Engine | **2.0 l AQY**, 85 kW — ECU `06A 906 018`, labels `06A-906-018-AQY.LBL` |
| Platform | PQ34 |
| Bought | **25 September 2017** at 126,200 km |

**The engine warning lamp was masked inside the cluster by the previous
owner.** Uncovered within days of the purchase; it has worked normally
since. It had been hiding a faulty pre-cat oxygen sensor (10/2017,
below). Nothing is known of what it reported before 9/2017; every
symptom in `docs/` is dated after it, with a working lamp.

---

## Distance and use

| | |
|---|---|
| At purchase, 25 Sep 2017 | 126,200 km |
| At 11 Aug 2026 | **153,032 km** (the bus, 0x520, captures `08`–`17`) |
| At 11 Sep 2026 | **153,088 km** (the bus, capture `18`) |
| At 13 Sep 2026 | about 154,000 km — *a round figure: the bus read 153,088 two days before and 153,569 on 24/9* |
| At 24 Sep 2026 | **153,569 km** (the bus, capture `20`) |
| At 23 Oct 2026 | **154,501 km** (`photos/odometer-2026-10-23.jpg`; the cluster's trip 289.4 km since the fill of 17/10) |
| At 24 Oct 2026 | **154,755 km** (`photos/odometer-2026-10-24.jpg`; the cluster's trip 543.5 km since the fill of 17/10, zeroed at this fill) |
| At 26 Oct 2026 | **154,999 km**, the oil change (*owner*) |
| At 27 Oct 2026 | **155,024 km**, the first oil top-up (*owner*) |
| At 29 Oct 2026 | **155,193 km** (`photos/odometer-2026-10-29.jpg`), the fill; the cluster's trip read 151.4 km, zeroed by the battery disconnect of 27/10 at about 155,042 |
| At 31 Oct 2026 | **155,277 km** (album, 20:14), after the can; the cluster's trip 83.5 km since the fill of 29/10 |
| At 3 Nov 2026 | **155,357 km** (`photos/odometer-2026-11-03.jpg`), at the tuner before the map; the cluster's trip 164.1 km since the fill of 29/10 |
| At 5 Nov 2026 | **155,546 km** (album, 22:07), the oil level read (`open.md` H18); the cluster's trip 190.7 km, zeroed at about 155,355 — at the tuner on 3/11, most likely the ECU's work (*reasoned*). *This said "since the fill of 29/10" until 8/11.* |
| At 8 Nov 2026 | **155,691 km** (album, 10:38), on reserve, before the part fill below; the cluster's trip 335.8 km, zeroed at about 155,355 as above |
| At 8 Nov 2026, the fill | **155,707 km** (album, 10:56), the cluster's trip 351.1 km |
| At 9 Nov 2026 | about **156,000 km**, the hydrogen clean (the provider's certificate, rounded; the bus read 155,834 the next afternoon, so about 155,8xx) |
| At 10 Nov 2026 | **155,834 → 155,853 km**, the relearn drive home (the bus, 0x520, the unfiltered capture of `47`) |
| At 12 Nov 2026 | **155,969 → 156,011 km**, the captured warm drive (the bus, 0x520, capture `49`) |
| At 12 Nov 2026, evening | **156,011 → 156,030 km**, the queue drive (the bus, 0x520, capture `50`) |
| At 14 Nov 2026 | **156,069 → 156,089 km**, the first drive on the new N80 (the bus, 0x520, capture `51`) |
| At 15 Nov 2026 | **156,089 → 156,104 km**, the second, gentle drive on the new N80 (the bus, 0x520, capture `52`) |
| At 15 Nov 2026 | **156,105 → 156,137 km**, the drive to 8h's loads and its stop (the bus, 0x520, capture `53`) |
| At 17 Nov 2026 | **156,204 → 156,243 km**, the first drive on the new lower manifold gasket (the bus, 0x520, capture `54`) |
| At 18 Nov 2026 | **156,365 km**, the top-up with the first can of 6t (*owner*) |
| At 22 Nov 2026 | **156,539 km**, the fill with the second can of 6t (the album 23:16) |
| At 26 Nov 2026 | **156,868 → 156,921 km**, the captured drive of 8ad (the bus, 0x520, capture `55`) |
| At 30 Nov 2026 | **156,953 km** (*owner*, off the cluster), after the morning's two drives; 6t's second tank at its end, 4.7 l indicated |
| At 30 Nov 2026, the fill | **156,962 km** (the display's album, 16:55), the cluster's trip 0.3 km, zeroed at the fill (*reasoned*); 6t's second tank down to 2.0 l indicated before it, plain fuel after |
| At 1 Dec 2026 | **156,969 → 157,009 km**, 8e's captured drive on the new rear probe (the bus, 0x520, capture `56`); **157,003 km** on the cluster at 8ah (the album, 01:42:34) |
| At 1 Dec 2026, evening | **157,009 → 157,021 km**, 8f's captured drive to football (the bus, 0x520, capture `57`) |
| At 1 Dec 2026, night | **157,021 → 157,034 km**, 8f's captured drive home from football, to about 1½ minutes into the drive home (the bus, 0x520, captures `58` and `59`) |
| At 2 Dec 2026, night | **157,035 → 157,074 km**, 8ae's captured drive on the meter's renewed plug, to the house (the bus, 0x520, capture `60`) |
| At 2 Dec 2026, morning | **157,074 → 157,094 km**, 8ae's second captured drive, to about four minutes before its end (the bus, 0x520, capture `61`) |
| At 2 Dec 2026, late morning | **157,095 → 157,104 km**, 8ae's third captured drive, to work, to the moment he drove off again (the bus, 0x520, capture `62`) |
| At 2 Dec 2026, night | **157,124 km** (the album, 23:16), after the drive home from work; the converter's firmware 2.0 flashed |
| At 8 Dec 2026, afternoon | **157,185 → 157,233 km**, Step 1's captured drive after the garage and the drive home (the bus, 0x520, captures `63`–`64`) |
| At 8 Dec 2026, late evening | **157,234 → 157,267 km**, `first1`, the first of the three captured drives with nothing changed, to about two minutes into the drive home (the bus, 0x520, capture `65`) |
| At 10 Dec 2026, night | **157,270 → 157,316 km**, `step2`, Step 2's captured drive after the earth point by the ECU, to "konec" on the way home (the bus, 0x520, capture `66`) |
| At 12 Dec 2026, night | **157,394 → 157,410 km**, `ecu2`'s captured drive, the first on Stage Z at 4 steps, to the garage (the bus, 0x520, captures `67`–`68`) |
| At 13 Dec 2026, afternoon | **157,410 → 157,430 km**, `ecu2b`, Stage Z's second captured drive, to "konec" at the end of its warm stop (the bus, 0x520, capture `69`) |
| At 13 Dec 2026, night | **157,433 → 157,466 km**, `ecu3`'s captured drive, the idle's spark 8 steps later in the idle rows only (the bus, 0x520, capture `70`) |
| At 14 Dec 2026, night | **157,468 → 157,484 km**, `ecu3c`, 8 steps later in every row (capture `71`); **157,484 → 157,515 km**, `ecu5c`, 8 earlier in every row (`72`); **157,515 → 157,526 km**, `ecu6`, 10 later in every row, to its warm stop's end (`73`) (the bus, 0x520) |
| At 14 Dec 2026, midday | **157,529 → 157,548 km**, `ecu7`, the steep spark, to driving off after its warm stop (the bus, 0x520, capture `74`) |
| At 14 Dec 2026, evening | **157,548 → 157,565 km**, `ecu8`, the idle at 860 rpm, to the end of its warm stop (the bus, 0x520, capture `75`) |
| At 15 Dec 2026, night | **157,568 → 157,601 km**, `fuel3`'s captured drive (the bus, 0x520, capture `76`) |
| At 15 Dec 2026, night | **157,608 → 157,621 km**, `fuel13`'s captured drive (the bus, 0x520, capture `77`) |
| At 15 Dec 2026, early morning | **157,621 → 157,633 km**, `fuel34`'s captured drive, to the end of its warm stop (the bus, 0x520, capture `78`) |
| At 15 Dec 2026, midday | **157,635 → 157,651 km**, `fuel134`'s captured drive, to the end of its warm stop and the cut of 4 (the bus, 0x520, capture `79`) |
| At 15 Dec 2026, evening | **157,652 → 157,668 km**, `fuel134b`'s captured drive, to the end of its warm stop and the cut of 4 (the bus, 0x520, capture `80`) |
| At 15 Dec 2026, night | **157,669 → 157,702 km**, `fuel134-adv8`'s captured drive, to the end of its warm stop and the cut of 4 (the bus, 0x520, capture `81`) |
| At 16 Dec 2026, evening | **157,738 → 157,759 km**, `alt1`'s captured drive home, its 57-minute warm stop and the cut of 4 (the bus, 0x520, capture `82`) |
| At 16 Dec 2026, night | **157,759 → 157,782 km**, `alt2`'s captured drive out (the bus, 0x520, capture `83`) |
| At 16 Dec 2026, night | **157,782 → 157,802 km**, `alt3`'s captured drive back, to a few minutes before home (the bus, 0x520, capture `84`) |
| At 17 Dec 2026, night | **157,804 → 157,844 km**, `image`'s captured drive, its warm stop, the cut of 4 and the way home to a last stop (the bus, 0x520, capture `85`) |
| **Covered in ownership** | **29,800 km over 9.1 years** (to 12 Nov 2026), about 3,300 km a year *(derived)* |

Odometer at the start of each year, from the owner's expense sheet
(round readings, *owner*, 20/10/2026):

| When | Odometer | Covered *(derived)* |
|---|---|---|
| 9/2017 | 126,200 km | — |
| 2/2018 | 135,000 km | 8,800 km in the first five months |
| 2/2019 | 139,000 km | 4,000 km in 2018 |
| 1/2020 | 142,000 km | 3,000 km in 2019 |
| 1/2022 | 152,000 km | 10,000 km over 2020–2021 |
| 1/2023 | 152,900 km | 900 km in 2022 |
| 1/2024 | 153,500 km | — |

| Year | Distance |
|---|---|
| 2023 | 900 km |
| 2024 | 600 km |
| 2025 | **0 km** — laid up, and **deregistered** |
| 2026 | re-registered September |

The 900 + 600 + 0 of 2023–2025 agrees with the **~1,500 km since the
plugs and leads of 12/2022** *(derived)*.

⚠ **Since the 13/9/2026 reading**: about 450 km to the Šumava and back,
ending 19/9/2026 (*owner-reported, not an odometer reading*), then the
investigation's drives (24/9, 25/9 about 100 km of motorway, 3/10, 4/10,
9/10, 10/10 and later). **No odometer reading taken
until 23/10/2026**, in the first table.

---

## Service entries from the owner's expense sheet, 2018–2026

*Owner's records; descriptions as he wrote them, makes not stated unless
given.*

| Date | Entry | Where |
|---|---|---|
| 20/6/2018 | service: A/C, **plugs, leads**, radiator, exhaust repair | a garage |
| 30/6/2018 | chiptuning (below) | the tuner |
| 6/7/2018 | **new MAF** | — |
| 12/7/2018 | dipstick, cap and a seal, against an oil leak (work table) | service record |
| 31/8/2018 | A/C, STK, **the intake looked at: no fault found; compression about 13 bar** (below) | Dakuma |
| 10/10/2018 | oil and oil filter (long-life) | — |
| 9/1/2020 | service: oil, **plugs**, boots, track-rod ends, **battery, thermostat** | Spei |
| 10/8/2021 | annual service: arms, brakes, oil, **decarbonisation, with hydrogen** (*owner*, 3/11/2026, found in his records; *this said "what kind is not recorded" until then*), filters; how the car ran after it is not remembered | Spei |
| 16/8/2022 | oil, STK, brake cleaning | Dakuma |
| 22/12/2022 | **plugs and leads, NGK** (invoice) | Dakuma |
| 15/6/2026 | oil and filter, the old fuel drained | the owner |
| 25/6/2026 | new ignition coil | — |
| 17/9/2026, 10/10/2026 | plugs and leads, NGK | Dakuma, then the owner |

**Plugs changed five times in the ownership, leads four**: 6/2018,
1/2020 (plugs only), 12/2022, 9/2026, 10/2026. The owner believes every
set was NGK; it is proven for 12/2022 and both sets of 2026, and 6/2018 and
1/2020 are to be checked against theirs.

---

## Work done to the engine, fuel and intake tract

Rows of September and October 2026 in the order the work was done.
Owner-supplied from service records or from his own work.

| Part | Fitted | Age in distance |
|---|---|---|
| **Both oxygen sensors, new: front Bosch `0 258 006 978`, rear Bosch `0 258 010 032`** (TecDoc's for the AQY, checked against the VIN at the shop); **no part number on the old probes or the new** (*owner*); 4-pin connectors, the same purple coding as the old (`photos/lambda-connector-new-2026-11-10.jpg`, `…-old-…`). Tightened by hand, about 50 Nm estimated, no torque wrench (the slotted socket's slot too narrow for the lead); the leads below tidied, the old ones had hung out (*owner*; `photos/lambda-rear-new-fitted-2026-11-10.jpg`); the threads carry Bosch's own paste (`photos/lambda-front-new-paste-2026-11-10.jpg`). The old probe plugging the spare boss left in place. **The old front probe's tip coated in a cracked grey-beige layer**, the rear's dark and clean (`photos/lambda-front-old-tip-2026-11-10.jpg`, `photos/lambda-rear-old-tip-2026-11-10.jpg`); the old probes kept; **the new rear probe's signal fell to zero under load on the drive home the same day, P0137 sporadic, cleared by the owner** (`open.md` S23); **the new rear probe taken out again and the old rear probe refitted, 12/11/2026 just after midnight** (both measured cold first: heater 8.3 Ω new, 9.2 Ω old, every other pair open; the album 00:29), so the front is new and the rear old; **on the drive of 12/11 the old rear probe read healthy and stored no P0137, so the new rear probe goes back to the seller** (`open.md` S23); **sent back under warranty 13/11/2026; the claim refused 24/11/2026** (no company registration number for a professional fitting), the failed new probe came back to the owner, kept but of no use; **another new rear probe, Bosch `0 258 010 032`, bought from another shop the same day, due by 29/11/2026, expected 26/11** (*owner*, 25/11), the old rear probe on until it comes (*owner*, 24/11) | **10/11/2026**, by the owner *(previously 10/2017, never changed until then)*; the rear back to the old **12/11/2026** | ~0 |
| **Timing belt, its tensioner and idler, the water pump, the ribbed belt, and a new alternator** (a garage; *the owner*, 8/12/2026: "the timing was OK, only the belts stretched"; nothing else found; parts' makes come with the invoice) | **8/12/2026** | 0 |
| Timing belt and water pump (renewed 8/12/2026, above). **Its marks read 13/11/2026**: the cam's OT set, the crank pulley's notch 30–60° short of its groove by eye (*the owner*, the same evening: 2–3 cm at least, not over 5, along the rim, the pulley's diameter not measured) — the cam advanced if those are the true marks, the size not settled, and the air at full throttle against so much (`refuted.md` C34: the timing found right at the renewal, 8/12); the owner has decided on a renewal at a garage (`plan.md` 8q) | **10/2017** | ~29,800 km |
| Fuel filter | **12/2017**; another bought 10/2022, believed the wrong type and never fitted (no record either way) | 4 or 9 years, **not established** |
| Chiptuning, described by the owner as mild | 6/2018 — **confirmed by the original order email** (*owner*, 12/10/2026). The tuner kept the original map; writing it back was set for 22/10/2026, postponed, and **was done on 3/11/2026** at 155,357 km, by the same tuner; the adaptations reset with it (032 0.0 / 0.0 %, 055 0.00, `test/fixtures/vcds/vcds-step5a-adaptations-032-055.csv`). **What the remap had changed**, off the tuner's two flashes: five tables, less fuel and more advance at high speed and the highest load only (`open.md` H14). *This said "booked for 3/11/2026" until it was done.* *This said "the car is not going back to standard" until 12/10* | — |
| MAF sensor | 7/2018 *(connector cleaned 7/2026)* | not recoverable |
| Dipstick, cap and a seal recorded as "valve seal", against an oil leak. *Owner's recollection (27/9/2026), not certain:* the dipstick's neck was cracked; the seal probably the rubber it seats in, not the valve cover gasket. Record not kept | **12/7/2018** | — |
| **Fuel tank** | **replaced inside the ownership, date not recoverable** (*owner certain*). *An earlier revision said the tank had never been touched* | unknown |
| Fuel pump, Bosch | 10/2022 | ~1,500 km |
| Spark plugs and leads, **NGK both** (Dakuma invoice, 22/12/2022, no part numbers; not kept here, it carries the owner's name and plate) | 12/2022 *(replaced 9/2026)* | ~1,500 km — came out destroyed (below) |
| Ignition coil | 6/2026 | ~0 |
| Coolant: **changed in 6/2026** (*owner*, 15/12/2026, "I think"), and **once more since, whether changed whole or topped up not remembered** (*owner*); the water pump's renewal of 8/12/2026 (below) opened the circuit too, how it was refilled not recorded | 6/2026 | — |
| Engine oil (filter presumably, not stated): **Total *Quartz***, the same as the new fill by his recollection; whether the *9000 Energy* or the plain *9000* not remembered (*owner*, 23/10/2026) | **6/2026**, **about three years after the change before it** (*owner*, 23/10/2026), the car having stood outdoors nearly a year of that (2025, `Distance` above); **the filler cap's underside slightly brown with condensed water** at the change, not coolant (*owner*); **the old oil really black**, changed without a flush (*owner*, 24/10/2026). At the upper mark on 27/9/2026. **Topped up at some point since the change** — the last top-up left it about 1 mm over the upper mark, **and it was still there on 24/10/2026** (*owner*, 25/10/2026; the date not given). *This said "not topped up since" until then.* | about 700 km to 27/9 (*owner's estimate*); odometer at the change not recorded |
| Throttle body `06A 133 064 H` (VDO `408 237/111/017`) | **original until 2/10/2026** (kept). 6/2026: inspected, already clean, new gasket, adaptation run. *Part number read off the label, photographed 26/9/2026; an earlier revision gave `028 129 748`, unsourced* | the car's |
| Fuel pressure regulator `037 133 035 C`, **3 bar** printed on it (*read off the part*, 10/10/2026) | **6/2026** (*owner*, 25/10/2026; *this said 7/2026 until then*) | ~0 |
| The regulator's vacuum hose, 4 mm, to a narrow tube on the intake; **the old one well perished** (*owner*, 25/10/2026). The new one rubber with an outer layer, where bought not remembered, **no clip**; off and on many times with the intake work, and **at least once left on while the intake came off, which pinched it** — the crack likely from that, **from about September** (*owner*, 25/10/2026; *this said "left off at least once" until he corrected it*); **found 25/10/2026 with its intake end breaking up** — layers parted with voids between them, a crack from the bore outwards (`photos/fpr-vacuum-hose-2026-10-25-end.jpg`) — still blowing through (*owner*). **25/10: cut back about 1 cm at that end and turned round, the cut end now on the regulator; the crack still in the fresh cut** (`photos/fpr-vacuum-hose-2026-10-25-after-cut.jpg`). **Replaced 25/10/2026** (below). |
| **The regulator's vacuum hose, new**: STARLINE fuel hose, rubber, 4 × 8 mm (AutoKelly `PH G040080`), both ends cut fresh, **a spring clip at each end** (`photos/fpr-vacuum-hose-2026-10-25-fitted.jpg`, `…-old-and-new.jpg`) | **25/10/2026**, by the owner | ~0 | **6/2026** (*owner*; the regulator itself 6/2026 too) | ~0 |
| Purge valve N80, **Bosch `0 280 142 353`, VW `1C0 906 517 A`**, date code `040` (*read off the part*, 6/11/2026, `photos/n80-2026-11-06-label.jpg`), in its rubber holder `051 133 459 A`; its rubber hoses old but sound, no granules or fuel smell in the canister side (*owner*) | **not known** — original or replaced before; P0440 stored 1/2018 and 6/11/2026 (`open.md` S21). **Taken out, cleaned with its contacts and refitted, 6/11/2026** (*owner*); replaced with the same part only if P0440 comes back (`plan.md` 8a; *until 9/11 also "or the decarbonisation changes nothing"*; it changed cylinder 3). *This said "to be replaced" until then.* | — |
| **Charcoal canister `1HM 201 801 B`**, its housing `171 201 813`, `3KD`, `PP5`, Mexico (*read off it*, 11/11/2026, the album 18:06–18:23; *this said "`… 201 813`, first group not clear" until then*): **found bypassed** — the line from the tank joined straight to the line to N80, the canister's port open (*owner*, 11/11/2026, the album); sound — dry inside, passes, holds with its top ports closed; the line across its top the mould's (the album, 18:55) | **before the owner's time**, not known | — |
| **Vent valve at the top of the filler neck, VW `1C0 201 756`** (*read off it*, 11/11/2026): **works** — passes as fitted, closed upside down (*owner*; *this said "stuck closed" briefly, the first test had it upside down*) | **the car's**, not known | — |
| Heater replacement, dashboard dismantled | **summer 2026, before 11/8**; **battery out for more than a week**, every ECM adaptation restarted | — |
| Small hose, secondary-air combination valve to the intake ahead of the MAF | torn off in the heater work; fault **16795 / P0411** photographed **11/8/2026 16:39**, the same screen reading the fault memory cleared (the album); refitted that day or a few days after. **The engine lamp was lit for it with the engine running in every capture before the clear** (`01`–`07`, 153,029–153,031 km) **and out in every one after** (`09`–`17`, 153,032 km) — read off the bus 10/11 (0x480 b1 bit 3, `docs/firmware/can-decoding.md`) | — |
| Catalytic converter, **flex pipe**, silencer, exhaust gaskets: flex pipe to the tail | **10/9/2026** *(previously 10/2017)*; the old converter found blocked (below). The new front pipe is universal; its lambda boss, **ahead of the converter, behind the front probe**, is closed by **an old lambda probe with its leads cut off short** (`photos/exhaust-blanked-boss-2026-10-12.jpg`; *this said only "blanked-off" until the photo*). The front probe sits **on the manifold**. The manifold-to-front-pipe joint **remade by the garage in this work**, and once before (date not recorded). Rear probe cable re-routed and tied up by the owner 12/10/2026 (`photos/rear-probe-2026-10-12.jpg`, `photos/exhaust-joint-2026-10-12-on-4.jpg`); the converter `photos/converter-2026-10-12.jpg` | ~0 |
| Rear shock absorbers, A/C recharge, minor items | 17/9/2026 | ~0 |
| Upper intake manifold gasket, **Elring `271.230`** (= VW `06A 129 717`, matched to the VIN by the shop) | **17/9/2026 at the garage**, then **23/9 by the owner**; packaging dated 17/9/2026, Carvo s.r.o. (*read off the photo*). *This row used to give one fitting.* New ones again 2/10, 4/10 and 10/10 (rows below) | ~0 |
| **Spark plugs and ignition leads**: NGK `BKUR6ET-10` plugs (*read off one on removal*, `photos/plug-old-2026-10-10-type.jpg`); NGK leads, grey, printed *"NGK SPARK PLUG CABLE"*, *"5ME2"* (`photos/cover-leak-2026-10-04-cleaned.jpg`) | **17/9/2026**, Dakuma; **off 10/10/2026**, kept numbered | ~0 |
| **Compression, 17/9/2026: 12 bar on all four** (*garage-recorded*; *earlier revisions said 13, misremembered*) | — | — |
| Injectors `06A 906 031 C` / Bosch `0 280 155 791`, new from the UK | delivered 22/9, **fitted 23/9/2026** by the owner; three not fully home until refitted 1/10/2026 (`idle-log.md`). **O-rings** (*owner*, 15/11): new ones at the rail on all four; in the manifold those supplied on the injectors on 1, 3 and 4, and on 2 one off an old injector since 1/10 (its own found pinched) | ~0 |
| **Fuel filter, new**, Bosch `0 450 905 318` | **23/9/2026**, with the injectors | ~0 |
| **MAF sensor, new**, genuine VW `06A 906 461 A`, **bought at VW by the VIN** (*owner*, 15/11) (the 2018 unit kept at first, **since thrown away**, *owner*, 28/11: housing Bosch `0 280 218 002`, insert Bosch `F 00C 2G2 032`, read off the album's photographs of 24/9, 10:43 and 11:07 — the type sellers list as `06A 906 461 A`, so the same type went back in). Hose to the throttle on the owner's clamps: at the MAF a rubber-lined pipe clamp, **since 9/10/2026 a worm-drive band clamp `W2 50-70mm`** (`photos/maf-clamp-2026-10-09-*.jpg`); a one-screw band clamp at the throttle | **24/9/2026** (`idle-log.md`, 24/9) | ~0 |
| Injectors' air-shroud line: **new 8 mm sleeves** on the rigid pipe | **1/10/2026**, by the owner | ~0 |
| **Throttle body, new**, Pierburg `7.03703.13.0` (cross-referenced to `06A 133 064 H`, without cruise control), new flange gasket | **2/10/2026**, by the owner; 098 *ADP OK* | ~0 |
| Throttle vacuum elbow `06A 133 374` — **replaced by a longer plain hose**, **8 mm bore**, on a tee whose other thin leg takes 6 mm (*owner*, 12/10/2026); the old elbow kept | **2/10/2026**, by the owner | ~0 |
| **Valve cover gasket** Elring `325.070` — ⚠ **the wrong part, for another engine; off again 3/10/2026** —, **crankcase breather** Febi `32452` (its ring fitted), **filler cap ring** Febi `100690` (= `06A 103 483 D`), sealant Elring `030.793` | **2/10/2026**, by the owner | ~0 |
| **Valve cover gasket, the right one**, Elring `915.653` (listed for AQY), on Dirko Elring `030.793`, with a new Elring `271.230` plenum gasket | **4/10/2026**, by the owner | ~0 |
| **Dipstick guide (orange upper tube), new**, clipped onto the original metal tube, held by a home-made sheet-metal bracket bolted to the head (thread-locked) and cable ties (`photos/dipstick-2026-10-09-final.jpg`). The old guide was not this engine's part — bent the other way, tab about 2 cm lower (`photos/dipstick-2026-10-09-old-vs-new-*.jpg`) — and the original bracket was missing | **9/10/2026**, by the owner (`photos/dipstick-2026-10-09-*.jpg`) | ~0 |
| **Exhaust joint behind the converter**, remade: two-bolt sleeve connector (55 mm) and exhaust sealant, replacing the garage's joint of 10/9. Pipes **54.2 mm** from the converter, **55.0 mm** behind (*owner-measured*, 12/10/2026; *this said the reverse until then*). **Remade again 12/10/2026**: a strip of the old connector, probably galvanised, as a shim round the narrower pipe, sealant under and over, the connector refitted | **9/10/2026** (`photos/exhaust-joint-2026-10-09-*.jpg`); **12/10/2026** (`photos/exhaust-joint-2026-10-12-*.jpg`), by the owner | ~0 |
| **Spark plugs and ignition leads, new**: NGK `BKUR6ET-10` at 25–30 Nm (*NGK box*); NGK `RC-VW254` leads, black, printed *"5MB"* (`photos/leads-new-2026-10-10-*.jpg`). New Elring `271.230` under the plenum. Battery left connected | **10/10/2026**, by the owner | ~0 |
| **Air filter element, new**, Bosch **`S 3714`** = `1 457 433 714` (`photos/air-filter-new-2026-10-12-label.jpg`), replacing one of **1/2023** (*owner's records*; old element `photos/air-filter-old-2026-10-12-*.jpg`). The car stands outdoors all year. **Airbox `1C0 129 607 A`** (element `1J0 129 620`, Mann `C37153`, *read off the lid*, `photos/airbox-2026-10-12-label.jpg`) **found cracked** on the filtered side ahead of the MAF; sealed with putty inside and out, a stopgap (`photos/airbox-crack-2026-10-12-sealed.jpg`, `-sealed-outside.jpg`, `photos/airbox-2026-10-12-detail.jpg`, `photos/airbox-2026-10-12-outlet-maf.jpg`) | **12/10/2026**, by the owner | ~0 |
| Valve cover nuts **re-tightened**: loosened about 90° to a full turn, all eight tightened with the plenum on | **12/10/2026**, by the owner | ~0 |
| **Crankcase breather hose, new**, Gates `EMH118`, for the original `06A 103 493 N` (split at its cuff); **the thin hose to the tee by the runners** and **the 8 mm hose to the throttle** renewed; new clips | **14/10/2026**, by the owner | ~0 |
| **Fuel filler cap, new** — bought for its torn tether, the rubber cord that holds it when unscrewed (*owner*, 6/11/2026) | **about early 10/2026** (*owner*: "about a month ago", 6/11) | — |
| **Fuel cleaner**: one can of Liqui Moly *DFI Cleaner* with about 18 l of OMV MaxxMotion 100 | **15/10/2026** | — |
| Valve cover nuts **re-tightened again** | **the week of 19/10/2026**, by the owner (reported 26/10) | ~0 |
| **Exhaust manifold** (stainless, double-flow, SSP 233 p. 7) | **original, never replaced** (*owner*: rusty outside; a hole cannot be told from below). `photos/manifold-2026-10-12-*.jpg`, `photos/exhaust-flange-2026-10-12-below-*.jpg` | the car's |
| **Idle speed adaptation**, 01 channel 01 (login 01283; `vcds.md`) | **128 = 780 rpm, as found 12/10/2026** (`photos/vcds-idle-adapt-2026-10-12-*.jpg`); raised to **133 = 830 rpm** (the most accepted) and **put back to 128** the same day (*owner*; `refuted.md` D9) | — |
| **Borescope look**: plenum off; inlet ports through the runners, chambers through the plug holes; plugs out and back hand-tight. **Lead 2's plug end tore** on removal. Injector 4's peeling harness tape renewed, the wires whole. **Clean amber oil on every plug thread** (`photos/plug-2026-10-20-cyl*.jpg`). Nothing cleaned. **Ordered from VW, arriving 21/10**: leads `06A 905 409 L`, plugs `101 000 033 AA`; plenum gasket Elring `271.230` (VW `06A 129 717` out of production). A row of their own once fitted | **19–20/10/2026**, by the owner | ~0 |
| Valve cover nuts **checked with the plenum off**: most already tight, the rest tightened | **20/10/2026**, by the owner | ~0 |
| **Spark plugs and ignition leads, VW**: plugs `101 000 033 AA`, whose box reads **"NGK BKUR6ET-10"** — the same plug as the set of 10/10, made in Japan, printed VW/Audi and NGK in black and stamped with the VW number (`photos/plug-vw-2026-10-21-*.jpg`; the 10/10 plug beside one, printed *NGK R* in blue, `photos/plug-ngk-old-vs-vw-2026-10-21.jpg`). Leads `06A 905 409 L` (`photos/leads-vw-2026-10-21-*.jpg`), **much stiffer to the touch** than the NGK `RC-VW254`, and **each plug end has a small rubber ring inside** where it seats on the plug, which the NGK ends do not have (*owner*; the inside of each, `photos/lead-end-vw-2026-10-21-inside.jpg`, `photos/lead-end-ngk-old-2026-10-21-inside.jpg`). Plugs fitted first, then the leads, 1, 4, 2, 3 clockwise from the coil's top tower, routed clear of the plenum (`photos/refit-2026-10-21-ports-covered.jpg`); every end clicked and sits with no play (*owner*). **The plenum refitted on a new Elring `271.230`** | **21/10/2026**, by the owner, bought from VW the same day | ~0 |
| **Fuel: OMV MaxxMotion 100**, always (*owner*, 10/10/2026). Before 9/2017 not known. **Until summer 2026 the tank held fuel about three years old** | 9/2017 to 23/10/2026 | ~28,300 km |
| **Fuel: Orlen Verva 100**, 50.88 l, with the second can of BG 44K; no OMV on the route (*owner*). *This row said "OMV MaxxMotion 100, always" until this fill* | **24/10/2026** at 154,755 km, run down to 2.2 l indicated by 29/10 | 438 km |
| **Fuel: OMV MaxxMotion 100plus**, the fuel of every year before the Verva, 50.16 l to the first click, no cleaner (*owner*) | **29/10/2026** at 155,193 km | — |
| **Fuel topped up from a can: 5 l, perhaps 6**, OMV MaxxMotion 100plus **bought into the can on 8/9/2026** (*owner*), so about eight weeks in the cellar; poured in because it smelt there. *This said "from when the car was laid up in the garden" until he gave the date.* About 46 l in the tank before (*owner's recollection*) | **31/10/2026** at 155,277 km, 83.5 km after the fill of 29/10; **50.0 l indicated after** (album) | — |
| **Fuel: Orlen Efecta 95, 4.76 l** — on reserve, no OMV within reach, enough to reach one in Prague and fill there (*owner*; the pump read off the photo, album 10:39; *the owner called it Verva 95*) | **8/11/2026**, 155,691 km | — |
| **Fuel: OMV MaxxMotion 100, 47.61 l**, to the click | **8/11/2026**, 155,707 km | — |
| **Exhaust heat shields: new clips** on the sheet-metal shields around the exhaust, which rattled at certain engine speeds (*owner*); `open.md` S17's resonance still heard after them. Held once before with nuts over the old clips, which did not hold (date not given) | **31/10/2026**, by the owner | — |
| **Battery disconnected** (every ECM adaptation restarts — *except 055, which a minute's disconnect on 26/10 left alone*) | after the summer heater work, then **23/9, 26/9, 1–2/10, the morning of 4/10, about a minute on 26/10 and from midday 27/10/2026** (several hours), **and on 10/11/2026 from the morning to the afternoon** at work (032 and 055 read all zero after it), **and again 10/11/2026 late night**, the battery taken out to look under it after the probes' harness was taped; **on 24/11/2026 night the battery stayed on but the ECU was unplugged for about an hour** (032 and 055 read all zero before the next drive, 24/11 23:56); **and on 4/12/2026 evening** the battery taken out for the earth point C (032 −5.5 / +8.6 and 055 −1.35 read just before); 098 run 2/10, 4/10, **10/11**, **10/11 late night (ADP OK)** and **4/12 after the earth point C** (*the owner*, done) (on 26/10 and the morning of 27/10 it was only read as a measuring block) | — |
| **Throttle cable slackened** at its detent (*owner*): it had been taken up to the stop on 1–2/10; 054 afterwards about 5° at rest to 90° on the floor | **27/10/2026**, by the owner | — |
| **Accelerator pedal greased** (*owner*): it stuck near the start of its travel, plate jumping 1–4° at a time; smooth afterwards (`idle-log.md`, 27/10 evening) | **27/10/2026**, by the owner | — |
| **Fuel cleaner, BG 44K** (`208`): the first can into 23.5 l of OMV MaxxMotion 100; the second into the Orlen fill of 24/10 (row above) | **23/10/2026** at 154,501 km; **24/10/2026** at 154,755 km | — |
| **Engine oil and filter**: two flushes with **BG EPR** (`109`), each 30 minutes at about 1250 rpm, drained hot, a Bosch `0 451 103 314` filter between; then **VW filter `06A 115 561 B`**, a **new VW drain plug** at about 30 Nm, **Total *Quartz 9000 Energy* 5W-40**, about 4 l. Next changes: EPR each time until the symptoms are settled, at most once a year (*owner*) | **26/10/2026** at 154,999 km, by the owner | 0 |
| Engine oil **topped up**, about 0.4 l, after the level fell overnight as the oil ran back from the head; at the top mark after the next drive | **27/10/2026** at 155,024 km, by the owner | — |
| **Decarbonisation, with hydrogen**, Bez Karbonu (HPower s.r.o.), Prague: oxyhydrogen from a machine of 800 l/h run at about 60 % (*owner*), into the intake behind the MAF, the engine held at 1,750–2,150 rpm by the provider for about an hour and at idle for the last two minutes, never stopped; a certificate given. The second such clean (the first 10/8/2021, above) | **9/11/2026** at about 156,000 km (the certificate's rounding) | — |
| **Purge valve N80, new**: Bosch `0 280 142 353`, VW `1C0 906 517 A`, the same part as the old one, which is kept (*owner*); **the small rubber hose from N80 to the plastic line back to the canister and tank renewed** — the old one well worn; the hose on N80's other side left on, too awkward to reach (*owner*); photographs in the album (*owner*) | **14/11/2026** at 156,069 km, by the owner (`plan.md` 8a); the fault memory empty and 032/055 photographed just before (*owner*): −9.4 / +7.8 %, −1.24 g/s | ~0 |
| **Fuel cleaner, BG 44K Platinum** (`208`), the first of `plan.md` 6t's two cans, poured in at a 4 l top-up of OMV: about **25 l in the tank** with it (21 l indicated before, 24–25 after; *owner*) | **18/11/2026** at 156,365 km, by the owner | — |
| **Fuel cleaner, BG 44K Platinum** (`208`), the second of `plan.md` 6t's two cans, into a full tank: **51.38 l** to the click, 0.2 l indicated before (the album 23:16), 51 l on the MFD after (*owner*) | **22/11/2026** evening at 156,539 km, by the owner | — |
| Engine oil **topped up, about 0.2 l**, the level about 2 mm under the top mark; the same day **an oil leak found at the oil cooler's line from the sump, under a makeshift rubber repair from before his ownership** (`open.md` S28) | **29/11/2026**, by the owner; the odometer not given | S28 |
| **Rear oxygen probe, new**: Bosch `0 258 010 032`, bought 24/11 from another shop (the first of its kind failed, `open.md` S23, its warranty refused); **the old rear probe off**; **the probes' harness in a new corrugated sleeve**, pulled over the joints of 25–26/11 (the old sleeve broken at its end, taped since); the battery left connected, nothing cleared, 032 and 055 to be read cold at the start of the next drive (`plan.md` 8e); **photographed**: the new probe beside the old on the desk (the album 30/11 23:46), the lead from below in its sleeve along the floor to its clipped connector, clear of the converter (1/12 00:04–00:19); **healthy on its first drive**, no code, 0.5–0.7 V driving (`56`, 1/12; `open.md` S29 for its swing at a warm idle) | **30/11/2026** night, by the owner; 156,969 km at the next start (the bus, `56`) | 0 |
| **The air mass meter's plug renewed**: the housing `1J0 973 999 A` and three repair wires `000 979 026 E` (a terminal at each end, cut in two: six leads, five used, one spare; *the owner*) (arrived 1/12), wire by wire into the car's harness, the battery and the ECU left connected, nothing cleared (`plan.md` 8ae); the old plug's broken lock of 15–16/11 gone with it; the car half measured with the ignition on, the same contacts live as at 8y and contact 3 earth, and a test start without a fault (*the owner*); **photographed** (the album, 1/12 23:57 to 2/12 02:47, 42 frames: all five contacts on new yellow repair leads, each joined to the old wire with an insulated red crimp butt connector, the joints staggered and taped one by one, the bundle taped and back in its corrugated sleeve; the old terminals tinned, their contact tips yellow, none visibly burnt or green, but loose in a brittle housing whose lock fell to pieces (*the owner*); the new terminals closed tubes, not gold-plated, a tighter grip (*the owner*); the new housing (the album's last frame, 2/12 02:46:41) has a blue lock and a face unlike the old red-locked one, and sits much firmer on the meter (*the owner*); the meter's own socket dry, a little dust on its lower lip) | **1–2/12/2026** night, by the owner; 157,034 km (the bus, the end of `59`) | 0 |
| **The ECU reflashed over OBD by the owner** (NefMoto's ECUFlasher, a KKL cable bridged OBD 13–16 for pin 43; the garage, the battery on a charger; `ecu/README.md`): **first the tuner's original written back** (00:25–00:41, read back equal), **then Stage Z at 4 steps** (01:06–01:23, `ecu/m59img.py stagez --steps 4`: the idle's spark tables 0x0B87B and 0x0B850 four steps of 0.75° later up to 1,000 and 1,200 rpm, the idle target 780 untouched, the checksum kept; read back equal). **Every adaptation reset by it** (032 −3.9 / +7.0 % and 055 −1.04 g/s read before). The ECU's flash status counts the writes (`00 01 01 00` after the first). Both whole images stay in the owner's private artifact, never here | **12/12/2026** night, by the owner with Claude; 157,394 km at the next start (the bus, `67`) | 0 |
| **The ECU reflashed four times over OBD by the owner, the spark series** (`ecu/README.md`; `plan.md` *Which image stays*): the black cable writing, the blue one reading. **`stagez-8-idle.bin`** (`ecu3`, the idle's spark tables 8 steps later in the idle rows only, the cranking rows the original's; written 21:44–22:01 over Stage Z 4, read back equal 22:03–22:24); **`stagez-8.bin`** (`ecu3c`, 8 later in every row up to 1,000 and 1,200 rpm; 23:33–23:49, not read back); **`advance-8.bin`** (`ecu5c`, 8 earlier in every row; built at the car, verified, written 01:11–01:27); **`stagez-10.bin`** (`ecu6`, 10 later in every row; built at the car, verified, written 02:31–02:46). **Every adaptation reset by each flash** (032 0.0 / 0.0 % read after the second); **the throttle's basic setting 098 run by the owner by hand** after the third and the fourth. Other units' sporadic faults after the writes (17, 19 01314; 46 01483, 00928), cleared by the owner; the engine's fault memory empty at every read. `stagez-10.bin` in the ECU until `ecu7` (below). The images stay on the laptop and in the owner's private artifacts, never here | **13/12/2026** evening to **14/12/2026** 02:46, by the owner with Claude; 157,433–157,526 km over the four captured drives (the bus, `70`–`73`) | 0 |
| **The ECU reflashed over OBD by the owner, `ecu7`**: **`steep.bin`** (the idle's base spark `0x0B850` tilted about the idle: 11.0° at 600 rpm, 4.25° at 760, −4.75° from 960; `0x0B87B` the original's; built 14/12 by `m59img.py shaped --recipe steep`), written over `stagez-10.bin` with the black cable, cold, 12:09–about 12:23, no read-back; **every adaptation reset**; the sporadic "no communication" codes (the cluster, sometimes the gateway) cleared and **the throttle's basic setting 098** run by the owner by hand. `steep.bin` in the ECU until `ecu8` (below); not kept (`plan.md`, *`ecu7` read*). The image stays on the laptop and in the owner's private artifacts, never here | **14/12/2026** midday, by the owner with Claude; 157,529 km (the bus, `74`) | 0 |
| **The ECU reflashed over OBD by the owner, `ecu8`**: **`idle860-z10.bin`** (`stagez-10.bin`'s spark — the idle's two spark tables 10 steps of 0.75° later — with the idle curve's 20 °C and 85 °C points at **860 rpm**; built by `m59img.py shaped --recipe idle860-z10`), written over `steep.bin` with the black cable, `--slow`: the first attempt 16:24 stopped at 50 % (the cable not fully home), the second 16:35–16:51 succeeded, checksum matched, no read-back; **every adaptation reset**; the sporadic "no communication" codes cleared and **the throttle's basic setting 098** run by the owner by hand. **`idle860-z10.bin` in the ECU**; `advance-4.bin` (`ecu9`) next (`plan.md`, *`ecu8` read*). The image stays on the laptop and in the owner's private artifacts, never here | **14/12/2026** evening, by the owner with Claude; 157,548 km (the bus, `75`) | 0 |
| **The ECU reflashed three times over OBD by the owner, the per-cylinder fuel factor** (`ecu/README.md`, *The per-cylinder fuel factor*; built by `m59img.py shaped --recipe ...` from the original, ecuflash-master, `--slow`, checksum matched each time, no read-back; **every adaptation reset by each**; the no-communication codes cleared and **098** by the owner after each): **`fuel3.bin`** over `idle860-z10.bin` 01:20–01:3x (the factor's mask `0x06D8C` 05 → 02, its map `0x092CC`'s 800 and 1,000 rpm rows at 148: 3 alone +15.6 %), **`fuel13.bin`** over it 03:13:42 (mask 03, 1 and 3 at 138), **`fuel34.bin`** over that 04:46–05:0x (mask 06, 3 and 4 at 138). `fuel134` chosen 15/12 (`plan.md`). The images stay on the laptop and in the owner's private artifacts, never here | **15/12/2026** night, by the owner with Claude; 157,565–157,621 km (the bus, `76`–`78`) | 0 |
| **The ECU reflashed over OBD by the owner, `fuel134.bin`** (the per-cylinder fuel factor's mask 05 → 07, 1, 3 and 4 at 138, the sum 542; `m59img.py shaped --recipe fuel134` from the original, SHA-256 `d7c98f6b…37dd`, ecuflash-master, `--slow`, checksum matched, no read-back; **every adaptation reset**; the no-communication codes cleared and **098** by the owner) over `fuel34.bin`. `fuel134.bin` in the ECU until `fuel134b` (below) | **15/12/2026** about 11:0x, by the owner with Claude; 157,635 km (the bus, `79`) | 0 |
| **The ECU reflashed over OBD by the owner, `fuel134b.bin`** (the same mask `07`, 1, 3 and 4 at **134**, the sum 530, 17 cells changed from the original; `m59img.py shaped --recipe fuel134b` and `verify`, SHA-256 `4946e33c…c542f`; the black cable, `flash_m59.py write --recipe fuel134b --slow`: the slow init failed twice then connected, the byte sum matched, SUCCEEDED, no read-back; **every adaptation reset**; the no-communication codes and `79`'s cut's cleared and **098** by the owner) over `fuel134.bin`. `fuel134b.bin` in the ECU until `fuel134-adv8` (below) | **15/12/2026** afternoon, by the owner with Claude; 157,652 km (the bus, `80`) | 0 |
| **The ECU reflashed over OBD by the owner, `fuel134-adv8.bin`** (`fuel134`'s fuel — the mask `0x06D8C` 05 → 07, sixteen fuel cells at 138 — with the two idle spark tables 8 steps earlier, as `stagez --steps 8 --advance`; 57 cells changed from the original; `m59img.py shaped --recipe fuel134-adv8` and `verify` OK, SHA-256 `a8dbe515…4c92`; the black cable, `flash_m59.py write --recipe fuel134-adv8 --slow --yes` from 22:20:08, the byte sum matched, the first wake's flash checksum matched, SUCCEEDED, no read-back; **every adaptation reset**; the no-communication codes cleared and **098** by the owner) over `fuel134b.bin`. **`fuel134-adv8.bin` in the ECU** | **15/12/2026** night, by the owner with Claude; 157,669 km (the bus, `81`) | 0 |
| **The ECU reflashed over OBD by the owner, `fuel134-adv8-swing6-throttle.bin`** (`fuel134-adv8.bin`'s fuel and spark, with the lambda controller's gain maps at 6 / 20 in the two cells of each the warm idle runs between and the throttle model's twin maps read at the throttle body's own angles in five columns; 197 cells changed from the original; `m59img.py shaped --recipe fuel134-adv8-swing6-throttle` and `verify` OK, SHA-256 `34aa1829…`; the black cable, `--slow`, the byte sum matched, no read-back; **every adaptation reset, the crank wheel's among them** — misfire detection counted nothing until it was learnt again on the overrun, `ecu/README.md`, *Misfire detection*; the no-communication codes cleared and **098** by the owner) over `fuel134-adv8.bin`. **`fuel134-adv8-swing6-throttle.bin` in the ECU** | **16/12/2026** before midnight, by the owner with Claude; 157,802–157,804 km (the bus, `84`, `85`) | 0 |
| Engine oil **topped up, about 0.15 l**, nothing new (*owner*); the same check **coolant topped up, about 0.25 l**, the first loss the owner has seen since the coolant was changed (6/2026 and once more since, the table above; the water pump renewed 8/12/2026), much brisk driving lately; only watched, not a symptom (*owner*) | **15/12/2026**, before `fuel134`, by the owner | — |

### Notes to the table

**Fuel fills are not recorded here from 14/11/2026** (*the owner*: he
keeps them himself, and the converter's reset at a fill is verified).
The fuel is OMV MaxxMotion 100plus every time; the exceptions are the
rows above (24/10, 8/11).

**The converter of 10/2017 came off blocked, 9/2026**: cracked outside,
blocked inside, one chamber burned right through (as shown to the
owner), after nine years and under 28,000 km.

**A coolant temperature sensor fault, some time before 2020** (*the
owner's recollection*, 13/12/2026; the date a guess, no record): the
engine ran as if cold all the time — "on the choke", the warm-up's
enrichment — the exhaust and the converter running very hot; the
converter that came off blocked (above) likely went early from it.
Which repair ended it is not recorded; the coolant on 0x288 warms up
like a healthy engine today (`refuted.md` C6). *Reasoned*: the scan of
5/2019 (P0172 too rich, P0300, P0304, *Fault memory* below) fits a rich
engine of that kind; nothing ties the two by date.

**The plugs and leads of 12/2022 came out destroyed at ~1,500 km**:
eroded electrodes and dry carbon on all four, one visibly worse (*the
owner's ranking, by hand*). Which cylinder each came from is not known —
the garage did not label them. *This said "worse on cylinders 1 and 4"
until 28/9/2026, a pair nothing recorded.* Replaced 17/9, ahead of the
injectors of 23/9.

**Compression**: about **13 bar, 31/8/2018** (Dakuma invoice, found
20/10/2026: "the engine's air path without apparent fault", "engine
compression about 13 bar", no per-cylinder figures; invoice not kept, it
carries name, address and plate), and **12 bar on all four, 17/9/2026**
— different gauges and garages. What it rules out is `refuted.md` A4.

**The valve cover and throttle job, 1–4/10/2026**: the rows dated 1/10,
2/10 and 4/10. What it found is `idle-log.md`, the entries of
1–2/10, 3/10 and 4/10.

---

## Fault memory, as found in old scans

*Owner's VCDS scans, found 10/10/2026; the dates are the owner's.*

| When | Stored | Since |
|---|---|---|
| **1/2018** | 16824 / P0440, EVAP emission control system, intermittent | not stored again until **6/11/2026**, the engine lamp lit (`photos/vcds-faults-2026-11-06.jpg`), cleared by the owner; **the cause found 11/11, the canister bypassed: plumbed back 11/11, N80 renewed 14/11, not stored since** (`refuted.md` D14, closed 15/11). *This said "never repaired" until 15/11.* |
| **5/2019** | 16556 / P0172, fuel trim too rich; 16684 / P0300, random/multiple misfire; **16688 / P0304, cylinder 4 misfire** — all intermittent | P0172 stored again in the window of 23–24/10/2026 (`open.md` S19); the others not stored since. *This said "not stored since" for all three until 6/11/2026.* |

Scans: `photos/vcds-faults-2018-01.png`, `photos/vcds-faults-2019-05.png`.

---

## Electrical work, 2026

*Owner-supplied; days not recorded.*

| Part | Fitted | Why |
|---|---|---|
| **Battery, new** | **end of August 2026** | the old one found dead in the headlight work |
| Headlights, complete: ALKAR `2741128` left / `2742128` right (H1 dipped, H1 main, W5W, levelling motor) | **end of August 2026** | reflectors degraded, water getting in |
| Light switch, Herth+Buss Elparts, replacing the original `1C0 941 531 A` | **September 2026** | 0.3–0.7 V lost across the old switch |
| Chafed main positive cable at the battery, wrapped in PVC tape (a stop-gap) | **26/9/2026**, by the owner | bare strands under the heat-shrink; **loses nothing**: 27/11's 20–40 mV from the battery's plus to each output of the fuse holder, every consumer on, includes this piece (*the owner's point*, 8/12), so September's loss before the cabin's fuse box lies after the holder |
| **The lower manifold gasket's bent edge at runner 3 straightened** by hand, from below (runner 4's is torn, perhaps into the sealing face) | **5/11/2026** night, by the owner | seen bent on a look from below (`open.md` H3) |
| **The oxygen probes' harness, taped** (a stopgap): the rear probe's heater lead (blue on the harness side, the probe's outer white) cracked and corroding behind its connector, and the front probe's signal earth (brown, the probe's grey) worn and cracked, each wrapped in PVC tape; then the whole bundle wrapped so it cannot move or be pressed, and Tesa fabric tape over all of it before it went back under the plastic; **the new probes' spare lead left outside the box and held with cable ties**, as the old probes' had been; both inside the black plastic box under the car where the leads run. Spliced under heat-shrink later | **10/11/2026** night, by the owner | found under the box that evening (`open.md` S23, *Found at the harness*); the photographs in the album, 21:32–21:50, the finished work 22:11–22:20 |
| **G62's connector and the sensor's socket cleaned of old engine oil** — a film standing round the sensor's pins, a ring round the harness side's seal — with a rag and contact spray; the sensor pulled from its housing (about 10 ml of coolant lost, not topped up), its O-ring whole, greased, refitted with its clip (the album 23:55–00:13) | **11/11/2026** late night, by the owner | P0118 sporadic and the coolant reading dropping fast (`open.md` S24) |
| **Contact cleaner** sprayed into injector 4's connector and the injector loom's 3-pin connector T3 (the supply, by cylinder 1; its latch worn) | **5/11/2026** evening, by the owner | both off for a first look at the loom (`open.md` H4); probably done once already this year |
| **The air mass meter's plug**: pieces of the car's half's broken red lock in the meter's half, got out but for one small piece wedged in (the lock itself left broken; every contact holds). **Renewed 1–2/12/2026** (above); **what VW sells for it** (its parts screen, the album 25/11 09:12): the housing `1J0 973 999 A` and repair wires `000 979 026 E` (a terminal at each end; VW's screen gives an ordering unit of five to a bag, but it is sold a wire at a time — 2.8 mm flat terminals, 0.5 mm² wire, *the owner*, 26/11, as the probes' `000 979 021 EA` were at VW); three wires for the five pins, plating not stated | **15–16/11/2026** night, by the owner | found looking for S19's form (`open.md` S19; `photos/maf-plug-2026-11-15-*.jpg`) |
| **The earth point by the ECU cleaned**: two brown wires' rings on a stud in the plenum beside the ECU, rings, stud and nut sanded to bare metal; **not re-crimped**, the crimps' green outside left (`photos/earth-point-by-ecu-2026-11-16*.jpg`); the battery off for it (032 and 055 reset) | **16/11/2026** night, by the owner | whose earth, the wiring diagram says |
| **The earth point by the ECU again**: the two original brass rings taken off (one brown wire from each of the ECU's two connectors; the smaller connector's ring the lower, as found), **the verdigris on the crimps brushed off with a fine wire brush**, tiny bits left under the strands; **the same rings refitted, not re-crimped** (the only spare rings at home were solder-type); **the ECU's two big connectors and the ECU's sockets sprayed with contact spray** (the album 22:51–23:07) | **24/11/2026** night, by the owner | — |
| **Both lambda probes' sockets on the harness side renewed**: the new harness-side housings that came with the new probes, **every wire on VW repair wires `000 979 021 EA`** (gold-plated terminals), each harness wire cut back and joined with a butt crimp sleeve under heat-shrink, each new terminal in its old cavity; the bundle wrapped again. **As found** (*owner*): every pin and both housings corroded all over ("rust"), **worst every time on the outer pin, the heater's** (supply or earth not known); the front's housing and crimps worse than the rear's; most harness wires corroded inside the copper itself once the insulation was off; no earlier repair — the wires the same length, the old ones stiff and hard, the new yellow ones soft. **The corrugated sleeve broken at its end**, held now only by PVC tape (a new one perhaps to buy). **The old rear probe stays on**, the only change the wiring (the album, 26/11 00:09–04:18). **Read from the album** (Claude, 26/11): **the blue wire, the one with a red seal, is green with verdigris from the seal to the tip in both sockets** (`photos/lambda-socket-rear-old-blue-terminal-2026-11-26.jpg`, `…-front-…`); in the rear socket two contacts gold-coloured and clean, two tin-coloured and corroded, the outer one worst (`photos/lambda-socket-rear-old-pins-2026-11-26.jpg`); **the terminal the owner took for broken in half is split by design** — two straight, parallel tines, ends square and level, an even gap, and the same fork on other old terminals of both sockets (`photos/lambda-socket-old-terminal-split-2026-11-26.jpg`; *the owner's reading until then*: broken in half, or made so); the harness copper dark under the insulation (`photos/lambda-harness-wire-stripped-2026-11-26.jpg`); the joints staggered under heat-shrink (`photos/lambda-harness-joints-2026-11-26.jpg`) | **25–26/11/2026** night, by the owner | `open.md` H21; `plan.md` 8e |
| **The earth point C in the engine bay renewed**, under the battery tray by the left headlight (the battery and the left headlight out to reach it; the same point discussed on the forums, *the owner*): a welded stud on the body under a round black plastic retainer, the cap full of dirt and leaves; **two thin brown wires** (one with a black trace) on small rings, **both crimps green with verdigris and the strands black inside the barrels** (`photos/earth-point-c-old-crimp-2026-12-04.jpg`); the old rings cut off, **each wire cut back to bright copper**, **new yellow insulated crimp rings** (a size larger than the wire, the only ones at home; *the owner*: "everything holds"), the nut and stud cleaned, the rings back under the retainer and **greased over** (white grease; `photos/earth-point-c-new-rings-2026-12-04.jpg`); the battery's clamps off and back (one with verdigris on the clamp, the album 21:41:40). **032 and 055 read just before** (ignition on, engine off, the album 20:56): **−5.5 / +8.6 %, 055 0.00 / −1.35 g/s**; the battery out (032 and 055 reset); **098 run after it** by the owner (done, his report) | **4/12/2026** evening, by the owner (the album 20:56–23:13, 24 frames) | whose earth, the wiring diagram says; `refuted.md` D16, H22 |
| **The battery's terminals cleaned**: the positive feed's ring off its clamp and sanded to bright metal, **both clamps (plus and minus) sanded bright inside**, contact spray on all of them (*the owner*; neither was bright before; verdigris on a clamp in the album 21:41:40) | **4/12/2026** evening, by the owner, with the earth point C | `refuted.md` D16, H22 |
| **The throttle body's (J338) plug cleaned and sealed**: its rear wire seal crumbled to a black crumb round the wires, the black boot loose; dirt or a dead insect taken out from between the wires, the plug sprayed through with contact spray, the rear end wrapped in PVC tape with a zip tie at each end; six terminals in eight cavities, no verdigris, the insulation whole (the album 22:25–22:45) | **8/12/2026** late evening, by the owner | `open.md` H8; read on the captured drive the same evening |
| **The light switch's contacts cleaned** (the Herth+Buss of 9/2026, a little play in its dial since it was fitted, the original's felt firmer): after two days parked in the frost, **the rear fog lamp and its tell-tale flickered at the start with the dial at its stop** — the rear fog meant only at the second pulled position — and flickered as the dial was moved, the rear lamp alone; gone once the car was warm (*the owner*). The switch taken out and its contacts cleaned; not seen since | **6/12/2026**, by the owner | an intermittent contact in the switch; watched, a genuine VW switch to be bought if it came back (*the owner*); it did not, and the switch was renewed all the same on 9/12 for its play (below); not a symptom (*the owner's decision*, 6/12) |
| **The light switch renewed**: the Herth+Buss of 9/2026 (above) out, a new **MEYLE `100 890 0011`** in (*the owner*) | **9/12/2026** evening, by the owner | the old switch's play in its dial; **the flicker of 6/12 had not come back** after the clean. **The new switch is firm, as the original was** (*the owner*) |
| **The earth point by the ECU renewed** (Step 2): both brown wires' original brass rings cut off; **the small connector's wire (plain brown) corroded black along its strands and too short to cut back**, sanded and cleaned with contact spray; **the large connector's (a red trace) cut back about 2 cm to clean copper**; **new blue insulated ring terminals crimped on both** (neither moves when pulled), **heat-shrink over each barrel onto the wire**; both back on the stud under its round plastic retainer; the ECU unplugged for it (**032 and 055 reset**, the fault memory empty after), **098 run after it**; the drop not measured (*the owner*: the loom is probably corroded along its length) (`photos/earth-point-by-ecu-*-2026-12-10.jpg`; the album 10/12 00:50–02:02) | **9–10/12/2026** night, by the owner | `plan.md` Step 2; `refuted.md` C27, `open.md` H22 |
| **Water in the ECU's bay** under the dashboard's top, found taking the ECU out for Step 2 after the car stood outdoors: **standing water round the ECU and on the bay's floor, the Tesa-wrapped looms and the ECU itself wet** — the looms not right up to the ECU, further along (*the owner*); in the album (10/12 00:30, five frames) water on the floor of the bay and drops on the black plastic box beside the ECU, and **leaves, twigs and dirt in the frame beside the ECU's tray** with a dried tide mark on the floor under it. **The window sealant in the corner opened again**, so that the moisture can get out as before (*the owner*; when it was sealed is not recorded) | **9–10/12/2026** night, by the owner | Step 2's repair, the earth point by the ECU (*the owner*: recorded with it, not a symptom); `open.md` H22, *Water in the ECU's bay* |
| **Lower intake manifold gasket, new**: Elring `165.210` (one piece, metal with a soft coating), the old one the original, black composite, its lower strap torn. **New Elring `271.230` under the plenum.** The lower manifold, its injector bores and the joint faces washed in benzine. The injectors back on their old lower rings (none to be had; all four sound, oiled), **injectors 2 and 3 swapped** (the one from 3 in 2, from 2 in 3). The lower manifold at 20 Nm, the rail and the upper manifold at 10 Nm. Battery disconnected throughout; **the throttle's adaptation (098) run after it**, by the owner | **16–17/11/2026** night, by the owner | ~0 |

**Voltage drops measured before the switch** (differential, under
load): 0.9 V at the dipped-beam bulb (1.6–1.9 V with main beam), all on
the positive side; lamp earth 0.1–0.2 V; battery terminals 0.000 V (+)
and 0.002 V (−) on the new battery; about half the loss before the fuse
box (~0.09 Ω). **After**: 0.2 V across the switch (0.6 V with main beam),
about 0.45 V remaining at the bulb. Left as it is, by decision. Read
against the engine's earth in `open.md` H4.

**The alternator** (label, 26/9/2026): Bosch `0 124 325 003`, VW
`028 903 028 D`, **14 V 90 A**, date code 17/99, made in Spain — most
likely the original. With headlights, rear window heater and blower on:
12.72 V at idle, 13.4 V at about 2000–3000 rpm. The B+ nut took a slight
further turn; eyelet in place, some surface corrosion at its edge.
**From the owner's memory** (8/12/2026; measured in September with the
cover over the B+ nut off, worked through in a claude.ai chat, never
recorded here): **the alternator's B+ about 13.7 V under a load while
the battery saw about 13.3 V — about 0.3–0.4 V lost between them**. Not
the old alternator's fault; to be read again (`open.md`, *Kept for
later*, 8af).
**The fuse holder on the battery** (`1C0 937 549 A`; the album
27/11/2026 22:25–22:29, read by Claude 8/12): the battery's plus feeds
it from the side; **five cable outputs, each on its own stud above a
strip fuse** (the ratings hidden in the photographs), and three 30 A
blade fuses. Left to right: **a thick black cable** with a later
heat-shrink sleeve (VERSAFIT CSA 125 °C), its nut under a beige paste —
**the alternator's, by the owner's reckoning** — and by the strip
fuse's shape: the leftmost link has the smallest cut-out, so the widest
neck and the highest rating, the three on the right the largest
cut-outs, the narrowest necks (*the owner's reading*, 8/12); **a thick red one — to
the cabin, his guess**; three thinner red ones, most likely the engine
bay's. Copper strands splayed out of every ring's crimp, rust on the
lower row's nuts. A part number `1C0 972 545 C` on the black moulding
beside it, what it is not known.
**Replaced by a new one at the belt's visit, 8/12/2026** (*the owner*,
from the garage): a refurbishment would have cost about as much as a
new unit, so a new one was fitted; its make and rating come with the garage's report.
**The new one, 8/12/2026** (*the owner*, a multimeter on the battery's
posts at a warm idle): with headlights, rear window heater and blower
on **13.56 V**; with every consumer at its maximum, the A/C and both
seat heaters included, **12.78 V**. 2,000–3,000 rpm and the ripple not
read.
**Its photographs** (the album, 8/12 15:49:44, 17:58:56, 17:59:03;
*the owner*: the exact type not known): the unit fitted, a new cast
housing, a six-groove pulley with a cap on its face, the regulator's
cover and the car's own plug (marked GHW 14516, Germany) on the back;
**no label, part number or rating visible in any frame** — the type
stays with the garage's invoice.

---

## The fuel system

**The fuel filter**: 12/2017, or a 10/2022 one if that was fitted after
all (believed not) — so 4 or 9 years old until **replaced 23/9/2026** as
protection for the new injectors, not on suspicion. If the 10/2022 part
turns up unopened, that settles it. The 2017 one was **leaking** at the
clamp (*owner*), heavily corroded, and drained a dark, cloudy "black
mixture" (photos below; the filter is the corroded can in the middle of
the frame, the markings on hoses around it belong to other parts). Its
age when removed is not known.

**At some time in the ownership the car ran out of fuel under load** —
stopped pulling, then picked up. A fuel-system fault, the part not
established; not seen for years (*owner, not dated*).

**The fuel tank** was replaced in the ownership, date unknown (work
table). Whether the 2017 filter ran on both tanks is therefore not known
either.

**Filter interval: five years on the calendar, regardless of distance —
a decision**, over six (the top of a 100,000 km / 5–6 year range the
owner found online, not a VW schedule) and over any distance trigger: the
car covers a few hundred km a year and parks outside.

---

## Photographs

`docs/engine-health/photos/`. **The written judgement is the record**; a
picture is kept so a later reader can see what was judged.

| | |
|---|---|
| [`fuel-filter-2017-in-situ.jpg`](photos/fuel-filter-2017-in-situ.jpg) | the filter on the car, 12/2017, before removal |
| [`fuel-filter-2017-removed.jpg`](photos/fuel-filter-2017-removed.jpg) | the can, off |
| [`fuel-filter-2017-drained.jpg`](photos/fuel-filter-2017-drained.jpg) | what drained out of it |
| [`plugs-2026-09-17-removed.jpg`](photos/plugs-2026-09-17-removed.jpg) | the four plugs out at 17/9/2026, after ~1,500 km |
| [`cover-leak-2026-10-03-cyl4-end.jpg`](photos/cover-leak-2026-10-03-cyl4-end.jpg) | the wrong cover gasket leaking at cylinder 4's end, 3/10/2026, first warm run |
| [`cover-leak-2026-10-03-below.jpg`](photos/cover-leak-2026-10-03-below.jpg) | the same leak, the oil below it |
| [`cover-leak-2026-10-03-bracket.jpg`](photos/cover-leak-2026-10-03-bracket.jpg) | the loom bracket under the cover's hold-down strip at that end |
| [`cover-gasket-old-halfmoon.jpg`](photos/cover-gasket-old-halfmoon.jpg) | the gasket off on 1/10: a solid half-moon |
| [`cover-gasket-old-halfmoon-edge.jpg`](photos/cover-gasket-old-halfmoon-edge.jpg) | the same half-moon from its edge, ribbed all round |
| [`cover-gasket-325070-open-arch.jpg`](photos/cover-gasket-325070-open-arch.jpg) | Elring `325.070`, the wrong part: an open arch at the same place |
| [`cover-gasket-325070-open-arch-2.jpg`](photos/cover-gasket-325070-open-arch-2.jpg) | the same arch from another side |
| [`cover-gasket-325070-profile.jpg`](photos/cover-gasket-325070-profile.jpg) | `325.070`'s taller ribbed section |
| [`cover-gasket-915653-halfmoon.jpg`](photos/cover-gasket-915653-halfmoon.jpg) | Elring `915.653`, the right part: a solid half-moon and a sleeved bolt hole |
| [`cover-gasket-915653-whole.jpg`](photos/cover-gasket-915653-whole.jpg) | the same gasket whole, beside the new plenum gasket |
| [`cover-gasket-915653-label.jpg`](photos/cover-gasket-915653-label.jpg) | its package label: `915.653`, Elring Germany |
| [`cover-leak-2026-10-04-cleaned.jpg`](photos/cover-leak-2026-10-04-cleaned.jpg) | coil, leads and harness after the oil was cleaned off, 4/10/2026 |
| [`cover-on-2026-10-04-belt-end.jpg`](photos/cover-on-2026-10-04-belt-end.jpg) | `915.653` fitted, the cover on: the timing-belt end |
| [`cover-on-2026-10-04-halfmoon.jpg`](photos/cover-on-2026-10-04-halfmoon.jpg) | the same, a half-moon in place at the end of the head |
| [`cover-on-2026-10-04-strip.jpg`](photos/cover-on-2026-10-04-strip.jpg) | a hold-down strip and its nut on the refitted cover |
| [`cover-on-2026-10-04-bracket.jpg`](photos/cover-on-2026-10-04-bracket.jpg) | the side bracket and harness at the refitted cover |
| [`plenum-on-2026-10-04.jpg`](photos/plenum-on-2026-10-04.jpg) | the engine reassembled, plenum on, 4/10/2026 |
| [`plug-well-cyl4-2026-10-09.jpg`](photos/plug-well-cyl4-2026-10-09.jpg) | cylinder 4's plug well: dark patches on the terminal, a smudge on the hex (seen 1/10, would not come off with petrol) |
| [`plug-well-2026-10-09-b.jpg`](photos/plug-well-2026-10-09-b.jpg), [`-c`](photos/plug-well-2026-10-09-c.jpg), [`-d`](photos/plug-well-2026-10-09-d.jpg) | the other three plug wells, cylinder not recorded; `-d` too dark to judge |
| `leads-2026-10-01-coil-end-1`…`-4.jpg` | the 9/2026 leads' **coil** ends: red sleeve, rolled terminal, wire spring; which lead not recorded |
| `leads-2026-10-01-plug-end-1`…`-6.jpg` | their **plug** ends: slotted metal sleeve round a rubber insert; `-1`'s insert darker and crusted; which lead not recorded |
| `leads-old-2026-10-10-plug-end-cyl1`…`cyl4.jpg` | the same leads' plug ends, **numbered by cylinder** on removal 10/10: 4's insert scored and ragged, terminal not visible; 1–3 smoother, terminals in view |
| `plug-old-2026-10-10-cyl1-top.jpg`, `-cyl1-tip.jpg` | old plug 1, **came out almost without effort**: terminal darkened, firing end sooted |
| `plug-old-2026-10-10-cyl2-top.jpg`, `-cyl2-tip.jpg` | old plug 2: terminal darkened, smooth; firing end lighter, grey electrodes |
| `plug-old-2026-10-10-cyl3-top.jpg`, `-cyl3-tip.jpg` | old plug 3: terminal smooth; firing end sooted, crusted ground electrodes |
| `plug-old-2026-10-10-cyl4-top.jpg`, `-cyl4-tip.jpg` | old plug 4: terminal dark and pitted; firing end in dry black soot |
| `plug-old-2026-10-10-type.jpg`, `plug-new-2026-10-10.jpg` | an old plug's print, NGK `BKUR6E…10`, `…ET … JAPAN`; a new one of the same type beside it |
| `leads-new-2026-10-10-set.jpg`, `-coil-end.jpg` | the NGK `RC-VW254` set: black (the old grey), *"5MB"* (the old *"5ME2"*); angled coil ends, metal-shielded plug ends |
| `plug-2026-10-20-cyl1.jpg` … `-cyl4.jpg` | the 10/10 plugs after nine days: insulators white; **1 and 4 sooted black, 2 lighter, 3 the cleanest** (*owner*, 20/10; *this said "plug 2 alone light" until he corrected it*); clean amber oil on every thread |
| `borescope-2026-10-20-cyl3-exhaust-valve.jpg`, `-2.jpg` | cylinder 3's exhaust valve: light patches with a raised dark rim, where deposit has come away |
| `borescope-2026-10-20-cyl4-piston-edge.jpg` | cylinder 4's piston crown: a granular crust heaviest along the bowl edge |
| `borescope-2026-10-20-cyl2-chamber.jpg` | cylinder 2's chamber: an even thin layer, nothing flaking |
| `lower-manifold-2026-10-19-ports.jpg` | the lower manifold's four runners with the plenum off, 19/10 late evening |
| `borescope-2026-10-20-cyl4-inlet-port-1`…`-3.jpg`, `-cyl3-…-1`…`-3`, `-cyl2-…-1`, `-2`, `-cyl1-…-1`, `-2` | **the inlet ports from above**, stem, guide boss and the back of the inlet valve; a deposit rim round the throat in each. `cyl4-inlet-port-2` is the frame the owner asked about on 21/10 (*a hole burnt beside the seat?* — the seat face cannot be seen from the port) |
| `borescope-2026-10-20-cyl4-valve`, `-cyl2-valve`, `-cyl1-valve.jpg` | a valve head through the plug hole; **inlet or exhaust not recorded** |
| `borescope-2026-10-20-cyl4-chamber`, `-cyl4-crown.jpg` | cylinder 4's crown: a granular layer, darker round the bowl |
| `borescope-2026-10-20-cyl4-crown-line-1`…`-3.jpg` | cylinder 4's crown: **a thin dark line from the crown's edge in towards the bowl**, in three frames from different angles. Read as **the edge of a deposit where old carbon has come away** (*owner*, 21/10: similar edges on other crowns; nothing but the borescope went in, and a fibre would not survive combustion). A crack is not excluded by a cheap screen, but nothing points to one |
| `borescope-2026-10-20-cyl3-crown-1`…`-4.jpg` | cylinder 3's crown: the layer broken into islands, bare metal between them |
| `borescope-2026-10-20-cyl2-crown.jpg` | cylinder 2's crown: a thin even layer, a flake lifting at the edge |
| `borescope-2026-10-20-cyl1-crown`, `-cyl1-crown-edge.jpg` | cylinder 1's crown: a thin layer; a small dark mark at the edge in `-edge` |

The borescope frames above were taken off the owner's album and **assigned
to cylinders by their timestamps** against his order (ports 4-3-2-1 from
23:59, a few minutes apart; then chambers 4-3-2-1, each after its plug came
out, the plug photographed first). The rest of the 109 frames of that night
are in the owner's album, not here.
| `lead2-plug-end-torn-2026-10-20.jpg` | lead 2's plug end, torn on removal |
| `injector4-loom-2026-10-19.jpg` | injector 4's wires leaving the harness, old tape peeling, insulation whole |
| `lower-manifold-gasket-2026-11-05-1.jpg`, `-2.jpg` | the lower intake manifold's joint to the head from below, 5/11: the gasket's edge torn at runner 4 (perhaps into the sealing face), bent at 3, whole at 1 and 2 (*owner*) |
| `dipstick-2026-11-05.jpg` | the dipstick at 155,546 km, a little under the top mark (*owner*) |
| `timing-belt-2026-11-13-cam-ot.jpg` | the camshaft sprocket at TDC of cylinder 1, 13/11, cold: the OT mark against its mark, a tooth painted white (`refuted.md` C34) |
| `timing-belt-2026-11-13-crank-notch-borescope.jpg` | the crankshaft pulley's notch on the borescope's screen, the owner's finger on it, 13/11: by his eye 30–60° of crank off the groove on the block (`refuted.md` C34) |
| `lambda-socket-rear-old-pins-2026-11-26.jpg` | the rear probe's old harness-side socket, 26/11: two contacts gold-coloured and clean, two tin-coloured with verdigris, the outer one worst |
| `lambda-socket-rear-old-blue-terminal-2026-11-26.jpg`, `lambda-socket-front-old-blue-terminal-2026-11-26.jpg` | the blue wire (red seal) of each old socket: verdigris over the crimp and the terminal, both sockets alike |
| `lambda-socket-old-terminal-split-2026-11-26.jpg` | an old terminal's split contact: two parallel tines, the gap even, the ends level — made so, not broken |
| `lambda-harness-wire-stripped-2026-11-26.jpg` | a harness wire stripped back under the car: the copper dark under the insulation |
| `lambda-harness-joints-2026-11-26.jpg` | the new yellow repair wires joined to the harness, the joints staggered under heat-shrink, before wrapping |
| `earth-point-c-old-crimp-2026-12-04.jpg` | one of the earth point C's two old rings off the stud, 4/12: verdigris over the barrel, the strands black inside it |
| `earth-point-by-ecu-old-crimp-2026-12-10.jpg` | an old brass ring of the earth point by the ECU off the stud, 10/12: the strands at the barrel's mouth dark and corroded |
| `earth-point-by-ecu-wire-small-connector-2026-12-10.jpg` | the small connector's earth wire stripped, 10/12: **every strand black with corrosion**; it could not be cut back further |
| `earth-point-by-ecu-wire-large-connector-2026-12-10.jpg` | the large connector's earth wire (a red trace) cut back about 2 cm, 10/12: bright copper |
| `earth-point-by-ecu-new-ring-2026-12-10.jpg` | a new blue insulated ring crimped on, 10/12 |
| `earth-point-c-new-rings-2026-12-04.jpg` | the earth point C with its two new yellow insulated rings on the stud, under the plastic retainer, before the grease |

---

## Keeping this current

- **Add a row, do not rewrite one.** The record is cumulative; it has to
  answer "what changed between those two dates".
- **Distances are derived in one place** — the odometer tables above —
  and say so. Do not type a second copy elsewhere.
- **Mark what is measured**: pump figures measured, service dates
  recorded, anything computed from them derived.
