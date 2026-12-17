#!/usr/bin/env python3
"""Read-only snapshot of the Behringer X32 over OSC (UDP 10023).

Queries the live console via /node and read-only info addresses (zero writes).
Writes into snapshots/<YYYY-MM-DD>/ (or snapshots/<YYYY-MM-DD>_<HHMMSS>/
when that date folder already exists):
  - x32_current_settings.scn : valid FW 4.0 scene save file
  - x32_desk_backup.dsk      : full console backup (scene + prefs + stat + headamp map)
  - x32_routing.rou          : FW 4.0 routing preset file
  - x32_full_dump.json       : complete raw dump + decoded routing summary
  - x32_routing_report.md    : human-readable routing & current settings report
"""
from __future__ import annotations

import json
import socket
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HOST = "10.1.10.81"
PORT = 10023
OUT_DIR = Path(__file__).resolve().parent
SNAPSHOTS_DIR = OUT_DIR / "snapshots"


def snapshot_dir(captured_at: datetime) -> Path:
    """Dated folder for one capture; add a time suffix if the date is taken."""
    day = SNAPSHOTS_DIR / captured_at.strftime("%Y-%m-%d")
    if not day.exists():
        return day
    return SNAPSHOTS_DIR / captured_at.strftime("%Y-%m-%d_%H%M%S")

XCARD_TYPES = {
    0: "None",
    1: "X-UF",
    2: "X-USB",
    3: "X-DANTE",
    4: "X-ADAT",
    5: "X-MADI",
    6: "DN32-USB",
    7: "DN32-DANTE",
    8: "DN32-ADAT",
    9: "DN32-MADI",
    10: "X-LIVE",
    11: "X-WSG",
}

OUTPUT_SOURCES = {
    0: "OFF",
    1: "Main L",
    2: "Main R",
    3: "Main M/C",
    74: "Monitor L",
    75: "Monitor R",
    76: "Talkback",
}


def osc_pad(text: str) -> bytes:
    raw = text.encode("utf-8") + b"\x00"
    return raw + b"\x00" * ((4 - len(raw) % 4) % 4)


def osc_message(addr: str, arg: str | None = None) -> bytes:
    if arg is None:
        return osc_pad(addr) + osc_pad(",")
    return osc_pad(addr) + osc_pad(",s") + osc_pad(arg)


def build_scene_nodes() -> list[str]:
    """Return canonical FW 4.0 scene /node paths in X32SetScene order."""
    nodes = [
        "/config/chlink",
        "/config/auxlink",
        "/config/fxlink",
        "/config/buslink",
        "/config/mtxlink",
        "/config/mute",
        "/config/linkcfg",
        "/config/mono",
        "/config/solo",
        "/config/talk",
        "/config/talk/A",
        "/config/talk/B",
        "/config/osc",
        "/config/userrout/out",
        "/config/userrout/in",
        "/config/routing",
        "/config/routing/IN",
        "/config/routing/AES50A",
        "/config/routing/AES50B",
        "/config/routing/CARD",
        "/config/routing/OUT",
        "/config/routing/PLAY",
        "/config/userctrl/A",
        "/config/userctrl/A/enc",
        "/config/userctrl/A/btn",
        "/config/userctrl/B",
        "/config/userctrl/B/enc",
        "/config/userctrl/B/btn",
        "/config/userctrl/C",
        "/config/userctrl/C/enc",
        "/config/userctrl/C/btn",
        "/config/tape",
        "/config/amixenable",
        "/config/dp48",
        "/config/dp48/assign",
        "/config/dp48/grpname",
    ]
    for ch in range(1, 33):
        p = f"/ch/{ch:02d}"
        nodes.extend([
            f"{p}/config",
            f"{p}/delay",
            f"{p}/preamp",
            f"{p}/gate",
            f"{p}/gate/filter",
            f"{p}/dyn",
            f"{p}/dyn/filter",
            f"{p}/insert",
            f"{p}/eq",
            *(f"{p}/eq/{b}" for b in range(1, 5)),
            f"{p}/mix",
            *(f"{p}/mix/{bus:02d}" for bus in range(1, 17)),
            f"{p}/grp",
            f"{p}/automix",
        ])
    for aux in range(1, 9):
        p = f"/auxin/{aux:02d}"
        nodes.extend([
            f"{p}/config",
            f"{p}/preamp",
            f"{p}/eq",
            *(f"{p}/eq/{b}" for b in range(1, 5)),
            f"{p}/mix",
            *(f"{p}/mix/{bus:02d}" for bus in range(1, 17)),
            f"{p}/grp",
        ])
    for fxr in range(1, 9):
        p = f"/fxrtn/{fxr:02d}"
        nodes.extend([
            f"{p}/config",
            f"{p}/eq",
            *(f"{p}/eq/{b}" for b in range(1, 5)),
            f"{p}/mix",
            *(f"{p}/mix/{bus:02d}" for bus in range(1, 17)),
            f"{p}/grp",
        ])
    for bus in range(1, 17):
        p = f"/bus/{bus:02d}"
        nodes.extend([
            f"{p}/config",
            f"{p}/dyn",
            f"{p}/dyn/filter",
            f"{p}/insert",
            f"{p}/eq",
            *(f"{p}/eq/{b}" for b in range(1, 7)),
            f"{p}/mix",
            *(f"{p}/mix/{mtx:02d}" for mtx in range(1, 7)),
            f"{p}/grp",
        ])
    for mtx in range(1, 7):
        p = f"/mtx/{mtx:02d}"
        nodes.extend([
            f"{p}/config",
            f"{p}/preamp",
            f"{p}/dyn",
            f"{p}/dyn/filter",
            f"{p}/insert",
            f"{p}/eq",
            *(f"{p}/eq/{b}" for b in range(1, 7)),
            f"{p}/mix",
        ])
    for main_path in ("/main/st", "/main/m"):
        nodes.extend([
            f"{main_path}/config",
            f"{main_path}/dyn",
            f"{main_path}/dyn/filter",
            f"{main_path}/insert",
            f"{main_path}/eq",
            *(f"{main_path}/eq/{b}" for b in range(1, 7)),
            f"{main_path}/mix",
            *(f"{main_path}/mix/{mtx:02d}" for mtx in range(1, 7)),
        ])
    for dca in range(1, 9):
        nodes.extend([f"/dca/{dca}", f"/dca/{dca}/config"])
    for fx in range(1, 9):
        nodes.append(f"/fx/{fx}")
        if fx <= 4:
            nodes.append(f"/fx/{fx}/source")
        nodes.append(f"/fx/{fx}/par")
    for idx in range(1, 17):
        nodes.extend([f"/outputs/main/{idx:02d}", f"/outputs/main/{idx:02d}/delay"])
    for idx in range(1, 7):
        nodes.append(f"/outputs/aux/{idx:02d}")
    for idx in range(1, 17):
        nodes.extend([f"/outputs/p16/{idx:02d}", f"/outputs/p16/{idx:02d}/iQ"])
    for idx in range(1, 3):
        nodes.append(f"/outputs/aes/{idx:02d}")
    for idx in range(1, 3):
        nodes.append(f"/outputs/rec/{idx:02d}")
    for idx in range(128):
        nodes.append(f"/headamp/{idx:03d}")
    return nodes


