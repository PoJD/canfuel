#!/usr/bin/env python3
"""Capture from a USBtin over its serial port, with hardware timestamps on.

This exists because **USBtinViewer must not be used for timing work**. It
stamps a frame when the Java GUI gets round to the line, not when the frame
arrived, and it says so of itself: "the timestamp is generated in the
application on the host, the hardware timestamping is currently not used"
(github.com/EmbedME/USBtinViewer). Open question 9 in docs/firmware/can-decoding.md is
the damage that did to two of the seven fixtures. This script talks to the
adapter directly and turns the adapter's own timestamping on with `Z1`.

The output is **the raw slcan stream, byte for byte as the adapter emits it**,
which is format A of tools/canlog.py with the four extra hex digits of
millisecond timestamp that Z1 appends:

    t480821e6330000000000  2a3f
    ^                      ^--- ms, stamped in the adapter
    +--- the frame, exactly as the older fixtures store it

So the file this writes is readable by canlog.py and replay.py with no
conversion, and is directly comparable with the existing fixtures.

`--filter kept` or `--filter split` has the adapter take in only the
identifiers a fixture keeps (`FILTERS`), and the file says so on a second `#`
line; without it the whole bus is recorded.

**One line is not the adapter's**: just before the first frame, the
laptop's date and time then (`canlog.HOST_CLOCK`, ISO 8601 with the UTC
offset; 20/12/2026). The adapter's clock says no date, and a drive
recorded without VCDS had none (aqyecu's plan.md, *The tools off VCDS's
logs*). Every reader skips it; `canlog.host_clock()` reads it.

Commands, from fischl.de/usbtin:

    C   close the channel (sent first, in case it was left open)
    S6  500 kbit/s
    Z1  timestamping on -- the whole point of this script
    L   open listen only; the adapter does not ACK and does not transmit
    O   open normally (--normal; not the default, deliberately)
    F   read the status flags (with the channel closed again)
    m   the acceptance mask; W, G  a register of the MCP2515 (--filter)

Every command answers CR for OK and BEL for error, and both are checked.

Usage:

    python usbtin_capture.py --seconds 60 --out idle_z1.txt
    python usbtin_capture.py --port COM5 --seconds 120 --out drive_z1.txt
    python usbtin_capture.py --list                     # show serial ports
"""

from __future__ import annotations

import argparse
import datetime
import sys
import time

from canlog import host_clock_line

# pyserial is this project's only third-party dependency and only the two
# adapter scripts need it, which is why CI installs nothing and there is no
# requirements.txt. So a missing import is recorded rather than fatal: the
# module must stay importable so its pure helpers can be unit tested on a
# machine -- or a CI runner -- with no pyserial and no hardware. The scripts
# that actually open a port call require_serial() first.
try:
    import serial
    from serial.tools import list_ports
except ImportError:  # pragma: no cover - depends on the machine
    serial = None
    list_ports = None


def require_serial() -> None:
    if serial is None:
        sys.exit("pyserial is not installed:  python -m pip install pyserial")


CR = b"\r"
BEL = b"\x07"

# 500 kbit/s. The powertrain bus, measured -- see docs/firmware/can-decoding.md.
BITRATE_CMD = b"S6"

# THE ACCEPTANCE FILTER IS OFF UNLESS ASKED FOR (--filter), and the whole bus
# is what a capture keeps. What the filter is for: the adapter does not take in
# everything. The engine ECU sends 0x280, 0x288, 0x480 and 0x488 back to back
# every 10 ms, and an unfiltered capture holds about 94, 79, 22 and 69 % of
# them (docs/firmware/can-decoding.md, question 1; busload.py --catch).
#
# The MCP2515 (DS20001801J) has two receive buffers. RXB0 takes what mask 0 and
# filters 0-1 accept, RXB1 what mask 1 and filters 2-5 accept (4.5.2). A frame
# for a full RXB0 rolls over into RXB1, never the other way (4.2.1), so one
# accepted by filters 2-5 alone has a single buffer. **A frame no filter
# accepts takes no buffer** (4.1.1) and none of the adapter's time after it.
# In the chip's registers a mask bit of 1 must match and 0 does not matter
# (Table 4-2); the USBtin's own `m` command is the inverse (SJA1000: 1 = does
# not matter; its firmware 1.8, mcp2515.c). `m`/`M` reach one filter a buffer,
# too few to tell these identifiers apart, so the registers are written one by
# one with `W`, which is the chip's own polarity -- and read back with `G`,
# because `W` answers CR even where the chip ignored it.
#
# WHETHER A FILTER LOSES LESS OF THE BURST HAS NOT BEEN MEASURED: that is one
# recording of each beside one without (aqyecu's docs/proposals.md, F2).
#
#: What a filtered capture keeps: the converter's six, the odometer and the
#: ECU's own frames, an image's up to -tel8 and those of -tel9 (0x6B4 on).
FILTER_KEEPS = (0x1A0, 0x280, 0x288, 0x320, 0x420, 0x480, 0x520,
                0x6B0, 0x6B1, 0x6B2, 0x6B3, 0x6B4, 0x6B5, 0x6B6)
