# Mountain Panic — Commodore 64 conversion

Port Dave Footitt's 2013 BBC Micro game to a stock Commodore 64. Preserve the rooms, puzzles, difficulty, controls, timing and Antarctic horror. Give the artwork, animation and sound the care of a commercial C64 release. A player who knows the BBC game should recognise each room and be able to solve it the same way.

## Authorship is mandatory

- **Never remove, replace, obscure or diminish Dave Footitt's original programming credit.** Keep it in source, documentation, metadata, loading screens and in-game credits wherever it appears. Explicitly credit him in derived source headers, including files whose BBC originals lack a byline.
- Preserve all original notices, dates, development history, meaningful comments and acknowledgements. Keep Roger Coe and Chris Hogg's artwork credits. Retain the thanks to Dave Moore and Pete Edwards in `README.md` and the full credits in `RES/LOADER`, including its spelling of Peter Edwards. Check the running credits as well as source text. The loader contains `Dave  Footitt` with two spaces.
- Keep original authorship distinct from conversion work. Use this wording where appropriate, with the conversion line optional:

  ```text
  MOUNTAIN PANIC
  Original BBC Micro game by Dave Footitt
  Commodore 64 conversion by Tor 'Looks Legit' Houghton
  ```

- `ArcEmpire rules 4ever!` may appear sparingly in a comment, loading screen, credits or Easter egg. Keep the original credits prominent. Preserve the loader's existing acknowledgement of Tor Houghton separately.
- Do not infer a licence or redistribution rights. Confirm permissions before publishing code, assets or builds.

## How to work here

1. Read this file, check `git status --short` and inspect the relevant BBC routines and current port before editing. Preserve unrelated work. Select one testable milestone within the requested scope.
2. Keep the original root assembly and `RES/` assets intact as the behavioural reference. Reuse portable 6502 logic, labels, comments and data formats. Record the source file and routine beside each translated routine. Isolate VIC-II, SID, CIA, IRQ and loader code from game rules.
3. Build and test after meaningful changes. Fix regressions before moving on. Record important decisions, hardware constraints and measured results with the affected code or project documentation. Keep this guide current when a proposal becomes a working interface.
4. Proceed through routine decisions. Ask only when a choice materially changes direction. Do not change gameplay to simplify rendering, add unrelated features, silently introduce dependencies, commit, push, delete original assets or perform destructive operations without explicit authorisation.
5. Report `CHECKPOINT: <milestone> — <completed work> — <verification result> — <next action>`. Finish with changes and files, build status, tests actually run, limitations, remaining work and the next milestone. State exactly what was blocked. Never invent an emulator observation, benchmark or passing test.

## BBC reference: what exists

`README.md` and `Makefile` describe a BBC Micro B build. Inspect the tool paths first: they refer to local installations. Even target discovery invokes `png2bbc -l gfxscript`. `make` builds `panic.ssd`; `make run` invokes BeebEm; `make sound` assembles the standalone `sound.ssd`. The original `make clean` deletes root `*.BIN` and `*.PAK` files. Check for user files before using it.

`png2bbc` slices `RES/TILE.PNG` according to `gfxscript`. `pucrunch` packs two tile banks for `$0E00`. BeebAsm runs `intro.asm`, `panic.asm` and `title.asm` in that order, starting from `RES/BLANK.SSD`. The loader presents the story, run menu, key definitions and credits, loads `TITLE` and runs `CODE`. The BASIC loader and the in-game title loop serve different purposes.

`panic.asm` includes `memory.asm` first. `relocate` runs from the image loaded at `$1900`, patches key definitions, relocates code to `$0100`, configures hardware and enters `mainEntryPoint`. Follow `drawTitle`, `setupPlayer`, `gameLoop` and `gameOver`. Check active conditional assembly: major blocks in `hardware.asm` are disabled. The live IRQ is in `memory.asm`.

### Conversion map

