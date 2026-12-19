"""PRG integration checks for Mountain Panic by Dave Footitt."""

from machine import Machine, root, sym
from hashlib import sha256


def disk():
    data = (root / "panic.d64").read_bytes()
    assert len(data) == 174848

    def read(track, sector):
        count = [21] * 17 + [19] * 7 + [18] * 6 + [17] * 5
        assert 1 <= track <= 35 and sector < count[track - 1]
        addr = 256 * (sum(count[: track - 1]) + sector)
        return data[addr : addr + 256]

    directory = read(18, 1)
    assert directory[2] == 130
    block = tuple(directory[3:5])
    seen = set()
    prg = b""
    while block[0]:
        assert block not in seen
        seen.add(block)
        sec = read(*block)
        block = tuple(sec[:2])
        prg += sec[2 : 256 if block[0] else block[1] + 1]
    assert len(seen) == int.from_bytes(directory[30:32], "little")
    assert prg == (root / "panic.prg").read_bytes()
    assert prg[:14] == bytes.fromhex("01 08 0b 08 0a 00 9e 32 30 36 31 00 00 00")
    print("D64 PRG chain verified", sha256(prg).hexdigest())


def room(m, i):
    m["playerScreen"] = i
    m.call("drawScreen")


def rooms(m):
    items = {
        10: 192,
        11: 64,
        15: 96,
        17: 32,
        20: 96,
        21: 192,
        24: 160,
        26: 192,
        31: 64,
        32: 96,
        34: 192,
        38: 128,
        42: 64,
    }
    exits = {}
    for i in range(50):
        room(m, i)
        addr = sym["mapData"] + i * 8
        flags, layout, effects = m.m[addr : addr + 3]
        exits[i] = set(m.m[addr + 3 : addr + 7]) - {0}
        assert m["location"] == flags & 31 and m["numAliens"] == effects & 3
        table = sym["screenTable"] + 2 * (layout & 127)
        p = int.from_bytes(m.m[table : table + 2], "little")
        assert p
        # Independently expand the BBC occupancy masks and tile runs.
        tiles = []
        for row in range(12):
            mask = m.m[p]
            p += 1
            run = 0
            for col in range(8):
                if not mask & (128 >> col):
                    tiles.append(None)
                    continue
                if not run:
                    v = m.m[p]
                    p += 1
                    run = 1
                    if v >= 240:
                        run = v % 16 or 8
                        v = m.m[p]
                        p += 1
                run -= 1
                tiles.append(v)
        assert m.m[512:608] == bytes(0 if v is None else v & 240 for v in tiles), i
        assert m.m[608:704] == bytes(128 if v is None else v & 15 for v in tiles), i
        if i in items:
            assert m["itemID"] == items[i] and m["itemTile"] < 96, (i, m["itemID"])
            assert m.m[p : p + 2] == bytes([m["itemX"], m["itemY"]])
            p += 5
        else:
            assert m["itemTile"] == 255
        for j in range(m["numAliens"]):
            a = sym["alien1"] + 8 * j
            assert m.m[a : a + 6] == m.m[p : p + 6]
            p += 6
        if effects & 8:
            assert not any(m.m[0x6000:0x6100])
    seen = {1}
    for _ in range(50):
        seen.update(set.union(*(exits[i] for i in seen)))
    assert seen == set(range(1, 50))
    m["playerInventory"] = 2
    room(m, 34)
    assert not m["screenDarkFlag"] and any(m.m[0x6000:0x6100])
    print("50 room decodes, exit graph, items, spawns and darkness passed")


def step(m, n, joy=0):
    for _ in range(n):
        m.frame(joy)


