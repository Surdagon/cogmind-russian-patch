# Cogmind RU localization — MODLOG

## Intake
- Game: Cogmind (Steam 722730), Beta 17.1 (patch 260906), at
  `<Cogmind game folder>`
- Tooling: universal-modder at `universal-modder` (`bin/um.cmd`)
- Goal: Russian localization mod/patch. Scope TBD after recon slice.

## Recon (2026-12-08)
- `um kb search Cogmind` — nothing. We may be first; write a field note at the end.
- `um scan Cogmind` — Unknown native engine, x86 exe, no anti-cheat, no loaders.
  Routes suggested proxy DLL; real route below is cheaper (data files).
- No existing RU/CN/JP localization: Steam lists English only. Found community
  font mod replacing `cogmind.x` (Ape3000 graphical ASCII) — precedent that
  replacing the zip is a supported-ish mod route.
- Game dir contents of interest:
  - `data/*.bin` — all gzip (magic 1f 8b). Decompressed:
    - `item.bin` (19 KB -> 152 KB): length-prefixed (u32 LE) ASCII names + binary stats.
    - `entity.bin` (22 KB -> 55 KB): same pattern ("Target Drone", ...).
    - `dialogue1..6.bin`: u32-length-prefixed strings, ROT13-obfuscated text
      (letters only; `%6` etc. placeholders). E.g. `Jub gur uryy` = "Who the hell".
    - `messages.bin` (577 KB -> 74 MB!): mostly binary ints, only 18 ASCII
      strings >=6 chars. Text encoding unknown yet (not plain, not ROT13-obvious).
    - `particles.bin` (1.6 MB -> 13.7 MB): contains score/achievement strings
      ("SCORE_EVOLUTIONS", "Evolutions", ...) interleaved with binary.
    - `maps.bin` (183 KB -> 477 KB): 3-letter codes + binary.
  - `cogmind.x` in game root = ZIP (95 entries, only PNG fonts under
    `data/fonts/`). Loose `data/fonts/` on disk contains only `_config.xt`;
    fonts live solely inside the zip. PhysFS presumably mounts the zip.
  - `data/fonts/_config.xt` — font sets: text / map / art sheets per set,
    glyph C/R, Unicode column all `-`.
  - `COGMIND.exe` 9.4 MB x86 native; ~26k ASCII strings (545 KB chars) — UI text
    is hardcoded there. No high-byte strings in .rdata-style runs.
  - `manual.txt` (196 KB) editable and shown in game (F1 -> 3), ASCII-only per
    manual line 2049: "foreign language characters are ignored because the
    engine cannot display them".
  - `user/system.cfg`: `fontSet="24/Smallcaps"` (= 12pt Smallcaps sheet x2),
    `fullscreen=1`. `user/options.cfg`, `user/advanced.cfg` plain key=value.
- Text font sheet `cogmind6x12_smallcaps.png` (192x120, 32x10 cells of 6x12):
  - Row-major custom charset order, NOT ascii/cp437 order:
    cell0 blank(space?), 1..31 = `!"#$%&'()*+,-./0123456789:;<=>?`,
    32..42 = `@[\]^_\`{|}~`, 43..44 patterned filler, 64..89 = `A-Z`,
    96..121 = `a-z` (smallcaps glyphs), 128..151 UI/box symbols,
    160..182 more symbols. Cells 192..319 (rows 6..9) ALL BLANK = 128 free cells.
  - Map font `_default12x12.png` is 32x21 (672 glyphs: text + sprites).
    Art font `cp437_12x12.png` is 16x16 = real CP437 order.
- Saves backed up before any modded launch:
  `um backup create ...\user --name cogmind-saves-pre-ru`
  -> `<user home>/.universal-modder\backups\cogmind-saves-pre-ru\20261208-232221.zip`

## Developer statement (from user link, 2026-12-09)
Steam discussion 1520386297686729896 (29 Sep 2017): asked if fan translation
possible given engine/ASCII limits; Kyzrati replied: "unfortunately
translations aren't possible due to the terminal ASCII system, among many
other internal limitations." This is the official position. It sets the
prior: some layer (loader or renderer) probably rejects bytes >= 0x80.
Empirical probes below test whether that rejection is universal or only in
the manual.txt loader path.

