# RotK PS2 auto-check client: reverse-engineering notes (2026-12-16)
Goal: auto-send checks for the Archipelago manual world Zojalyx/Return-of-the-King-AP-Manual.
Disc: PAL SLES-52017, ISO in ~/Downloads. Extract ELF: bsdtar -xf <iso> SLES_520.17
ELF: no symbols. Load segment file offset 0x100 -> 0x110000 (NOT the 0xa0 header). gp=0x2920f0.
Ghidra 12.2 (brew), needs JAVA_HOME=$(brew --prefix openjdk@25)/libexec/openjdk.jdk/Contents/Home.
analyzeHeadless <proj> rotk -import SLES_520.17 -processor MIPS:LE:64:64-32addr ; then -process -noanalysis -postScript Dec.java <addr>...
xref.py (run in the ELF's folder): lui/addiu references to a data address.

Addresses (static, none confirmed in a running game):
- Level table 0x288d20: {id, path-ptr} x 8 bytes: hel01 pat01 pat02 min02 pel01 bla01 ise01 min00 min04 osg01 she01 cir00 cra01, then special* bonus levels.
- Scene select FUN_0025c640: current level index = *0x2fda84 (from FUN_0025c750).
- Upgrade name pointer tables ~0x278480-0x278700 (upgrade<Ara|Leg|Gim|Gan|Hob><Dev|Range|Combo|Ability|Health>N).
- Save slot label (with 1P/co-op %) near FUN_00154088; char select level text FUN at ref 0x2265dc; %sUnlockDesc FUN_0025d180.
Decompiler output is patchy (PS2-specific instructions); a PS2 EE processor extension would likely help.
Next: find the profile struct (level clears per character, owned upgrades) via FUN_0025c750 and the save code; confirm in PCSX2 with PINE.

## Update (clean decompile)
Stock Ghidra can't decode lq/sq. Fix: patch a COPY: stack-pointer lq(0x1e)->ld(0x37), sq(0x1f)->sd(0x3f) (5.8k each), import with -preScript Gp.java (gp=0x2920f0), -postScript Dec.java. Output is then clean. (Earlier "upgrade table" rows read with offset 0xa0 were wrong; real data offset is 0x100.)
- Save-slot label FUN_00153ee0 calls FUN_00153e10(profile,0|1) = 1P / co-op completion %, and FUN_001f4240(profile, id, buf, 0) for ids 0xf,0x15..0x19 = a profile getter by field id. Trace these for the clear/upgrade storage.
- Char select FUN_002265d0 builds per-character widgets: Level, Number, Locked, Completed (so "completed" and "locked" are per character).
- Level table 0x288d20: second field is the path name (wizardPath etc.), so each level has a path; level index at 0x2fda84 is only the scene-select cursor.

## Profile layout (static, UNCONFIRMED in-game; also needs PCSX2 check)
Also patch 3-operand mult/multu (op0 fn 0x18/0x19, rd!=0) -> SPECIAL2 mul (0x1c<<26 | fields | 2) or Ghidra stops decoding.
- Profile base = 0x2f2390 (FUN_001f4ab0). Reader FUN_001f4240(profile, statId<0x1e, &err, mode) with field table at 0x28ecdc (5 words/entry: offset, type, ..).
- addr = base + mode*0x988 + region(type) + field_offset. Regions: type0 +0x0, type1 +0x4, type2 +0x244 + char*0x3c, type3 +0x460 + j, type4 +0x474 + char*0x48 + k*8. mode 0=1P, 1=co-op (0x988 stride).
- Stat ids 0-14 = type 2 = the 15 words of each character's 0x3c record (9 chars * 0x3c = 0x21c -> 0x460 ok).
- Completion % (FUN_00153e10) counts ids from list 0x27c6c0 (1P: 0,1,15,3..12,16,17) / 0x27c700 (co-op) for which ANY character has bit (1<<id) set (FUN_00223a90 loops chars 0..8; FUN_00223350 = 1<<(id&31)). So level clears are per-character bitmasks in the char records.
- Guess: type4 region (char*0x48) holds upgrades; not verified.
Next: runtime check in PCSX2 (PINE): read 0x2f2390.. before/after clearing a level.

## IMPORTANT: which apworld
The V1.7 RELEASE file (sha256 a9a96b02...) has 118 locations / 74 items (progressive upgrades per character, 13 level items, 9 character items, extra locations such as path clears and gallery items). The file at the repo's main branch (112 / 98 items, individual named upgrades) is an OLDER build. The auto client must target the exact apworld the host generates with; item and location IDs come from that file.