The middle columns describe the BBC source. The last two columns recommend work in dependency order: P0 foundation, P1 playable room, P2 complete game, P3 presentation and release.

| File or subsystem | Current responsibility | BBC dependency | C64 approach | Priority |
| --- | --- | --- | --- | --- |
| `Makefile`, `intro.asm`, `title.asm`, `RES/LOADER`, `RES/LOADSCR.BIN` | Disk assembly, menu, credits and loading picture | DFS, BBC BASIC, MOS, `$3000` image | Bootstrap a PRG first; reproduce the loader experience and credits before release | P0/P3 |
| `panic.asm`, `hardware.asm` | Startup, main loop, title, restart, palette | Relocation, CRTC, ULA, VIA, machine patches | Retain update order; replace startup and hardware access | P0 |
| `memory.asm`, `unpack.asm` | Zero page, IRQ, tables, packed tile decoding | Fixed addresses, ADC, VIA timers, OS assumptions | Allocate new storage; replace IRQ; verify decompressed bytes before reusing decoder | P0 |
| `leveldata.asm`, `screen.asm` | Room records, exits, tile runs, effects and spawns | Screen pointers, palette writes and tile unpacking | Preserve room IDs and decode into a logical tile grid before rendering | P1 |
| `gfxscript`, `RES/TILE.PNG`, `tiles.asm`, `drawing.asm` | Asset slices, tile flags, pixel and box plotting | Mode 2 block/line packing and address tables | Generate VIC-II glyphs, colours and metatiles; retain logical tile queries | P1 |
| `sprites.asm`, `snowflakes.asm` | Masking, flipping, background restoration and snow windows | Software plotting into screen RAM | Hardware actors; test character overlays for flakes and transient effects | P1 |
| `keys.asm`, `player.asm`, `collision.asm` | Action flags, movement states, exits, rectangle tests | VIA, ADC, patched operands, redraw calls | CIA input feeding existing flags; keep state transitions and hit boxes | P1 |
| `rope.asm`, `enemy.asm`, `shoggoth.asm` | Hooks, climbing, enemy motion and final encounter | Direct drawing, erase routines and mutable data | Preserve state machines; separate simulation from compositing | P2 |
| `items.asm`, `inventory.asm`, `gems.asm` | Pickups, selection, gem placement | Sprite offsets and fixed collision patch | Keep item bits and button edges; resolve patches to named grid locations | P2 |
| `HPandSan.asm`, `panels.asm`, `text.asm`, `dyntext.asm` | Energy, panels, font and temporary messages | `$7800`, OS font, pixel writes | Recompose HUD with custom glyphs. `panic.asm` embeds panels directly; `panels.asm` is separate | P2 |
| `sound.asm`, `soundtest.asm` | Note requests, envelopes, standalone sound test | PSG writes via VIA, interrupt timing | Map cues to SID voices; provide a repeatable cue test | P2 |

## Current C64 implementation

Run `make c64`, `make test`, `make replay` and `make video` in the repository root. See `c64/README.md` for dependencies, the implemented memory layout and open verification work. The current port uses multicolour bitmap mode, a source adapter and a bundled 6502 assembler. Keep the BBC routines and assets authoritative. The local CPU harness shares the assembler opcode table and cannot validate the VIC-II, CIA or SID hardware. Its assisted replay replenishes energy. Keep this separate from a normal playthrough.

## Proposed C64 build and layout

These paths, tools and targets are **proposals**. Check the tree before using them. Keep BBC sources in place. Put native code in `c64/`, hand-edited derivatives in `c64/art/`, converters in `tools/`, regression fixtures in `tests/` and disposable products in `build/c64/`. Create directories only when needed. Generate shared data from one authoritative source; avoid maintaining two independent level sets.

