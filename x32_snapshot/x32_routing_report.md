# Behringer X32 Routing and Current State

- **Console:** `X32-07-82-E9` (10.1.10.81:10023, firmware `4.13`, captured `2026-12-16T21:57:43.884693+00:00`)
- **Active Show / Scene:** Show `MyShow`, Scene `008` (`jeremy`)
- **Expansion Card:** `X-USB` (`/-stat/xcardtype 2`, sync `ON`, card prefs `/-prefs/card FW 32/32 32/32 IN WC 64 1-32 1-32 BOTH 32Ch USB AUTO SD1`)
- **Clock / Network:** `/-prefs "ablesque" 85 50 100 50 ON 48K INT ON ON ON ON OFF OFF OFF %0000 OFF SCENES 24h OFF OFF NORM "X32-07-82-E9" USB 0 "4.13"` | IP `/-prefs/ip/addr 10 1 10 81` (DHCP `/-prefs/ip/dhcp ON`)
- **AES50 Status:** `/-stat/aes50 "          " "          " 31`

## Routing Overview

- **Routing Switch:** `REC` (active input patch uses `/config/routing/IN`)
- **Home Inputs (`IN`):** `AN1-8 AN9-16 AN17-24 UIN25-32 AUX1-4`
- **Play Inputs (`PLAY`):** `CARD1-8 CARD9-16 CARD17-24 CARD25-32 AUX1-4`
- **AES50-A Out:** `OUT1-8 OUT9-16 OUT1-8 OUT9-16 P161-8 P169-16`
- **AES50-B Out:** `OUT1-8 OUT9-16 OUT1-8 OUT9-16 P161-8 P169-16`
- **Card Out (`X-USB`):** `UOUT1-8 AN9-16 AN17-24 AN25-32`
- **XLR Out (`OUT`):** `OUT1-4 OUT5-8 OUT9-12 OUT13-16`
- **Linked Pairs:** Ch `Ch07-08, Ch09-10, Ch31-32` | Aux `Aux7-8` | FX `FX1-2, FX3-4, FX5-6, FX7-8` | Bus `Bus01-02` | Mtx `none`
- **Engaged Mute Groups:** `[6]`

### User Routing (Patched Slots)

**User In (feeds `UIN25-32` -> Console Ch 25-32):**
- User In 25 -> `Local In 25` (code `25`)
- User In 26 -> `Local In 26` (code `26`)
- User In 27 -> `Local In 27` (code `27`)
- User In 28 -> `Local In 28` (code `28`)
- User In 29 -> `Local In 29` (code `29`)
- User In 30 -> `Local In 30` (code `30`)
- User In 31 -> `Card In 01` (code `129`)
- User In 32 -> `Card In 02` (code `130`)

**User Out (feeds `UOUT1-8` -> X-USB Card Out 1-8):**
- User Out 01 -> `Aux Out 01` (code `201`)
- User Out 02 -> `Out 02` (code `170`)
- User Out 03 -> `Local In 03` (code `3`)
- User Out 04 -> `Local In 04` (code `4`)
- User Out 05 -> `Local In 05` (code `5`)
- User Out 06 -> `Local In 06` (code `6`)
- User Out 07 -> `Local In 07` (code `7`)
- User Out 08 -> `Local In 08` (code `8`)

## Physical and Digital Output Taps

### Main Outputs (`OUT 1-16` -> Rear XLR 1-16 and AES50 `OUT1-16`)

