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

## PINE confirmed (2026-12-16)
PCSX2 2.8.2 PINE socket on macOS: $TMPDIR/pcsx2.sock (unix socket, not TCP). Packet: u32 total_len, u8 opcode, args; reply u32 len, u8 status(0=ok), data. Opcodes: read8/16/32/64=0..3, write=4..7, title=0xB, id=0xC, status=0xF. Game id read back: SLES-52017.
Fresh profile at 0x2f2390: nine identical char records (base+0x244+c*0x3c), word 6 = 0x3f800000 (1.0f). Stride confirmed. Next: clear a level and diff.

## First confirmed clear (2026-12-16, relaunched from the saved card)
After clearing the first level (Helm's Deep) with Gandalf, only Gandalf's record (base 0x2f2390 + 0x244 + 3*0x3c) changed: word0 = 1 (bit 0 set), word6 1.0f -> 2.0f, words 7,8 = 0x450d4000 (2260.0f), word13 = 2, word14 = 10. All records now have word2 = 0x80ff (profile-loaded marker).
=> word0 is the per-character cleared-levels bitmask; bit 0 = Helm's Deep. Bit <-> level mapping for the other levels is still a hypothesis (level-table index 0..12); the 1P completion list (0,1,15,3..12,16,17) suggests ids are not simply the table index, so confirm by clearing 1-2 more levels.
Note: PCSX2 PINE handles one client at a time; don't poll more than a few hundred words per snapshot.

## Level id -> bit (code-derived, only bit 0 observed)
Scene-index -> level-id table at 0x288b40: indices 0..12 map to ids 0..12 (identity), so the 13 main levels in the 0x288d20 table use bit = table index (hel01=0, pat01=1, pat02=2, min02=3, pel01=4, bla01=5, ise01=6, min00=7, min04=8, osg01=9, she01=10, cir00=11, cra01=12). Bonus scenes 13+ map elsewhere (13->0, 14->11, 15->2).
Mark-clear fn FUN_00223e80: when id 2 is set it also sets id 15; id 14 also sets 11. That is why the game's completion list uses 15 instead of 2.
The profile has 18 ids (0..17); the client should only watch bits 0..12 of word0 of each char record.
Names for those bits still use the manual's guesses (see data.py). Verify 1-2 more levels when convenient.

## Profile copies and upgrades (2026-12-16, observed + static)
The profile has 3 copies at base + m*0x988 (m=0,1,2). After clearing Paths of the Dead with Aragorn and buying upgrades: m=1 and m=2 had the new clear (word0 bit1), m=0 did not. m=2 additionally had Aragorn word2 = 0x900180ff (was 0x80ff: bits 16,28,31 = purchases), and extra XP (word7/8 as float). So m=2 looks like the live copy, m=1 a checkpoint, m=0 the last saved/loaded. Client ORs all three for clears.
Upgrade ownership (FUN_00223dc0): stat id (upgradeId>>5)+2, bit upgradeId&31, read in copy m=2 -> char record words 2.. . Default 0x80ff = bits 0-7 and 15 owned from the start.
Per character the game has 39 upgrade ids (switch in FUN_00224890 up to 0x26), grouped in "Level N" tiers of ~4 with XP costs, plus a fellowship ("all") column. The world's current upgrade items (Health/Range/Devastating/Ability per type) do NOT match that structure: redesign before locking upgrades.

## Status 2026-12-16 (v0.1.2)
Live-tested: upgrade grant (Gandalf id 33 showed Purchased on his upgrade screen). PINE is single-client; PCSX2 crashed twice while my scripts were attached (cause unknown, logs overwritten on restart).
Characters/levels are NOT locked in game. Static look: character availability is computed per level (FUN_00227920/FUN_00226200, state array at +0x124), levels open from earlier clears; no single flag. Locking is client-side only, so the world/YAML stays frozen. Client has /unlocked and warns when you clear something you have not received.

## Real upgrade names (v0.1.3)
Names come from the game's text table, found decompressed in EE RAM (a PCSX2 save state's eeMemory.bin, ~0x1048300) as key\0text pairs (upgradeAraHealth1 -> Strength of Stone ...). Per-character upgrade lists = the UI slot pages at 0x280d40 (37 ids per page, 39 = divider); name keys = pointer table at 0x278498, row = id-2. 78 shuffled upgrades (13 shared + 65 per character type). Free from the start and not shuffled: ids 0-7, 11, 15.

## Locking (v0.1.4, written 2026-12-16, NOT yet live-tested)
Game gates: FUN_00224460(char,level,mode) == (FUN_00224490 == 2) decides selectability (FUN_00226200 -> state 5); FUN_00223fe0(level,mode) gates level availability (called from 224490, 1f4bd0, 25cbf0, 2478f0). Both replaced by pnach (patches/SLES-52017_9771C478.pnach) with mask lookups: locked-char mask 0x2F7E04, locked-level mask 0x2F7E08 (zero gap in .bss/data, referenced by nothing). Masks zero = everything open, so no client = free play. Client (apply_locks) writes masks each tick. Code written only by pnach at boot, client writes data only (PCSX2 may not drop recompiled blocks for PINE code writes). Helm's Deep Gandalf-only rule is not enforced.

## Locking verified live (2026-12-16)
Works on PCSX2 2.8.2: only received characters selectable, only received levels startable. Needed: gamesettings ini `[Patches] Enable = ROTK Archipelago Lock` (pnach alone is found but disabled). King of the Dead will not start if the bonus-level bits (13+) of the level mask are locked, so the client only locks bits 0..12.

## v0.1.5 (2026-12-16)
Pair tests all passed with only that char+level open (Faramir/BlackGate, Merry/Courtyard, Pippin/Osgiliath, Sam/TopOfWall, Frodo/Shelob, Gimli/CirithUngol, Gandalf/CrackOfDoom). Helm's Deep: vanilla popup "already completed, finish Crack of Doom to play again" (FUN_0025c890 case 0x2000, gated by FUN_00224ad0) so only once per profile; world now makes Helm's Deep Clear need Gandalf and forces Gandalf start if Helm's Deep is the start level. Victory now needs all 13 levels + any character; client only sends the goal when all levels are received.