Prefer GNU Make, **64tass**, a deterministic Python 3 asset converter and VICE **x64sc** on Linux. Document versions and any PNG dependency. 64tass supports direct address placement, expressions, binary inclusion and assembly-time checks without a separate link step. ACME is a viable alternative; ca65/ld65 would require a segment/linker configuration and Kick Assembler adds a JVM dependency. Demonstrate a concrete benefit before changing tools. Defer compression until the map shows a need; verify any pucrunch format and destination against the runtime decoder. Use VICE `c1541` for later D64 packaging.

Translate BeebAsm `&` hex to `$`, `ORG` to `* =`, `EQUB`/`EQUW` to `.byte`/`.word`, `INCLUDE`/`INCBIN` to `.include`/`.binary` and `LO`/`HI` to explicit low/high-byte expressions. Review local scopes, colon-separated instructions, operator precedence, branch ranges, conditionals, `SKIPTO`, `GUARD` and `SAVE` manually. Compare emitted tables byte for byte. Keep BBC tool discovery out of C64-only builds.

| Proposed command | Acceptance criterion |
| --- | --- |
| `make bbc` | Builds the reference `panic.ssd` through the original pipeline |
| `make c64` | Produces a bootable `build/c64/panic.prg` and a symbol/memory listing |
| `make run-c64` | Boots that PRG in PAL x64sc |
| `make debug-c64` | Starts x64sc with matching monitor symbols and debugging enabled |
| `make test` | Runs deterministic asset, room and available emulator checks; reports missing checks explicitly |
| `make clean` | Revised target removes only known generated products; protect originals and user files |

## Graphics: prove the layout in Base Camp

The BBC display has a **128 × 192 logical playfield**: 8 × 12 tiles of 16 × 16, bracketed by two 128 × 32 panels. `tiles.asm:getTile` subtracts 32 from Y. Preserve those world coordinates, tile flags, exit thresholds and collision rectangles. The complete 256-line composition cannot fit unchanged into the standard 200-line C64 display.

**First prototype:** use multicolour character mode with a custom character set. Map a tile to 4 × 2 cells, each containing 4 × 8 multicolour pixels. The room uses 32 × 24 cells, leaving eight columns for a side panel and one row for text. Test labels, energy, inventory and legibility before adopting this layout. Put the Y offset, sprite origin, horizontal doubling and ninth sprite X bit in one coordinate transform. Never crop the room or change physics to fit the HUD.

- Budget 256 glyphs per 2 KiB character set. Deduplicate tile quadrants, including flipped variants. Reserve space for text, rope segments, snow and altered cells; count the worst room. Track modified cells so erasing an effect restores the correct tile, item and overlay.
- In multicolour text mode `$D021`–`$D023` supply shared colours. Colour RAM bit 3 selects multicolour per cell; the local colour is limited to indices 0–7. Use high-resolution cells for type and thin details where suitable. Reject unrepresentable cells during conversion and identify their source coordinates.
- Standard high-resolution text offers two colours per cell. Extended background mode gives four background choices but only 64 glyphs. High-resolution bitmap gives two colours per 8 × 8 cell; multicolour bitmap gives a shared background plus three local colours per 4 × 8 cell. Both cost an 8 KiB bitmap allocation plus attributes. Consider bitmap for the loading picture or if measured glyph pressure justifies it. Try a raster split for a separate HUD palette only if simpler layouts fail timing or readability tests.
- Prefer hardware sprites for the player and mobile enemies. A sprite is 24 × 21 high-resolution pixels or 12 × 21 multicolour pixels, with two shared multicolours and one individual colour. Inspect visible bounds inside each 16 × 16 source frame. Redraw or combine sprites where needed; never silently truncate a frame. Keep the feet, hook and contact points aligned across animation frames.
- Budget eight simultaneous sprite channels, including layers, icicles and boss pieces. Test overlap, foreground priority, clipping and same-line demand. Multiplex only across separated raster bands with measured setup time. Use tile composition for large static portions of the Shoggoth if needed. VIC-II collision latches cannot replace the game's collision tests.

### Art direction and conversion checks

