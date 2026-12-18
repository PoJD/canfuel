#!/usr/bin/env python3
"""Build the converter and flash it in one command, with a verdict.

`docs/firmware/install.md` step 5 is the procedure this automates;
`docs/firmware/flashing.md` is the argument for every flag and the record of
what IPECMD actually prints. Read that file before changing anything here.

    python tools/flash.py                      # normal build, then flash it
    python tools/flash.py --mode loopback      # step 6
    python tools/flash.py --mode listen-only   # steps 7.4 and 8
    python tools/flash.py --power-from-programmer --preserve-eeprom
                                               # the usual command: the PICkit
                                               # powers the board (in the car
                                               # with the ignition off), and
                                               # the persist ring is kept
    python tools/flash.py --identify           # asks, writes nothing, keeps it running
    python tools/flash.py --read-eeprom FILE   # dump the ring, change nothing
    python tools/flash.py --dry-run            # print the commands, run none

WHY THIS EXISTS, WHICH IS NOT "TO SAVE TYPING".

Three of the ways to get step 5 wrong are invisible at the time:

  * **The mode and the hex can disagree.** The three builds differ by one -D
    and are otherwise indistinguishable, so a hex flashed in the belief that it
    is a loopback build produces a correctly programmed board doing the wrong
    thing. Building and flashing in one invocation is what stops that, and
    build/can_mode is checked afterwards as the belt to that brace.
  * **CANMX is one bit and the most expensive one in the project.** Clear, and
    the CAN pins are on RC6/RC7 while this board is wired to RB2/RB3. It is
    checkable in the hex before anything is written, so it is checked.
  * **A read-only check is not a harmless one.** `-I` on its own leaves the
    part **held in reset**, because that is IPECMD's default and `-OL` is what
    releases it -- so asking a running converter what it is stops it dead, and
    it stays stopped until something programs it again. Measured both ways on
    a live board: with `-OL` it kept transmitting at its nominal 22 frames a
    second through the identify; without, it went to zero and stayed there.
    That cost an afternoon once, diagnosed as a wedged CAN module. Every
    invocation here passes `-OL`, including this one.
  * **IPECMD's exit code cannot carry the decision.** A target nobody powered
    prints `Operation Succeeded` and returns 0, while bad ICSP wiring returns
    1. Every verdict here comes from the printed text; the return code is
    reported and never branched on.

PRESERVING THE EEPROM, AND WHY IT IS THREE COMMANDS RATHER THAN ONE FLAG.

`--preserve-eeprom` passes `-Z0-3FF`, which *Readme for IPECMD.htm* §13 defines
as `Z<range>  Preserve EEData on Program`, default `Do Not Preserve`, with the
worked example in §17.7. `-E` overrides it (§17.8) and is not passed here.
IPECMD addresses this part's EEData from zero -- not inferred from the readme
but observed, in the `-Y` failure that prints `Address: 0 Expected Value: ff
Received Value: 0` against a stored record. On the two ranges, and why they
differ, see EEPROM_DUMP_RANGE below.

**The switch had never been run when this was written**, so it is not trusted;
it is checked. The run reads EEData with `-GE0-3FF` before programming and
again afterwards, and compares the two byte for byte. **The programming step
therefore omits `-OL` and a separate `-I -OL` releases the part at the end**,
which is the only way the comparison means anything: released immediately, the
firmware can append a record between the program and the read, and then a
difference says nothing about whether `-Z` worked. `persist_save()` would not
usually write that fast, but "usually" is not a verification.

A part left in reset looks exactly like dead firmware, so the release runs even
when an earlier step has failed, and its own failure is reported loudly.

If either dump cannot be parsed the run does not invent a verdict: it says the
preserve was requested and not verified, and writes both raw outputs into
`mplab/build/`. The format is recorded in `docs/firmware/flashing.md` and the capture
itself is `tools/testdata/ipecmd-ge0-400.txt`.

STILL NOT HERE: nothing. Both gaps that file listed are closed -- the other was
reading memory back off the part, which is `--read-eeprom`. All of it has run
against a real part holding a real trip: 38 records in, 38 records out, byte
for byte.

`-Y` is not run either, and that is a finding rather than an omission: it
verifies EEData against a hex with no EEPROM section, so on a perfectly
programmed board that has stored a persist record it reports
`Expected ff, Received 0` at address 0 and exits 7. Whether it does depends on
what the firmware has had to store since `-OL` released the part, which is not
a thing a verify should depend on. `-M` verifies implicitly, and that is the
verify that counts.

WHAT WENT INTO THE PART IS PRINTED, because nobody wrote it down once and it
was missed. A successful flash ends with one `flashed:` line -- the date, the
commit the tree was on, whether `src/` or `mplab/Makefile` differed from it,
the mode, and the SHA-256 of the hex that was written. It goes into
`docs/firmware/flashing.md`, *What is in the car*, so that "which firmware is
the converter running" is read rather than reconstructed from the git log.
With `--no-build` the commit is the tree's and not necessarily the hex's, and
the line says so.

WARNING: **JP2 comes off before programming and goes back on afterwards**, and
no software can check that. IPECMD also drops an `MPLABXLog.xml` into whatever
directory it is run from.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

DEVICE = "18F25K80"
TOOL = "PPK3"

# make's CAN_MODE for each name this tool accepts. Empty is the normal build:
# config.h defaults CAN_START_MODE to HAL_CAN_MODE_NORMAL when nothing defines
# it, so the normal build is the absence of the flag rather than a value of it.
MODES = {
    "normal": "",
    "loopback": "LOOPBACK",
    "listen-only": "LISTEN_ONLY",
}

# CONFIG3H, byte address 300005h. Bit 0 is CANMX: 1 puts CANTX and CANRX on
# RB2 and RB3, which is what this board is wired to (DS39977C Register 28-5).
CONFIG3H_ADDR = 0x300005
CANMX_BIT = 0x01

# The whole data EEPROM of the PIC18F25K80: 1,024 bytes (DS39977C Table 1),
# addressed from zero by IPECMD -- observed, see the docstring. persist.c uses
# 0..767 of it and leaves the top 256 alone; the range here is the whole array
# because preserving half of it would be a stranger thing to explain than
# preserving all of it.
EEPROM_BYTES = 1024

# TWO RANGES, AND THEY LOOK INCONSISTENT ON PURPOSE.
#
# `-G`'s end address is EXCLUSIVE, which no readme says and which was measured:
# `-GE0-3FF` returns 1,023 bytes, 0x000..0x3FE, and prints the last cell as
# `--`; `-GE0-400` returns all 1,024. So a dump asks for 0-400.
#
# `-Z` is left at the readme's own form. Whether its end is exclusive too has
# NOT been established, and the way to find out is not to try `0-400` on a
# board holding a real trip: if IPECMD rejected the argument and carried on
# programming, the erase would take the ring with it. The only byte in question
# is 0x3FF, and persist.c uses 0..767 (PERSIST_SLOTS * PERSIST_RECORD_BYTES),
# so both forms cover everything that matters either way.
EEPROM_DUMP_RANGE = "0-400"
EEPROM_PRESERVE_RANGE = "0-3FF"

# What a failed run says, and what it means. A table rather than a chain of
# ifs, because these strings are the whole diagnosis and belong where they can
# be read at a glance. The observed outputs are in docs/firmware/flashing.md.
FAILURES = [
    ("could not detect target voltage VDD",
     "the board is not powered. Give it its own 5 V, or, for a bare board on "
     "the desk with nothing else attached, pass --power-from-programmer. That "
     "run still exits 0"),
    ("is an Invalid Device ID",
     "power is fine and ICSP is not: JP2 still fitted, the MCLR/PGC/PGD "
     "wiring, or a dead part"),
    ("Programmer not found",
     "no programmer: MPLAB X or IPE open and holding the tool, the firewall "
     "rule on IPECMD's localhost socket, or the USB cable"),
    ("Connection Failed.",
     "the programmer did not reach the target"),
]

IPECMD_MISSING = (
    "ipecmd was not found on PATH. It ships with MPLAB X, in\n"
    "mplab_platform/mplab_ipe under the install directory, and the installer\n"
    "does not put it on PATH for you. It is the one tool this repository\n"
    "needs on PATH without a fallback."
)


# ----------------------------------------------------------------- parsing


def diagnose(text: str) -> str | None:
    """The first known failure signature in text, as an explanation."""
    for needle, meaning in FAILURES:
        if needle in text:
            return meaning
    return None


def parse_identify(text: str, device: str = DEVICE) -> tuple[bool, str]:
    """Did -I find the right part? Never look at the return code."""
    bad = diagnose(text)
    if bad:
        return False, bad
    if "Target device PIC" + device + " found" not in text:
        return False, "no device line in the output"
    if "Operation Succeeded" not in text:
        return False, "the operation did not report success"

    detail = "PIC" + device
    for line in text.splitlines():
        if "Device Revision ID" in line:
            detail += ", revision " + line.split("=")[-1].strip()
            break
    if "Target voltage detected" in text:
        detail += ", powered from the board"
    return True, detail


def parse_blank_check(text: str) -> tuple[bool, str]:
    """True when the part is blank. A programmed part is not an error here."""
    bad = diagnose(text)
    if bad:
        return False, bad
    if "device is blank" in text:
        return True, "blank"
    if "not blank" in text.lower():
        return False, "already programmed, which is normal for a reflash"
    return False, "no blank check verdict in the output"


def parse_eeprom_dump(text: str, want: int = EEPROM_BYTES) -> bytes | None:
    """The EEData bytes out of a `-GE` screen dump, or None.

    What IPECMD really prints, and every part of it matters:

        000000  00  00  00  00  ...  A1  FA  45  00  00  00   . . . . . E . .

    a six-digit address, sixteen bytes separated by two spaces, and then an
    ASCII column. The ASCII column is what a naive line-anchored regex dies on,
    and it cannot be matched positionally either -- so this reads tokens after
    the address and stops at the first one that is not a hex pair. Every cell
    of the ASCII column renders one byte as one character, so it always stops
    in the right place, and an unread cell prints `--`, which stops it too.

    Nothing else is assumed: not the row width, not the address width, not the
    separator. What is checked instead is the RESULT -- the bytes must cover
    0..want-1 with none missing and none repeated -- so a layout this does not
    understand yields None rather than a short or scrambled image, and the
    caller reports "not verified" instead of inventing a verdict.
    """
    if diagnose(text):
        return None

    seen: dict[int, int] = {}
    head = re.compile(r"\s*(?:0x)?([0-9A-Fa-f]{4,8})\s*:?[ 	]+(.*)$")
    byte = re.compile(r"[0-9A-Fa-f]{2}$")
    for line in text.splitlines():
        m = head.match(line)
        if not m:
            continue
        addr = int(m.group(1), 16)
        for i, tok in enumerate(m.group(2).split()):
            if not byte.match(tok):
                break
            if addr + i in seen:
                return None
            seen[addr + i] = int(tok, 16)

    if len(seen) != want or min(seen) != 0 or max(seen) != want - 1:
        return None
    return bytes(seen[i] for i in range(want))


def describe_eeprom(image: bytes) -> str:
    """One line about what is in an EEData image."""
    used = sum(1 for b in image if b != 0xFF)
    if used == 0:
        return "blank (all 0xFF), which is a virgin ring and a correct start"
    return "%d of %d bytes written" % (used, len(image))


def parse_program(text: str) -> tuple[bool, str]:
    """Did -M programme and implicitly verify?"""
    bad = diagnose(text)
    if bad:
        return False, bad
    for loud in ("Verify failed", "Programming failed", "Operation Failed"):
        if loud in text:
            return False, loud
    if "Program Succeeded" not in text:
        return False, "no 'Program Succeeded' in the output"
    if "Operation Succeeded" not in text:
        return False, "the operation did not report success"
    return True, "programmed and implicitly verified"


# --------------------------------------------------------------- the hex


def hex_byte(hex_text: str, want: int) -> int | None:
    """One byte out of an Intel HEX file, by absolute address.

    Minimal on purpose: record type 00 for data and 04 for the upper sixteen
    address bits, which is all XC8 emits. The configuration words live at
    300000h and are reachable only through the type 04 records, so ignoring
    those would silently read the wrong part of the file.
    """
    upper = 0
    for line in hex_text.splitlines():
        line = line.strip()
        if not line.startswith(":") or len(line) < 11:
            continue
        count = int(line[1:3], 16)
        addr = int(line[3:7], 16)
        rtype = int(line[7:9], 16)
        data = line[9:9 + count * 2]
        if rtype == 0x04:
            upper = int(data, 16) << 16
        elif rtype == 0x00:
            base = upper + addr
            if base <= want < base + count:
                off = (want - base) * 2
                return int(data[off:off + 2], 16)
    return None


def check_canmx(hex_path: Path) -> tuple[bool, str]:
    """CANMX must be set, or the CAN pins are on the wrong side of the part."""
    value = hex_byte(hex_path.read_text(encoding="ascii", errors="replace"),
                     CONFIG3H_ADDR)
    if value is None:
        return False, "CONFIG3H is not in the hex at all"
    if not value & CANMX_BIT:
        return False, ("CONFIG3H = 0x%02X, CANMX clear -- that hex puts "
                       "CANTX/CANRX on RC6/RC7 and this board is wired "
                       "RB2/RB3" % value)
    return True, "CONFIG3H = 0x%02X, CANMX set (RB2/RB3)" % value


# --------------------------------------------------------------- running


class Report:
    def __init__(self) -> None:
        self.rows: list[tuple[str, bool, str]] = []

    def check(self, name: str, ok: bool, detail: str = "") -> bool:
        self.rows.append((name, ok, detail))
        print("  [%s] %s%s" % ("ok  " if ok else "FAIL", name,
                               " -- " + detail if detail else ""))
        return ok

    @property
    def failed(self) -> list[str]:
        return [n + ": " + d if d else n for n, ok, d in self.rows if not ok]


def fail(rep: Report, extra: str) -> int:
    print()
    print("FAIL")
    for line in rep.failed:
        print("  " + line)
    if extra:
        print("  " + extra)
    return 1


def run(cmd: list[str], dry: bool, timeout: float = 300.0) -> str:
    print("  $ " + " ".join(cmd))
    if dry:
        return ""
    try:
        done = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=timeout, cwd=REPO)
    except FileNotFoundError:
        sys.exit(IPECMD_MISSING)
    out = (done.stdout or "") + (done.stderr or "")
    for line in out.splitlines():
        print("      " + line)
    print("      (exit %d, which decides nothing)" % done.returncode)
    return out


#: Set by --power-from-programmer: `-W` on every call, so the PICkit supplies
#: the target. docs/firmware/flashing.md, *Powering a bare board from the
#: programmer*, has when that is right and when it is not.
POWER_ARGS: list[str] = []

#: 4.5 V, not the default 5.0, and measured rather than chosen for comfort.
#: A plain -W asks for 5.0 V, the PICkit 3 on USB delivers 4.625, and IPECMD
#: then answers "Connection Failed" -- docs/firmware/refuted.md E6 is the same 4.625 V read
#: wrongly as droop. -W4.5 is regulated to, reported as "VDD = 4,500000
#: volts", and the part answers. 4.5 V is inside DS39977C's VDD range for the
#: PIC18F25K80 and at the bottom of the MCP2562's 4.5-5.5 V (DS20005167C), and
#: well above BORV's 3.0 V.
PROGRAMMER_VDD = "4.5"


def ipecmd(args: list[str], dry: bool, device: str, tool: str) -> str:
    return run(["ipecmd", "-P" + device, "-T" + tool] + args + POWER_ARGS, dry)


def drop_programmer_power(dry: bool, device: str, tool: str) -> None:
    """One plain call, without -W, to take the programmer's supply off the
    header. `-W` leaves the rail live after the command exits and a plain run
    clears it -- measured, docs/firmware/flashing.md, *Hazard*. What it prints
    is expected to be the not-powered message, and nothing is parsed from it:
    whether the rail really dropped is a voltmeter's question."""
    POWER_ARGS.clear()
    print()
    print("drop the programmer's supply -- a plain -I, no -W")
    ipecmd(["-I"], dry, device, tool)
    print("  [note] the header should now read 0 V. Measure it before the board")
    print("         is connected to its own supply again.")


