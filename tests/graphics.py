"""VIC memory checks for Dave Footitt's Mountain Panic, with art by Roger Coe and Chris Hogg."""

from machine import Machine, root, sym
from assets import pixel, tile


m = Machine()
m.run("menu")
data = (root / "panic.prg").read_bytes()
p = sym["titleInks"] - 2049 + 2
assert m.m[0x4400:0x46F8] == data[p : p + 760]
assert m.m[0xD800:0xDAF8] == data[p + 760 : p + 1520]


def row(ptr, y):
    offset = 0x4000 + ptr * 64 + y * 3
    return [b >> shift & 3 for b in m.m[offset : offset + 3] for shift in (6, 4, 2, 0)]


def pair(ptr, y):
    return (row(ptr, y) + row(ptr + 1, y))[:16]


for pose in range(7):
    for y in range(16):
        mask = [pixel(16 * pose + x, 48 + y) != 8 for x in range(16)]
        base = 32 + 4 * pose
        assert list(map(bool, pair(base, y))) == mask
        for ptr in (base, base + 50):
            assert pair(ptr, y) == pair(ptr + 2, y)[::-1]
        assert all(not c or mask[x] for x, c in enumerate(pair(base + 50, y)))

for pose in range(5):
    for y in range(16):
        ptr = 60 + pose * 2
        assert row(ptr, y) == row(ptr + 1, y)[::-1]
        assert list(map(bool, row(ptr, y))) == [
            bool(pixel((pose % 4) * 16 + x, 64 + 16 * (pose // 4) + y))
            for x in range(2, 14)
        ]

for n in range(20):

    def unpack(flip):
        t = tile(n, flip)
        result = []
        for y in range(16):
            pixels = []
            for x in range(16):
                cell = y // 8 * 4 + x // 4
                shift = 6 - 2 * (x % 4)
                pixels.append(
                    (t[cell * 8 + y % 8] >> shift & 3, t[64 + cell], t[72 + cell])
                )
            result.append(pixels)
        return result

    pixels = unpack(False)
    assert unpack(True) == (
        pixels[::-1] if n in (0, 8, 16) else [r[::-1] for r in pixels]
    )

colours = set(m.render().getdata())
m.start()
for room in range(50):
    m["playerScreen"] = room
    m["playerInventory"] = 255
    m.call("drawScreen")
    m.call("actors")
    assert m.m[0xD015] & 15 == 15
    for i in range(8):
        if m.m[0xD015] & (1 << i):
            assert 32 <= m.m[0x47F8 + i] < 110
    colours.update(m.render().getdata())
assert len(colours) == 16, colours
print(
    "Title colours, 20 tile flips, 7 player masks, 5 enemy masks and 16 VIC colours passed"
)
