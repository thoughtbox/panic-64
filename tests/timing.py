"""Estimate CPU cost of selected scenes in Dave Footitt's Mountain Panic."""

from machine import Machine
from statistics import median

for ntsc in (False, True):
    for i in (1, 11, 31, 45, 2):
        m = Machine(ntsc)
        m.start()
        m["playerScreen"] = i
        m.call("drawScreen")
        if i == 31:
            m["playerPosX"] = 64
            m["playerPosY"] = 48
        samples = []
        if i == 2:
            m["playerPosX"] = 112
            m.joy = 8
        for _ in range(50):
            m.run("input")
            samples.append(m.run("gameLoop"))
        print(
            "NTSC" if ntsc else "PAL",
            i,
            int(median(samples)),
            max(samples),
            hex(m.lowSP),
        )