def puzzles(m):
    m["playerInventory"] = 13
    m["playerPosX"] = 80
    m["playerPosY"] = 192
    room(m, 28)
    for item in (32, 128):
        m["playerUsingItem"] = item
        m.frame(16)
        assert m["playerUsingItem"] == item
        step(m, 2)
    assert m["playerGems"] == 12 and m.m[512 + 86] == 0 and m["playerInventory"] == 1
    room(m, 41)
    m.a = 3
    m.call("checkForScreenChange")
    assert m["playerScreen"] == 41
    m["playerInventory"] = 241
    m.a = 3
    m.call("checkForScreenChange")
    assert m["playerScreen"] == 44
    room(m, 45)
    m["playerPosY"] = 192
    m["playerPosX"] = 30
    # Checkpoints isolate each stun, sign drop and the original timeout.
    for j in range(4):
        m["shogX"] = 62
        m["icicleDropFlag"] = 1
        m["icicleDropY"] = 201
        m["icicleDropX"] = 90
        m["icicleDropFrames"] = 12
        m.frame()
        assert m["shogState"] == 2 and m["shogSignsDropped"] == j + 1
        m.frame()
        assert m["shogSignsDropped"] == j + 1
        m["shogWaitFrames"] = 1
        m.frame()
        assert m["shogState"] == (1 if j < 3 else 3)
    step(m, 16)
    assert m["shogState"] == 4 and m.m[512 + 87] == 0
    step(m, 82, 8)
    m.run("promptWait")
    assert m["playerScreen"] == 49
    m.joy = 16
    m.run("released")
    m.joy = 0
    m.run("menu")
    m.joy = 16
    m.run("startGame")
    m.joy = 0
    m.run("gameLoop")
    assert m["playerScreen"] == 1 and m["playerEnergy"] == 28 and m["shogState"] == 1
    assert m["playerInventory"] == 0 and m["shogSignsDropped"] == 0
    room(m, 11)
    assert m["itemTile"] == 22
    print(
        "Gem gate, signs gate, four stuns, melt, right exit, victory and restart passed"
    )


def input_test(ntsc):
    m = Machine(ntsc)
    m.start()
    assert m["ntscFlag"] == ntsc and m["playerEnergy"] == 28
    m.frame(8, [33])
    assert m["keyFlags"] == 34
    m.frame(keys=[18])
    assert m["playerPosX"] == 22 and m["keyFlags"] == 2
    for key, flag in zip((10, 18, 9, 13, 60, 33), (1, 2, 8, 16, 4, 32)):
        m.frame(keys=[key])
        assert m["keyFlags"] == flag
    step(m, 92, 8)
    assert m["playerScreen"] == 2
    print(
        "NTSC" if ntsc else "PAL",
        "boot and inputs passed, lowest observed SP",
        hex(m.lowSP),
    )
    return m


def rope():
    m = Machine()
    m.start()
    room(m, 5)
    m["playerPosX"] = 48
    m["playerFlags"] = 1
    m["playerInventory"] = 1
    m["playerUsingItem"] = 64
    original = m.m[512:608]
    m.frame(16)
    step(m, 25)
    assert m["ropeState"] == 4
    step(m, 2, 1)
    assert m["playerState"] == 4
    step(m, 14, 8)
    assert (m["playerPosX"], m["playerPosY"]) == (62, 178)
    m.call("fastEraseRope")
    assert m.m[512:608] == original
    print("Rope fire, attachment, climb and tile restoration passed")


disk()
m = input_test(False)
input_test(True)
rooms(m)
rope()
m = Machine()
m.start()
puzzles(m)


def menus():
    m = Machine()
    m.run("menu")
    for key, pages in [(20, 1), (13, 2)]:
        m.keys = [key]
        for _ in range(pages):
            m.run("released")
            m.keys = []
            m.run("promptWait")
            m.joy = 16
            m.run("released")
            m.joy = 0
        m.run("menu")
    m.keys = [18]
    bindings = [8, 10, 14, 12, 60, 33]
    for key in bindings:
        m.run("released")
        m.keys = []
        m.run("waitKey")
        m.keys = [key]
    m.run("released")
    m.keys = []
    m.run("menu")
    a = sym["bindings"]
    assert list(m.m[a : a + 6]) == bindings
    m.keys = [17]
    m.run("startGame")
    m.keys = []
    m.run("gameLoop")
    m.frame(keys=[8])
    assert m["keyFlags"] == 1
    m["playerEnergy"] = 1
    m["playerHPLoss"] = 1
    m["hpLossFrameDelay"] = 1
    m.keys = []
    m.run("over")
    m.run("menu", limit=2500000)
    assert m["playerEnergy"] == 0
    print("Credits, both story pages, six key bindings, R start and death passed")


menus()


