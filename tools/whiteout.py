"""Whiteout, original title music for the C64 conversion of Dave Footitt's Mountain Panic."""

# One bar per line, sixteen steps. A dash ties the previous note.
# Bass and lead use eighths, the glassy countervoice uses sixteenths.
bass = {
    "D": "D2 . D2 . . . A1 .",
    "E": "Eb2 . Eb2 . . . A1 .",
    "B": "Bb1 . Bb1 . . F2 . C2",
    "A": "A1 . A1 . Eb2 . A2 .",
    "d": "D2 . D2 A2 . D2 F2 C2",
    "g": "G1 . G1 D2 . G2 F2 Eb2",
    "e": "Eb2 . Eb2 Bb2 . Eb2 G2 F2",
    "a": "A1 . A1 E2 . Bb1 A1 .",
    "x": "D2 . D2 . . . . .",
}
ice = {
    ".": ". . . . . . . .",
    "s": ". . . . . A4 . Eb5",
    "D": "D4 A4 Eb5 A4 F4 A4 Eb5 C5",
    "E": "Eb4 Bb4 D5 Bb4 G4 Bb4 D5 A4",
    "B": "Bb3 F4 A4 F4 D4 F4 A4 C5",
    "A": "A3 E4 Bb4 E4 Db4 E4 G4 Bb4",
    "G": "G3 D4 A4 D4 Bb3 D4 F4 A4",
}
# Each pair selects the first and second half of a bar.
arrangement = [
    ("D", "..", ". . . . . . . ."),
    ("D", ".s", ". . . . . . . ."),
    ("E", "..", "A3 - - - - - Bb3 -"),
    ("D", ".s", "F3 - - - Eb3 - . ."),
    ("D", "D.", "D4 - - A3 - - . C4"),
    ("E", "E.", "Bb3 - - - A3 - G3 -"),
    ("B", "BB", "F4 - - E4 - C4 D4 -"),
    ("A", "A.", "Db4 - - - . . A3 C4"),
    ("d", "DD", "D4 - - A4 - - G4 F4"),
    ("e", "EE", "Eb4 - - D4 - Bb3 A3 -"),
    ("g", "GG", "Bb3 - D4 - F4 - A4 -"),
    ("a", "AA", "G4 - - E4 - Db4 E4 -"),
    ("d", "DD", "F4 - - A4 - - Eb5 -"),
    ("B", "BB", "D5 - - - C5 - A4 -"),
    ("A", "A.", "Bb4 - - G4 - E4 Db4 -"),
    ("x", "..", "D4 - - - - - . ."),
]


def score():
    pitches = {}
    tracks = [[], [], []]
    for root, pair, line in arrangement:
        for track, part in zip(tracks, [bass[root], " ".join(ice[k] for k in pair), line]):
            notes = part.split()
            assert len(notes) in (8, 16)
            for note in notes:
                if note in (".", "-"):
                    value = 0 if note == "." else 255
                else:
                    midi = 12 * (int(note[-1]) + 1) + "C D EF G A B".index(note[0])
                    midi -= "b" in note
                    value = pitches.setdefault(midi, len(pitches) + 1)
                track.append(value)
                if len(notes) == 8:
                    track.append(255 if value else 0)
    assert all(len(track) == 256 for track in tracks)
    return tracks, [0] + [round(440 * 2 ** ((n - 69) / 12) * 2**24 / 985248) for n in pitches]