#: name: ((mask 0, its two codes), (mask 1, its four codes)). Both accept
#: FILTER_KEEPS and none of the car's other seven periodic identifiers.
FILTERS = {
    # Most of the traffic has both buffers; 0x420, 0x480 and 0x520 have one.
    "kept": ((0x450, (0x000, 0x410)), (0x0BA, (0x080, 0x020, 0x020, 0x020))),
    # The burst split: 0x280, 0x480 and 0x6B0-0x6B6 have both buffers; 0x288,
    # 0x1A0, 0x320, 0x420 and 0x520 have one.
    "split": ((0x078, (0x000, 0x030)), (0x4A8, (0x0A0, 0x088, 0x020, 0x420))),
}
RXF_AT = (0x00, 0x04, 0x08, 0x10, 0x14, 0x18)   # RXFnSIDH, DS20001801J 4.5
RXM_AT = (0x20, 0x24)                           # RXMnSIDH
EFLG_AT = 0x2D


def accepts(name: str, can_id: int) -> tuple[bool, bool]:
    """Whether filter `name` lets a standard frame into (RXB0, RXB1) -- the
    second without the rollover, which RXB0's frames have on top."""
    return tuple(any((can_id ^ code) & mask == 0 for code in codes)
                 for mask, codes in FILTERS[name])


def filter_registers(name: str) -> list[tuple[int, int]]:
    """[(address, value)] of the MCP2515's filters and masks. SIDH is the
    identifier's bits 10-3, SIDL its bits 2-0 in 7-5; EXIDE (SIDL bit 3) 0:
    standard frames. The masks' extended bytes are 0: in a standard frame
    they would be held against the first two data bytes (4.5.1)."""
    masks = [mask for mask, _ in FILTERS[name]]
    codes = [code for _, group in FILTERS[name] for code in group]
    out = []
    for at, value in list(zip(RXF_AT, codes)) + list(zip(RXM_AT, masks)):
        out += [(at, value >> 3), (at + 1, (value & 7) << 5),
                (at + 2, 0), (at + 3, 0)]
    return out


def find_port() -> str:
    """Guess the USBtin's port. Raises if it is not obvious."""
    require_serial()
    named, generic = [], []
    for p in list_ports.comports():
        text = f"{p.description} {p.manufacturer or ''} {p.product or ''}".lower()
        if "usbtin" in text or "lpc" in text:
            named.append(p.device)
        elif "bluetooth" in text:
            # A Windows box has several of these and none of them is a CAN
            # adapter. Skipping them is what makes the fallback below useful.
            continue
        elif p.vid is not None:
            # A real USB device rather than a legacy or virtual COM port. On
            # this machine Windows describes the USBtin as nothing more than
            # "Serial USB device", so name matching alone finds nothing.
            generic.append(p.device)

    if len(named) == 1:
        return named[0]
    if not named and len(generic) == 1:
        return generic[0]

    ports = [p.device for p in list_ports.comports()]
    if not ports:
        raise SystemExit("No serial ports at all. Is the USBtin plugged in?")
    raise SystemExit(
        "Could not identify the USBtin. Pass --port explicitly.\n"
        "Ports seen: " + ", ".join(ports)
    )


def command(ser: "serial.Serial", cmd: bytes, *, expect_payload: bool = False) -> bytes:
    """Send one command and check the adapter's answer.

    Returns whatever came back before the terminating CR. A BEL is an error
    and is raised rather than warned about -- a misconfigured adapter that
    keeps running produces a file that looks fine and is not.
    """
    ser.reset_input_buffer()
    ser.write(cmd + CR)
    ser.flush()

    answer = bytearray()
    deadline = time.monotonic() + 1.0
    while time.monotonic() < deadline:
        ch = ser.read(1)
        if not ch:
            continue
        if ch == BEL:
            raise SystemExit(
                f"The USBtin rejected {cmd.decode()!r} (BEL). "
                "Is the channel already open, or the adapter in a bad state? "
                "Unplug it and try again."
            )
        if ch == CR:
            return bytes(answer)
        answer += ch

    if expect_payload:
        raise SystemExit(f"No answer to {cmd.decode()!r} within a second.")
    return bytes(answer)