| Out | Source | Tap | Polarity Invert | Delay |
|---|---|---|---|---|
| Out 01 | MixBus 01 "LIVESTREAM L" | POST | OFF | OFF 0.6 ms |
| Out 02 | MixBus 02 "LIVESTREAM R" | POST | OFF | OFF 0.3 ms |
| Out 03 | MixBus 03 "FOH SUB" | POST | OFF | OFF 0.3 ms |
| Out 04 | MixBus 04 "SIDE FILL" | POST | OFF | OFF 0.3 ms |
| Out 05 | MixBus 05 "FLR MONITOR" | POST | OFF | OFF 0.3 ms |
| Out 06 | MixBus 06 "Keys Monitor" | POST | OFF | OFF 0.3 ms |
| Out 07 | MixBus 07 "Drum Monitor" | POST | OFF | OFF 0.3 ms |
| Out 08 | MixBus 08 "TDrum Monito" | POST | OFF | OFF 0.3 ms |
| Out 09 | MixBus 09 "Guitar Mon." | POST | OFF | OFF 0.3 ms |
| Out 10 | MixBus 10 "IEM I R" | POST | OFF | OFF 0.3 ms |
| Out 11 | MixBus 11 "IEM I L" | POST | OFF | OFF 0.3 ms |
| Out 12 | MixBus 12 "IEM II R" | POST | OFF | OFF 0.3 ms |
| Out 13 | MixBus 13 "Fx 1" | POST | OFF | OFF 0.3 ms |
| Out 14 | MixBus 14 "Fx 2" | POST | OFF | OFF 0.3 ms |
| Out 15 | Main L | POST | OFF | OFF 0.3 ms |
| Out 16 | Main R | POST | OFF | OFF 0.3 ms |

### Aux Outs (`AUX 1-6`)

| Aux Out | Source | Tap | Polarity Invert |
|---|---|---|---|
| Aux Out 01 | MixBus 10 "IEM I R" | POST | ON |
| Aux Out 02 | DirectOut Ch 29 | POST | OFF |
| Aux Out 03 | DirectOut Ch 29 | POST | OFF |
| Aux Out 04 | MixBus 12 "IEM II R" | POST | OFF |
| Aux Out 05 | DirectOut Ch 29 | POST | OFF |
| Aux Out 06 | OFF | POST | OFF |

### AES/EBU, USB Recorder, and Ultranet P16

- AES/EBU 01: `Main L` (POST, invert OFF)
- AES/EBU 02: `Main R` (POST, invert OFF)
- USB 2-Track Rec 01: `Main L` (<-EQ)
- USB 2-Track Rec 02: `Main R` (<-EQ)
- Ultranet P16 1-16: P16-01: DirectOut Ch 01 "KICK OUT" (<-EQ), P16-02: DirectOut Ch 02 "SNARE" (<-EQ), P16-03: DirectOut Ch 03 "HIGH TOM" (<-EQ), P16-04: DirectOut Ch 04 "LOW TOM" (<-EQ), P16-05: DirectOut Ch 05 "FLR TOM" (<-EQ), P16-06: DirectOut Ch 06 "BASS GUIT" (<-EQ), P16-07: DirectOut Ch 07 "OVH 1" (<-EQ), P16-08: DirectOut Ch 08 "OVH 2" (<-EQ), P16-09: DirectOut Ch 09 "MOD-X 8" (<-EQ), P16-10: DirectOut Ch 10 "MOD-X 8" (<-EQ), P16-11: DirectOut Ch 11 "CONGA" (<-EQ), P16-12: DirectOut Ch 12 "TALKING DRUM" (<-EQ), P16-13: DirectOut Ch 13 "PAST MIC" (<-EQ), P16-14: DirectOut Ch 14 "LEAD MIC" (<-EQ), P16-15: DirectOut Ch 15 "LEAD GUIT" (<-EQ), P16-16: DirectOut Ch 16 "LOOP" (<-EQ)

## Channels (1-32)