Use `RES/TILE.PNG` (128 × 208 RGBA) and the slice definitions in `gfxscript` as references. Keep the player transparency key `#404040` separate from opaque `#000000`. Preserve tile-bank colour 8's green, red and magenta changes from `screen.asm:handlePalette`. Assign semantic colours per room; changing a shared register must not recolour an unrelated actor, clue or HUD element.

Use the full 16-colour palette across scenes. Trial these ramps within the mode's limits:

| Scene | Palette and visual purpose |
| --- | --- |
| Base Camp and wasteland | Blue `$6`, light blue `$E`, cyan `$3`, white `$1`. Cut clean snow edges against distant blue ridges and keep flakes visible. |
| Rock, ice and caves | Black `$0`, dark grey `$B`, grey `$C`, light grey `$F`. Dither recesses sparingly; outline climbable edges and hook points. Preserve darkness until the torch applies. |
| Catacombs and hell | Purple `$4` and light red `$A` for unnatural light; brown `$9`, red `$2` and orange `$8` for heat. Separate the Shoggoth silhouette from the wall. |
| Actors, items and HUD | Green `$5`, light green `$D` and yellow `$7` as accents. Keep gem colours distinct, rope continuous, lettering crisp and damage flashes local. |

Compare matching BBC and C64 captures at intended pixel aspect ratio. Check silhouettes, animation, foreground depth, panel readability, title typography and loading art. Require gameplay objects to remain recognisable without relying on colour alone.

## Hardware and memory contract

Target a stock 64 KiB 6510 machine, VIC-II, both CIAs and either SID revision. No required expansion, accelerator or cartridge. Start with PAL; plan NTSC from the first timer implementation. Use CIA 1 for keyboard and joystick port 2, preserving shared-line direction and scan state. Keep six configurable actions (left, right, up, down, fire, item) and test simultaneous joystick and keyboard use. Preserve unrelated CIA 2 bits when selecting the VIC bank.

**Provisional allocation, inclusive addresses.** Confirm with a listing before treating any range as available. `memory.asm` starts at `$0000` and places code in page one. On the C64, `$0000/$0001` are the 6510 data direction and banking ports. Reassign `LZPOS` and all other zero-page storage. Reserve the whole hardware stack.

| Range | Proposed use and constraints |
| --- | --- |
| `$0000–$0001` | CPU ports; document every banking change and restore mapping as required |
| `$0002–$00FF` | Allocate named zero-page ranges after auditing loader, KERNAL, IRQ and decoder use |
| `$0100–$01FF` | Stack only; measure maximum depth including interrupt entry |
| `$0200–$07FF` | Protect system workspace, soft vectors and default screen during startup |
| `$0800–$3FFF` | Reserve `$0800`; BASIC stub at `$0801`, bootstrap and resident program |
| `$4000–$7FFF` | VIC bank 1, selected through CIA 2 `$DD00`; configure `$D018` for the active screen and graphics |
| `$4000–$43FF` | Screen matrix; sprite pointers at `$43F8–$43FF` |
| `$4400–$47FF` | Staging or spare screen; update pointers if switching screens |
| `$4800–$4FFF` | 2 KiB aligned custom character set |
| `$5000–$5FFF` | 64 sprite blocks of 64 bytes, addressed relative to the VIC bank |
| `$6000–$7FFF` | Optional aligned bitmap or alternate graphics storage; never use both simultaneously |
| `$8000–$9FFF` | Level tables and assets; assume no cartridge mapping |
| `$A000–$BFFF` | Optional packed data or additional code in RAM beneath BASIC; bank out BASIC before reading |
| `$C000–$CFFF` | Mutable state, room grid, decompression workspace; prove live ranges do not overlap |
| `$D000–$DFFF` | Keep I/O visible for VIC-II `$D000`, SID `$D400`, colour RAM `$D800–$DBE7` (1,000 cells), CIA 1 `$DC00` and CIA 2 `$DD00` |
| `$E000–$FFFF` | KERNAL initially visible. If disabled, provide RAM NMI/reset/IRQ vectors at `$FFFA–$FFFF` and safe handlers before switching |