def try_command(ser: "serial.Serial", cmd: bytes) -> bytes | None:
    """`command()` where a refusal must not end the session: None for BEL."""
    try:
        return command(ser, cmd)
    except SystemExit:
        return None


def set_filter(ser: "serial.Serial", name: str) -> None:
    """Write filter `name` into the adapter and read it back. The channel
    must be closed: the chip takes these registers, and reads them as other
    than zero, only in its configuration mode (DS20001801J 4.5.5)."""
    registers = filter_registers(name)
    for at, value in registers:
        command(ser, b"W%02X%02X" % (at, value))
    for at, value in registers:
        got = command(ser, b"G%02X" % at, expect_payload=True)
        if got[-2:].upper() != b"%02X" % value:
            clear_filter(ser)
            raise SystemExit(
                f"The filter did not take: register {at:02X} reads "
                f"{got.decode(errors='replace')!r}, not {value:02X}. Nothing "
                "was recorded; run again without --filter.")


def clear_filter(ser: "serial.Serial") -> bool:
    """Accept everything again -- a filter outlives the channel's closing and
    stays until the adapter is unplugged. `m` is the SJA1000's polarity."""
    return try_command(ser, b"mFFFFFFFF") is not None


def _now():
    return datetime.datetime.now().astimezone()


def record(ser, fh, deadline, progress=None, clock=_now, note=None):
    """Read slcan lines into `fh` until the deadline, or until Ctrl-C.

    Returns (lines written, stopped by hand). Just before the first frame
    goes `canlog.host_clock_line()` of `clock()` -- the laptop's date and
    time as that frame arrived -- and `note`, a `#` line of its own (the
    filter); neither is counted among the lines.

    **Ctrl-C is a supported way to end a capture, not an abort**, and that is
    why it is caught here rather than left to propagate. The recording this
    script exists for runs beside a drive whose length nobody knows in advance,
    so `--seconds` is a ceiling and the real end is somebody deciding the drive
    is over. Left uncaught, that ends the run
    with a traceback and skips the summary and the status flags, which are the
    only report of whether frames were dropped.

    ⚠ **A hard kill is a different matter.** The file is block-buffered, so up
    to about 8 kB -- half a second of this bus -- is still in the buffer at any
    moment and is written out when the file closes. Ctrl-C closes it; `kill -9`
    and a dead battery do not, and lose that much off the end.
    """
    lines = 0
    pending = bytearray()
    stopped_by_hand = False
    try:
        while time.monotonic() < deadline:
            chunk = ser.read(4096)
            if not chunk:
                continue
            pending += chunk
            while CR in pending:
                raw, _, pending = pending.partition(CR)
                line = raw.decode("ascii", errors="replace").strip()
                if not line or line == "\x07":
                    continue
                if lines == 0:
                    fh.write(host_clock_line(clock()) + "\n")
                    if note:
                        fh.write(f"# {note}\n")
                fh.write(line + "\n")
                lines += 1
            if progress is not None:
                progress(lines, deadline - time.monotonic())
    except KeyboardInterrupt:
        stopped_by_hand = True
    return lines, stopped_by_hand


def capture(port: str, seconds: float, out_path: str, *, normal: bool,
            only: str | None = None) -> int:
    require_serial()
    with serial.Serial(port, baudrate=115200, timeout=0.1) as ser:
        # The channel may have been left open by a previous run or by a viewer
        # that exited badly. Closing an already-closed channel answers BEL on
        # some firmware, so this one send is deliberately not checked.
        ser.write(b"C" + CR)
        ser.flush()
        time.sleep(0.1)
        ser.reset_input_buffer()

        version = command(ser, b"V", expect_payload=True)
        firmware = try_command(ser, b"v") or b"not known"
        print(f"USBtin on {port}, hardware {version.decode(errors='replace')}, "
              f"firmware {firmware.decode(errors='replace')}")

        command(ser, BITRATE_CMD)
        command(ser, b"Z1")
        # An earlier run's filter and overrun flag both outlive its channel:
        # `F` at the end is to speak of this capture alone.
        if not clear_filter(ser):
            print("The adapter refused to clear its filter: if identifiers "
                  "are missing, unplug it and plug it in again.")
        try_command(ser, b"W%02X00" % EFLG_AT)
        if only:
            set_filter(ser, only)
            print(f"Filter {only!r}: only "
                  + " ".join(f"{i:03X}" for i in FILTER_KEEPS))

        mode = b"O" if normal else b"L"
        command(ser, mode)
        print(
            "Channel open at 500 kbit/s, timestamps ON, "
            + ("NORMAL -- this node ACKs the bus" if normal
               else "LISTEN ONLY -- silent on the bus")
        )

        started = time.monotonic()
        deadline = started + seconds

        def progress(lines, left):
            print(f"\r{lines} frames, {left:5.1f} s left ", end="", flush=True)

        try:
            with open(out_path, "w", newline="\n", encoding="ascii") as fh:
                lines, stopped_by_hand = record(
                    ser, fh, deadline, progress,
                    note=f"acceptance filter: {only}" if only else None)
        finally:
            print()
            elapsed = time.monotonic() - started
            # Close the channel *before* asking for the status flags. Sent
            # while the channel is open, `F` races the frames still arriving
            # and the first CR back is the end of somebody else's frame --
            # which is what the first version of this script did, and it
            # reported "unreadable answer" on a perfectly good capture.
            ser.write(b"C" + CR)
            ser.flush()
            time.sleep(0.1)
            flags = read_flags(ser)
            if only:
                clear_filter(ser)

        print(f"{lines} frames in {elapsed:.1f} s = {lines / elapsed:.0f}/s"
              f"  ->  {out_path}"
              + ("  (stopped by hand)" if stopped_by_hand else ""))
        report_flags(flags)
        return lines


