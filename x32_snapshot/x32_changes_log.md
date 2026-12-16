# X32 change log

Console: Behringer X32 `X32-07-82-E9` at 10.1.10.81:10023 (FW 4.13).

## 2026-12-16 — USB Card Out routing

- `/config/routing/CARD` (4 slots, set via `/config/routing/CARD/<slot>` `,i` enum):
  - before: `UOUT1-8 AN9-16 AN17-24 AN25-32`
  - after:  `AN1-8 AN9-16 AN17-24 AN25-32`
- Result: USB 1-32 now carries local inputs 1-32 straight through.
- Verified by re-read of all 4 slots and full routing-node diff vs original snapshot
  (only `/config/routing/CARD` changed).

## 2026-12-16 — Channel 26 name

- `/ch/26/config`:
  - before: `"" 1 YE 26`
  - after:  `"jemo" 1 YE 26`
- Set via parameter address `/ch/26/config/name` `,s` `"jemo"`.
  (Node-address `,sisi` form is ignored by X32/M32 — see Maillot OSC doc footnote 7.)
- Verified: all other `/ch/26/*` nodes byte-identical to original snapshot.