Choose and document IRQ ownership: KERNAL dispatch via `$0314/$0315` or direct hardware vectors with ROM out. Initialise and acknowledge enabled VIC/CIA sources, protect registers, preserve stack balance and handle NMI during banking. Assert segment bounds, alignment, pointer ranges, zero-page allocations and asset sizes at assembly time. Check load, relocation and decompression overlap as well as final addresses.

### Assembly conventions

Use documented NMOS 6510 instructions, `$` hex, named hardware registers and bit masks. Undocumented opcodes require explicit approval and a tested justification. Keep established labels where practical; scope local branches. Document inputs, outputs, A/X/Y and flag clobbers, scratch storage, stack use, interrupt safety and cycle limits for externally used routines. Keep IRQ scratch separate from foreground temporaries.

Preserve carry-sensitive sequences and table indexing. Check indexed loads and branches for page crossings, indirect JMP page wrap and zero-page pointer boundaries. Keep self-modifying operands in writable RAM, name patch sites, document their lifetime and prevent IRQ races. Explain and measure each non-obvious optimisation. Never copy absolute BBC patches blindly: `gems.asm` writes `$0A56`, `shoggoth.asm` modifies `screen40DataEx`, and `player.asm` unwinds six stack bytes on the final exit. Preserve the effects safely when call depth or layout changes.

## Simulation, timing and SID

The BBC's 2 MHz 6502 code has a smaller CPU budget on a roughly 1 MHz C64. In `memory.asm`, vertical sync updates sound and starts a timer; the timer advances `irqCounter`. In `panic.asm`, `unused1` alternates player and enemy updates while rope, damage and messages run on the main loop. Measure actual BBC cadence before setting rates. Keep simulation order and real-time durations independent of presentation. Aim for stable 50 Hz PAL output; use a rate accumulator on approximately 60 Hz NTSC and verify elapsed time, input edges and animation.

For a common PAL VIC-II, 312 × 63 = 19,656 gross cycles per frame. Subtract badline stalls, sprite DMA and IRQ overhead before budgeting code. Recalculate for the tested NTSC revision. Measure peak scenes, including snow, multiple enemies, rope and boss effects. Check raster deadlines with VICE breakpoints or temporary border markers; reject visible tearing, unintended flicker and unstable splits.

Record budgets using `scene | video standard/chip | subsystem | bytes/range | typical cycles | peak cycles | available cycles | margin | measured/estimated | method`. Include the interrupt, rendering, logic and sound costs. Confirm memory from listings and runtime high-water marks.

`sound.asm:updatesound` consumes requests for three tone channels and noise with pitch and volume envelopes. Translate cue intent to three SID voices. Keep cue triggers and lengths. Define deterministic priorities and voice stealing; preserve critical damage, pickup and puzzle feedback over ambience. Derive SID frequencies from the selected clock, tune waveform, ADSR, noise and pulse-width modulation per cue, and test gate retriggers. Compare 6581 and 8580 with filters enabled and disabled. Use `soundtest.asm` as a reference for isolated playback. Extra music or ambience requires scope approval and measured headroom.

## Regression checklist

Capture BBC inputs, elapsed ticks, screenshots and state at repeatable checkpoints. Replay equivalent actions in x64sc. Use symbols, watchpoints and memory dumps to compare logical state separately from pixels. Record emulator versions, video standard, SID model and any unavailable hardware tests.

