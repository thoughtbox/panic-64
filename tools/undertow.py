"""Undertow, original gameplay music for Dave Footitt's Mountain Panic."""

# Six eighths per bar. The low voice rocks between the two dotted beats.
# The high voice enters late, then inverts the falling B-G-F# figure.
# A dash sustains the gate, a dot leaves space for the release.
bars = [
    ("E2 - - B2 - .", ". . . . B4 ."),
    ("E2 - . G2 - .", "G4 . F#4 - . ."),
    ("C2 - - G2 - .", ". E4 . . B3 ."),
    ("B1 - - - - .", "C4 - . B3 . ."),
    ("E2 - - B2 - .", ". . B4 G4 . F#4"),
    ("D2 - . A2 - .", "A4 - . E4 . ."),
    ("C2 - - E2 - .", "G4 . . F#4 . E4"),
    ("B1 - - F#2 - .", "D#4 - - . . ."),
    ("A1 - E2 A2 - .", "E4 . F#4 G4 . B4"),
    ("C2 - G2 C3 - .", "C5 - . B4 . G4"),
    ("E2 - B2 G2 - .", "F#4 . E4 . B3 ."),
    ("D2 - A2 F#2 - .", "A3 - . D4 . ."),
    ("A1 - E2 C3 - .", ". E4 F#4 G4 . A4"),
    ("F2 - C3 A2 - .", "C5 . . A4 . E4"),
    ("B1 - F#2 B2 - .", "F#4 . C4 D#4 . F#4"),
    ("B1 - - - . .", "B3 - . . . ."),
    ("E2 - - B2 - .", ". B4 . G4 F#4 ."),
    ("G2 - . D3 - .", "D5 - . B4 . ."),
    ("C2 - - G2 - .", "E5 . B4 . G4 ."),
    ("A1 - - E2 - .", "A4 - . E4 . ."),
    ("F2 - - C3 - .", ". C4 . F4 . E4"),
    ("E2 - - B2 - .", "B3 - - . . ."),
    ("C2 - - - - .", ". . . G3 . C4"),
    ("B1 - - - . .", "B3 - . . . ."),
]


def score():
    pitches = {}
    tracks = [[], []]
    for bar in bars:
        for line, track in zip(bar, tracks, strict=True):
            assert len(line.split()) == 6
            for note in line.split():
                if note in (".", "-"):
                    track.append(255 if note == "-" else 0)
                    continue
                midi = 12 * (int(note[-1]) + 1) + "C D EF G A B".index(note[0])
                midi += "#" in note
                track.append(pitches.setdefault(midi, len(pitches) + 1))
    assert len(bars) == 24
    return tracks, [0] + [round(440 * 2 ** ((n - 69) / 12) * 2**24 / 985248) for n in pitches]