def build_desk_nodes() -> list[str]:
    """Return desk status, preferences, and headamp-index /node paths."""
    return [
        "/-stat",
        "/-stat/screen",
        "/-stat/screen/CHAN",
        "/-stat/screen/METER",
        "/-stat/screen/ROUTE",
        "/-stat/screen/SETUP",
        "/-stat/screen/LIB",
        "/-stat/screen/FX",
        "/-stat/screen/MON",
        "/-stat/screen/USB",
        "/-stat/screen/SCENE",
        "/-stat/screen/ASSIGN",
        "/-stat/aes50",
        "/-stat/talk",
        "/-stat/tape",
        "/-stat/osc",
        "/-stat/solosw",
        "/-stat/xcardtype",
        "/-stat/xcardsync",
        "/-stat/usbmounted",
        "/-prefs",
        "/-prefs/card",
        "/-prefs/rta",
        "/-prefs/ip/dhcp",
        "/-prefs/ip/addr",
        "/-prefs/ip/mask",
        "/-prefs/ip/gateway",
        "/-prefs/remote",
        "/-prefs/key",
        "/config/routing/routswitch",
        *(f"/-ha/{i:02d}" for i in range(40)),
    ]


def build_routing_nodes() -> list[str]:
    """Return FW 4.0 routing preset /node paths."""
    nodes = [
        "/config/userrout/out",
        "/config/userrout/in",
        "/config/routing",
        "/config/routing/IN",
        "/config/routing/AES50A",
        "/config/routing/AES50B",
        "/config/routing/CARD",
        "/config/routing/OUT",
        "/config/routing/PLAY",
    ]
    for idx in range(1, 17):
        nodes.extend([f"/outputs/main/{idx:02d}", f"/outputs/main/{idx:02d}/delay"])
    for idx in range(1, 7):
        nodes.append(f"/outputs/aux/{idx:02d}")
    for idx in range(1, 17):
        nodes.extend([f"/outputs/p16/{idx:02d}", f"/outputs/p16/{idx:02d}/iQ"])
    for idx in range(1, 3):
        nodes.append(f"/outputs/aes/{idx:02d}")
    for idx in range(1, 3):
        nodes.append(f"/outputs/rec/{idx:02d}")
    return nodes


