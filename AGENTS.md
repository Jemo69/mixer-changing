# AGENTS.md

This repo gives an agent read and write access to the live Behringer X32
mixer on the local network. The mixer may be in use for a service or
rehearsal, so change it only when the user asks for that change.

## Mixer

- Address: `10.1.10.81`, OSC over UDP `10023`
- Console: Behringer X32 `X32-07-82-E9`, firmware `4.13`
- Card: X-USB, synced, 48K
- State when this repo was captured: show `MyShow`, scene `008` (`jeremy`)
- Changes applied by this repo: `/config/routing/CARD` is
  `AN1-8 AN9-16 AN17-24 AN25-32`, and channel 26 is named `jemo`
- Original baseline snapshot: `x32_snapshot/snapshots/2026-12-16/`

## Safety

- Reads are always safe. Use `x32_osc.py get <node>` or `x32_snapshot.py`.
- Change the mixer only when the user asks for that change.
- Make one small change at a time at the narrowest parameter address.
- Read the value first, apply the write, then read it back to confirm.
- Record every change in `x32_snapshot/x32_changes_log.md` with before and
  after values.
- Do not run `x32_snapshot.py` unless the user asks for a fresh snapshot.
  Each run writes a new dated folder under `x32_snapshot/snapshots/` in UTC
  and never overwrites an earlier snapshot.
- Do not load a scene, show, or backup file over the live console unless the
  user asks for a restore. Loading a `.scn` overwrites live state.

## Protocol rules

These rules come from live testing and from Patrick-Gilles Maillot's
Unofficial X32/M32 OSC Remote Protocol.

- Read a node with `/node` and the path, for example
  `x32_osc.py get config/routing/CARD`. The reply starts with the path and
  holds the full node line.
- Write one parameter at its parameter address, for example
  `/ch/26/config/name` `,s` `"jemo"` or `/config/routing/CARD/1-8` `,i` `0`.
- Never write strings to a node address. `/ch/26/config` with `,sisi ...` is
  ignored on X32 and M32. Use the parameter address `/ch/26/config/name`.
- Enums take an int or the enum string. Routing banks use one sub-address per
  slot: `/config/routing/CARD/1-8`, `9-16`, `17-24`, `25-32`.
- Card and AES50 output bank enum values: `AN1-8=0`, `AN9-16=1`, `AN17-24=2`,
  `AN25-32=3`, `CARD1-8=16` through `CARD25-32=19`, `OUT1-8=20`, `OUT9-16=21`,
  `P161-8=22`, `P169-16=23`, `UOUT1-8=26`, `UOUT9-16=27`, `UOUT17-24=28`,
  `UOUT25-32=29`, `UIN1-8=32` through `UIN25-32=35`.
- Input bank enum values for `/config/routing/IN/<slot>` and
  `/config/routing/PLAY/<slot>` are `AN1-8=0` through `AN25-32=3`, the A and B
  AES50 banks from 4 to 15, `CARD1-8=16` through `CARD25-32=19`, then
  `UIN1-8=20` through `UIN25-32=23`.
- `/xremote` makes the console push parameter changes to the client for 10
  seconds. Renew it to keep listening. Simple reads and sets do not need it.
- The console silently ignores malformed set messages. Always confirm a
  write by reading the value back.

## Tools

- `uv run x32_snapshot/x32_osc.py get <node>` reads one node.
- `uv run x32_snapshot/x32_osc.py set <address> <s|i|f> <value>` writes one
  parameter and prints the re-read node line.
- `uv run x32_snapshot/x32_set_card_routing.py [--dry-run]` sets the X-USB
  card output bank to all 32 local inputs by default.
- `uv run x32_snapshot/x32_snapshot.py` takes a full read-only snapshot and
  writes the files to `x32_snapshot/snapshots/<YYYY-MM-DD>/` in UTC, with a
  `_HHMMSS` suffix when that date folder already exists.
- `x32_snapshot/snapshots/2026-12-16/x32_full_dump.json` lists all 2178 node
  paths from the original snapshot for finding the node to read.
