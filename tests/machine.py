"""Focused 6510 instruction harness for Mountain Panic by Dave Footitt.
No bus contention, CIA timers, interrupt timing or VIC emulation.
"""

import json
from pathlib import Path
import sys

sys.path.insert(0, "tools")
from asm import codes
from PIL import Image

root = Path("build/c64")
sym = json.loads((root / "symbols.json").read_text())
decode = {v: k for k, v in codes.items()}
palette = bytes.fromhex(
    "000000 ffffff 883932 67b6bd 8b3f96 55a049 40318d bfce72 8b5429 574200 b86962 505050 787878 94e089 7869c4 9f9f9f"
)


class Machine:
    def __init__(self, ntsc=False):
        self.m = bytearray(65536)
        p = (root / "panic.prg").read_bytes()
        self.m[2049 : 2049 + len(p) - 2] = p[2:]
        self.pc = sym["boot"]
        self.a = self.x = self.y = self.n = self.z = self.c = self.v = 0
        self.sp = 255
        self.keys = []
        self.joy = 0
        self.cycles = 0
        self.lines, self.period = (263, 65) if ntsc else (312, 63)
        self.lowSP = 255

    def __getitem__(self, k):
        return self.m[sym[k]]

    def __setitem__(self, k, v):
        self.m[sym[k]] = v

    def push(self, b):
        self.m[256 + self.sp] = b & 255
        self.sp -= 1
        self.lowSP = min(self.lowSP, self.sp)
        assert self.sp >= 0

    def pop(self):
        self.sp += 1
        assert self.sp < 256
        return self.m[256 + self.sp]

    def call(self, label):
        pc = self.pc
        self.push(3)
        self.push(255)
        self.pc = sym[label]
        self.run(1024)
        self.pc = pc

    def run(self, stop, limit=1000000):
        if isinstance(stop, str):
            stop = sym[stop]
        m = self.m
        a, x, y, n, z, c, v = self.a, self.x, self.y, self.n, self.z, self.c, self.v
        pc = self.pc
        cycles = self.cycles
        for i in range(limit):
            if pc == stop and i:
                break
            if m[pc] not in decode:
                raise ValueError(f"bad opcode {m[pc]:02x} at {pc:04x}")
            op, mode = decode[m[pc]]
            pc += 1
            adr = pc
            cycles += 2
            if mode == "s":
                b = a
            else:
                b = m[pc]
                pc += 1
                if mode.startswith("a"):
                    adr = b + 256 * m[pc]
                    pc += 1
                    cycles += 2
                    idx = x if mode == "ax" else y if mode == "ay" else 0
                    cycles += int(
                        mode != "a" and (op.startswith("ST") or (adr & 255) + idx > 255)
                    )
                    adr = (adr + idx) & 65535
                elif mode.startswith("z"):
                    adr = (b + (x if mode == "zx" else y if mode == "zy" else 0)) & 255
                    cycles += len(mode)
                elif mode == "iy":
                    adr = (m[b] + 256 * m[(b + 1) & 255] + y) & 65535
                    cycles += 3 + int(op == "STA" or (adr & 255) < y)
                elif mode == "r":
                    if {
                        "BEQ": z,
                        "BNE": not z,
                        "BPL": not n,
                        "BMI": n,
                        "BCS": c,
                        "BCC": not c,
                        "BVC": not v,
                        "BVS": v,
                    }[op]:
                        old = pc
                        pc += b if b < 128 else b - 256
                        cycles += 1 + int(old >> 8 != pc >> 8)
                    continue
                else:
                    assert mode == "i", mode
                b = m[adr]
                if adr == 0xD012:
                    b = cycles // self.period % self.lines & 255
                elif adr == 0xD011:
                    b = (b & 127) | ((cycles // self.period % self.lines >= 256) << 7)
                elif adr == 0xDC00:
                    b = 255 - self.joy
                elif adr == 0xDC01:
                    b = 255
                    for key in self.keys:
                        if (m[0xDC02] >> (key // 8)) & 1:
                            b &= ~(1 << (key % 8))
            if op == "STA":
                m[adr] = a
                continue
            elif op == "STX":
                m[adr] = x
                continue
            elif op == "STY":
                m[adr] = y
                continue
            elif op == "LDA":
                a = r = b
            elif op == "LDX":
                x = r = b
            elif op == "LDY":
                y = r = b
            elif op == "ADC" or op == "SBC":
                if op == "SBC":
                    b ^= 255
                t = a + b + c
                v = bool((a ^ t) & (b ^ t) & 128)
                c = t > 255
                a = r = t & 255
            elif op in ("CMP", "CPX", "CPY"):
                t = (a if op == "CMP" else x if op == "CPX" else y) - b
                c = t >= 0
                r = t & 255
            elif op == "BIT":
                n = b & 128
                v = b & 64
                z = (a & b) == 0
                continue
            elif op == "EOR":
                a = r = a ^ b
            elif op == "AND":
                a = r = a & b
            elif op == "ORA":
                a = r = a | b
            elif op == "INX":
                x = r = (x + 1) & 255
            elif op == "DEX":
                x = r = (x - 1) & 255
            elif op == "INY":
                y = r = (y + 1) & 255
            elif op == "DEY":
                y = r = (y - 1) & 255
            elif op == "TAX":
                x = r = a
            elif op == "TAY":
                y = r = a
            elif op == "TXA":
                a = r = x
            elif op == "TYA":
                a = r = y
            elif op == "TXS":
                self.sp = x
                continue
            elif op == "CLC":
                c = 0
                continue
            elif op == "SEC":
                c = 1
                continue
            elif op == "PHA":
                self.push(a)
                cycles += 1
                continue
            elif op == "PLA":
                a = r = self.pop()
                cycles += 2
            elif op == "JMP":
                pc = adr
                cycles -= 1
                continue
            elif op == "JSR":
                self.push((pc - 1) >> 8)
                self.push(pc - 1)
                pc = adr
                cycles += 2
                continue
            elif op == "RTS":
                pc = self.pop() + 256 * self.pop() + 1
                cycles += 4
                continue
            elif op in ("SEI", "CLD", "NOP"):
                continue
            else:
                if op in ("ASL", "ROL"):
                    r = (b * 2 + (c if op == "ROL" else 0)) & 255
                    c = b >> 7
                elif op in ("LSR", "ROR"):
                    r = b // 2 + (c * 128 if op == "ROR" else 0)
                    c = b & 1
                elif op == "INC":
                    r = (b + 1) & 255
                elif op == "DEC":
                    r = (b - 1) & 255
                else:
                    raise ValueError((op, mode, pc))
                if mode == "s":
                    a = r
                else:
                    m[adr] = r
                    cycles += 2
            n = r & 128
            z = r == 0
        else:
            raise TimeoutError(f"at ${pc:x}, waiting for ${stop:x}")
        self.pc = pc
        self.a, self.x, self.y, self.n, self.z, self.c, self.v = a, x, y, n, z, c, v
        elapsed = cycles - self.cycles
        self.cycles = cycles
        return elapsed

    def start(self):
        self.run("menu")
        self.joy = 16
        self.run("startGame")
        self.joy = 0
        self.run("gameLoop")

    def frame(self, joy=0, keys=()):
        self.joy = joy
        self.keys = keys
        return self.run("gameLoop")

    def render(self):
        m = self.m
        pixels = bytearray(160 * 200)
        for cell in range(1000):
            s = m[0x4400 + cell]
            pal = (0, s >> 4, s & 15, m[0xD800 + cell] & 15)
            pos = cell // 40 * 1280 + cell % 40 * 4
            for b in m[0x6000 + 8 * cell : 0x6008 + 8 * cell]:
                pixels[pos : pos + 4] = bytes(
                    (pal[b >> 6], pal[b >> 4 & 3], pal[b >> 2 & 3], pal[b & 3])
                )
                pos += 160
        for i in reversed(range(8)):
            if not m[0xD015] >> i & 1:
                continue
            x = (m[0xD000 + 2 * i] + 256 * (m[0xD010] >> i & 1) - 24) // 2
            y = m[0xD001 + 2 * i] - 50
            p = 0x4000 + 64 * m[0x47F8 + i]
            for j in range(21):
                for k in range(12):
                    b = m[p + 3 * j + k // 4] >> (6 - 2 * (k % 4)) & 3
                    if b and 0 <= x + k < 160 and 0 <= y + j < 200:
                        pixels[160 * (y + j) + x + k] = (
                            0,
                            m[0xD025],
                            m[0xD027 + i],
                            m[0xD026],
                        )[b] & 15
        im = Image.frombytes("P", (160, 200), bytes(pixels))
        im.putpalette(palette)
        return im.convert("RGB").resize((640, 400), Image.Resampling.NEAREST)
