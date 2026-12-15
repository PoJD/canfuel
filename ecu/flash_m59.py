#!/usr/bin/env python3
"""Drive NefMoto's ecuflash.exe for the engine ECU, one guarded step at a time.

Not the canfuel firmware: see ecu/README.md, *The procedure*. Windows, the
maintainer's laptop, a dumb FTDI/CH340 K-line cable. Every step logs the
tool's whole output (ecuflash writes it all to stderr) beside the files.
Nothing here branches on ecuflash's exit code: what the ECU holds is decided
by reading the calibration back and comparing it (`m59img.py calcheck`); the
tool's own words are only reported. This script's own exit code after
`write`: 0 a success line and no failure line, 1 a failure line (it wins
over a success line), 3 cancelled, 4 no verdict line.

    python flash_m59.py check
    python flash_m59.py read  --orig ORIG.bin --out DIR [--expect IMAGE.bin]
    python flash_m59.py probe --out DIR
    python flash_m59.py write IMAGE.bin --orig ORIG.bin --out DIR [--steps N] [--advance] [--idle-only]
    python flash_m59.py write IMAGE.bin --orig ORIG.bin --out DIR --recipe NAME

"Switch ON/OFF": the bridge's switch, or with the owner's two cables
(ecu/README.md, *The bridge*) the bridged cable in the socket / the plain one.

`read`  : switch OFF (pin 43 not at +12 V), ignition on, engine off.
          `ecuflash kwp read cal --slow -f -vv` (NefMoto after v1.9.9.3, which
          wakes the ECU twice): the held KWP1281 session, 0x0000-0xBFFF, nothing
          written.
`probe` : switch ON before the ignition, ignition on, engine off.
          `ecuflash kwp info`: shows whether the ECU answers in its write
          session (pin 43 reached through OBD 13). Nothing written.
`write` : switch ON before the ignition, ignition on, engine off.
          `ecuflash kwp write full --layout 29F200`. Only the original image
          or a Stage Z image (lowered, or raised with --advance) that passes
          `m59img.py verify` (NefMoto's own
          preparation included) is written; anything else is refused before
          the cable is opened.
"""

import argparse
import codecs
import datetime
import hashlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m59img  # noqa: E402

# The local build of NefMoto's source (README, *The ecuflash that reads*),
# the only ecuflash that writes this ECU: the release v1.9.9.3 asks for
# security up-front with a key the M5.9.2 refuses (InvalidKey), and each
# refused key starts a lockout (the car, 15/12: four writes refused, half an
# hour waited). No fallback to the release or to PATH.
DEFAULT_EXE = r"C:\Cars\VW\ecuflash-master\ecuflash.exe"

# ecuflash's own words (ecuflash/Program.cs, FirstWakeFlash.cs, read 11/12)
READ_OK = "Calibration read succeeded"
WRITE_OK = "Writing ECU flash memory succeeded"
WRITE_FAIL = ("Writing ECU flash memory failed", "FAILURE at ")
NEED_SLOW = "need the held session"
CANCELLED = "Cancelled."

# Decision (README, *What is not known*): the ECU keeps itself powered for a
# while after the ignition goes off; a minute lets it shut down before the
# next power-up decides between the write session and the normal one.
OFF_WAIT_S = 60

# The car, 12/12: with pin 43 at +12 V the OTP boot left every fast init
# unanswered through the black FTDI cable, and answered slow init at 0x01
# (key bytes 6F 0F, `10 81` refused 7F 10 12). ecuflash wakes the write the
# way the connection was opened (KWP2000Interface.WakeForFirstWakeFlash), so
# --slow makes the 0x11 wake a slow init as well.
SLOW_HELP = "ecuflash --slow: slow init for the connect and the write's wake"


def find_exe(given):
    p = given or DEFAULT_EXE
    if os.path.exists(p):
        return p
    sys.exit(f"ecuflash.exe not found at {p}: build NefMoto's source there "
             "(README, *The ecuflash that reads*)")