def read_eeprom(dry: bool, device: str, tool: str, release: bool,
                save_to: Path | None) -> tuple[bytes | None, str]:
    """`-GE0-3FF`, parsed. Reads only; writes nothing to the part.

    `release` adds `-OL`. A read is not a harmless command without it -- see
    the docstring at the top -- so it is on for a standalone read and off
    while a preserve check wants the part held still.
    """
    args = ["-GE" + EEPROM_DUMP_RANGE]
    if release:
        args.append("-OL")
    out = ipecmd(args, dry, device, tool)
    if dry:
        return None, "dry run"
    if save_to is not None:
        try:
            save_to.write_text(out, encoding="utf-8")
        except OSError as exc:                      # a full disk, a read-only tree
            print("      [note] could not save the raw dump: %s" % exc)
    image = parse_eeprom_dump(out)
    if image is None:
        bad = diagnose(out)
        return None, bad or "the dump did not parse; the raw output is saved"
    return image, describe_eeprom(image)


def build(mode: str, dry: bool) -> bool:
    cmd = ["make", "-C", "mplab"]
    if MODES[mode]:
        cmd.append("CAN_MODE=" + MODES[mode])
    print("  $ " + " ".join(cmd))
    if dry:
        return True
    done = subprocess.run(cmd, cwd=REPO, text=True, capture_output=True)
    out = (done.stdout or "") + (done.stderr or "")
    for line in out.splitlines():
        print("      " + line)
    return done.returncode == 0