## Probe results so far
- Probe font installed: every blank cell of cogmind6x12_smallcaps.png filled
  with 'X' glyph (cell 87); repacked cogmind.x (hash differs from orig
  FBD3A8B9... -> 2651E9C1...), exe untouched (6D24C525...).
- Probe2 bytes 80 A0 C0 E0 FF in manual.txt word "exhaustive" -> rendered as
  blank spaces ("STIVE") in F1->3 manual. Consistent with manual line 2049
  ("foreign language characters are ignored") — but may be loader-specific
  sanitization; NOT yet proof for data/HUD strings.
- Probe2 also patched 5 item names in item.bin (Aluminum Leg 0x80,
  Ion Engine 0xA0, Power Shielding 0xC0, Lgt. Treads 0xE0, Sml. Laser 0xFF);
  ground labels did not appear reliably in screenshots, so item path is
  still UNVERIFIED. Next: same-length patch of exe HUD string "WARNING"
  (always visible at spawn) — straight to renderer, no loader.

## Probe3/4 results (exe string patches)
- Probe3 patched exe spawn-log literal "CORE=STABLE" (offset 8215956) with
  80 A A0 B C0 C E0 D FF E F. On-screen LOG at spawn still showed
  "CORE=STABLE" intact -> that literal is NOT what the screen draws
  (boot lines likely come from messages.bin templates or the save).
  Inconclusive for renderer; abandoned that target.
- Probe4b patched HUD literals " CORE   " @8393876 and " MATTER " @8394168
  (CHudData::drawContent) with 80 A A0 B C0 C E0 D. GAME CRASHED on first
  HUD draw. crash.log frame 6 shows our bytes followed by "250/250":
  `80 41 A0 42 C0 43 E0 44 32 35 30 2F 32 35 30 00`; frames 4-5 show
  `80 FF FF FF` (sign-extended -128). Conclusion: renderer indexes its
  char->glyph table with a SIGNED char; bytes >= 0x80 = negative index =
  crash in the HUD/text path. Developer statement confirmed empirically
  for this path. NOTE: probe4 (first attempt) failed on non-unique
  " MATTER " and never wrote the exe; run that crashed was probe4b.
- Backup/pristine exe saved: orig/COGMIND.exe (hash 6D24C525...).
  Restore path: copy orig/COGMIND.exe, orig/cogmind.x, orig/manual.txt,
  orig/item.bin back (restore_probe.py covers all but exe; update it).

## Route B hypothesis (control codes)
If bytes 0x01-0x1F (positive, safe indexing) map via the char table to
BLANK glyph cells of the text sheet, Cyrillic can be encoded as control
bytes in length-prefixed data strings (dialogue/item/entity) with Cyrillic
glyphs drawn into blank cells. Probe5: HUD labels patched with
01 A 02 B 03 C 04 D / 05 E 06 F 07 G 08 H. X-filled blank cells make any
blank-cell mapping visible as 'X'.
Fallback Route A: ASCII transliteration (works everywhere, no font work).
Route C (last resort): binary-patch the renderer's signed indexing.

## Route C breakthrough (binary patch, probes 7-9)
- Disassembly (capstone/pefile) of draw loop: VA 0x429853 `movsx ecx, byte [eax]`
  sign-extends each char before glyph lookup (vector::at throws on negative).
  Second site VA 0x42988D `movsx eax, byte [ebp-0x39]` feeds CRT ctype import.
  Patch both to movzx (0F BE -> 0F B6): 1 byte each, same length.
- With movzx: HUD high bytes no longer crash. Mapping for codes >=128 in TEXT
  font is IDENTITY (code == glyph cell): probe8 (128..143 pristine font) showed
  cells 128.. symbol glyphs in order; probe9 (192..199, 248..255 on X-font)
  showed all X (blank cells). Free code range in 6x12 sheet: cells 183..255
  blank (73 codes) >= 66 needed for RU upper+lower.
- Control codes 1..31 all map to cell0 (probe6: uniform '0' glyph) — unusable.
- Encoding (CM-RU1): RU uppercase А..ЯЁ -> codes 192..224 (alphabet order);
  lowercase а..яё -> 225..255 + 183,184. Cell index == code (identity).
  ASCII printable passes through unchanged (digits/punct preserved).
