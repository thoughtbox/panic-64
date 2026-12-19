# Mountain Panic for Commodore 64

**Original BBC Micro game by Dave Footitt** (2013)<br>
**Original artwork by Roger Coe and Chris Hogg**<br>
**Commodore 64 conversion by Tor 'Looks Legit' Houghton**<br>
The C64 conversion was made using GPT-6.3 Astra (High).

Antarctica, 1931. You wake at Base Camp to find your companions missing. A scrap of paper in the tent shows four stars. Follow their trail across the ice, find the grappling rope and descend into the caves.

[![Animated gameplay showing the explorer walking past the tent at Base Camp under falling snow](docs/gameplay.gif)](docs/gameplay.mp4?raw=true)

[Download the opening route (MP4)](docs/gameplay.mp4?raw=true) (49 seconds, silent) · [Compare the first C64 graphics with the revised palette](docs/comparison.png)

The clip follows the explorer from Base Camp to the first rope pickup and the cave entrance. The PAL test harness reconstructs the picture from the running program’s bitmap, colour and sprite memory. The silent recording omits the [SID music](#sid-music) and sound effects.

## What changed for the C64

The conversion builds on Dave Footitt’s original 6502 code. It reads the room layouts directly from [leveldata.asm](leveldata.asm) and reuses the routines for movement, rope climbing, enemies, inventory, the gem puzzle and the Shoggoth encounter. The original BBC assembly and [artwork](RES/) remain in the repository.

- **Graphics.** The VIC-II version uses all 16 colours across the title and rooms. Blue and cyan shade the ice, amber picks out the tent, and the caves, catacombs and abyss each have their own stone colours. Layered hardware sprites add detail to the explorer’s goggles and gloves.
- **Display.** The full 128 × 192 logical playfield fits beside a new panel for energy, the selected item, Elder Signs and room number. The bottom line displays locations and pickup messages.
- **Music.** The [original SID soundtrack](#sid-music) features *Whiteout* on the title screen and *Undertow* during gameplay.
- **Controls.** The C64 version supports six configurable keys and a joystick in port 2.

## SID music

Two original tracks accompany the C64 conversion. On the title screen, *Whiteout* builds from a low double pulse into a three-voice arrangement with a wavering melody. At Base Camp, *Undertow* takes over with a slower 6/8 rhythm, triangle bass and a bell-like pulse melody.

During play, one SID voice stays free for footsteps. Rope, damage and pickup sounds briefly interrupt the bass or melody. Each part returns on its next note.

## Build and play

Install GNU Make, Python 3.10 or later and Pillow. Run the following command from the repository root.

```sh
make c64
```

This creates `build/c64/panic.prg` and a 35-track disk image, `build/c64/panic.d64`. The build also exports both tracks as `build/c64/whiteout.sid` and `build/c64/undertow.sid`. The C64 build includes its own assembler and asset converter.

With VICE installed, run `make run-c64` for PAL or `x64sc -ntsc -autostart build/c64/panic.prg` for NTSC. To play from the disk image, attach it to drive 8, enter `LOAD"*",8,1` and then `RUN`.

At the title screen, press **R** or fire to start, **S** for the story, **C** for credits or **D** to redefine the keys.

| Action | Keyboard | Joystick in port 2 |
| --- | --- | --- |
| Walk | A / D | Left / right |
| Climb | W / S | Up / down |
| Fire | Space | Fire button |
| Cycle items | Press and release I | Use I on the keyboard |

**Using the rope.** Select the rope, face a hook point and fire. Once the hook catches, press up to grab the rope, move towards the hook and press up again to climb onto the ledge.

## Verification

`make test` passed in the local 6510 instruction harness. It checks all 50 screens, including the title and ending, along with sprite silhouettes, controls, puzzles, the final encounter and restart. It also checks that the program on the disk matches the standalone PRG.

The assisted replay (`make replay`) visited 45 rooms and reached the congratulations screen with seven energy refills supplied by the test. **An unassisted win, VICE testing and real C64 testing remain open.**

See the [C64 technical notes](c64/README.md) for the memory map, PAL and NTSC timing estimates, test coverage and instructions for recording gameplay with `make video`.

## The original BBC Micro game

Dave Footitt began work on *Mountain Panic* in 2008 and completed it in 2013. It was released on physical disk in a box with cover art. He later shared the source to preserve the game. In his original README, Dave wrote:

> It was very much a labour of love but with time at such a premium it became a real struggle to finish.

To build the BBC Micro version, set the paths to [BeebAsm](https://github.com/stardot/beebasm), [png2bbc](https://github.com/dave-f/png2bbc) and [pucrunch](https://github.com/dave-f/pucrunch) in the [Makefile](Makefile). Run `make bbc` to produce `panic.ssd` for a BBC Micro emulator.

Many thanks to Roger Coe and Chris Hogg for the artwork, and to Dave Moore and Pete Edwards for their tireless enthusiasm. The [original loader](RES/LOADER) contains the full credits and acknowledgements.