def hex_sha256(hex_path: Path) -> str:
    """The SHA-256 of the hex file as written to the part."""
    return hashlib.sha256(hex_path.read_bytes()).hexdigest()


def git_state() -> tuple[str, bool]:
    """(commit, whether anything that ends up in the hex differs from it).

    Only `src/` and `mplab/Makefile` count: a dirty document changes nothing
    in the part, and calling the build dirty for it would teach the reader to
    ignore the flag.
    """
    def git(*a: str) -> str:
        done = subprocess.run(["git", *a], cwd=REPO, text=True,
                              capture_output=True)
        return done.stdout.strip() if done.returncode == 0 else ""
    commit = git("rev-parse", "--short=12", "HEAD") or "<no git>"
    dirty = bool(git("status", "--porcelain", "--", "src", "mplab/Makefile"))
    return commit, dirty


CHANGELOG = REPO / "docs" / "firmware" / "changelog.md"


def version_table(text: str) -> list[tuple[str, str]]:
    """[(version, firmware commit)] from changelog.md's *Versions* table,
    in the order written there, newest first."""
    rows = []
    for line in text.splitlines():
        m = re.match(r"\|\s*(\d+\.\d+)\s*\|\s*`([0-9a-f]{7,40})`\s*\|", line)
        if m:
            rows.append((m.group(1), m.group(2)))
    return rows


