# X32 Card Out (USB) routing change log

Target: Behringer X32 `X32-07-82-E9` at 10.1.10.81:10023 (FW 4.13), X-USB card.

## 2026-12-16 17:30 UTC

- **Before:** `UOUT1-8 AN9-16 AN17-24 AN25-32`
  (USB 1-8 carried User Out: Aux Out 01, Out 02, Local In 03-08 — inputs 1-8 never reached USB)
- **After:** `AN1-8 AN9-16 AN17-24 AN25-32`
  (USB 1-32 = local analog inputs 1-32 straight through)
- **Method:** `/config/routing/CARD/<slot>` `,i` enum sets over OSC UDP 10023
  (enum: AN1-8=0, AN9-16=1, AN17-24=2, AN25-32=3)
- **Result:** verified by re-read of all 4 slots + full bank line

Notes:
- First attempt used the wrong form (`/config/routing/CARD` with 4 string args,
  copied from how the reader reports the line) — the console silently ignored it.
  The console's set protocol takes one sub-address per slot with an int enum.
- Only the USB send path changed. Console sound, buses, monitors, AES50 and
  XLR outs untouched. USB return still lands on channels 31/32 (Card In 01/02,
  both currently OFF).

## 2026-12-16 22:49:22 UTC — re-run / re-verify

- **Before:** `AN1-8 AN9-16 AN17-24 AN25-32`
- **After:** `AN1-8 AN9-16 AN17-24 AN25-32` (idempotent re-apply)
- **Method:** `/config/routing/CARD/<slot>` `,i` enum sets (UDP 10023)
- **Result:** verified by re-read of all 4 slots + full bank line.
  Full routing-node diff vs original snapshot: only `/config/routing/CARD`
  changed (slot 1-8 `UOUT1-8` -> `AN1-8`); IN, OUT, PLAY, AES50A, AES50B,
  routswitch and all userrout nodes byte-identical.
