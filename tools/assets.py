"""VIC-II conversion of Mountain Panic by Dave Footitt. Art by Roger Coe and Chris Hogg."""

import re
from pathlib import Path
from PIL import Image

sheet = Image.open("RES/TILE.PNG").convert("RGB")


def pixel(x, y):
    r, g, b = sheet.getpixel((x, y))
    if r == 64:
        assert (r, g, b) == (64, 64, 64)
        return 8
    assert {r, g, b} <= {0, 255}
    return (r + 2 * g + 4 * b) // 255


def pack(p):
    a, b, c, d = p
    return 64 * a + 16 * b + 4 * c + d


# Shade codes 1..3 are ordered from shadow to highlight. Code zero is
# background. The VIC can change these three inks once per 4 by 8 cell.
ICE = (6, 14, 3)
FROST = (14, 3, 1)
SNOW = (3, 15, 1)
CANVAS = (9, 8, 7)
BONE = (11, 15, 1)
# $f in the first screen nibble selects a room-dependent stone ramp.
STONE = (15, 0, 0)
CARVING = (15, 1, 0)
THORNS = (15, 2, 0)


def bitmap_tile(shade, inks):
    bitmap, screen, colour = [], [], []
    for j in range(8):
        x, y = j % 4 * 4, j // 4 * 8
        shadow, mid, light = inks(x, y)
        screen.append(shadow * 16 + mid)
        colour.append(light)
        for dy in range(8):
            values = [shade(x + i, y + dy) for i in range(4)]
            assert all(0 <= v <= 3 for v in values)
            bitmap.append(pack(values))
    return bytes(bitmap + screen + colour)