- Remaining unknowns: other draw paths (map labels use MAP font sheet —
  identity there untested; may need separate movzx sites), messages.bin
  format, other font sizes' blank ranges, exe UI labels (same-length patches
  only). Slice verifies item names in text-font surfaces first.

## Slice v1 findings (item names live in exe table)
- Slice installed (exe movzx + RU font 6x12 + item.bin in-place RU names).
  Map hover labels at fresh spawn still showed ENGLISH names
  ("LGT. ION ENGINE", "ALUMINUM LEG"). item.bin names occur once (patched
  spot) and not in messages.bin (plain or u32-char). Exe DOES contain item
  names as C strings ('Aluminum Leg' x2 @8053900/8056861, 'Lgt. Ion Engine'
  @8046820, etc.) — display names likely come from an exe string table
  keyed by item id; item.bin first string may be internal ID/save key.
  Entity names ('Target Drone') are NOT in exe -> entity.bin path is data.
- Probe10: same-length RU patches of exe name occurrences (string-start
  only, space-padded) -> check hover labels + panels.

## SLICE v1 WORKING (probe19, verified in game)
Installed & verified on screen: map labels, SCAN panel, DATA info page all
show Russian ("ЛЕГ. ИОН. ДВИГ.", "АЛЮМ. НОГА", "МАЛ. ЛА..."). Old user save
loads fine with mod active.

Final patch set (apply_probe19.py + build_slice.py + apply_particles_slice.py):
1. exe @0x429853 movsx->movzx, @0x42988D movsx->movzx (HUD/text draw path).
2. exe builder hook: call #5 at 0x424B84 jmp->cave @0x42ECC3 (loadCharmap
   error branch, dead on valid fonts). Cave: original call + extra call
   builder(idx,192,255,0,6) + jmp back. The builder loop (0x424AD9) fills the
   WIDE-font charmap via five ASCII range calls to 0x425F40->0x416BB0; labels/
   SCAN/DATA-name use wide map over TEXT sheet texture (proven by checker
   'A' marker probe12). Wide map defaulted >=128 to cell0; hook adds row6.
3. Font cogmind6x12_smallcaps: CM-RU1 glyphs identity cells183-255
   (upper 192-224, lower 225-255+183/184). Homoglyphs copied from Latin cells;
   21 letters hand-crafted 6x12; lowercase = upper minus one body row.
4. particles.bin (master DB!): display names ×2 copies per record, in-place
   same-length RU (space-padded). Slice: 10 items + Target Drone.
   item.bin first-string turned out NOT to be display name — particles is.
5. config pristine (32x10). No exe HUD label patches (CORE etc. still English).

Known limitations / risks:
- Cave overwrites first 42B of loadCharmap error branch: on font-load failure
  game crashes instead of clean error (fatal anyway). Documented tradeoff.
- 'Scrap' patched 12 copies in particles (incl. category fields in other
  records) — game ran fine in tests, but final mod must parse records and
  patch only name fields. particles record layout: [desc][u32 id?][len][name]
  [len][name][stats...][desc] — needs proper parser for full rebuild.
- Wide map {|}~ (123-126) NOT sacrificed in final (hook adds range; call3
  intact). Only probe18 (failed) would have sacrificed them.
- Lowercase RU glyphs painted but untested in dialogue/log context.
- Other font sizes/sets unpainted: switching font set in options breaks RU
  (HUD falls back to blank cells; labels likewise). Paint all text sheets
  (scaled glyphs) in phase 2.
- HUD exe labels (CORE/ENERGY/MATTER/WARNING...) still English: same-length
  RU patches possible (verified HUD text path identity). Phase 2.
- Descriptions/dialogue/manual/messages.bin untouched. messages.bin format
  still unknown (74MB, not plain/u32/utf16 text). Dialogue ROT13 files are
  tractable (encode RU after ROT13 decode step in rebuild).
- Glyph quality: Л/Д/Б/Ъ/Ы/Ь/Э stylized; readable in context at 24pt.
  Refine bitmaps in phase 2 if desired.