def read_flags(ser: "serial.Serial") -> bytes:
    """Ask for the status flags and pick the answer out of the stream.

    Anything still in flight from before the channel closed is skipped: frames
    begin with t/T/r/R, and the answer we want begins with F. Returns b"" if
    no such line turns up, which is reported as "not available" rather than as
    a fault -- the capture itself is unaffected either way.
    """
    ser.reset_input_buffer()
    ser.write(b"F" + CR)
    ser.flush()

    pending = bytearray()
    deadline = time.monotonic() + 1.0
    while time.monotonic() < deadline:
        chunk = ser.read(64)
        if chunk:
            pending += chunk
        while CR in pending:
            raw, _, pending = pending.partition(CR)
            line = bytes(raw).strip(BEL).strip()
            if line.startswith(b"F"):
                return line
    return b""


def report_flags(flags: bytes) -> None:
    """Decode the answer to `F`, which is 'F' plus two hex digits.

    Bit meanings are the Lawicel status byte the USBtin inherits. The two that
    matter here both mean the capture has holes in it, which would otherwise be
    indistinguishable from a quiet bus.
    """
    text = flags.decode(errors="replace").strip()
    if not text.startswith("F") or len(text) < 3:
        print("Status flags: not available from this adapter "
              "(the capture itself is unaffected).")
        return

    value = int(text[1:3], 16)
    meanings = {
        0x01: "CAN receive FIFO queue full",
        0x02: "CAN transmit FIFO queue full",
        0x04: "error warning",
        0x08: "data overrun",
        0x20: "passive error",
        0x40: "arbitration lost",
        0x80: "bus error",
    }
    hits = [t for bit, t in meanings.items() if value & bit]
    if not hits:
        print(f"Status flags: {value:#04x}, clean.")
    else:
        print(f"Status flags: {value:#04x}  ** {', '.join(hits)} **")
        print("  Frames were lost, so the frame counts and any average rate "
              "computed from them are understated.")
        print("  A frame *period* survives this, and it is worth knowing why: "
              "a lost frame merges two")
        print("  intervals into one, so losses only ever add counts at "
              "integer multiples of the true")
        print("  period and never below it. Read the mode, not the mean:  "
              "canlog.py --gaps --id 0x480")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--port", help="serial port, e.g. COM5 (default: autodetect)")
    ap.add_argument("--seconds", type=float, default=60.0,
                    help="how long to record (default 60)")
    ap.add_argument("--out", default="capture_z1.txt", help="output file")
    ap.add_argument("--normal", action="store_true",
                    help="open the channel in NORMAL mode -- this node then "
                         "ACKs frames on the car's bus. The default is listen "
                         "only, which is silent.")
    ap.add_argument("--filter", choices=sorted(FILTERS), dest="only",
                    help="have the adapter take in only the identifiers a "
                         "fixture keeps (FILTERS); the rest of the bus is "
                         "not recorded. Not yet tried on the car")
    ap.add_argument("--list", action="store_true",
                    help="list serial ports and exit")
    args = ap.parse_args(argv)

    if args.list:
        for p in list_ports.comports():
            print(f"{p.device:10s} {p.description}")
        return 0

    port = args.port or find_port()
    lines = capture(port, args.seconds, args.out, normal=args.normal,
                    only=args.only)

    if lines == 0:
        print("\nNothing was captured. Either the bus is asleep (ignition off) "
              "or CANH/CANL are not connected."
              + (" Or the filter: run again without it." if args.only else ""))
        return 1

    print(f"\nNext:  python canlog.py {args.out}")
    print(f"       python canlog.py --dump --id 0x480 {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
