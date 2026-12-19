"""Write a single closed PRG on a 35-track 1541 disk for Mountain Panic."""


def disk(prg):
    geometry = [0] + [21] * 17 + [19] * 7 + [18] * 6 + [17] * 5
    image = bytearray(256 * sum(geometry))

    def sector(t, s):
        offset = (sum(geometry[:t]) + s) * 256
        return memoryview(image)[offset : offset + 256]

    bam = sector(18, 0)
    bam[:3] = bytes([18, 1, 65])
    bam[144:171] = b"MOUNTAIN PANIC".ljust(18, b"\xa0") + b"64\xa02A" + b"\xa0" * 4
    directory = sector(18, 1)
    directory[1] = 255
    directory[2] = 130
    directory[5:21] = b"MOUNTAIN PANIC".ljust(16, b"\xa0")
    count = (len(prg) + 253) // 254
    blocks = [(t, s) for t in range(1, 36) if t != 18 for s in range(geometry[t])][
        :count
    ]
    assert len(blocks) == count
    directory[3:5] = bytes(blocks[0])
    directory[30:32] = count.to_bytes(2, "little")
    used = set(blocks) | {(18, 0), (18, 1)}
    for t in range(1, 36):
        mask = sum(1 << s for s in range(geometry[t]) if (t, s) not in used)
        bam[t * 4] = mask.bit_count()
        bam[t * 4 + 1 : t * 4 + 4] = mask.to_bytes(3, "little")
    for i, addr in enumerate(blocks):
        block = sector(*addr)
        data = prg[i * 254 : i * 254 + 254]
        block[:2] = bytes(blocks[i + 1] if i + 1 < count else (0, len(data) + 1))
        block[2 : 2 + len(data)] = data
    return image
