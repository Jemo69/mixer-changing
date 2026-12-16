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
| `x32_snapshot/x32_snapshot.py` | Full read-only snapshot: scene, backup, routing preset, JSON dump, routing report |
| `x32_snapshot/x32_current_settings.scn` | Scene save of the original state |
| `x32_snapshot/x32_desk_backup.dsk` | Full desk backup of the original state |
| `x32_snapshot/x32_routing.rou` | Routing preset of the original state |
| `x32_snapshot/x32_full_dump.json` | Raw dump of all 2178 OSC nodes |
| `x32_snapshot/x32_routing_report.md` | Human-readable routing report |
| `x32_snapshot/x32_changes_log.md` | Changes made to the live console |
| `x32_snapshot/x32_card_routing_log.md` | Detailed log for the card routing change |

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

`X32_HOST` and `X32_PORT` override the default `10.1.10.81:10023`.

## Agent instructions

Read `AGENTS.md` before changing the mixer. Read nodes with `x32_osc.py get`,
write one parameter at its parameter address, verify the value by reading it
back, and log the change in `x32_snapshot/x32_changes_log.md`.

## Protocol reference

[Unofficial X32/M32 OSC Remote Protocol](https://drive.google.com/file/d/1Yt_S1mpPt3CAzeq3Dnpe_IqctQ-1GlTz/view)
by Patrick-Gilles Maillot.
