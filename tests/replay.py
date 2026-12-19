"""Assisted route through Dave Footitt's Mountain Panic, using the built PRG.
Only the energy byte is replenished. Never use this as a normal win test.
"""

import re
from pathlib import Path
from machine import Machine

game = Machine()
game.start()
seen = set()
refills = 0


def controls(sequence):
    global refills
    chunks = re.findall(r"([lrudif.])(\d+)", sequence)
    assert "".join(k + n for k, n in chunks) == sequence
    for key, count in chunks:
        joy = {"l": 4, "r": 8, "u": 1, "d": 2, "f": 16, "i": 0, ".": 0}[key]
        for _ in range(int(count)):
            if game["playerEnergy"] <= 2:
                refills += 1
                game["playerEnergy"] = 28
            game.frame(joy, [33] if key == "i" else ())
            game.frame(joy & 15)
            seen.add(game["playerScreen"])


controls(Path("tests/route.txt").read_text().strip())
print(
    "Boss entrance",
    game["playerScreen"],
    game["playerInventory"],
    game["shogX"],
    game["random"],
)
assert game["playerScreen"] == 45 and game["playerInventory"] & 240 == 240
assert game["playerGems"] == 12 and game["currentRopeLength"] == 40
for j, wait in enumerate([29, 91, 89, 89]):
    controls(f".{wait}r{18 if j==0 else 8}f1.11l8.8")
    assert game["shogSignsDropped"] == j + 1
controls(".140r36")
assert game["shogState"] == 4 and game["playerPosX"] == 112
game.joy = 8
game.run("promptWait")
assert game["playerScreen"] == 49
print(
    "Reached congratulations with",
    refills,
    "energy refills and",
    len(seen),
    "rooms visited",
)
