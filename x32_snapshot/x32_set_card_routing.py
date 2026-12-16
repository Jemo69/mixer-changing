#!/usr/bin/env python3
"""Set the X32 X-USB Card Out source bank (what the computer receives on USB).

Protocol note: the X32 does NOT accept one address with 4 string args.
Each bank slot is its own address set with an int enum, per Maillot's
Unofficial X32 OSC Remote Protocol:
    /config/routing/CARD/1-8   ,i  <enum>
Enum for the card slots (AN1-8 = 0): {AN1-8=0, AN9-16=1, AN17-24=2,
AN25-32=3, ...}. The reader /node "config/routing/CARD/<slot>" returns
the source name, which is used for verification.

Usage:
  x32_set_card_routing.py                 # apply the default: all 32 local inputs
  x32_set_card_routing.py --dry-run       # show current value, change nothing

Writes the 4 card slots over OSC (UDP 10023), re-reads to verify all four,
and appends a before/after entry to x32_card_routing_log.md next to this file.
"""
from __future__ import annotations

import socket
import struct
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HOST = "10.1.10.81"
PORT = 10023
OUT_DIR = Path(__file__).resolve().parent
LOG = OUT_DIR / "x32_card_routing_log.md"

SLOTS = ("1-8", "9-16", "17-24", "25-32")
# enum values for /config/routing/CARD/<slot>; AN* are the local analog inputs
ENUM = {
    "AN1-8": 0,
    "AN9-16": 1,
    "AN17-24": 2,
    "AN25-32": 3,
}
DEFAULT = ("AN1-8", "AN9-16", "AN17-24", "AN25-32")


def pad(text: str) -> bytes:
    raw = str(text).encode("utf-8") + b"\x00"
    return raw + b"\x00" * ((4 - len(raw) % 4) % 4)


def osc_int(addr: str, value: int) -> bytes:
    return pad(addr) + pad(",i") + struct.pack(">i", value)


class X32:
    def __init__(self, host: str, port: int, timeout: float = 0.5) -> None:
        self.addr = (host, port)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.settimeout(timeout)

    def send(self, payload: bytes) -> None:
        self.sock.sendto(payload, self.addr)

    def query(self, path: str, retries: int = 4) -> str | None:
        expected = "/" + path.lstrip("/")
        msg = pad("/node") + pad(",s") + pad(path.lstrip("/"))
        for _ in range(retries):
            self.send(msg)
            deadline = time.monotonic() + 0.5
            while time.monotonic() < deadline:
                try:
                    data, _ = self.sock.recvfrom(65535)
                except socket.timeout:
                    break
                if not data.startswith(b"node\x00"):
                    continue
                idx = data.find(b",s\x00\x00")
                payload = data[idx + 4:] if idx >= 0 else data
                text = payload.split(b"\x00", 1)[0].decode("utf-8", "replace").strip()
                first = text.splitlines()[0].strip()
                if first == expected or first.startswith(expected + " "):
                    return text
        return None

    def read_card(self) -> list[str | None]:
        out = []
        for slot in SLOTS:
            text = self.query(f"config/routing/CARD/{slot}")
            out.append(text.split(maxsplit=1)[1].strip() if text and " " in text else None)
        return out


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    dry = "--dry-run" in sys.argv
    banks = tuple(args) if args else DEFAULT
    if len(banks) != 4 or any(b not in ENUM for b in banks):
        print(f"need 4 banks from {sorted(ENUM)}", file=sys.stderr)
        return 2

    x32 = X32(HOST, PORT)
    before = x32.read_card()
    if any(v is None for v in before):
        print(f"no reply from mixer at {HOST}:{PORT} (got {before})", file=sys.stderr)
        return 1
    print(f"before: {' '.join(before)}")

    if dry:
        print("dry run, nothing sent")
        return 0

    for slot, bank in zip(SLOTS, banks):
        x32.send(osc_int(f"/config/routing/CARD/{slot}", ENUM[bank]))
        time.sleep(0.15)

    after = None
    for _ in range(5):
        time.sleep(0.3)
        after = x32.read_card()
        if after == list(banks):
            break
    print(f"after:  {' '.join(v or '?' for v in after)}")

    if after != list(banks):
        print("FAILED: mixer did not confirm the new values", file=sys.stderr)
        return 1

    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    entry = (
        f"\n## {stamp}\n\n"
        f"- **Before:** `{' '.join(before)}`\n"
        f"- **After:** `{' '.join(after)}`\n"
        f"- **Method:** `/config/routing/CARD/<slot>` `,i` enum sets (UDP 10023)\n"
        f"- **Result:** verified by re-read of all 4 slots\n"
    )
    if not LOG.exists():
        LOG.write_text("# X32 Card Out (USB) routing change log\n" + entry, encoding="utf-8")
    else:
        with LOG.open("a", encoding="utf-8") as fh:
            fh.write(entry)
    print(f"logged to {LOG}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
