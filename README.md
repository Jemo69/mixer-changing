<img src="assets/icon.svg" width="64" height="64" alt="">

# mixer-changing

Snapshot and control scripts for the Behringer X32 at `10.1.10.81` on the
local network. The scripts use OSC over UDP port `10023` and only the Python
standard library.

## Mixer

- Console: Behringer X32 `X32-07-82-E9`, firmware `4.13`
- Address: `10.1.10.81`, UDP port `10023`
- Card: X-USB, synced, 48K
- Show: `MyShow`, scene `008` (`jeremy`)

## Files

| File | Purpose |
|---|---|
| `x32_snapshot/x32_osc.py` | Read any node, write any single parameter |
| `x32_snapshot/x32_set_card_routing.py` | Set the X-USB card output bank |
| `x32_snapshot/x32_snapshot.py` | Full read-only snapshot, writes a dated folder under `x32_snapshot/snapshots/` |
| `x32_snapshot/snapshots/2026-12-16/` | Original baseline: scene, desk backup, routing preset, JSON dump, routing report |
| `x32_snapshot/x32_changes_log.md` | Changes made to the live console |
| `x32_snapshot/x32_card_routing_log.md` | Detailed log for the card routing change |

## Snapshots

`x32_snapshot.py` writes each run into `x32_snapshot/snapshots/<YYYY-MM-DD>/`
in UTC. If that date folder already exists, the run uses
`<YYYY-MM-DD>_<HHMMSS>` so earlier snapshots are kept. Every folder holds the
same five files: `x32_current_settings.scn`, `x32_desk_backup.dsk`,
`x32_routing.rou`, `x32_full_dump.json`, and `x32_routing_report.md`.

The `2026-12-16` folder is the original baseline capture, taken before the
card routing and channel 26 name changes.

## Usage

Read a node:

```sh
uv run x32_snapshot/x32_osc.py get config/routing/CARD
```

Set one parameter and print the re-read value:

```sh
uv run x32_snapshot/x32_osc.py set /ch/26/config/name s jemo
uv run x32_snapshot/x32_osc.py set /config/routing/CARD/1-8 i 0
```

Set the card output bank to all 32 local inputs, or preview the change:

```sh
uv run x32_snapshot/x32_set_card_routing.py
uv run x32_snapshot/x32_set_card_routing.py --dry-run
```

Take a fresh full snapshot into a dated folder:

```sh
uv run x32_snapshot/x32_snapshot.py
```

`X32_HOST` and `X32_PORT` override the default `10.1.10.81:10023`.

## Agent instructions

Read `AGENTS.md` before changing the mixer. Read nodes with `x32_osc.py get`,
write one parameter at its parameter address, verify the value by reading it
back, and log the change in `x32_snapshot/x32_changes_log.md`.

## Protocol reference

[Unofficial X32/M32 OSC Remote Protocol](https://drive.google.com/file/d/1Yt_S1mpPt3CAzeq3Dnpe_IqctQ-1GlTz/view)
by Patrick-Gilles Maillot.