class X32Client:
    """Minimal read-only OSC/UDP client for Behringer X32."""

    def __init__(self, host: str, port: int, timeout: float = 0.4) -> None:
        self.addr = (host, port)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.settimeout(timeout)

    def ask_matching(self, path: str, arg: str | None, match_fn, retries: int = 3) -> bytes | None:
        msg = osc_message(path, arg)
        for _ in range(retries):
            self.sock.sendto(msg, self.addr)
            deadline = time.monotonic() + 0.4
            while time.monotonic() < deadline:
                try:
                    data, _ = self.sock.recvfrom(65535)
                except socket.timeout:
                    break
                if match_fn(data):
                    return data
        return None

    def ask_raw(self, path: str, arg: str | None = None, retries: int = 3) -> bytes | None:
        prefix = path.encode("utf-8") + b"\x00"
        return self.ask_matching(path, arg, lambda d: d.startswith(prefix), retries=retries)

    def query_node(self, path: str) -> str | None:
        expected = "/" + path.lstrip("/")

        def parse_node(data: bytes) -> str | None:
            if not data.startswith(b"node\x00"):
                return None
            idx = data.find(b",s\x00\x00")
            payload = data[idx + 4:] if idx >= 0 else data
            text = payload.split(b"\x00", 1)[0].decode("utf-8", "replace").strip()
            first = text.splitlines()[0].strip() if text else ""
            if first == expected or first.startswith(expected + " "):
                return text
            return None

        data = self.ask_matching("/node", path.lstrip("/"), lambda d: parse_node(d) is not None)
        return parse_node(data) if data is not None else None


def split_tokens(line: str) -> list[str]:
    """Split an X32 ASCII node line preserving quoted strings."""
    tokens: list[str] = []
    i = 0
    n = len(line)
    while i < n:
        while i < n and line[i].isspace():
            i += 1
        if i >= n:
            break
        if line[i] == '"':
            j = line.find('"', i + 1)
            if j < 0:
                tokens.append(line[i + 1:])
                break
            tokens.append(line[i + 1:j])
            i = j + 1
        else:
            j = i
            while j < n and not line[j].isspace():
                j += 1
            tokens.append(line[i:j])
            i = j
    return tokens


def decode_user_source(code: int) -> str:
    if code == 0:
        return "OFF"
    if 1 <= code <= 32:
        return f"Local In {code:02d}"
    if 33 <= code <= 80:
        return f"AES50-A {code - 32:02d}"
    if 81 <= code <= 128:
        return f"AES50-B {code - 80:02d}"
    if 129 <= code <= 160:
        return f"Card In {code - 128:02d}"
    if 161 <= code <= 166:
        return f"Aux In {code - 160:02d}"
    if code == 167:
        return "Talkback Internal"
    if code == 168:
        return "Talkback External"
    if 169 <= code <= 184:
        return f"Out {code - 168:02d}"
    if 185 <= code <= 200:
        return f"P16 {code - 184:02d}"
    if 201 <= code <= 206:
        return f"Aux Out {code - 200:02d}"
    if code == 207:
        return "Monitor L"
    if code == 208:
        return "Monitor R"
    return f"Unknown({code})"


def decode_output_source(code: int, bus_names: dict[int, str], ch_names: dict[int, str]) -> str:
    if code in OUTPUT_SOURCES:
        return OUTPUT_SOURCES[code]
    if 4 <= code <= 19:
        b = code - 3
        label = bus_names.get(b, "")
        return f"MixBus {b:02d}" + (f' "{label}"' if label else "")
    if 20 <= code <= 25:
        return f"Matrix {code - 19:02d}"
    if 26 <= code <= 57:
        c = code - 25
        label = ch_names.get(c, "")
        return f"DirectOut Ch {c:02d}" + (f' "{label}"' if label else "")
    if 58 <= code <= 65:
        return f"DirectOut Aux {code - 57:02d}"
    if 66 <= code <= 73:
        fx_idx = (code - 66) // 2 + 1
        side = "L" if (code - 66) % 2 == 0 else "R"
        return f"DirectOut FX{fx_idx}{side}"
    return f"Unknown({code})"


def decode_channel_source(code: int, ch_names: dict[int, str]) -> str:
    if code == 0:
        return "OFF"
    if 1 <= code <= 32:
        return f"Input {code:02d}"
    if 33 <= code <= 40:
        return f"Aux {code - 32:02d}"
    if 41 <= code <= 48:
        fx_idx = (code - 41) // 2 + 1
        side = "L" if (code - 41) % 2 == 0 else "R"
        return f"FX{fx_idx}{side}"
    if 49 <= code <= 64:
        return f"MixBus {code - 48:02d}"
    return f"Src({code})"


def decode_bitmask_msb(mask_str: str, labels: list[str]) -> list[str]:
    bits = mask_str.lstrip("%")
    active = []
    n = len(bits)
    for pos, ch in enumerate(bits):
        bit_index = n - 1 - pos
        if ch == "1" and bit_index < len(labels):
            active.append((bit_index, labels[bit_index]))
    active.sort(key=lambda x: x[0])
    return [lbl for _, lbl in active]


