"""Published checkpoint A values.

Sources, quoted as data: README §G.7.1, §G.7.2 A, §F.5.2 M-A1 through M-A4,
§F.5.3 N-2 and N-3, §G.8 N-2 and N-3, and the published CE 3.1 statement
(widths 4 and 1/2, ratio 8; spans [0, 4] and [4, 8], one sound [0, 3/2]).
The S-fit native cell in §G.7.2 A is an em dash and is stored here as None.
"""

SOUNDS = (
    ("row2", 0, 0, "0", "3/2"),
    ("row2", 0, 1, "3/2", "2"),
    ("row2", 1, 0, "2", "7/2"),
    ("row2", 1, 1, "7/2", "4"),
    ("row3", 0, 0, "4", "5"),
    ("row3", 0, 1, "5", "11/2"),
    ("row3", 1, 0, "11/2", "13/2"),
    ("row3", 1, 1, "13/2", "7"),
    ("row3", 2, 0, "7", "8"),
    ("row3", 2, 1, "8", "17/2"),
    ("row3", 3, 0, "17/2", "19/2"),
    ("row3", 3, 1, "19/2", "10"),
)

FITS = (
    {"set_id": "row2.G", "boundaries": ("0", "2", "4"), "width": "2", "offset": "0",
     "native": ("0", "1", "2"), "multiples": ("1", "1")},
    {"set_id": "row2.S", "boundaries": ("0", "3/2", "2", "7/2", "4"), "width": "1/2", "offset": "0",
     "native": None, "multiples": ("3", "1", "3", "1")},
    {"set_id": "row3.G", "boundaries": ("4", "11/2", "7", "17/2", "10"), "width": "3/2", "offset": "1",
     "native": ("2", "3", "4", "5", "6"), "multiples": ("1", "1", "1", "1")},
    {"set_id": "row3.S", "boundaries": ("4", "5", "11/2", "13/2", "7", "8", "17/2", "19/2", "10"),
     "width": "1/2", "offset": "0", "native": None, "multiples": ("2", "1", "2", "1", "2", "1", "2", "1")},
)

RATIOS = (("row2", "4"), ("row3", "3"))

SKELETONS = (
    ("row2", ("1", "1"), "2"),
    ("row3", ("1", "1", "1", "1"), "4"),
)

CE31 = {
    "groups": ((("0", "3/2"), ("3/2", "4")), (("4", "8"),)),
    "width_g": "4",
    "width_s": "1/2",
    "ratio": "8",
}

N2_POINTS = ((), ("0",))
N2_REASON = "fewer than 2 boundary points"
N3_FLOAT = 0.5