Restore: python restore_all.py (copies orig/* back; saves untouched).
Rebuild slice from pristine: build_slice.py (exe movzx + font + item.bin)
  + apply_particles_slice.py + apply_probe19.py (hook; note probe19 also
  installs font/copies config — order: build_slice, particles, probe19 OK;
  probe19 exe starts from pristine backup so run it LAST for exe).

## Phase 2 done (verified in game)
- Full item pass: 684 items (particles pairs 700 + item.bin 687 occurr.)
  compositional translation (translations.py: WORD/SHORT/PREFIX dicts,
  fit-to-length, overrides). Spot-verified: ДВИГАТЕЛЬНЫЙ ЩИТ (new item).
- Entities (87) + projectiles (42): particles singles (all copies) +
  entity.bin singles. Overflow-free after overrides. Not spot-verified
  in-world (no encounter); mechanism identical to items.
- All 58 text font sheets painted (paint_all_fonts.py): homoglyphs copied
  natively, crafted scaled. Verified 16/Smallcaps: СТРУКТУРНЫЙ СКАНЕР.
- HUD bars RU: ЯДРО / ЭНЕРГИЯ / МАТЕРИЯ / СИСТ. ПОВРЕЖДЕНИЕ / ТЕМП. /
  ДВИЖЕНИЕ: / ВАРНИНГ (apply_probe20_hud.py, offsets in CHudData region).
- Slot headers RU: ОРУЖИЕ / УТИЛИТЫ / ДВИГАТЕЛЬ / ЭНЕРГ (probe21, two tables
  + spaced variants). Panel titles (/ LOG / etc.) still English — source is
  console-name enum table (config-keyed; patching risks config mismatch).
- Glyph v2 (user feedback): Л = lambda legs no bottom bar; Ы = v1 shape with
  gap column before right stem; Э = spine-right with leftward bars.
  Verified in УТИЛИТЫ (Л,Ы) + ЭНЕРГИЯ (Э) screenshots.
- Reproducible build: restore_all.py + build_all_ru.py chain reproduces
  identical exe/particles/item/entity hashes (font zip differs only in
  zip metadata). User saves restored; fullscreen back to user's =1.

## Next phases (proposed)
1. Full item/entity name pass: parse particles.bin records properly
   (variable tails), translate all ~1000 names with length-aware rebuild
   (drop same-length constraint; keep record structure).
2. Paint RU glyphs into all text font sheets (scaled per size) + map sheet
   not needed (labels use text texture).
3. HUD exe labels RU same-length patches (CORE->ЯДРО etc. fits? CORE=4 chars:
   ЯДРО 4 ✓; ENERGY=6: ЭНЕРГИЯ=6 ✓; MATTER=6: МАТЕРИЯ=7 ✗ -> "МАТЕР."? careful).
4. Item descriptions (particles), then dialogue (ROT13), then messages.bin
   reverse (find text encoding), manual.txt (loader sanitizes >=128 — needs
   wide-map path test: manual drawn via which console? probe via RU manual
   heading after patches).
5. Glyph polish pass at 24pt in-game screenshot review.

## Chosen route (hypothesis to prove)
Data-files-only localization, no exe patching for the slice:
1. Cyrillic encoded as single bytes >= 0x80 (1 byte/char, same length logic).
2. Repurpose BLANK glyph cells (>=192 in text sheet) with Cyrillic glyphs,
   only in the TEXT font sheet(s) — map/art fonts untouched.
3. Replace strings in `data/*.bin` (u32 length prefix updated) and re-gzip.
Gating question: how does the renderer map string bytes >= 0x80 to glyph
cells? (table? formula? ignored?) — test empirically in the running game.

## Next steps
1. Vanilla launch (windowed), screenshot spawn HUD — see what is visible
   without input (parts panel = item names surface).
2. Slice: put test bytes 0x80/0xA0/0xC0/0xE0/0xFF into a visible string
   (item name and/or manual.txt heading), put a copied 'X' glyph into the
   corresponding blank/free cells, launch, screenshot, compare.
3. Based on result: design CM-RU single-byte encoding + font regeneration
   for all text font sizes, then extraction/translation pipeline.

## Phase 3 done (final candidate, verified 2026-12-09)
- Dialogue: 937 entries translated (dialogue_translations.py DLG), patched
  by patch_dialogue.py (same-length, dual storage search):
  dialogue1/3/4/5 are ROT13-stored (RU encoded CM-RU1 then ROT13 on A-Z
  bytes only); dialogue6 (arena) is PLAIN-stored (CM-RU1 only; TSV idx>=629
  is rot13(EN) from extraction, patcher derives EN accordingly).
  Result: 943 occurrences (plain=438 in dialogue6, rot13=505 in dl1/3/4/5),
  0 missing, 0 overflow. dialogue2.bin = intentional EN gibberish noise
  (896 random strings), left untouched (only gzip-normalized).
  Gibberish/binary false-positive strings in the extraction scan skipped.
- Names/descriptions remainder: patch_others.py (928 names, 1872 occurr.),
  patch_descs.py (936 descs, 1278 fields, 0 missing after fixing one key:
  'As a relatively...' with spurious 's a' -> actual 'A relatively...').
  Mapping Drone overflow fixed via translations OVERRIDES 'КАРТ.ДРОН.'
  (entity occurrences 86->87, particles entity singles 351->354).
- Full build chain now in build_all_ru.py: probe19 -> probe20 -> probe21 ->
  probe22 -> probe23 -> paint_all_fonts -> patch_phase2 -> patch_entities
  -> patch_others -> patch_descs -> patch_dialogue. restore_all.py also
  restores entity.bin + dialogue1..6.bin (pristine backups added to orig/).
  paint_all_fonts/probe19 now preserve original zip ZipInfo date_time.
- Determinism: two consecutive `restore_all.py` + `build_all_ru.py` runs
  produce byte-identical COGMIND.exe (538744B47F61...), cogmind.x,
  item/particles/entity/dialogue1..6/manual (hashes_run2.json).
  NOTE: rebuilt particles/entity differ from the earlier ad-hoc applied
  state because translations.py was edited after phase 2 (entity patch
  originally ran with older translations); rebuild is the canonical state.
- In-game launch verification (windowed, fresh spawn): no crash;
  ЯДРО/ЭНЕРГИЯ/МАТЕРИЯ/ТЕМП./ДВИЖЕНИЕ:/ВРЕМЯ:/ЛОК: bars, ВАРНИНГ,
  БЕЗ... / СКАН /, УКЛОНЕНИЕ, slot headers ОРУЖИЕ/УТИЛИТЫ/ДВИГАТЕЛЬ/ЭНЕРГ,
  item labels «ЛЕГ. БРОНЯ ОБШИВКА», «62 МАТЕР.», and RU tutorial LOG lines
  from particles.bin all render (shot_launch2/shot_wait/shot_talk.png).
  Ally/arena chatter not triggered this session; dialogue verified offline
  by game-style decode (ROT13 -> CM-RU1 decode == RU for all 937 entries,
  verify_dialogue.py).
- User state restored after tests: restore_user_prefs.py (fontSet
  24/Smallcaps, 3 saves + progress/meta from save-backup-now) and
  set_windowed.py 1 (fullscreen=1, user's original).
- Unmodified by design: panel titles (/ LOG /, / COMBAT /, / PARTS /,
  / INVENTORY / — enum/config-keyed), boot lines from messages.bin
  (SYSTEMS ONLINE... CORE=STABLE...), manual.txt (loader sanitizes >=128),
  dialogue2 gibberish, internal IDs/save keys.
- Uninstall/undo anytime: python restore_all.py (game pristine, saves
  untouched) — or simply delete the modded files back via Steam verify.

## Glyph v4 (user feedback 2026-12-09)
- Б redesigned: upper counter OPEN (stem only in row 2, middle bar ####.),
  lower bowl kept — no longer resembles latin B/8.
  Б = ['#####', '#....', '####.', '#...#', '#...#', '#...#', '.###.']
- Я mirrored correctly: stem on the RIGHT, bowl upper-left, diagonal leg
  descending to the lower-left (mirror of R).
  Я = ['.####', '#...#', '.####', '..#.#', '.#..#', '.#..#', '#...#']
  (was stem-left with a zigzag leg reading as R/other-way).
  Lowercase б/я derive via small_variant as before.
- Rebuilt via restore_all + build_all: ONLY cogmind.x changed
  (exe/data hashes identical to run2: exe 538744B47F61..., particles
  21364fdb..., dialogue 74134e07... etc). New cells verified in installed
  zip sheet + preview_glyphs strip (glyph_preview_BY.png: Б Я б я).
  In-game: shot_glyphv4b.png / shot_glyphv4_crop.png — ЯДРО/ЭНЕРГИЯ/
  МАТЕРИЯ now show Я with right stem + leg to lower-left. Final hashes
  in hashes_final.json (only cogmind.x differs from run2).

## Phase 4 (user screenshot leftovers, 2026-12-09)
Visible EN on user screenshot traced to sources and fixed:
- Exe HUD literals (apply_probe24_hud3.py, after probe23): Unused/Unusable
  -> ПУСТО/НЕГОДЕН, '% Avoidance' -> '% УКЛОНЕНИЕ' (+ Theoretical/Modified
  Avoidance lines), heat levels FREEZING/FRIGID/Heat/Critical/Danger/
  Warning/Hot/Warm/Cool -> МОРОЗН./ХОЛОДН/ТЕПЛ/КРИТИЧ./ОПАСН./ВНИМАН./ЖАР/
  ТЕПЛ/ОХЛ., FAST/SLOW arrays -> БЫСТ/МЕДЛ (x2/x3 kept), movement-mode
  table @7955480 Core/Immobile/Flying/Hovering/Rolling/Walking/Treading
  -> ЯДРО/НЕПОДВ./ПОЛЁТ/ПАРЕНИЕ/КАЧЕНИЕ/ШАГАНИЕ/ГУСЕНИЧ., negative-stat
  warnings, Immobile/Running/Weaving/INTERDICT movement modes.
- LOG message templates: particles.bin holds the template table
  (~2.81-3.10M region, 2389 unique texts with %1/%2/[name]/{name} tokens).
  Translated the whole 2.8M section: 766 templates (msg_translations.py,
  patch_messages.py: 890 fields patched, 0 missing/overflow) incl.
  screenshot strings 'Acquired %1 matter.', '[name] is excavating.',
  'No applicable swap parts', 'Pressing F3 toggles ASCII mode...'.
  REMAINING: ~1623 templates in 2.9M/3.0M/3.1M sections (msg_templates.tsv)
  — next batches if wanted.
- Bot model names (patch_entitymodels.py): 84 entries / 163 occurrences
  (designations T-07 Excavator etc. in ~12.4M model records, drones,
  Protovariants, flavor names) — these feed [name] substitution + scan.
- Verified in-game (shot_phase4_final2.png): ПУСТО slots, ТЕМП. ОХЛ.
  ТЕПЛ., ДВИЖЕНИЕ: ЯДРО БЫСТx2, 50% УКЛОНЕНИЕ; live log line
  'T-07 EXCAVATOR КОПАЕТ.' generated from RU template. NOTE: log history
  and entity instance names stored inside an OLD save stay EN (they are
  save data, not regenerated) — resumed old saves show EN there; new
  runs/new spawns use RU templates+model names.
- Still EN by design/limitation: panel titles / LOG / / COMBAT / / PARTS /
  / INVENTORY / (config-keyed enum names), boot lines (messages.bin),
  manual.txt, Records/score category labels + some 13M-region fields
  (leftover_en.tsv inventory, 6197 candidates incl. internal duplicates).
- Determinism: two full restore+build runs byte-identical
  (hashes_phase4_build1.json = hashes_final.json; exe 8C97CD93...,
  particles 7B6E60C5...). User saves preserved across tests
  (save-preserve-phase4/, restored byte-identical), fullscreen=1,
  fontSet 24/Smallcaps.

## Phase 5 (remaining LOG templates, 2026-12-09)
- Translated ALL remaining message templates: 1623 more (2.9M/3.0M/3.1M
  sections) in msg_translations.py. Total MSG = 2388 entries covering the
  whole template table except 3 gibberish ID strings and 1 in-world
  cipher text (^12_[tgsk], intentionally left as cipher), plus 1 phantom
  duplicate key reported missing by patch_messages (real len78 template
  is translated). patch_messages fields patched: 2607, overflow 0.
  Sections covered: derelict/companion barks, scientist lines, SUB-speak
  shouts, Scraptown/0bPrime faction lines, Cetus/Sigix/Optimus/MAIN.C
  story lines, X0-1V1 event templates, stat/event one-liners.
  278 length overflows fixed via telegraphic shortening (audit clean:
  0 overflow, 0 token mismatches, 0 bad chars).
- Determinism: two full restore+build runs byte-identical
  (hashes_phase5_build1.json = hashes_final.json; particles 0E402809...,
  exe unchanged 8C97CD93...). Launch verified (shot_phase5.png, HUD RU,
  no crash; old-save log history stays EN as before, new events RU).
- User saves preserved across tests (save-preserve-phase5/, restored
  byte-identical), fullscreen=1, fontSet 24/Smallcaps.
- REMAINING untranslated (inventory leftover_en2.tsv, 3059 unique):
  Records/Achievements screen labels (~1100 short names in 0-1M region:
  stat labels + achievement titles), some 13M/5M region description and
  name fields missed by earlier passes, panel titles (config-keyed,
  by design), boot lines + manual (engine limits). Records labels are
  the next batch if wanted.

## Phase 6 (entity DATA panel fixes, user screenshot, 2026-12-09)
- User preference (standing): when a rebuild needs the game closed,
  close it myself (graceful WM_CLOSE) without asking.
- probe25 (apply_probe25_data.py, after probe24): entity DATA cluster
  @8401448 Overview/Class/Size/Rating/ID/Running/Weaving/Immobile/
  Movement/Core Integrity/Core Temp/Core Exposure/Salvage Potential/
  Armament/None/Inventory (/Empty/Depleted/Components/Resistances/
  IMMUNE/Fabrication/ANALYSIS/TRAITS/NAME/No Image Data/No Analysis
  Data; damage-type table @7956592 Phasic..Kinetic; alignment display
  @7948624 FRIENDLY/NEUTRAL/HOSTILE; SCAN tags (HOSTILE)/(FRIENDLY),
  Emergency Access, Phase Wall, Broken x2, Base Hit x2; size names
  @7953604 Huge..Tiny; entity statuses @7953276 BROKEN..ERROR; class
  display-name tables @79506xx-79532xx (209 occurrences, offset-scoped,
  uppercase job-ID table intentionally untouched).
- Verified in-game (shot_phase6_data.png): DATA panel fully RU
  (ОБЗОР, КЛАСС=ТУННЕЛЁР, РАЗМ=СРЕДН., РЕЙТ., ИД=НЕЙТРАЛ, ДВИЖЕНИЕ,
  ЦЕЛОСТН. ЯДРА, ТЕМП.ЯДРА=ОХЛ., ВЫСТАВ. ЯДРА, ЦЕННОСТЬ ЛОМА, ВООРУЖ.,
  КОМПОНЕНТЫ, СОПРОТИВЛ. ЭЛЕКТРОМАГН.) and SCAN 'БАЗ.ШАНС 81%'.
  Entity title 'T-07 Excavator' remains EN in this old save only —
  instance name is stored in the save; new spawns/runs use the patched
  model name 'T-07 ЭКСКАВАТ.' from particles.
- Deterministic (hashes_phase6.json = hashes_final.json; exe
  9DCFCF0B4A81, particles unchanged 0E402809...). Saves preserved
  (save-preserve-phase6/, byte-identical after tests), fullscreen=1.

## Phase 7 (ESC help screen + "hang" diagnosis, 2026-12-09)
- ESC/F1 help screen translated (apply_probe26_help.py, 72 literals):
  help cluster @8365292 (mouse help, panel helps, drag&drop,
  visualization lines), HUD legend parentheticals @8369744,
  restore/hibernate/abort/shutdown buttons + footers
  ([Сейв], [Загр], [Сейв+выход], [Самоуничт.], [Выход, уд. сейв],
  (нет)), keybind extras (Помощь/Опции, Сейв+выход, ДАМП СТАТОВ,
  САМОУНИЧТ./РЕСТАРТ).
- HANG DIAGNOSIS: user reported freeze after phase5. Root cause found
  by bisection: probe26 tabs/commands cluster patches @8463xxx
  ('Basic Commands' etc.) break a name-sorted lookup table — title/
  commands screen init busy-loops (CPU ~100%, window Not Responding).
  Resumed-save path unaffected (why tests passed). FIX: tabs cluster
  removed from probe26 (tabs derive from CMD_COMMANDS_* ids and stay
  EN; buttons/help/legend subsets verified safe by variant tests).
  Also: boot intro animation on title/new-game path legitimately takes
  ~60-90s busy-rendering (window reports Not Responding during it,
  capture tools fail) — looks like a hang but completes to title/new run.
- Boot intro text (probe27, written+dry-run OK) REVERTED from chain:
  intro console uses CP437 art font — RU bytes render as box-drawing
  garbage and CP437 cells 192-255 are the intro background pattern.
  Intro stays EN (like SYSTEMS ONLINE boot lines).
- Verified in-game (shot_phase7_help2.png): ESC help fully RU incl.
  buttons/footers/legend; title path reaches new run without hanging.
  Deterministic rebuild (hashes_phase7_build1.json = hashes_final.json;
  exe 5656CC8F32B5). User standing preference noted: close the game
  myself (graceful) whenever a rebuild needs it, no need to ask.
  Saves/configs preserved (save-preserve-phase7/) and restored
  byte-identical; fullscreen=1, fontSet 24/Smallcaps.

## Phase 8 (Advanced commands + Options labels; manual test, 2026-12-09)
- probe28 (apply_probe28_help2.py, 160 literals): Advanced commands
  descriptions @8366652-8369600 (map/movement/control/general/parts/
  visualization/inventory keybind descriptions + section headers),
  SCAN legend extras @8370040 (object data / target range / avoidance
  rate / remember line), footer definitions @8370224 (KP/LMB/Wheel),
  Options section headers ' General '...' Alarms ' @8370368, and Options
  labels @8155340-8164708 (Screenshake..UI Layout; display names only,
  values/config keys untouched). Verified in-game (shot_phase8_adv/
  shot_phase8_opts.png): Advanced tab + Options tab RU.
  NOTE: only 836xxxx copies of descriptions patched; duplicate copies in
  the 846xxxx commands table intentionally untouched (sorted-lookup hang).
- Manual test: patched one word robot->РОБОТ in manual.txt. Result:
  word renders BLANK in-game (manual loader strips bytes >=128 even
  with probe19 patches) — full manual translation via CM-RU1 is
  impossible; manual.txt restored pristine, stays EN.
- Boot intro (probe27) NOT in chain: intro console uses CP437 art
  font (RU bytes render as box-drawing garbage; cells 192-255 are the
  intro background pattern). Confirmed visually, reverted.
- Deterministic (hashes_phase8_build1.json = hashes_final.json; exe
  C87C97626762). Saves/configs preserved (save-preserve-phase8/) and
  restored byte-identical; fullscreen=1, fontSet 24/Smallcaps.
- Remaining EN (user screenshots): Records/Achievements labels (~1100),
  DATA component variant prefixes (LIGHT/COMPACT/SMALL/IMPROVED inside
  some part names/descriptions), alarm labels [ENERGY]/[MATTER] in
  Options (resource-name generated), PAGE 1/2 pagination, tabs (by
  necessity, see Phase 7), panel titles, boot intro, manual.

## Phase 9 (GitHub release + exe patcher, 2026-12-10)
- GitHub repo Surdagon/cogmind-russian-patch (public, MIT) published:
  standalone patcher (patch.py + src/steps with COGMIND_DIR/BACKUP/WORK
  env parameterization), sanitized MODLOG, screenshots in docs/images.
  Patcher tested end-to-end from pristine game -> --check deterministic.
- PyInstaller onefile exe built (build_exe.py; steps run via
  --run-step self-reexec protocol, fresh interpreter per step).
  Exe tested end-to-end (pristine -> patch -> --check OK -> launch OK).
  Release v1.0.0 published via API with cogmind-russian-patch.exe
  asset (28.7 MB). Repo description/topics set via API.
- User saves/configs restored (hybrid: phase9 saves + phase8 cfgs,
  byte-identical), fullscreen=1, fontSet 24/Smallcaps.
