"""Build the native Mountain Panic conversion from Dave Footitt's BBC sources."""

from pathlib import Path
import json
import assets
import whiteout
import undertow
from psid import psid
from asm import assemble
from port import game
from disk import disk

out = Path("build/c64")
out.mkdir(parents=True, exist_ok=True)
src = (
    "\n".join(game())
    + "\n"
    + Path("c64/display.asm").read_text()
    + Path("c64/actors.asm").read_text()
)
blobs = {}


def block(label, b):
    global src
    src += "\n." + label + "\n"
    blobs[label] = bytes(b)


def pointers(name, values):
    block(name + "Lo", [x & 255 for x in values])
    block(name + "Hi", [x >> 8 for x in values])


loading, title_inks = assets.title()
src += "\n.codeEnd\nORG $2a00\n"
block("titleInks", title_inks)
src += "ORG $3000\n"
block("mountain", assets.mountain())
src += "ORG $4800\n"
block("spriteData", assets.sprites())
src += ".spritesEnd\nORG $5b80\n" + Path("c64/whiteout.asm").read_text()
tracks, pitches = whiteout.score()
pointers("pitch", pitches)
for label, track in zip(("bassLine", "iceLine", "leadLine"), tracks):
    block(label, track)
src += ".musicEnd\nORG $6000\n"
block("loading", loading)
src += "ORG $8000\n"
block("art", b"".join(assets.tile(i // 2, i % 2) for i in range(41)))
pointers(
    "tile", [0x8000 + i * 80 for i in range(41)] + [0x3000 + i * 80 for i in range(56)]
)
pointers("bitmap", [0x6000 + i // 8 * 640 + i % 8 * 32 for i in range(96)])
pointers("screen", [0x4400 + i // 8 * 80 + i % 8 * 4 for i in range(96)])
pointers("row", [0x6000 + i * 320 for i in range(25)])
pointers("freq", [round(85 * 2 ** (i / 48) * 16777216 / 985248) for i in range(256)])
src += "ORG $9300\n"
block("font", assets.font())
pointers("glyph", [0x9300 + i * 8 for i in range(len(assets.alphabet))])
strings = assets.labels()
block("padding", [(40 - len(s)) // 2 for s in strings])
src += "ORG $9600\n"
data = bytearray()
addresses = []
for s in strings:
    addresses.append(0x9600 + len(data))
    data.extend(assets.alphabet.index(c) for c in s.upper())
    data.append(255)
block("messages", data)
pointers("strings", addresses)
src += Path("c64/undertow.asm").read_text()
(low, high), pitches = undertow.score()
pointers("driftPitch", pitches)
block("tide", low)
block("beacon", high)
src += ".end\n"
(out / "linked.asm").write_text("; Original BBC Micro game by Dave Footitt\n" + src)
mem, s = assemble(src, blobs)
assert (
    s["boot"] == 2061
    and s["zpEnd"] <= 256
    and s["codeEnd"] <= 0x2A00
    and s["spritesEnd"] <= s["musicInit"]
    and s["musicEnd"] <= 0x6000
    and s["end"] <= 0xA000
)
assert s["screenTable"] - s["mapData"] == 400
prg = b"\x01\x08" + mem[0x801 : s["end"]]
(out / "panic.prg").write_bytes(prg)
(out / "symbols.json").write_text(json.dumps(s, indent=2))
(out / "panic.vs").write_text(
    "".join(f"al C:{a:04x} .{k}\n" for k, a in s.items() if not k.startswith("_"))
)
print(
    len(prg),
    "bytes",
    {k: hex(s[k]) for k in ["zpEnd", "boot", "codeEnd", "spritesEnd", "end"]},
)
(out / "panic.d64").write_bytes(disk(prg))
(out / "whiteout.sid").write_bytes(psid(mem, s["musicInit"], s["musicPlay"], s["musicEnd"], b"Whiteout"))
(out / "undertow.sid").write_bytes(psid(mem, s["driftInit"], s["driftPlay"], s["end"], b"Undertow"))