| Ch | Name | Input Patch | Headamp / Trim | On | Fader | Pan | LR | Active Bus Sends | DCAs |
|---|---|---|---|---|---|---|---|---|---|
| 01 | KICK OUT | AN1-8 ch 01 | /headamp/000 +22.0 OFF | ON | -9.7 | +0 | ON | Bus01(LIVESTREAM L): -9.8 POST; Bus02(LIVESTREAM R): -9.8 POST; Bus03(FOH SUB): -4.5 POST; Bus04(SIDE FILL): -15.0 POST; Bus05(FLR MONITOR): -21.5 PRE; Bus07(Drum Monitor): -5.5 PRE; Bus08(TDrum Monito): -19.0 PRE; Bus09(Guitar Mon.): -26.5 PRE; Bus10(IEM I R): -69.0 PRE; Bus13(Fx 1): -53.0 POST | DCA1 (DRUM MIX) |
| 02 | SNARE | AN1-8 ch 02 | /headamp/001 +18.0 OFF | ON | -9.1 | +0 | ON | Bus01(LIVESTREAM L): -9.5 POST; Bus02(LIVESTREAM R): -9.5 POST; Bus04(SIDE FILL): -9.5 POST; Bus05(FLR MONITOR): -19.0 PRE; Bus07(Drum Monitor): -4.3 PRE; Bus08(TDrum Monito): -18.5 PRE; Bus09(Guitar Mon.): -28.0 PRE; Bus13(Fx 1): -5.8 POST; Bus14(Fx 2): -9.8 POST; Bus15(Fx 3): -21.5 POST; Bus16(Fx 4): -11.5 POST | DCA1 (DRUM MIX) |
| 03 | HIGH TOM | AN1-8 ch 03 | /headamp/002 +17.5 OFF | ON | -9.0 | -40 | ON | Bus01(LIVESTREAM L): -13.0 POST; Bus02(LIVESTREAM R): -13.0 POST; Bus04(SIDE FILL): -21.0 POST; Bus05(FLR MONITOR): -21.0 PRE; Bus07(Drum Monitor): -5.3 PRE; Bus08(TDrum Monito): -19.0 PRE; Bus09(Guitar Mon.): -32.0 PRE; Bus13(Fx 1): +2.8 POST; Bus14(Fx 2): -9.0 POST | DCA1 (DRUM MIX) |
| 04 | LOW TOM | AN1-8 ch 04 | /headamp/003 +17.5 OFF | ON | -9.8 | -26 | ON | Bus01(LIVESTREAM L): -15.0 POST; Bus02(LIVESTREAM R): -15.0 POST; Bus04(SIDE FILL): -18.0 POST; Bus05(FLR MONITOR): -20.0 PRE; Bus07(Drum Monitor): -5.8 PRE; Bus08(TDrum Monito): -19.0 PRE; Bus09(Guitar Mon.): -36.0 PRE; Bus13(Fx 1): +2.8 POST; Bus14(Fx 2): -11.0 POST | - |
| 05 | FLR TOM | AN1-8 ch 05 | /headamp/004 +20.0 OFF | ON | -9.9 | -26 | ON | Bus01(LIVESTREAM L): -15.5 POST; Bus02(LIVESTREAM R): -15.5 POST; Bus03(FOH SUB): -18.5 POST; Bus04(SIDE FILL): -20.0 POST; Bus05(FLR MONITOR): -21.0 PRE; Bus07(Drum Monitor): -7.5 PRE; Bus08(TDrum Monito): -17.5 PRE; Bus09(Guitar Mon.): -39.0 PRE; Bus13(Fx 1): -23.0 POST; Bus14(Fx 2): -40.0 POST | DCA1 (DRUM MIX) |
| 06 | BASS GUIT | AN1-8 ch 06 | /headamp/005 +11.5 OFF | ON | -10.6 | +0 | ON | Bus01(LIVESTREAM L): -23.0 POST; Bus02(LIVESTREAM R): -23.0 POST; Bus03(FOH SUB): -2.8 POST; Bus06(Keys Monitor): -10.0 PRE; Bus07(Drum Monitor): 0.0 PRE; Bus08(TDrum Monito): -13.0 PRE; Bus09(Guitar Mon.): -2.0 PRE; Bus10(IEM I R): -84.0 PRE; Bus13(Fx 1): -26.0 POST; Bus14(Fx 2): -26.5 POST | DCA1 (DRUM MIX) |
| 07 | OVH 1 | AN1-8 ch 07 | /headamp/006 +10.0 ON | ON | -10.3 | -16 | ON | Bus01(LIVESTREAM L): -18.5 POST; Bus02(LIVESTREAM R): -18.5 POST; Bus06(Keys Monitor): -29.0 PRE; Bus07(Drum Monitor): -13.0 PRE | DCA1 (DRUM MIX) |
| 08 | OVH 2 | AN1-8 ch 08 | /headamp/007 +10.0 ON | ON | -10.3 | +26 | ON | Bus01(LIVESTREAM L): -18.5 POST; Bus02(LIVESTREAM R): -18.5 POST; Bus06(Keys Monitor): -29.0 PRE; Bus07(Drum Monitor): -13.0 PRE | DCA1 (DRUM MIX) |
| 09 | MOD-X 8 | AN9-16 ch 09 | /headamp/008 +16.0 OFF | ON | -2.4 | -100 | ON | Bus01(LIVESTREAM L): -8.0 POST; Bus02(LIVESTREAM R): -8.0 POST; Bus03(FOH SUB): -28.5 POST; Bus04(SIDE FILL): -9.8 POST; Bus05(FLR MONITOR): -9.8 PRE; Bus06(Keys Monitor): +6.0 PRE; Bus07(Drum Monitor): -5.8 PRE; Bus08(TDrum Monito): -12.5 PRE; Bus09(Guitar Mon.): -10.5 PRE; Bus10(IEM I R): -1.0 PRE; Bus11(IEM I L): -0.3 PRE; Bus12(IEM II R): -0.5 PRE | DCA2 (Piano) |
| 10 | MOD-X 8 | AN9-16 ch 10 | /headamp/009 +16.0 OFF | ON | -2.4 | +100 | ON | Bus01(LIVESTREAM L): -8.0 POST; Bus02(LIVESTREAM R): -8.0 POST; Bus03(FOH SUB): -28.5 POST; Bus04(SIDE FILL): -9.8 POST; Bus05(FLR MONITOR): -9.8 PRE; Bus06(Keys Monitor): +6.0 PRE; Bus07(Drum Monitor): -5.8 PRE; Bus08(TDrum Monito): -12.5 PRE; Bus09(Guitar Mon.): -10.5 PRE; Bus10(IEM I R): -1.0 PRE; Bus11(IEM I L): -0.3 PRE; Bus12(IEM II R): -0.5 PRE | DCA2 (Piano) |
| 11 | CONGA | AN9-16 ch 11 | /headamp/010 +28.0 OFF | OFF | -3.7 | +6 | ON | Bus01(LIVESTREAM L): -6.5 POST; Bus02(LIVESTREAM R): -6.5 POST; Bus05(FLR MONITOR): -27.5 PRE; Bus06(Keys Monitor): -16.0 PRE; Bus07(Drum Monitor): -18.5 PRE; Bus08(TDrum Monito): -1.8 PRE; Bus13(Fx 1): -9.0 POST; Bus14(Fx 2): -34.0 POST | DCA8 (PERC) |
| 12 | TALKING DRUM | AN9-16 ch 12 | /headamp/011 +22.0 OFF | OFF | -4.3 | +0 | ON | Bus01(LIVESTREAM L): -9.3 POST; Bus02(LIVESTREAM R): -9.3 POST; Bus05(FLR MONITOR): -17.0 PRE; Bus06(Keys Monitor): -15.5 PRE; Bus07(Drum Monitor): +0.8 PRE; Bus08(TDrum Monito): +4.5 PRE; Bus13(Fx 1): -14.0 POST; Bus14(Fx 2): -29.0 POST | DCA8 (PERC) |
| 13 | PAST MIC | AN9-16 ch 13 | /headamp/012 +5.5 OFF | OFF | -4.5 | +0 | ON | Bus01(LIVESTREAM L): -4.3 POST; Bus02(LIVESTREAM R): -4.3 POST; Bus04(SIDE FILL): -5.0 POST; Bus05(FLR MONITOR): -5.3 PRE; Bus06(Keys Monitor): -5.5 PRE; Bus07(Drum Monitor): -0.3 PRE; Bus08(TDrum Monito): -5.8 PRE; Bus09(Guitar Mon.): -12.5 PRE; Bus10(IEM I R): +0.3 PRE; Bus11(IEM I L): +0.8 PRE; Bus12(IEM II R): +0.8 PRE; Bus13(Fx 1): -9.3 POST; Bus14(Fx 2): -9.8 POST | - |
| 14 | LEAD MIC | AN9-16 ch 14 | /headamp/013 +20.0 OFF | ON | -0.8 | +0 | ON | Bus01(LIVESTREAM L): -4.5 POST; Bus02(LIVESTREAM R): -4.5 POST; Bus04(SIDE FILL): -2.3 POST; Bus05(FLR MONITOR): -4.8 PRE; Bus06(Keys Monitor): +0.5 PRE; Bus07(Drum Monitor): -0.8 PRE; Bus08(TDrum Monito): -5.5 PRE; Bus09(Guitar Mon.): -1.5 PRE; Bus10(IEM I R): +0.3 PRE; Bus11(IEM I L): +0.8 PRE; Bus12(IEM II R): +0.8 PRE; Bus13(Fx 1): -6.5 POST; Bus14(Fx 2): -1.8 POST; Bus15(Fx 3): -7.8 POST; Bus16(Fx 4): -14.5 POST | - |
| 15 | LEAD GUIT | AN9-16 ch 15 | /headamp/014 +13.5 ON | OFF | -8.3 | -30 | ON | Bus01(LIVESTREAM L): -8.5 POST; Bus02(LIVESTREAM R): -8.5 POST; Bus06(Keys Monitor): -38.0 PRE; Bus07(Drum Monitor): -15.5 PRE; Bus08(TDrum Monito): -18.5 PRE; Bus10(IEM I R): -84.0 PRE; Bus13(Fx 1): -5.5 POST; Bus14(Fx 2): -6.3 POST | - |
| 16 | LOOP | AN9-16 ch 16 | /headamp/015 +22.0 OFF | ON | -3.8 | -20 | ON | Bus01(LIVESTREAM L): -14.0 POST; Bus02(LIVESTREAM R): -14.0 POST; Bus05(FLR MONITOR): +1.5 PRE; Bus06(Keys Monitor): +2.8 PRE; Bus07(Drum Monitor): +7.3 PRE; Bus08(TDrum Monito): -3.5 PRE; Bus09(Guitar Mon.): +3.3 PRE; Bus10(IEM I R): +0.3 PRE; Bus11(IEM I L): -1.0 PRE; Bus12(IEM II R): -1.5 PRE | - |
| 17 | BGV 1 | AN17-24 ch 17 | /headamp/016 +16.0 OFF | ON | -5.6 | -26 | ON | Bus01(LIVESTREAM L): -10.0 POST; Bus02(LIVESTREAM R): -10.0 POST; Bus04(SIDE FILL): -8.0 POST; Bus05(FLR MONITOR): -4.8 PRE; Bus10(IEM I R): -10.5 PRE; Bus11(IEM I L): -9.5 PRE; Bus12(IEM II R): -9.3 PRE; Bus13(Fx 1): -8.0 POST; Bus14(Fx 2): -6.3 POST; Bus15(Fx 3): -6.5 POST; Bus16(Fx 4): -0.5 POST | - |
| 18 | BGV 2 | AN17-24 ch 18 | /headamp/017 +16.0 OFF | ON | -1.4 | +26 | ON | Bus01(LIVESTREAM L): -10.0 POST; Bus02(LIVESTREAM R): -10.0 POST; Bus04(SIDE FILL): -4.0 POST; Bus05(FLR MONITOR): -5.0 PRE; Bus10(IEM I R): -14.0 PRE; Bus11(IEM I L): -13.0 PRE; Bus12(IEM II R): -14.5 PRE | - |
| 19 | BGV 3 | AN17-24 ch 19 | /headamp/018 +16.0 OFF | ON | -1.1 | +26 | ON | Bus01(LIVESTREAM L): -9.3 POST; Bus02(LIVESTREAM R): -9.3 POST; Bus04(SIDE FILL): -7.5 POST; Bus05(FLR MONITOR): -5.5 PRE; Bus07(Drum Monitor): -78.0 PRE; Bus10(IEM I R): -22.5 PRE; Bus11(IEM I L): -20.0 PRE; Bus12(IEM II R): -17.0 PRE; Bus13(Fx 1): -6.3 POST; Bus14(Fx 2): -6.3 POST; Bus15(Fx 3): -5.5 POST; Bus16(Fx 4): -2.0 POST | - |
| 20 | BGV 4 | AN17-24 ch 20 | /headamp/019 +15.0 OFF | ON | -5.5 | -26 | ON | Bus01(LIVESTREAM L): -9.5 POST; Bus02(LIVESTREAM R): -9.5 POST; Bus04(SIDE FILL): -8.0 POST; Bus05(FLR MONITOR): -5.3 PRE; Bus06(Keys Monitor): -81.0 PRE; Bus10(IEM I R): -18.5 PRE; Bus11(IEM I L): -19.5 PRE; Bus12(IEM II R): -20.0 PRE; Bus13(Fx 1): -7.5 POST; Bus14(Fx 2): -6.5 POST; Bus15(Fx 3): -7.0 POST; Bus16(Fx 4): -2.0 POST | - |
| 21 | BGV 5 | AN17-24 ch 21 | /headamp/020 +13.0 OFF | OFF | -5.6 | +26 | ON | Bus01(LIVESTREAM L): -10.5 POST; Bus02(LIVESTREAM R): -10.5 POST; Bus04(SIDE FILL): -8.0 POST; Bus05(FLR MONITOR): -5.8 PRE; Bus10(IEM I R): -24.0 PRE; Bus11(IEM I L): -23.5 PRE; Bus12(IEM II R): -23.5 PRE; Bus13(Fx 1): -7.5 POST; Bus14(Fx 2): -5.3 POST; Bus15(Fx 3): -6.3 POST; Bus16(Fx 4): +1.0 POST | - |
| 22 | TBK 1 | AN17-24 ch 22 | /headamp/021 +15.0 OFF | OFF | -9.9 | -42 | ON | Bus01(LIVESTREAM L): -12.0 POST; Bus02(LIVESTREAM R): -12.0 POST; Bus04(SIDE FILL): -26.5 POST; Bus05(FLR MONITOR): -4.8 PRE; Bus10(IEM I R): -9.8 PRE; Bus11(IEM I L): -9.5 PRE; Bus12(IEM II R): -9.5 PRE; Bus13(Fx 1): -7.5 POST; Bus14(Fx 2): -34.0 POST; Bus16(Fx 4): -2.0 POST | - |
| 23 | TBK 2 | AN17-24 ch 23 | /headamp/022 +21.0 OFF | ON | -6.3 | +4 | OFF | Bus06(Keys Monitor): +10.0 PRE; Bus07(Drum Monitor): +2.3 PRE; Bus08(TDrum Monito): +10.0 PRE; Bus09(Guitar Mon.): +0.5 PRE | - |
| 24 | ACOU GUIT | AN17-24 ch 24 | /headamp/023 +17.5 OFF | OFF | -3.3 | -8 | ON | Bus01(LIVESTREAM L): -10.5 POST; Bus02(LIVESTREAM R): -10.5 POST; Bus05(FLR MONITOR): -5.8 PRE; Bus08(TDrum Monito): -18.5 PRE; Bus09(Guitar Mon.): -0.5 PRE; Bus10(IEM I R): -84.0 PRE; Bus13(Fx 1): -8.0 POST; Bus14(Fx 2): -8.0 POST | - |
| 25 | ACOU GUIT | UIN25-32 slot 25 -> Local In 25 | /headamp/024 +17.5 OFF | OFF | -1.8 | -8 | ON | Bus01(LIVESTREAM L): -10.0 POST; Bus02(LIVESTREAM R): -10.0 POST; Bus05(FLR MONITOR): -5.8 PRE; Bus08(TDrum Monito): -18.5 PRE; Bus09(Guitar Mon.): -0.5 PRE; Bus10(IEM I R): -84.0 PRE; Bus13(Fx 1): -8.0 POST; Bus14(Fx 2): -8.0 POST | DCA5 (LEAD MIC) |
| 26 | (unnamed) | UIN25-32 slot 26 -> Local In 26 | /headamp/025 +0.0 OFF | OFF | +9.2 | +0 | ON | - | - |
| 27 | (unnamed) | UIN25-32 slot 27 -> Local In 27 | /headamp/026 +0.0 OFF | OFF | +10.0 | +0 | ON | - | - |
| 28 | (unnamed) | UIN25-32 slot 28 -> Local In 28 | /headamp/027 +0.0 OFF | OFF | +10.0 | +0 | ON | - | - |
| 29 | (unnamed) | UIN25-32 slot 29 -> Local In 29 | /headamp/028 +0.0 OFF | ON | -6.6 | +0 | ON | Bus12(IEM II R): -69.0 PRE | - |
| 30 | (unnamed) | UIN25-32 slot 30 -> Local In 30 | /headamp/029 +11.0 OFF | OFF | -3.1 | +0 | ON | - | - |
| 31 | (unnamed) | UIN25-32 slot 31 -> Card In 01 | digital trim -2.0 | OFF | -21.7 | -100 | ON | Bus04(SIDE FILL): -17.0 POST; Bus05(FLR MONITOR): -16.5 PRE; Bus12(IEM II R): -84.0 PRE | - |
| 32 | (unnamed) | UIN25-32 slot 32 -> Card In 02 | digital trim -2.0 | OFF | -21.7 | +100 | ON | Bus04(SIDE FILL): -17.0 POST; Bus05(FLR MONITOR): -16.5 PRE; Bus12(IEM II R): -84.0 PRE | - |