def firmware_version() -> str:
    """The version the tree's firmware is, by changelog.md's table (no git
    tags: a cloud session cannot push them).

    Only `src/` and `mplab/Makefile` are compared, so commits of documents
    after a version leave it the same version. A tree matching none of them
    is the newest version `+changes`."""
    try:
        rows = version_table(CHANGELOG.read_text(encoding="utf-8"))
    except OSError:
        rows = []
    if not rows:
        return "<no version table>"
    for version, commit in rows:
        done = subprocess.run(["git", "diff", "--quiet", commit, "--",
                               "src", "mplab/Makefile"], cwd=REPO,
                              capture_output=True)
        if done.returncode == 0:
            return version
    return rows[0][0] + "+changes"


def provenance_line(date: str, commit: str, dirty: bool, mode: str,
                    sha256: str, built: bool, version: str | None = None) -> str:
    """The one line that records what went into the part."""
    line = "flashed: %s  %scommit %s%s  mode %s  hex sha256 %s" % (
        date, "version %s  " % version if version else "",
        commit, "+dirty" if dirty else "", mode, sha256)
    if not built:
        line += "  (--no-build: the commit is the tree's, not the hex's)"
    return line


def stamped_mode(build_dir: Path) -> str:
    """What mplab/Makefile recorded the last build as -- see MODE_STAMP there."""
    stamp = build_dir / "can_mode"
    if not stamp.exists():
        return "<no stamp>"
    return stamp.read_text(encoding="ascii").strip()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--mode", choices=sorted(MODES), default="normal",
                    help="which build to make and flash (default: normal)")
    ap.add_argument("--identify", action="store_true",
                    help="only ask what is on the header, and change nothing")
    ap.add_argument("--preserve-eeprom", action="store_true",
                    help="pass -Z0-3FF so the persist ring survives, and "
                         "check afterwards that it did")
    ap.add_argument("--read-eeprom", metavar="FILE", nargs="?", const="-",
                    help="dump the persist ring and change nothing; FILE takes "
                         "the raw bytes, '-' or no argument prints a summary")
    ap.add_argument("--blank-check", action="store_true",
                    help="also run -C first; a programmed part is not an error")
    ap.add_argument("--no-build", action="store_true",
                    help="flash whatever is already in mplab/build")
    ap.add_argument("--power-from-programmer", metavar="VOLTS", nargs="?",
                    const=PROGRAMMER_VDD, default=None,
                    help="-W<VOLTS> on every call (default %s): the PICkit "
                         "powers the board, the usual way: in the car with the "
                         "ignition off, or bare on the desk -- never while "
                         "another supply feeds it; the rail is dropped again "
                         "at the end" % PROGRAMMER_VDD)
    ap.add_argument("--device", default=DEVICE)
    ap.add_argument("--tool", default=TOOL)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    hex_path = REPO / "mplab" / "build" / "canfuel.hex"
    rep = Report()
    if args.power_from_programmer:
        POWER_ARGS[:] = ["-W" + args.power_from_programmer]
    try:
        return _main(args, hex_path, rep)
    finally:
        if args.power_from_programmer:
            drop_programmer_power(args.dry_run, args.device, args.tool)