def run(exe, args, log):
    """Run ecuflash with args, echo and log everything, return the output.

    stdin is closed: a prompt the tool still shows reads end-of-file and
    cancels ("Cancelled. Nothing was sent / erased."), which is safe.

    The output is passed on as it arrives, not a line at a time, and the
    log is flushed with it: the write's progress can be followed live on
    the screen and in the log (`tail -f`, Get-Content -Wait) whether the
    tool ends its progress lines with a newline or a carriage return (the
    laptop session of 14/12 asked for it).
    """
    cmd = [exe] + args
    stamp = datetime.datetime.now().strftime("%H:%M:%S")
    line = f"[{stamp}] $ {' '.join(cmd)}"
    print(line, flush=True)
    with open(log, "a", encoding="utf-8") as f:
        f.write(line + "\n")
        f.flush()
        p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT)
        dec = codecs.getincrementaldecoder("utf-8")(errors="replace")
        out = []
        while True:
            raw = os.read(p.stdout.fileno(), 4096)
            chunk = dec.decode(raw, final=not raw)
            if chunk:
                sys.stdout.write(chunk)
                sys.stdout.flush()
                f.write(chunk)
                f.flush()
                out.append(chunk)
            if not raw:
                break
        p.stdout.close()
        p.wait()
        f.write(f"[exit {p.returncode}, not used]\n")
    return "".join(out).replace("\r\n", "\n").replace("\r", "\n")


def ask(text):
    print()
    print(text)
    return input("Type YES to go on: ").strip() == "YES"