## Aux Ins (1-8) and FX Returns (1-8)

| Source | Name | On | Fader | Pan | LR | Active Bus Sends |
|---|---|---|---|---|---|---|
| Aux 01 (src 33) | (unnamed) | ON | -oo | +0 | ON | - |
| Aux 02 (src 34) | (unnamed) | ON | -oo | +0 | ON | - |
| Aux 03 (src 35) | (unnamed) | ON | -77.3 | +0 | ON | - |
| Aux 04 (src 36) | (unnamed) | ON | -oo | +0 | ON | - |
| Aux 05 (src 37) | (unnamed) | ON | -oo | +0 | ON | - |
| Aux 06 (src 38) | (unnamed) | ON | -oo | +0 | ON | - |
| Aux 07 (src 39) | USB L | ON | -81.1 | -100 | ON | - |
| Aux 08 (src 40) | USB R | ON | -81.1 | +100 | ON | - |
| FX Rtn 01 | (unnamed) | ON | -7.2 | -100 | ON | Bus01(LIVESTREAM L): -3.5 POST; Bus02(LIVESTREAM R): -3.5 POST; Bus04(SIDE FILL): -5.3 POST; Bus05(FLR MONITOR): -24.5 POST; Bus06(Keys Monitor): -29.5 POST; Bus07(Drum Monitor): -38.0 POST; Bus08(TDrum Monito): -25.5 POST; Bus13(Fx 1): -25.0 POST |
| FX Rtn 02 | (unnamed) | ON | -7.2 | +100 | ON | Bus01(LIVESTREAM L): -3.5 POST; Bus02(LIVESTREAM R): -3.5 POST; Bus04(SIDE FILL): -5.3 POST; Bus05(FLR MONITOR): -24.5 POST; Bus06(Keys Monitor): -29.5 POST; Bus07(Drum Monitor): -38.0 POST; Bus08(TDrum Monito): -25.5 POST; Bus13(Fx 1): -25.0 POST |
| FX Rtn 03 | (unnamed) | ON | -18.0 | -100 | ON | Bus01(LIVESTREAM L): -14.5 POST; Bus02(LIVESTREAM R): -14.5 POST; Bus04(SIDE FILL): -10.5 POST |
| FX Rtn 04 | (unnamed) | ON | -18.0 | +100 | ON | Bus01(LIVESTREAM L): -14.5 POST; Bus02(LIVESTREAM R): -14.5 POST; Bus04(SIDE FILL): -10.5 POST |
| FX Rtn 05 | (unnamed) | ON | -21.7 | -100 | ON | Bus01(LIVESTREAM L): +1.5 POST; Bus02(LIVESTREAM R): +1.5 POST |
| FX Rtn 06 | (unnamed) | ON | -21.7 | +100 | ON | Bus01(LIVESTREAM L): +1.5 POST; Bus02(LIVESTREAM R): +1.5 POST |
| FX Rtn 07 | (unnamed) | ON | -15.1 | -44 | ON | Bus01(LIVESTREAM L): 0.0 POST; Bus02(LIVESTREAM R): 0.0 POST |
| FX Rtn 08 | (unnamed) | ON | -15.1 | +32 | ON | Bus01(LIVESTREAM L): 0.0 POST; Bus02(LIVESTREAM R): 0.0 POST |