def tile(n, flip):
    if n == 20:
        return bitmap_tile(lambda x, y: 0, lambda x, y: FROST)

    def source(x, y):
        if not (0 <= x < 16 and 0 <= y < 16):
            return 0
        return pixel(n % 8 * 16 + x, n // 8 * 16 + y)

    def inks(x, y):
        if n in (1, 3):
            return CANVAS
        if n in (2, 19) and y < 8:
            return SNOW
        if n in (4, 5, 6):
            return (14, 3, 1) if n == 4 else (3, 15, 1)
        if n == 2:
            return ICE
        if n in (8, 9, 10, 16, 19):
            return STONE
        if n == 11:
            return CARVING
        if n in (12, 15):
            return THORNS
        if n in (13, 14):
            return (6, 14, 1)
        if n == 18:
            return BONE
        return FROST if n in (0, 17) else ICE

    def shade(x, y):
        c = source(x, y)
        left = source(x - 1, y)
        above = source(x, y - 1)
        if n in (2, 19) and y < 8:
            # A continuous windward lip and a broken blue seam underneath.
            if y < 2 and not c:
                return 0
            if y < 4:
                return 3
            if y == 4:
                return 2 if c == 6 else 3
            return 1 if y == 6 or (y == 5 and c == 6) else 2
        if n in (2, 4, 5, 6):
            # Glacier facets are periodic at tile boundaries. Keep the blue
            # handholds of the ice wall distinct from decorative fractures.
            if n == 4 and c != 7:
                return 1 if c == 4 else 2
            if n == 6 and c == 6:
                return 1
            if n == 2:
                # Translucent ice below the snow cap. Tapered vertical
                # inclusions break up the long runs of floor.
                depth = (1, 2, 2, 1, 2, 4, 3, 2, 3, 3, 2, 1, 0, 1, 3, 2)[x]
                if y < 9 + depth:
                    return 3
                if y < 12 + depth:
                    return 2
                return 1
            if n == 4 and 3 <= x < 13 and 4 <= y < 12:
                return 3
            if (x, y) in ((1, 10), (2, 9), (12, 2), (11, 3), (10, 4)):
                return 1
            return (
                2
                if (x, y)
                in ((0, 10), (1, 9), (2, 8), (3, 8), (12, 3), (13, 2), (10, 5))
                else 3
            )
        if n == 9 or (n in (16, 19) and y >= 8):
            # Two offset courses. Mortar follows the old broken rock face.
            u = (x + (5 if y >= 8 else 0)) % 16
            v = y % 8
            seam = (0, 1, 1, 0, 0, 0, 15, 15)[v]
            if u == seam or v == 7:
                return 0
            if v == 0 or u == (seam + 1) % 16:
                return 3 if c and u < 12 else 2
            if v >= 6 or u == (seam - 1) % 16:
                return 1
            if v == 1 and c == 7 and u < 9:
                return 3
            return 1 if not c or (v > 3 and u > 9) else 2
        if not c:
            return 0
        if n in (1, 3):
            # Amber canvas, shaded seams and snow along the tent ridge.
            if c == 4:
                return 1
            if c == 2:
                return 2 if not above or not left else 1
            return 3 if c == 7 or (x + 2 * y) % 13 < 4 else 2
        if n == 0:
            return 1 if c == 4 or x > 10 else 3 if c == 7 and x < 9 else 2
        if n == 17:
            return 1 if c == 4 else 3 if c == 7 or not left else 2
        if n == 18:
            return 1 if not source(x, y + 1) else 3 if not above or x + y < 12 else 2
        if n in (13, 14):
            return 3 if c == 7 else 2 if not left or not above else 1
        if n in (12, 15):
            return 3 if c == 3 and (not left or y < 2) else 1 if c == 1 else 2
        if n == 7:
            return 2 if not above else 1
        if c == 3 or not above:
            return 3
        return 1 if c == 2 or not source(x, y + 1) else 2

    def coords(x, y):
        if flip:
            if n in (0, 8, 16):
                y = 15 - y
            else:
                x = 15 - x
        return x, y

    return bitmap_tile(
        lambda x, y: shade(*coords(x, y)), lambda x, y: inks(*coords(x, y))
    )


def mountain():
    """A moonlit ice shelf, two ridgelines and a recessed foreground."""
    import random

    rng = random.Random(1931)

    def chain(points):
        result = []
        for (x, y), (u, v) in zip(points, points[1:]):
            result += [round(y + (v - y) * i / (u - x)) for i in range(u - x)]
        return result

    far = chain(
        [
            (0, 58),
            (12, 35),
            (16, 39),
            (22, 29),
            (26, 43),
            (30, 40),
            (46, 64),
            (61, 47),
            (66, 50),
            (82, 19),
            (86, 26),
            (88, 24),
            (98, 43),
            (104, 38),
            (114, 53),
            (120, 47),
            (128, 60),
        ]
    )
    near = chain(
        [
            (0, 57),
            (16, 77),
            (31, 64),
            (42, 72),
            (56, 52),
            (62, 63),
            (70, 61),
            (94, 84),
            (110, 54),
            (114, 61),
            (118, 56),
            (128, 70),
        ]
    )
    stars = {(rng.randrange(128), rng.randrange(53)) for _ in range(35)}

    def shade(x, y):
        r = (2 * x - 60) ** 2 + (y - 16) ** 2
        if r < 196:
            if (x, y) in [(28, 11), (29, 12), (27, 20), (31, 19), (30, 19)]:
                return 2
            return 3 if r < 154 else 2
        if y < min(far[x], near[x]):
            if (x, y) in stars:
                return 2
            if r < 375 and (x + y) % 2 == 0:
                return 1
            return 0
        if y >= near[x]:
            h = y - near[x]
            if h <= 1 and near[x - 1] > near[x]:
                return 2
            if h < 6 and (x + h) % 5 == 0 and y < 80:
                return 2
            if y < 80 and h < 7 + (x * 7 % 5):
                return 1
            # Wind-polished reflection on the lake, interrupted by floes.
            if 82 <= y <= 90:
                dist = abs(x - 30 - (y * 13 % 7) + 3)
                if dist < (91 - y) * 2 and y % 2 == 0:
                    return 2 if dist < 4 else 1
                if y in (84, 85, 88) and (x + 7 * y) % 53 < 19:
                    return 1
            return 0
        h = y - far[x]
        lit = far[x - 1] >= far[x]
        if h < 2:
            return 3
        if h < 6 + (x * 7 % 5) and lit:
            return 3 if h < 4 else 2
        if h < 7 and (x + y) % 3:
            return 2
        if (x + y // 3) % 13 < 3 and h < 25 and lit:
            return 2
        return 2 if lit and h < 18 and y % 2 == x % 2 else 1

    def inks(x, y):
        if 20 <= x <= 36 and y < 40:
            return (6, 3, 1)
        return (6, 14, 3) if y < 80 else (6, 14, 1)

    data = bytearray()
    for j in range(56):
        ox, oy = j % 8 * 16, j // 8 * 16
        data += bitmap_tile(
            lambda x, y: shade(ox + x, oy + y), lambda x, y: inks(ox + x, oy + y)
        )
    return bytes(data)


# VIC sprite multicolour codes. The private colour varies by character.
# The other two are shared by all sprites on screen.
CLEAR, WHITE, ACCENT, SHADOW = range(4)


def parka(rows, n):
    """Shade the original mask. White snow trim, recessed goggles and gloves."""
    base, extra = [], []
    # Visor and chin follow the vertical bob of the walking frames.
    visor = ("33333", "32123", "33233", "32223")
    for y, row in enumerate(rows):
        coat, trim = [], []
        for x, c in enumerate(row):
            v = (SHADOW, ACCENT, ACCENT, WHITE, SHADOW, ACCENT, ACCENT, WHITE, CLEAR)[c]
            warm = c in (1, 5)
            h = y - (n == 1)
            if n not in (2, 3):
                if c == 4 and h in (0, 1, 2) and x <= 9:
                    v = ACCENT
                if 7 <= x < 12 and 3 <= h <= 6 and c in (0, 5):
                    v = int(visor[h - 3][x - 7])
                    warm = v == ACCENT
                if c == 4 and x <= 4 and 3 <= h <= 9:
                    v = ACCENT
                if c == 6 and h == 8 and x < 6:
                    v = WHITE
            elif c == 6:
                # Rounded hood, with the jacket seam in shadow.
                if y == 0 or y == 7 or (y >= 8 and (x + y) % 9 > 6):
                    v = SHADOW
                elif y == 2 and 5 <= x <= 7:
                    v = WHITE
            if c == 5 and y >= 10:
                v = WHITE
                warm = False
            if c == 1 and y >= 10:
                v = ACCENT
            coat.append(v)
            trim.append(ACCENT if warm else CLEAR)
        base.append(coat)
        extra.append(trim)
    return base, extra


def creature(n, rows):
    def shade(x, y, c):
        if c == 0:
            return CLEAR
        if n in (7, 8):  # penguin beak and feet
            if c == 3 or y >= 14:
                return ACCENT
            return SHADOW if y > 4 and x >= 10 else WHITE
        if n in (9, 10):  # Elder Things
            if c == 3 or (c == 6 and x <= 7):
                return WHITE
            return SHADOW if y > 8 and x > 7 else ACCENT
        # A snowball has a bright cap and a cool crescent on its underside.
        if y >= 12 or (x >= 11 and y >= 8):
            return SHADOW
        if y >= 9 or x >= 10 or x <= 3:
            return ACCENT
        return WHITE if c == 7 or y < 6 else ACCENT

    return [[shade(x, y, c) for x, c in enumerate(row)] for y, row in enumerate(rows)]


def sprites():
    frames = []

    def add(rows):
        width = len(rows[0])
        assert width in (8, 12, 16, 48)
        for start in range(0, width, 12):
            data = bytearray(64)
            for y, row in enumerate(rows):
                for x, v in enumerate(row[start : start + 12]):
                    data[y * 3 + x // 4] |= v << (6 - 2 * (x % 4))
            frames.append(data)

    # Normal and mirrored poses share the same registration for both layers.
    details = []
    for n in range(7):
        rows = [[pixel(n * 16 + x, 48 + y) for x in range(16)] for y in range(16)]
        coat, trim = parka(rows, n)
        add(coat)
        add([r[::-1] for r in coat])
        details.extend((trim, [r[::-1] for r in trim]))

    # The two transparent columns on each side of every enemy allow a single
    # hardware sprite per enemy. Assert that no visible pixel is cropped.
    for n in range(7, 12):
        x, y = (n - 7) % 4 * 16, 64 + (n == 11) * 16
        rows = [[pixel(x + i, y + j) for i in range(16)] for j in range(16)]
        for row in rows:
            assert not any(row[:2] + row[14:])
        art = creature(n, rows)
        add([r[2:14] for r in art])
        add([r[2:14][::-1] for r in art])

    boss = []
    for y in range(64, 80):
        side = [pixel(x, y) for x in range(64, 80)]
        row = side + [pixel(x, y) for x in range(80, 96)] + side[::-1]
        boss.append(
            [
                (
                    CLEAR
                    if not c
                    else (
                        WHITE
                        if c == 3 and y <= 68
                        else SHADOW if c in (4, 5) or (y >= 77 and x % 4) else ACCENT
                    )
                )
                for x, c in enumerate(row)
            ]
        )
    add(boss)

    # Hook, both gem facets, rope coils, rations, lamp, sign and icicle.
    for n, x in enumerate([0, 8, 16, 24, 32, 40, 48, 96]):
        rows = []
        for y in range(8):
            row = []
            for i in range(8):
                c = pixel(x + i, 128 + y)
                if not c:
                    v = CLEAR
                elif n in (1, 4):
                    v = (
                        WHITE
                        if (i, y) in ((2, 1), (3, 1), (1, 2), (2, 2), (2, 3), (4, 4))
                        else SHADOW if i + y >= 10 or (i == 3 and y >= 5) else ACCENT
                    )
                elif n == 2:
                    v = (
                        WHITE
                        if y in (0, 2) or i == 0
                        else SHADOW if y == 7 or i == 7 else ACCENT
                    )
                elif n == 3:
                    # White ration tin with a red cross and crimped lid.
                    if y in (0, 7):
                        v = ACCENT
                    elif (i in (3, 4) and 1 <= y <= 6) or (y in (3, 4) and 1 <= i <= 6):
                        v = ACCENT
                    else:
                        v = WHITE
                elif n == 5:
                    if y == 0 or y >= 6:
                        v = SHADOW
                    elif i in (0, 7) or y in (1, 5):
                        v = ACCENT
                    else:
                        v = WHITE
                elif n == 6:
                    v = WHITE if y < 3 or c == 3 else SHADOW if i > 4 else ACCENT
                elif n == 7:
                    v = WHITE if i == 2 else ACCENT if c == 3 else SHADOW
                else:
                    v = WHITE if c == 7 else SHADOW if c == 4 else ACCENT
                row.append(v)
            rows.append(row)
        add(rows)
    for rows in details:
        add(rows)
    return b"".join(frames)


def title():
    """Filter the BBC Mode 1 dither before resampling to VIC double pixels."""
    raw = Path("RES/LOADSCR.BIN").read_bytes()
    light = Image.new("L", (320, 186))
    light.putdata(
        [
            (0, 155, 255, 68)[(c >> s & 1) + 2 * (c >> (s + 4) & 1)]
            for y in range(36, 222)
            for c in raw[y // 8 * 640 + y % 8 : y // 8 * 640 + 640 : 8]
            for s in (3, 2, 1, 0)
        ]
    )
    art = light.resize((160, 152), Image.Resampling.LANCZOS)
    data = bytearray(8000)
    screen, colour = bytearray(), bytearray()
    for j in range(760):
        x, y = j % 40 * 4, j // 40 * 8
        # Cool blue distance, platinum snow and charcoal around the explorer.
        # Pick the sky highlights per cell, following the windblown snow.
        ramp = (6, 14, 1)
        if y < 24:
            ramp = (6, 3, 1) if y < 16 else (6, 14, 3)
        elif 72 <= y < 144:
            ramp = (6, 14, 1)
            if 24 <= x < 36 and 80 <= y < 96:
                ramp = (11, 12, 1)
            elif 24 <= x < 40 and 96 <= y < 120:
                ramp = (11, 12, 1)
        elif y < 72:
            bright = sum(
                art.getpixel((x + i, y + k)) >= 234 for i in range(4) for k in range(8)
            )
            ramp = (6, 14, 3) if bright < 9 else (6, 3, 1)
        elif y >= 144:
            ramp = (14, 3, 1)
        screen.append(16 * ramp[0] + ramp[1])
        colour.append(ramp[2])
        for dy in range(8):
            row = []
            for dx in range(4):
                value = art.getpixel((x + dx, y + dy))
                row.append(sum(value >= level for level in (44, 122, 206)))
            data[j * 8 + dy] = pack(row)
    return data, screen + colour


# Compact 3x5 face for 40-column multicolour labels.
alphabet = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,'!-+()/?:"
patterns = """00000 25755 65656 34443 65556 74647 74644 34553 55755 72227
11152 55655 44447 57755 57775 25552 65644 25573 65655 34216 72222
55557 55552 55775 55255 55222 71247 75557 26227 71647 71217 55711
74617 34757 71122 75757 75716 00002 00024 22000 22202 00700 02720
24442 21112 11244 71202 02020"""


def font():
    # One scanline of low-contrast relief. Keep the gutter clear at x=3.
    data = bytearray()
    for pattern in patterns.split():
        prev = 0
        data.append(0)
        for d in pattern + "0":
            bits = int(d)
            data.append(
                pack([3 if bits & m else 2 if prev & m else 0 for m in (4, 2, 1, 0)])
            )
            prev = bits
        data.append(0)
    return data


def labels():
    strings = re.findall('EQUS "([^"]*)"', Path("memory.asm").read_text())
    strings += [
        "ENERGY",
        "ITEM",
        "SIGNS",
        "ROOM",
        "LEFT",
        "RIGHT",
        "UP",
        "DOWN",
        "FIRE",
        "ITEM",
        "ORIGINAL BBC MICRO GAME BY DAVE  FOOTITT",
        "R RUN    D DEFINE KEYS    C CREDITS",
        "S STORY     SPACE OR JOYSTICK 2 TO RUN",
        "MOUNTAIN PANIC",
        "ART BY ROGER COE AND CHRIS HOGG",
        "WITH THANKS TO",
        "TOM WALKER, PETER EDWARDS, PETE SHEPPARD",
        "RICH TALBOT-WATKINS, DAVE EDWARDS",
        "DAVE MOORE, TOR HOUGHTON, HP LOVECRAFT",
        "C64 BY TOR 'LOOKS LEGIT' HOUGHTON",
        "PRESS FIRE",
        "PRESS A KEY FOR",
        "A D MOVE    W S CLIMB    SPACE FIRE",
        "I ITEM    OR USE JOYSTICK IN PORT 2",
        "RETRO SOFTWARE/A PAPA'S GONG PRODUCTION",
    ]
    raw = Path("RES/LOADER").read_bytes()
    story = re.findall(rb'"([^"\r]+)"', raw[raw.index(b'"Antarctica') :])
    for line in story:
        if line == b" ":
            break
        strings.append(line.decode("ascii"))
    strings += ["RED GEM", "BLUE GEM", "NONE", "HOOK", "PRESS FIRE TO CONTINUE"]
    return strings