def decode_summary(nodes: dict[str, str], show_info: dict[str, Any]) -> dict[str, Any]:
    """Decode human-readable routing and console configuration from raw nodes."""
    ch_names = {i: split_tokens(nodes[f"/ch/{i:02d}/config"])[1] for i in range(1, 33)}
    bus_names = {i: split_tokens(nodes[f"/bus/{i:02d}/config"])[1] for i in range(1, 17)}
    dca_names = {i: split_tokens(nodes[f"/dca/{i}/config"])[1] for i in range(1, 9)}
    dca_labels = [f"DCA{i} ({dca_names[i]})" if dca_names[i] else f"DCA{i}" for i in range(1, 9)]
    mute_labels = [f"MuteGrp {i}" for i in range(1, 7)]
    talk_labels = [*(f"Bus {i:02d} ({bus_names[i]})" if bus_names[i] else f"Bus {i:02d}" for i in range(1, 17)), "Main LR", "Main M/C"]

    routing = {
        "mode": split_tokens(nodes["/config/routing"])[1],
        "IN": split_tokens(nodes["/config/routing/IN"])[1:],
        "PLAY": split_tokens(nodes["/config/routing/PLAY"])[1:],
        "AES50A": split_tokens(nodes["/config/routing/AES50A"])[1:],
        "AES50B": split_tokens(nodes["/config/routing/AES50B"])[1:],
        "CARD": split_tokens(nodes["/config/routing/CARD"])[1:],
        "OUT": split_tokens(nodes["/config/routing/OUT"])[1:],
    }

    user_in_codes = [int(x) for x in split_tokens(nodes["/config/userrout/in"])[1:]]
    user_out_codes = [int(x) for x in split_tokens(nodes["/config/userrout/out"])[1:]]
    user_in = [{"slot": i + 1, "code": c, "source": decode_user_source(c)} for i, c in enumerate(user_in_codes)]
    user_out = [{"slot": i + 1, "code": c, "source": decode_user_source(c)} for i, c in enumerate(user_out_codes)]

    def parse_outputs(prefix: str, count: int, has_delay: bool = False) -> list[dict[str, Any]]:
        rows = []
        for idx in range(1, count + 1):
            toks = split_tokens(nodes[f"{prefix}/{idx:02d}"])
            code = int(toks[1])
            row: dict[str, Any] = {
                "out": idx,
                "code": code,
                "source": decode_output_source(code, bus_names, ch_names),
                "tap": toks[2],
                "invert": toks[3] if len(toks) > 3 else None,
            }
            if has_delay:
                dtoks = split_tokens(nodes[f"{prefix}/{idx:02d}/delay"])
                row["delay_on"] = dtoks[1]
                row["delay_ms"] = dtoks[2]
            rows.append(row)
        return rows

    outputs = {
        "main_1_16": parse_outputs("/outputs/main", 16, has_delay=True),
        "aux_1_6": parse_outputs("/outputs/aux", 6),
        "p16_1_16": parse_outputs("/outputs/p16", 16),
        "aes_1_2": parse_outputs("/outputs/aes", 2),
        "rec_1_2": parse_outputs("/outputs/rec", 2),
    }

    def collect_bus_sends(prefix: str) -> list[str]:
        sends = []
        odd_tap = ""
        for bus in range(1, 17):
            stoks = split_tokens(nodes[f"{prefix}/mix/{bus:02d}"])
            if bus % 2 == 1:
                odd_tap = stoks[4] if len(stoks) > 4 else ""
            if stoks[1] == "ON" and stoks[2] != "-oo":
                sends.append(f"Bus{bus:02d}({bus_names[bus]}): {stoks[2]} {odd_tap}".strip())
        return sends

    # Resolve physical input patch for each channel 1..32
    active_in_blocks = routing["PLAY"] if routing["mode"] == "PLAY" else routing["IN"]
    channels = []
    for ch in range(1, 33):
        ctoks = split_tokens(nodes[f"/ch/{ch:02d}/config"])
        mtoks = split_tokens(nodes[f"/ch/{ch:02d}/mix"])
        ptoks = split_tokens(nodes[f"/ch/{ch:02d}/preamp"])
        itoks = split_tokens(nodes[f"/ch/{ch:02d}/insert"])
        gtoks = split_tokens(nodes[f"/ch/{ch:02d}/grp"])
        src_num = int(ctoks[4])
        ha_idx = split_tokens(nodes[f"/-ha/{ch - 1:02d}"])[1] if f"/-ha/{ch - 1:02d}" in nodes else None
        ha_val = nodes.get(f"/headamp/{int(ha_idx):03d}") if ha_idx is not None and int(ha_idx) >= 0 else None
        block_name = active_in_blocks[(ch - 1) // 8] if 1 <= src_num <= 32 else None
        in_patch = decode_channel_source(src_num, ch_names)
        if 1 <= src_num <= 32 and block_name and block_name.startswith("UIN"):
            in_patch = f"{block_name} slot {src_num} -> {decode_user_source(user_in_codes[src_num - 1])}"
        elif 1 <= src_num <= 32 and block_name:
            in_patch = f"{block_name} ch {src_num:02d}"

        channels.append({
            "ch": ch,
            "name": ctoks[1],
            "color": ctoks[3],
            "src_num": src_num,
            "input_patch": in_patch,
            "headamp": ha_val,
            "trim": ptoks[1],
            "hpf": f"{ptoks[3]} {ptoks[4]}{ptoks[5]}Hz",
            "on": mtoks[1],
            "fader": mtoks[2],
            "to_lr": mtoks[3],
            "pan": mtoks[4],
            "to_mc": mtoks[5],
            "insert": f"{itoks[1]} {itoks[2]} {itoks[3]}",
            "dcas": decode_bitmask_msb(gtoks[1], dca_labels),
            "mutes": decode_bitmask_msb(gtoks[2], mute_labels),
            "sends": collect_bus_sends(f"/ch/{ch:02d}"),
        })

    auxins = []
    for aux in range(1, 9):
        atoks = split_tokens(nodes[f"/auxin/{aux:02d}/config"])
        mtoks = split_tokens(nodes[f"/auxin/{aux:02d}/mix"])
        gtoks = split_tokens(nodes[f"/auxin/{aux:02d}/grp"])
        auxins.append({
            "aux": aux,
            "name": atoks[1],
            "src_num": int(atoks[4]),
            "on": mtoks[1],
            "fader": mtoks[2],
            "to_lr": mtoks[3],
            "pan": mtoks[4],
            "to_mc": mtoks[5],
            "dcas": decode_bitmask_msb(gtoks[1], dca_labels),
            "sends": collect_bus_sends(f"/auxin/{aux:02d}"),
        })

    fxrtns = []
    for fxr in range(1, 9):
        ftoks = split_tokens(nodes[f"/fxrtn/{fxr:02d}/config"])
        mtoks = split_tokens(nodes[f"/fxrtn/{fxr:02d}/mix"])
        gtoks = split_tokens(nodes[f"/fxrtn/{fxr:02d}/grp"])
        fxrtns.append({
            "fxrtn": fxr,
            "name": ftoks[1],
            "on": mtoks[1],
            "fader": mtoks[2],
            "to_lr": mtoks[3],
            "pan": mtoks[4],
            "to_mc": mtoks[5],
            "dcas": decode_bitmask_msb(gtoks[1], dca_labels),
            "sends": collect_bus_sends(f"/fxrtn/{fxr:02d}"),
        })

    buses = []
    for bus in range(1, 17):
        btoks = split_tokens(nodes[f"/bus/{bus:02d}/config"])
        mtoks = split_tokens(nodes[f"/bus/{bus:02d}/mix"])
        itoks = split_tokens(nodes[f"/bus/{bus:02d}/insert"])
        gtoks = split_tokens(nodes[f"/bus/{bus:02d}/grp"])
        mtx_sends = []
        for mtx in range(1, 7):
            stoks = split_tokens(nodes[f"/bus/{bus:02d}/mix/{mtx:02d}"])
            if stoks[1] == "ON" and stoks[2] != "-oo":
                mtx_sends.append(f"Mtx{mtx:02d}: {stoks[2]}")
        buses.append({
            "bus": bus,
            "name": btoks[1],
            "color": btoks[3],
            "on": mtoks[1],
            "fader": mtoks[2],
            "to_lr": mtoks[3],
            "pan": mtoks[4],
            "to_mc": mtoks[5],
            "insert": f"{itoks[1]} {itoks[2]} {itoks[3]}",
            "dcas": decode_bitmask_msb(gtoks[1], dca_labels),
            "mtx_sends": mtx_sends,
        })

    main_lr = {
        "name": split_tokens(nodes["/main/st/config"])[1],
        "mix": split_tokens(nodes["/main/st/mix"])[1:],
        "mtx_sends": [
            f"Mtx{m:02d}: {split_tokens(nodes[f'/main/st/mix/{m:02d}'])[2]}"
            for m in range(1, 7)
            if split_tokens(nodes[f"/main/st/mix/{m:02d}"])[1] == "ON"
            and split_tokens(nodes[f"/main/st/mix/{m:02d}"])[2] != "-oo"
        ],
    }
    main_mc = {
        "name": split_tokens(nodes["/main/m/config"])[1],
        "mix": split_tokens(nodes["/main/m/mix"])[1:],
        "mtx_sends": [
            f"Mtx{m:02d}: {split_tokens(nodes[f'/main/m/mix/{m:02d}'])[2]}"
            for m in range(1, 7)
            if split_tokens(nodes[f"/main/m/mix/{m:02d}"])[1] == "ON"
            and split_tokens(nodes[f"/main/m/mix/{m:02d}"])[2] != "-oo"
        ],
    }

    talk_a_toks = split_tokens(nodes["/config/talk/A"])
    talk_b_toks = split_tokens(nodes["/config/talk/B"])
    links = {
        "chlink": [f"Ch{2*i+1:02d}-{2*i+2:02d}" for i, v in enumerate(split_tokens(nodes["/config/chlink"])[1:]) if v == "ON"],
        "auxlink": [f"Aux{2*i+1}-{2*i+2}" for i, v in enumerate(split_tokens(nodes["/config/auxlink"])[1:]) if v == "ON"],
        "fxlink": [f"FX{2*i+1}-{2*i+2}" for i, v in enumerate(split_tokens(nodes["/config/fxlink"])[1:]) if v == "ON"],
        "buslink": [f"Bus{2*i+1:02d}-{2*i+2:02d}" for i, v in enumerate(split_tokens(nodes["/config/buslink"])[1:]) if v == "ON"],
        "mtxlink": [f"Mtx{2*i+1}-{2*i+2}" for i, v in enumerate(split_tokens(nodes["/config/mtxlink"])[1:]) if v == "ON"],
        "active_mute_groups": [i + 1 for i, v in enumerate(split_tokens(nodes["/config/mute"])[1:]) if v == "ON"],
    }
    talkback = {
        "config": nodes["/config/talk"],
        "A": {"level": talk_a_toks[1], "dim": talk_a_toks[2], "latch": talk_a_toks[3], "dest": decode_bitmask_msb(talk_a_toks[4], talk_labels)},
        "B": {"level": talk_b_toks[1], "dim": talk_b_toks[2], "latch": talk_b_toks[3], "dest": decode_bitmask_msb(talk_b_toks[4], talk_labels)},
    }
    return {
        "show": show_info,
        "routing": routing,
        "user_in": user_in,
        "user_out": user_out,
        "outputs": outputs,
        "links": links,
        "talkback": talkback,
        "channels": channels,
        "auxins": auxins,
        "fxrtns": fxrtns,
        "buses": buses,
        "main_lr": main_lr,
        "main_mc": main_mc,
    }


def render_report(meta: dict[str, Any], summary: dict[str, Any], nodes: dict[str, str]) -> str:
    """Render a concise Markdown routing and console state summary."""
    show = summary["show"]
    r = summary["routing"]
    out = summary["outputs"]
    lines = [
        "# Behringer X32 Routing and Current State",
        "",
        f"- **Console:** `{meta['xinfo_name']}` ({meta['host']}:{meta['port']}, firmware `{meta['firmware']}`, captured `{meta['captured_at_utc']}`)",
        f"- **Active Show / Scene:** Show `{show.get('show_name')}`, Scene `{show.get('current_scene_index'):03d}` (`{show.get('current_scene_name')}`)" if show.get("current_scene_index") is not None else "- **Active Show / Scene:** Unknown",
        f"- **Expansion Card:** `{meta['xcard_name']}` (`/-stat/xcardtype {meta['xcard_type']}`, sync `{meta['xcardsync']}`, card prefs `{nodes['/-prefs/card']}`)",
        f"- **Clock / Network:** `{nodes['/-prefs']}` | IP `{nodes['/-prefs/ip/addr']}` (DHCP `{nodes['/-prefs/ip/dhcp']}`)",
        f"- **AES50 Status:** `{nodes['/-stat/aes50']}`",
        "",
        "## Routing Overview",
        "",
        f"- **Routing Switch:** `{r['mode']}` (active input patch uses `/config/routing/{'PLAY' if r['mode'] == 'PLAY' else 'IN'}`)",
        f"- **Home Inputs (`IN`):** `{' '.join(r['IN'])}`",
        f"- **Play Inputs (`PLAY`):** `{' '.join(r['PLAY'])}`",
        f"- **AES50-A Out:** `{' '.join(r['AES50A'])}`",
        f"- **AES50-B Out:** `{' '.join(r['AES50B'])}`",
        f"- **Card Out (`X-USB`):** `{' '.join(r['CARD'])}`",
        f"- **XLR Out (`OUT`):** `{' '.join(r['OUT'])}`",
        f"- **Linked Pairs:** Ch `{', '.join(summary['links']['chlink']) or 'none'}` | Aux `{', '.join(summary['links']['auxlink']) or 'none'}` | FX `{', '.join(summary['links']['fxlink']) or 'none'}` | Bus `{', '.join(summary['links']['buslink']) or 'none'}` | Mtx `{', '.join(summary['links']['mtxlink']) or 'none'}`",
        f"- **Engaged Mute Groups:** `{summary['links']['active_mute_groups'] or 'none'}`",
        "",
        "### User Routing (Patched Slots)",
        "",
        "**User In (feeds `UIN25-32` -> Console Ch 25-32):**",
    ]
    for item in summary["user_in"]:
        if item["code"] != 0:
            lines.append(f"- User In {item['slot']:02d} -> `{item['source']}` (code `{item['code']}`)")
    lines.extend(["", "**User Out (feeds `UOUT1-8` -> X-USB Card Out 1-8):**"])
    for item in summary["user_out"]:
        if item["code"] != 0:
            lines.append(f"- User Out {item['slot']:02d} -> `{item['source']}` (code `{item['code']}`)")

    lines.extend(["", "## Physical and Digital Output Taps", "", "### Main Outputs (`OUT 1-16` -> Rear XLR 1-16 and AES50 `OUT1-16`)", "", "| Out | Source | Tap | Polarity Invert | Delay |", "|---|---|---|---|---|"])
    for row in out["main_1_16"]:
        lines.append(f"| Out {row['out']:02d} | {row['source']} | {row['tap']} | {row['invert']} | {row['delay_on']} {row['delay_ms']} ms |")

    lines.extend(["", "### Aux Outs (`AUX 1-6`)", "", "| Aux Out | Source | Tap | Polarity Invert |", "|---|---|---|---|"])
    for row in out["aux_1_6"]:
        lines.append(f"| Aux Out {row['out']:02d} | {row['source']} | {row['tap']} | {row['invert']} |")

    lines.extend(["", "### AES/EBU, USB Recorder, and Ultranet P16", ""])
    for row in out["aes_1_2"]:
        lines.append(f"- AES/EBU {row['out']:02d}: `{row['source']}` ({row['tap']}, invert {row['invert']})")
    for row in out["rec_1_2"]:
        lines.append(f"- USB 2-Track Rec {row['out']:02d}: `{row['source']}` ({row['tap']})")
    p16_desc = ", ".join(f"P16-{row['out']:02d}: {row['source']} ({row['tap']})" for row in out["p16_1_16"])
    lines.append(f"- Ultranet P16 1-16: {p16_desc}")

    lines.extend(["", "## Channels (1-32)", "", "| Ch | Name | Input Patch | Headamp / Trim | On | Fader | Pan | LR | Active Bus Sends | DCAs |", "|---|---|---|---|---|---|---|---|---|---|"])
    for ch in summary["channels"]:
        ha = ch["headamp"] or f"digital trim {ch['trim']}"
        sends = "; ".join(ch["sends"]) if ch["sends"] else "-"
        dcas = ", ".join(ch["dcas"]) if ch["dcas"] else "-"
        lines.append(f"| {ch['ch']:02d} | {ch['name'] or '(unnamed)'} | {ch['input_patch']} | {ha} | {ch['on']} | {ch['fader']} | {ch['pan']} | {ch['to_lr']} | {sends} | {dcas} |")

    lines.extend(["", "## Aux Ins (1-8) and FX Returns (1-8)", "", "| Source | Name | On | Fader | Pan | LR | Active Bus Sends |", "|---|---|---|---|---|---|---|"])
    for a in summary["auxins"]:
        sends = "; ".join(a["sends"]) if a["sends"] else "-"
        lines.append(f"| Aux {a['aux']:02d} (src {a['src_num']}) | {a['name'] or '(unnamed)'} | {a['on']} | {a['fader']} | {a['pan']} | {a['to_lr']} | {sends} |")
    for f in summary["fxrtns"]:
        sends = "; ".join(f["sends"]) if f["sends"] else "-"
        lines.append(f"| FX Rtn {f['fxrtn']:02d} | {f['name'] or '(unnamed)'} | {f['on']} | {f['fader']} | {f['pan']} | {f['to_lr']} | {sends} |")

    lines.extend(["", "## MixBuses (1-16)", "", "| Bus | Name | On | Fader | Pan | LR | M/C | Insert | DCAs | Matrix Sends |", "|---|---|---|---|---|---|---|---|---|---|"])
    for b in summary["buses"]:
        ms = ", ".join(b["mtx_sends"]) if b["mtx_sends"] else "-"
        dcas = ", ".join(b["dcas"]) if b["dcas"] else "-"
        lines.append(f"| Bus {b['bus']:02d} | {b['name'] or '(unnamed)'} | {b['on']} | {b['fader']} | {b['pan']} | {b['to_lr']} | {b['to_mc']} | {b['insert']} | {dcas} | {ms} |")

    lines.extend([
        "",
        "## Main, Matrices, FX, and Talkback",
        "",
        f"- **Main LR (`{summary['main_lr']['name']}`):** `{nodes['/main/st/mix']}` | Matrix sends: {', '.join(summary['main_lr']['mtx_sends']) or 'none'}",
        f"- **Main M/C:** `{nodes['/main/m/mix']}` | Matrix sends: {', '.join(summary['main_mc']['mtx_sends']) or 'none'}",
    ])
    for m in range(1, 7):
        lines.append(f"- **Matrix {m:02d}:** `{nodes[f'/mtx/{m:02d}/config']}` | `{nodes[f'/mtx/{m:02d}/mix']}`")
    for fx in range(1, 9):
        src = nodes.get(f"/fx/{fx}/source", "(insert/rack)")
        lines.append(f"- **FX {fx}:** `{nodes[f'/fx/{fx}']}` | source `{src}`")
    tb = summary["talkback"]
    lines.extend([
        f"- **Talkback:** `{tb['config']}`",
        f"  - Talk A ({tb['A']['level']}, dim {tb['A']['dim']}, latch {tb['A']['latch']}): {', '.join(tb['A']['dest'])}",
        f"  - Talk B ({tb['B']['level']}, dim {tb['B']['dim']}, latch {tb['B']['latch']}): {', '.join(tb['B']['dest'])}",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    scene_nodes = build_scene_nodes()
    desk_nodes = build_desk_nodes()
    routing_nodes = build_routing_nodes()

    all_paths: list[str] = []
    seen: set[str] = set()
    for p in (*scene_nodes, *desk_nodes):
        if p not in seen:
            seen.add(p)
            all_paths.append(p)

    client = X32Client(HOST, PORT)

    xinfo = client.ask_raw("/xinfo")
    info = client.ask_raw("/info")
    status = client.ask_raw("/status")
    xinfo_parts = [s for s in (xinfo or b"").split(b"\x00") if s]
    xinfo_str = " ".join(p.decode("utf-8", "replace") for p in xinfo_parts)

    nodes: dict[str, str] = {}
    missing: list[str] = []
    t0 = time.time()
    for idx, path in enumerate(all_paths, 1):
        val = client.query_node(path)
        if val is None:
            missing.append(path)
        else:
            # /-stat returns a trailing second line "/-stat 0" in firmware; keep first clean line for node dict
            nodes[path] = val.splitlines()[0].strip() if path == "/-stat" else val
        if idx % 250 == 0:
            print(f"{idx}/{len(all_paths)} elapsed {time.time() - t0:.1f}s", file=sys.stderr)

    # Read show/scene metadata (read-only)
    show_line = client.query_node("-show/showfile/show")
    prepos_line = client.query_node("-show/prepos/current")
    current_scene_idx = int(split_tokens(prepos_line)[1]) if prepos_line else None
    scenes = []
    for idx in range(100):
        s_line = client.query_node(f"-show/showfile/scene/{idx:03d}")
        if s_line and '"" "" %000000000 0' not in s_line:
            scenes.append({"index": idx, "raw": s_line})

    current_scene_name = None
    if current_scene_idx is not None:
        cur = client.query_node(f"-show/showfile/scene/{current_scene_idx:03d}")
        if cur:
            current_scene_name = split_tokens(cur)[1]

    show_toks = split_tokens(show_line) if show_line else []
    show_info = {
        "show_raw": show_line,
        "show_name": show_toks[1] if len(show_toks) > 1 else None,
        "current_scene_index": current_scene_idx,
        "current_scene_name": current_scene_name,
        "scenes": scenes,
    }

    xcard_toks = split_tokens(nodes.get("/-stat/xcardtype", ""))
    xcard_type = int(xcard_toks[1]) if len(xcard_toks) > 1 else None
    captured_at = datetime.now(timezone.utc)
    meta = {
        "captured_at_utc": captured_at.isoformat(),
        "host": HOST,
        "port": PORT,
        "protocol": "OSC over UDP /node queries (read-only)",
        "model": "Behringer X32",
        "xinfo_name": xinfo_parts[3].decode("utf-8", "replace") if len(xinfo_parts) > 3 else "X32",
        "firmware": xinfo_parts[5].decode("utf-8", "replace") if len(xinfo_parts) > 5 else "4.13",
        "xcard_type": xcard_type,
        "xcard_name": XCARD_TYPES.get(xcard_type, f"Unknown({xcard_type})") if xcard_type is not None else "Unknown",
        "xcardsync": split_tokens(nodes.get("/-stat/xcardsync", ""))[1] if "/-stat/xcardsync" in nodes else None,
        "/xinfo": xinfo_str,
        "/info": (info or b"").replace(b"\x00", b" ").decode("utf-8", "replace").strip(),
        "/status": (status or b"").replace(b"\x00", b" ").decode("utf-8", "replace").strip(),
        "duration_s": round(time.time() - t0, 2),
        "requested": len(all_paths),
        "received": len(nodes),
        "missing": missing,
    }

    def collect_lines(paths: list[str]) -> list[str]:
        out_lines: list[str] = []
        for p in paths:
            if p in nodes:
                for ln in nodes[p].splitlines():
                    ln = ln.strip()
                    if ln.startswith("/"):
                        out_lines.append(ln)
        return out_lines

    scene_lines = collect_lines(scene_nodes)
    desk_lines = collect_lines(all_paths)
    routing_lines = collect_lines(routing_nodes)

    scene_label = f"{current_scene_idx:03d}:{current_scene_name}" if current_scene_idx is not None else "unknown"
    scene_note = f"Show={show_info['show_name']} Scene={scene_label} {meta['captured_at_utc']}"
    out_dir = snapshot_dir(captured_at)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "x32_current_settings.scn").write_text(
        f'#4.0# "{current_scene_name or "LiveSnapshot"}" "{scene_note}" %000000000 1\n' + "\n".join(scene_lines) + "\n"
    )
    (out_dir / "x32_desk_backup.dsk").write_text(
        f'#4.0# 0 "x32_desk_backup.dsk" 0 %000000000 1\n' + "\n".join(desk_lines) + "\n"
    )
    (out_dir / "x32_routing.rou").write_text(
        f'#4.0# 0 "x32_routing.rou" 0 %0000000000000000 1\n' + "\n".join(routing_lines) + "\n"
    )

    summary = decode_summary(nodes, show_info)
    (out_dir / "x32_full_dump.json").write_text(
        json.dumps({"meta": meta, "summary": summary, "nodes": nodes}, indent=2, ensure_ascii=False) + "\n"
    )
    (out_dir / "x32_routing_report.md").write_text(render_report(meta, summary, nodes))

    print(
        f"snapshot={out_dir.relative_to(OUT_DIR)} "
        f"requested={len(all_paths)} received={len(nodes)} missing={len(missing)} "
        f"scn_lines={len(scene_lines)} dsk_lines={len(desk_lines)} rou_lines={len(routing_lines)} "
        f"elapsed={meta['duration_s']}s"
    )
    if missing:
        print("missing:", ", ".join(missing))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