def after_power(what):
    print(f"\nNext: ignition OFF, wait {OFF_WAIT_S} s, {what}.")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--exe", help="path to ecuflash.exe")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    s = sub.add_parser("read")
    s.add_argument("--orig", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--expect", help="the image the ECU should hold "
                   "(default: the original)")
    s.add_argument("--usb", help="ecuflash --usb index")
    s = sub.add_parser("probe")
    s.add_argument("--out", required=True)
    s.add_argument("--usb", help="ecuflash --usb index")
    s.add_argument("--slow", action="store_true", help=SLOW_HELP)
    s = sub.add_parser("write")
    s.add_argument("image")
    s.add_argument("--orig", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--steps", type=int, default=4)
    s.add_argument("--advance", action="store_true",
                   help="the image raises the cells by --steps")
    s.add_argument("--idle-only", action="store_true",
                   help="the image leaves the rows under 800 rpm alone")
    s.add_argument("--recipe", choices=sorted(m59img.RECIPES),
                   help="a shaped image (m59img.py shaped); --steps and the "
                        "rest are then ignored")
    s.add_argument("--usb", help="ecuflash --usb index")
    s.add_argument("--slow", action="store_true", help=SLOW_HELP)
    s.add_argument("--yes", action="store_true",
                   help="skip the typed YES (only when the maintainer has "
                        "confirmed in the chat that the switch is ON and the "
                        "ignition was switched on after it)")
    a = ap.parse_args(argv)
    exe = find_exe(a.exe)

    if a.cmd == "check":
        log = os.path.join(os.getcwd(), "ecuflash-check.log")
        run(exe, ["--version"], log)
        run(exe, ["layouts"], log)
        run(exe, ["usb"], log)
        print(f"\nlog: {log}")
        return 0

    os.makedirs(a.out, exist_ok=True)
    log = os.path.join(a.out, "ecuflash.log")
    usb = ["--usb", a.usb] if a.usb else []
    slow = ["--slow"] if getattr(a, "slow", False) else []

    if a.cmd == "probe":
        out = run(exe, ["kwp", "info", "-vv"] + slow + usb, log)
        print("\nRead the lines above: the ECU's answer in its write session "
              "(pin 43 at +12 V) differs from its normal ident. No answer at "
              "all: the switch, OBD 13, or the ignition order.")
        after_power("switch as the next step needs, ignition ON")
        return 0 if out.strip() else 1

    orig = m59img.load(a.orig)
    if hashlib.sha256(orig).hexdigest() != m59img.ORIGINAL_SHA256:
        sys.exit("--orig is not the original image (SHA-256 differs)")

    if a.cmd == "read":
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        cal = os.path.join(a.out, f"cal-read-{stamp}.bin")
        out = run(exe, ["kwp", "read", "cal", "--slow", "-f", "-vv"] + usb + [cal], log)
        if NEED_SLOW in out:
            print("\nThe tool asks for the held session: is the switch OFF?")
        if not os.path.exists(cal):
            print("\nNO FILE: the read did not finish. Switch OFF, ignition "
                  f"OFF, wait {OFF_WAIT_S} s, ignition ON, `read` again.")
            return 1
        expect = a.expect or a.orig
        name = "the original" if expect == a.orig else expect
        print(f"\necuflash said: {'read succeeded' if READ_OK in out else 'no success line'}")
        rc = m59img.main(["calcheck", cal, expect])
        print(f"\nTHE ECU HOLDS {name}" if rc == 0 else
              f"\nTHE ECU DOES NOT HOLD {name} (see the differences)")
        return rc

    if a.cmd == "write":
        img = m59img.load(a.image)
        sha = hashlib.sha256(img).hexdigest()
        if sha == m59img.ORIGINAL_SHA256:
            what = "the ORIGINAL image"
            if m59img.nefmoto_prepare(img) != img:
                sys.exit("REFUSED: NefMoto would change the original")
        elif a.recipe:
            bad = m59img.verify(orig, img, 0, recipe=a.recipe)
            if bad:
                sys.exit(f"REFUSED, not the shaped image {a.recipe!r}: "
                         + "; ".join(bad))
            what = f"the shaped image {a.recipe!r}"
        else:
            way = "raised" if a.advance else "lowered"
            bad = m59img.verify(orig, img, -a.steps if a.advance else a.steps,
                                a.idle_only)
            if bad:
                sys.exit("REFUSED, not a Stage Z image "
                         f"{way} {a.steps} steps"
                         + (" (idle rows only)" if a.idle_only else "")
                         + ": " + "; ".join(bad))
            what = (f"Stage Z, {way} {a.steps} steps"
                    + (", idle rows only" if a.idle_only else ""))
        print(f"image   {a.image}\nsha256  {sha}\nwhat    {what}\n"
              "NefMoto sends it unchanged (checked)")
        if not a.yes and not ask(
                "Switch ON (pin 43 at +12 V) and THEN the ignition on; "
                "engine off and cold; lights, blower, seat heaters, radio "
                "off; VCDS closed; laptop on mains, sleep off."):
            return 1
        out = run(exe, ["kwp", "write", "full", "--layout", "29F200", "-f", "-vv"]
                  + slow + usb + [a.image], log)
        # Decision (14/12/2026, after an independent review): only a success
        # line with no failure line is a success. A failure line wins over a
        # success line, and a cancel or no verdict at all is not a success
        # either: each has its own exit code, so nothing that branches on it
        # can read an unknown write as a written ECU.
        ok = WRITE_OK in out
        failed = any(w in out for w in WRITE_FAIL)
        if failed:
            print("\nThe tool says the write FAILED"
                  + (" (and also printed a success line: trust the failure)"
                     if ok else "")
                  + ". Next: ignition OFF, "
                  f"LEAVE THE SWITCH ON, wait {OFF_WAIT_S} s, ignition ON, "
                  "`write` again (NefMoto: a failed write is not cleared "
                  "while the ECU stays powered). Do not start the engine.")
            return 1
        if ok:
            print("\nthe tool says the write SUCCEEDED.")
            after_power("switch OFF, ignition ON, then `read --expect "
                        f"{a.image}` to see what the ECU holds")
            return 0
        if CANCELLED in out:
            print("\nthe tool CANCELLED before erasing (a prompt -f did not "
                  "skip): run the same ecuflash command by hand in a "
                  "terminal and press Enter at its prompt. NOT WRITTEN.")
            return 3
        print("\nno verdict line found: read the output above. Do not start "
              "the engine until a `read --expect` says what the ECU holds.")
        return 4
    return 2


if __name__ == "__main__":
    sys.exit(main())
