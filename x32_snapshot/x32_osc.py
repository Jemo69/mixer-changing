#!/usr/bin/env python3
"""Minimal OSC client for the Behringer X32 on UDP 10023.

  x32_osc.py get <node>                    read a node through /node
  x32_osc.py set <address> <s|i|f> <value> write one parameter, read it back

Examples:
  x32_osc.py get config/routing/CARD
  x32_osc.py set /ch/26/config/name s jemo
  x32_osc.py set /config/routing/CARD/1-8 i 0

The mixer ignores strings sent to a node address. Write to the parameter
address with one typed value, for example /ch/26/config/name ,s "jemo".
Set X32_HOST or X32_PORT to override 10.1.10.81:10023.
"""
from __future__ import annotations

import os
import socket
import struct
import sys
import time

DEFAULT_HOST = "10.1.10.81"
DEFAULT_PORT = 10023
TYPES = ("s", "i", "f")


def pad(text: str) -> bytes:
    raw = text.encode("utf-8") + b"\x00"
    return raw + b"\x00" * ((4 - len(raw) % 4) % 4)


def encode(kind: str, value: str) -> bytes:
    if kind == "s":
        return pad(value)
    if kind == "i":
        return struct.pack(">i", int(value))
    if kind == "f":
        return struct.pack(">f", float(value))
    raise ValueError(f"unsupported type {kind!r}")


def message(address: str, kind: str, value: str) -> bytes:
    return pad(address) + pad("," + kind) + encode(kind, value)


class X32:
    def __init__(self, host: str, port: int, timeout: float = 0.5) -> None:
        self.addr = (host, port)
        self.timeout = timeout
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.settimeout(timeout)

    def send(self, payload: bytes) -> None:
        self.sock.sendto(payload, self.addr)

    def read_node(self, path: str, retries: int = 4) -> str:
        node = path.strip("/")
        expected = "/" + node
        query = pad("/node") + pad(",s") + pad(node)
        for _ in range(retries):
            self.send(query)
            deadline = time.monotonic() + self.timeout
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
        raise TimeoutError(f"no reply for node {node}")


def connect() -> X32:
    host = os.environ.get("X32_HOST", DEFAULT_HOST)
    port = int(os.environ.get("X32_PORT", DEFAULT_PORT))
    return X32(host, port)


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == "get":
        try:
            print(connect().read_node(argv[1]))
        except TimeoutError as exc:
            print(exc, file=sys.stderr)
            return 1
        return 0

    if len(argv) == 4 and argv[0] == "set":
        address, kind, value = argv[1:]
        if kind not in TYPES:
            print("type must be s, i, or f", file=sys.stderr)
            return 2
        try:
            encode(kind, value)
        except ValueError as exc:
            print(exc, file=sys.stderr)
            return 2
        x32 = connect()
        x32.send(message(address, kind, value))
        time.sleep(0.25)
        try:
            print(x32.read_node(address))
        except TimeoutError as exc:
            print(exc, file=sys.stderr)
            return 1
        return 0

    print(__doc__.strip(), file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
