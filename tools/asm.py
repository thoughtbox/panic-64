"""Small NMOS 6502 assembler for the BeebAsm subset used by Mountain Panic."""

import re
import ast
import operator

codes = {}


def op(name, modes, *values):
    for mode, value in zip(modes.split(), values, strict=True):
        codes[name, mode] = value


for i, name in enumerate("ORA AND EOR ADC STA LDA CMP SBC".split()):
    op(
        name,
        "ix z i a iy zx ay ax",
        *(32 * i + j for j in (1, 5, 9, 13, 17, 21, 25, 29)),
    )
del codes["STA", "i"]
for i, name in enumerate("ASL ROL LSR ROR DEC INC".split()):
    k = (i if i < 4 else i + 2) * 32
    op(name, "z a zx ax", k + 6, k + 14, k + 22, k + 30)
    if i < 4:
        op(name, "s", k + 10)
op("LDX", "i z a zy ay", 162, 166, 174, 182, 190)
op("LDY", "i z a zx ax", 160, 164, 172, 180, 188)
op("STX", "z a zy", 134, 142, 150)
op("STY", "z a zx", 132, 140, 148)
op("CPX", "i z a", 224, 228, 236)
op("CPY", "i z a", 192, 196, 204)
op("BIT", "z a", 36, 44)
op("JMP", "a ind", 76, 108)
op("JSR", "a", 32)
for i, name in enumerate("BPL BMI BVC BVS BCC BCS BNE BEQ".split()):
    op(name, "r", 16 + 32 * i)
for name, code in zip(
    "CLC SEC CLD SEI CLI RTS PHA PLA PHP PLP INX INY DEX DEY TXS TSX TXA TYA TAX TAY NOP RTI".split(),
    bytes.fromhex("18 38 d8 78 58 60 48 68 08 28 e8 c8 ca 88 9a ba 8a 98 aa a8 ea 40"),
    strict=True,
):
    op(name, "s", code)

ops = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.BitOr: operator.or_,
    ast.BitAnd: operator.and_,
    ast.BitXor: operator.xor,
    ast.LShift: operator.lshift,
    ast.RShift: operator.rshift,
}


def expression(s):
    s = re.sub(r"[$&]([a-fA-F0-9]+)", r"0x\1", s).replace("%", "0b")
    s = s.replace(" OR ", " | ").replace(" AND ", " & ").replace(" EOR ", " ^ ")
    return ast.parse(s.strip(), mode="eval").body


def parse(lines):
    scope = group = 0
    for raw in lines.splitlines():
        line = raw.partition(";")[0].strip()
        if line.startswith(("PRINT", "\\")):
            continue
        if line == "{":
            group += 1
            scope = group
            continue
        if line == "}":
            scope = 0
            continue
        for part in line.split(":"):
            s = part.strip()
            if s.startswith("."):
                label, *rest = s[1:].split(maxsplit=1)
                yield scope, label, "label", "", []
                s = rest[0] if rest else ""
            if not s:
                continue
            if "=" in s:
                name, val = s.split("=")
                yield 0, name.strip(), "const", "", [expression(val)]
                continue
            name, arg = re.match(r"(\w+)\s*(.*)", s).groups()
            name = name.upper()
            if name in ("EQUB", "EQUW", "SKIP", "ORG"):
                yield scope, "", name, "", list(map(expression, arg.split(",")))
                continue
            mode = "a"
            if not arg or arg == "A":
                mode, arg = "s", ""
            elif (name, "r") in codes:
                mode = "r"
            elif arg.startswith("#"):
                mode, arg = "i", arg[1:]
            elif arg.startswith("(") and name != "JSR":
                mode = "ind" if name == "JMP" else "iy"
                arg = arg[1 : arg.rindex(")")]
            elif "," in arg:
                arg, index = arg.split(",")
                mode += index.strip().lower()
            yield scope, "", name, mode, [expression(arg)] if arg else []


def assemble(source, blobs):
    symbols = {}
    records = list(parse(source))
    for iteration in range(3):
        mem = bytearray(65536)
        used = bytearray(65536)
        pc = 0
        defined = set()

        def val(n):
            if isinstance(n, ast.Constant):
                return n.value
            if isinstance(n, ast.Name):
                for key in ((scope, n.id), (0, n.id)):
                    if key in symbols:
                        return symbols[key]
                if iteration == 2:
                    raise ValueError(f"undefined {n.id} at ${pc:04x}")
                return 65535
            if isinstance(n, ast.Call):
                x = val(n.args[0])
                return {"LO": x & 255, "HI": x >> 8 & 255}[n.func.id]
            if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
                return -val(n.operand)
            return ops[type(n.op)](val(n.left), val(n.right))

        for scope, label, name, mode, args in records:
            values = list(map(val, args))
            if label:
                key = scope, label
                assert key not in defined, key
                defined.add(key)
                v = values[0] if values else pc
                if iteration == 2:
                    assert symbols[key] == v, (key, v)
                symbols[key] = v
                if label not in blobs:
                    continue
                data = blobs[label]
            elif name == "ORG":
                pc = values[0]
                continue
            elif name == "SKIP":
                data = bytes(values[0])
            elif name in ("EQUB", "EQUW"):
                width = 1 if name == "EQUB" else 2
                data = b"".join(
                    (v if iteration == 2 else 0).to_bytes(width, "little")
                    for v in values
                )
            else:
                v = values[0] if values else 0
                if mode.startswith("a") and v < 256 and (name, "z" + mode[1:]) in codes:
                    mode = "z" + mode[1:]
                if mode == "r":
                    v -= pc + 2
                    if iteration == 2 and not -128 <= v <= 127:
                        raise ValueError(
                            f"branch {name} at ${pc:x} out of range {v} {ast.unparse(args[0])}"
                        )
                    v &= 255
                width = (
                    0
                    if mode == "s"
                    else 2 if mode.startswith("a") or mode == "ind" else 1
                )
                data = bytes([codes[name, mode]]) + (
                    v if iteration == 2 else 0
                ).to_bytes(width, "little")
            end = pc + len(data)
            assert end <= 65536 and not any(used[pc:end]), (hex(pc), name)
            mem[pc:end] = data
            used[pc:end] = bytes([1]) * len(data)
            pc = end
    return mem, {k: v for (s, k), v in symbols.items() if not s}
