"""Standalone SID exports for Dave Footitt's Mountain Panic conversion."""

import struct


def psid(mem, start, play, end, title):
    # PSID v2, one PAL VBI song, either SID model.
    return struct.pack(
        ">4s7HI32s32s32sH4x", b"PSID", 2, 124, start, start, play,
        1, 1, 0, title + b" - Mountain Panic", b"OpenAI ChatGPT",
        b"BBC game by Dave Footitt", 4,
    ) + mem[start:end]