def feedback():
    m = Machine()
    m.start()
    m["playerInventory"] = 13
    m["playerUsingItem"] = 64
    m.frame(keys=[33])
    assert m["playerUsingItem"] == 64
    m.frame()
    assert m["playerUsingItem"] == 32
    m.frame()
    assert m["playerUsingItem"] == 32
    for channel, cue, control in [
        (0, "ropeAttachSound", 65),
        (1, "walkSound1", 129),
        (2, "pickupSound", 33),
    ]:
        request = sym["notereq"] + 2 * channel
        m.m[request : request + 2] = sym[cue].to_bytes(2, "little")
        m.call("sound")
        sid = 0xD400 + 7 * channel
        assert any(m.m[sid : sid + 2]) and m.m[sid + 4] == control
        for _ in range(10):
            m.call("sound")
        assert not m.m[sid + 4] & 1
    print("Inventory release, SID frequency writes and voice gates passed")


feedback()


def title_music():
    m = Machine()
    data = (root / "whiteout.sid").read_bytes()
    assert data[:8] == b"PSID\0\2\0|"
    for offset, label in [(8, "musicInit"), (10, "musicInit"), (12, "musicPlay")]:
        assert int.from_bytes(data[offset:offset+2], "big") == sym[label]
    assert data[124:] == m.m[sym["musicInit"]:sym["musicEnd"]]
    m.call("musicInit")
    costs = []
    for frame in range(2048):
        before = m.cycles
        m.call("musicPlay")
        costs.append(m.cycles - before)
        assert m.sp == 255
        if frame % 8 == 0:
            for i, line in enumerate(("bassLine", "iceLine", "leadLine")):
                note = m.m[sym[line] + frame // 8]
                if note != 255:
                    assert (m.m[0xd404 + 7*i] & 1) == bool(note)
    assert m["musicStep"] == m["musicTick"] == m["musicPhase"] == 0
    m.call("musicPlay")
    assert m.m[0xd404] == 0x41
    for key, stop in [(17, "startGame"), (13, "storyPage"), (20, "creditLoop"), (18, "nextKey")]:
        m = Machine()
        m.run("menu")
        m.keys = [key]
        m.run(stop)
        assert not any(m.m[0xd404:0xd413:7])
    print("Whiteout loop and handoff passed, mean/peak cycles", sum(costs)/len(costs), max(costs))


title_music()


def gameplay_music():
    m = Machine()
    data = (root / "undertow.sid").read_bytes()
    assert data[124:] == m.m[sym["driftInit"]:sym["end"]]
    assert int.from_bytes(data[12:14], "big") == sym["driftPlay"]
    m.call("driftInit")
    costs = []
    for tick in range(144 * 17):
        before = m.cycles
        m.call("driftPlay")
        costs.append(m.cycles - before)
        assert m.sp == 255 and not any(m.m[0xD407:0xD40E])
        if tick % 17 == 0:
            for offset, line in [(0, "tide"), (14, "beacon")]:
                note = m.m[sym[line] + tick // 17]
                if note != 255:
                    assert (m.m[0xD404 + offset] & 1) == bool(note)
    assert m["driftTick"] == m["driftStep"] == 0
    print("Undertow loop passed, mean/peak cycles", sum(costs)/len(costs), max(costs))

    m.start()
    m.frame()
    assert m["driftTick"] == 1 and m.m[0xD404] == 0x11
    # Overlap the first bell and the next bass onset with three BBC cues.
    for _ in range(66):
        m.call("driftPlay")
    for i, cue in enumerate(("soundEerie", "walkSound1", "pickupSound")):
        addr = sym["notereq"] + 2*i
        m.m[addr:addr+2] = sym[cue].to_bytes(2, "little")
    m.call("sound")
    assert list(m.m[0xD404:0xD413:7]) == [17, 129, 33]
    for frame in range(87):
        for i, duration in enumerate((48, 2, 8)):
            assert m.m[sym["cueLength"] + 2*i] == max(0, duration - frame)
        before = m.m[0xD400:0xD415]
        m.call("driftPlay")
        for i, duration in enumerate((48, 2, 8)):
            if frame < duration:
                assert before[7*i:7*i+7] == m.m[0xD400+7*i:0xD407+7*i]
        m.call("sound")
        if frame + 67 == 6 * 17:
            assert m.m[0xD412] == 0x41
    # Bass onset on step 6 was stolen. Step 9 is its next attack.
    assert m.m[0xD404:0xD406] == bytes([0x11, 0x67])
    print("Simultaneous cues, protected voices and musical re-entry passed")


gameplay_music()
