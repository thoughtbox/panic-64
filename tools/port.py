"""Link the original BBC game by Dave Footitt to the C64 display and I/O."""

from pathlib import Path
import re


def source(file, start="", stop=""):
    lines = []
    disabled = False
    for line in Path(file + ".asm").read_text(encoding="latin1").splitlines():
        s = " ".join(line.partition(";")[0].split())
        if s.startswith("IF "):
            disabled = True
        elif s == "ENDIF":
            disabled = False
        elif s and not disabled and not s.startswith("PRINT"):
            lines.append(s)
    text = "\n".join(lines) + "\n"
    i = text.index(start) if start else 0
    return text[i : text.index(stop, i) if stop else None]


def replace(text, start, end, new=""):
    i = text.index(start)
    return text[:i] + new + "\n" + text[text.index(end, i + len(start)) :]


def game():
    # Use the original ZP layout starting at $02. Omit the BBC unpack and IRQ tail.
    yield "FALSE = 0\nORG 2"
    yield source("memory", ".runLenCnt", ".unpackTable")
    yield source("memory", ".animDelay", "ORG &100")
    yield source("keys", "", ".updateKeys")
    yield source("panic", "_startingScreen", ".mainEntryPoint")
    yield source("items", "", "MACRO")
    yield source("snowflakes", "", ".snowFlakes")
    yield source("tiles", "", ".getTile")
    yield Path("c64/main.asm").read_text()
    yield source("tiles", ".getTile", ".redrawTile")
    yield source("memory", ".playerAnimDrawTable", ".textPixelTable")
    yield source("memory", ".shogPatchOne", "SKIPTO &204")
    yield source("memory", ".congratulationsScreen", ".gameOverText")
    yield source("memory", ".localElderSignPos", "SKIPTO &258")
    yield source("memory", ".playerStateJumpTables", "SKIPTO &500")
    yield source("memory", ".itemTable", ".pageD")
    # items.asm DEFITEM stores coordinates before the ID.
    yield re.sub(
        r"DEFITEM ([^,]+),([^,]+),([^,]+),", r"EQUB \2,\3,\1,", source("leveldata")
    )
    yield source("panic", ".setupPlayer", ".fxRoutines")
    yield source("inventory")
    yield source("collision")

    # screen.asm: retain the RLE decoder, map resets, window and entity records.
    # VIC-II tiles are already converted, so compose the bitmap after decoding.
    s = source("screen")
    s = replace(
        s,
        "CLC\nLDA packedTileTable",
        "TXA\nLDX #0\nAND #_effectDark",
        "LDY #2\nLDA (tb),Y\nSTA effects\nTAX",
    )
    s = replace(
        s, "PLA\nAND #$1f", "INY\nLDA (tb),Y", "PLA\nAND #$1f\nSTA location\nLDY #0"
    )
    s = replace(s, "LDY td", "LDA t6\nAND #&80")
    s = replace(
        s,
        "TXA\nAND #_bitFlipped",
        ".skipTile:",
        "TXA\nAND #15\nSTA tileData,Y\nINC tb\n.drawTile:",
    )
    s = replace(s, "LDA screenDarkFlag\nBNE drawItemFinished", ".drawItemFinished:")
    yield s.replace(
        "JSR initialiseEnemiesForScreen",
        "JSR initialiseEnemiesForScreen\nJSR paintRoom",
    )

    # Hardware sprites never overwrite the background. Preserve contact tests.
    p = replace(source("player"), ".redrawPlayer\n", ".buildTileTable", ".redrawPlayer")
    p = replace(p, ".drawPlayer:", ".updatePlayerFalling")
    p = replace(p, "LDA t4\nEOR #1", "LDA #128-16")
    p = replace(p, "LDX #49", ".notLastScreen:", "JMP victory")
    yield p.replace("JSR redrawTile", "").replace("JSR drawElderSign", "").replace(
        "JSR drawItem", ""
    ).replace("JSR refillHealthBars", "")
    yield source("enemy", "", "MACRO") + source(
        "enemy", ".initialiseEnemiesForScreen", ".frameTable"
    ) + replace(
        source("enemy", ".updateEnemies", ".drawEnemy"),
        "LDA screenDarkFlag",
        ".doneAliens:",
    ).replace(
        "&FE44", "random"
    )
    yield source("HPandSan", "_hpLossFrameDelayLatch =", ".refillHealthBars")
    h = source("HPandSan", ".updateHPAndSan")
    yield replace(replace(h, "BNE jump2", ".jump2:"), "LDX #0", ".out:")
    # The BBC gem patch at $0a56 refers to collision cell 86.
    yield source("gems", "", ".drawGems:").replace(
        "&a56", "collData+86"
    ) + ".drawGems:\nRTS\n}"
    r = source("rope", "", ".fastPlotRope") + source("rope", ".fastEraseRope")
    r = replace(r, "TYA\nLDX #$ff", "LDX tf", "TYA\nJSR redrawTile")
    r = replace(
        r,
        ".attachEffectSkip\nLDA ropeAttachFrames",
        ".attachEffectSkip3",
        ".attachEffectSkip",
    )
    r = replace(r, "LDA ropePosX\nSTA t0", "INC ropePosY")
    r = replace(r, ".firingSkip\nLDA ropeCounter", ".norem\n", ".firingSkip")
    r = replace(r, ".doneAdd:", "INC ropeLength", ".doneAdd:\nJSR ropeDot")
    r = replace(r, "LDA ropeOrgDir\nEOR #1", ".cancelThisRopeFire", "RTS")
    r = replace(r, "LDA ropeTile\nPHA", "JSR fastEraseRope")
    yield r.replace("&FE44", "random").replace("STA ropeData", "STA ropeLength")
    b = replace(
        source("shoggoth"), ".drawShoggoth:", ".updateMoving:", ".drawShoggoth:\nRTS"
    )
    b = replace(b, ".okYet:", ".updateStunned:", ".okYet:\nRTS\n}")
    b = replace(
        b,
        "LDA #LO(icicleSprite)",
        "JSR getTile",
        "LDA icicleDropY\nCLC\nADC #8\nSTA getTileY\nLDA icicleDropX\nSTA getTileX",
    )
    b = replace(b, "LDA #LO(icicleSprite)", ".lastFrame:", "RTS")
    for addr in (0xAB7, 0xAAF, 0xA57, 0xAA7, 0xA4F):
        base = "tileData" if addr >= 0xA60 else "collData"
        b = b.replace(f"${addr:x}", f"{base}+{(addr-0xa00)%96}")
    yield b.replace("JSR drawElderSign", "")