- [ ] Boot from a clean build; exercise story, credits, key redefinition, title, start, death and restart. Check initial energy (28), inventory, rope, item restoration and boss reset.
- [ ] Decode `mapData` as eight-byte records: tile bank/text, layout/flip, effects/item/enemy flags, N/S/E/W exits and reset flags. Check masks against `screen.asm`, including `$E0` and `$1F`. Distinguish screen IDs from shared `screenTable` layouts. Include title 0, Base Camp 1 and congratulations 49. Exclude `IF FALSE` rooms. Compare every active exit, blocked edge, mirrored tile and spawn.
- [ ] Test walking, falling, ladders, scenery climbing, firing and climbing ropes. The state jump table dispatches routines; do not infer a jump action from its name. Check original movement timing, edge contacts, rope length, hookable surfaces, attachment delay, cancellation and restoration behind the rope.
- [ ] Check enemy paths, animation, collision rectangles, damage delays, health pickups and game over. `HPandSan.asm` disables the separate sanity-loss bar with `IF 0`; preserve the active eerie room cue in `screen.asm`. Do not introduce a second resource without approval.
- [ ] Verify inventory cycling, press/release debouncing, torch visibility, red and blue gem placement, opened passage, four Elder Sign pieces and the downward gate in room 41. Exercise snow windows, darkness, palette changes and transient text.
- [ ] In room 45 check icicle stun, sign drops, recovery timing, all four pieces, melting, right exit and congratulations screen 49. Verify a fresh game afterwards.
- [ ] Compare corresponding scenes and audio cues on PAL and NTSC. Automate boot, room decoding and deterministic state checks where possible. Test the packaged game on real hardware when available; report emulator-only coverage explicitly.

## Milestones and exit criteria

Each phase depends on the preceding verified work unless indicated. Keep the first playable slice in Base Camp until movement, rendering and timing agree with the reference. Use the conversion map above for the related BBC files.

| Phase | Deliverable and source anchors | Verify before advancing |
| --- | --- | --- |
| 0. Reference | Trace `panic.asm`, `leveldata.asm`, `RES/LOADER` and capture BBC behaviour | Record tool versions, boot path, Base Camp capture, inputs and timing; flag missing evidence |
| 1. Bootstrap | Add isolated C64 build and PRG entry, retaining `Makefile` BBC behaviour | Clean build boots twice in x64sc and reproduces the same PRG bytes |
| 2. Hardware | Replace `memory.asm` layout and BBC startup/IRQ | Listing passes bounds checks; stable frame counter, stack and interrupt returns |
| 3. Room | Convert `gfxscript` slices and `screen.asm` decoding for Base Camp | All 96 logical tiles match; screen, snow, HUD and palette fit measured limits |
| 4. Player | Connect `keys.asm`, `player.asm` and actor artwork | Keyboard and port 2 drive the same state; compare position, cadence and animation |
| 5. Traversal | Adapt `tiles.asm`, `collision.asm`, `rope.asm` and adjoining exits | Replay blocked movement, falls, hooks, climbs and room crossings without visual debris |
| 6. Interactions | Port enemies, inventory, items, gems, energy and messages | Compare pickup, damage, puzzle and restart traces in representative rooms |
| 7. Progression | Complete `leveldata.asm` coverage and `shoggoth.asm` | Verify active room graph and play from start to congratulations without bypasses |
| 8. SID | Map `sound.asm` cues and create isolated tests; can begin after phase 2 | Compare triggers and durations on both SID models, including simultaneous requests |
| 9. Presentation | Finish artwork, panels, loader, title and credits | Paired captures show enhanced depth and legibility; verify all original credits |
| 10. Performance | Profile integrated worst cases on PAL and NTSC | Record peak budgets and timing comparisons; fix overruns and display faults |
| 11. Release | Rebuild PRG, package D64, document exact build and execution commands | Cold-boot both products, run the checklist and report real-hardware coverage and rights status |

**Done** means a reproducible native game for standard C64 hardware, with complete playable content, preserved difficulty and attribution, visibly enhanced VIC-II graphics, recognisable SID cues, stable performance, documented PAL/NTSC results and no known progression blockers. Keep outstanding validation explicit. A successful assembly alone does not establish playability.

Once the C64 conversion is complete, record gameplay from the final build as an MP4 video. Verify that the video plays and include its path in the release report.