## MixBuses (1-16)

| Bus | Name | On | Fader | Pan | LR | M/C | Insert | DCAs | Matrix Sends |
|---|---|---|---|---|---|---|---|---|---|
| Bus 01 | LIVESTREAM L | ON | 0.0 | -100 | OFF | OFF | OFF PRE OFF | DCA4 (PASTOR'S) | - |
| Bus 02 | LIVESTREAM R | ON | 0.0 | +0 | OFF | OFF | OFF PRE OFF | DCA4 (PASTOR'S) | - |
| Bus 03 | FOH SUB | ON | -2.7 | +0 | OFF | OFF | OFF PRE OFF | - | - |
| Bus 04 | SIDE FILL | ON | -4.7 | +0 | OFF | OFF | OFF PRE OFF | - | Mtx01: -13.0, Mtx02: -24.0 |
| Bus 05 | FLR MONITOR | ON | -4.4 | +0 | OFF | OFF | OFF PRE OFF | - | Mtx01: -31.0 |
| Bus 06 | Keys Monitor | ON | -5.2 | +0 | OFF | OFF | OFF PRE OFF | - | - |
| Bus 07 | Drum Monitor | ON | -0.3 | +0 | OFF | OFF | OFF PRE OFF | - | - |
| Bus 08 | TDrum Monito | ON | -4.8 | +0 | OFF | OFF | OFF PRE OFF | - | - |
| Bus 09 | Guitar Mon. | ON | -0.7 | +0 | OFF | OFF | OFF PRE OFF | - | - |
| Bus 10 | IEM I R | ON | -4.6 | +0 | OFF | OFF | OFF PRE OFF | - | - |
| Bus 11 | IEM I L | ON | -4.3 | +0 | OFF | OFF | OFF PRE OFF | - | - |
| Bus 12 | IEM II R | ON | -6.8 | +0 | OFF | OFF | OFF PRE OFF | - | - |
| Bus 13 | Fx 1 | ON | -5.3 | +0 | ON | OFF | OFF PRE OFF | - | - |
| Bus 14 | Fx 2 | ON | -6.0 | +0 | OFF | OFF | OFF PRE OFF | - | - |
| Bus 15 | Fx 3 | ON | -5.7 | +0 | ON | OFF | OFF PRE OFF | - | - |
| Bus 16 | Fx 4 | OFF | -4.5 | +0 | OFF | OFF | OFF PRE OFF | - | - |

## Main, Matrices, FX, and Talkback

- **Main LR (`FOH L-R`):** `/main/st/mix ON -11.6 +0` | Matrix sends: Mtx01: -49.0, Mtx02: -38.0
- **Main M/C:** `/main/m/mix ON -64.7` | Matrix sends: none
- **Matrix 01:** `/mtx/01/config "" 72 MG` | `/mtx/01/mix ON -76.9`
- **Matrix 02:** `/mtx/02/config "" 72 MG` | `/mtx/02/mix ON -75.0`
- **Matrix 03:** `/mtx/03/config "" 72 MG` | `/mtx/03/mix ON -76.4`
- **Matrix 04:** `/mtx/04/config "" 72 MG` | `/mtx/04/mix ON -77.8`
- **Matrix 05:** `/mtx/05/config "" 72 MG` | `/mtx/05/mix ON   -oo`
- **Matrix 06:** `/mtx/06/config "" 72 MG` | `/mtx/06/mix ON   -oo`
- **FX 1:** `/fx/1 ROOM` | source `/fx/1/source MIX13 MIX13`
- **FX 2:** `/fx/2 PLAT` | source `/fx/2/source MIX14 MIX14`
- **FX 3:** `/fx/3 DLY` | source `/fx/3/source MIX15 MIX15`
- **FX 4:** `/fx/4 CRS` | source `/fx/4/source MIX16 MIX16`
- **FX 5:** `/fx/5 WAVD` | source `(insert/rack)`
- **FX 6:** `/fx/6 ULC2` | source `(insert/rack)`
- **FX 7:** `/fx/7 SUB` | source `(insert/rack)`
- **FX 8:** `/fx/8 GEQ` | source `(insert/rack)`
- **Talkback:** `/config/talk ON EXT`
  - Talk A (-3.5, dim OFF, latch ON): Bus 10 (IEM I R), Bus 11 (IEM I L), Bus 12 (IEM II R)
  - Talk B (-6.0, dim OFF, latch ON): Bus 06 (Keys Monitor), Bus 07 (Drum Monitor), Bus 08 (TDrum Monito), Bus 09 (Guitar Mon.)