def _main(args: argparse.Namespace, hex_path: Path, rep: "Report") -> int:

    print()
    print("flash.py -- docs/firmware/install.md step 5")

    if args.identify:
        print()
        print("identify -- writes nothing, and releases the part afterwards")
        out = ipecmd(["-I", "-OL"], args.dry_run, args.device, args.tool)
        if args.dry_run:
            return 0
        ok, detail = parse_identify(out, args.device)
        rep.check("device answers on the ICSP header", ok, detail)
        return fail(rep, "") if rep.failed else 0

    if args.read_eeprom:
        print()
        print("read EEData -- writes nothing, and releases the part afterwards")
        raw = REPO / "mplab" / "build" / "eeprom-read.txt"
        image, detail = read_eeprom(args.dry_run, args.device, args.tool,
                                    release=True, save_to=raw)
        if args.dry_run:
            return 0
        rep.check("EEData read back", image is not None, detail)
        if image is not None:
            print("  [note] raw output in " + str(raw))
            if args.read_eeprom != "-":
                Path(args.read_eeprom).write_bytes(image)
                print("  [note] %d bytes written to %s"
                      % (len(image), args.read_eeprom))
        return fail(rep, "") if rep.failed else 0

    print()
    print("build -- " + args.mode)
    if args.no_build:
        print("  (skipped, --no-build)")
    elif not build(args.mode, args.dry_run):
        return fail(rep, "the build failed; nothing was flashed")

    if not args.dry_run:
        want = MODES[args.mode]
        got = stamped_mode(hex_path.parent)
        rep.check("the hex is the mode that was asked for", got == want,
                  "build/can_mode is %r, wanted %r" % (got, want))
        if not hex_path.exists():
            return fail(rep, str(hex_path) + " does not exist")
        ok, detail = check_canmx(hex_path)
        rep.check("CANMX in the hex", ok, detail)
        if rep.failed:
            return fail(rep, "nothing was written to the part")

    print()
    print("identify")
    out = ipecmd(["-I", "-OL"], args.dry_run, args.device, args.tool)
    if not args.dry_run:
        ok, detail = parse_identify(out, args.device)
        rep.check("device answers on the ICSP header", ok, detail)
        if rep.failed:
            return fail(rep, "nothing after this could have succeeded")

    if args.blank_check:
        print()
        print("blank check")
        out = ipecmd(["-C"], args.dry_run, args.device, args.tool)
        if not args.dry_run:
            _, detail = parse_blank_check(out)
            print("  [note] " + detail)
            if diagnose(out):
                rep.check("blank check ran", False, detail)

    build_dir = REPO / "mplab" / "build"
    before = None
    if args.preserve_eeprom:
        print()
        print("read EEData before -- the image the preserve has to bring back")
        before, detail = read_eeprom(args.dry_run, args.device, args.tool,
                                     release=True,
                                     save_to=build_dir / "eeprom-before.txt")
        if not args.dry_run:
            print("  [note] " + detail)
            if before is not None and all(b == 0xFF for b in before):
                print("  [note] nothing to preserve; -Z0-3FF will be passed "
                      "anyway and the check still runs")

    print()
    if args.preserve_eeprom:
        print("program -- -M -Z%s, and NOT -OL: the part stays in reset so"
              % EEPROM_PRESERVE_RANGE)
        print("           it cannot write to EEData before the check below")
        cmd = ["-F" + str(hex_path), "-M", "-Z" + EEPROM_PRESERVE_RANGE]
    else:
        print("program -- -M -OL, which erases the EEPROM with it")
        cmd = ["-F" + str(hex_path), "-M", "-OL"]
    out = ipecmd(cmd, args.dry_run, args.device, args.tool)
    if not args.dry_run:
        ok, detail = parse_program(out)
        rep.check("programmed", ok, detail)

    if args.preserve_eeprom:
        print()
        print("read EEData after -- still held in reset, so nothing can have")
        print("                     been written since")
        after, detail = read_eeprom(args.dry_run, args.device, args.tool,
                                    release=False,
                                    save_to=build_dir / "eeprom-after.txt")
        if not args.dry_run:
            if before is None or after is None:
                print("  [note] " + detail)
                print("  [note] -Z0-3FF was passed and NOT verified: a dump "
                      "did not parse.")
                print("         Both raw outputs are in mplab/build/. Put the "
                      "real format into")
                print("         tools/test_flash.py and docs/flash-tool-notes."
                      "md, and this stops")
                print("         being a gap.")
            else:
                same = before == after
                differ = sum(1 for a, b in zip(before, after) if a != b)
                rep.check("EEData survived the reflash", same,
                          "identical, %s" % describe_eeprom(after) if same
                          else "%d of %d bytes changed -- -Z0-3FF did not "
                               "preserve it" % (differ, len(after)))

        print()
        print("release -- -I -OL, because the program step did not")
        out = ipecmd(["-I", "-OL"], args.dry_run, args.device, args.tool)
        if not args.dry_run:
            ok, detail = parse_identify(out, args.device)
            rep.check("released from reset", ok, detail)
            if not ok:
                print()
                print("  !! THE PART MAY STILL BE HELD IN RESET, which looks")
                print("     exactly like dead firmware: no frames, no LEDs.")
                print("     Run  python tools/flash.py --identify  to release")
                print("     it. Replug the programmer first if that fails too.")

    print()
    if args.dry_run:
        print("dry run -- nothing was built and nothing was written.")
        return 0
    if rep.failed:
        return fail(rep, "")
    if args.power_from_programmer:
        print("PASS -- the %s build is in the part. It ran on the programmer's"
              % args.mode)
        print("supply only until that is dropped below.")
    else:
        print("PASS -- the %s build is in the part and running." % args.mode)
    commit, dirty = git_state()
    print()
    print(provenance_line(datetime.date.today().isoformat(), commit, dirty,
                          args.mode, hex_sha256(hex_path), not args.no_build,
                          firmware_version()))
    print("  ^ into docs/firmware/flashing.md, *What is in the car*, and the")
    print("    version's section of docs/firmware/changelog.md.")
    print()
    print("Put JP2 back on. JP1 decides whether the LEDs light and whether")
    print("0x603 is transmitted; steps 6 and 7 both want it fitted.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
