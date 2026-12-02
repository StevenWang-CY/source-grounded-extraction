"""Outlines of the small icons in the workflow figure.

The icons come from Lucide 0.469.0 (https://lucide.dev). Each one is redrawn here as plain
outlines on Lucide's 24-unit grid, so the report and the README can draw it without reading
SVG files. An icon is a tuple of subpaths, and a subpath is a tuple of segments: ("M", x, y)
moves, ("L", x, y) draws a line, ("C", x1, y1, x2, y2, x, y) draws a curve, and ("Z",) closes.
The names say what an icon stands for in the figure, not what Lucide calls it.

Lucide is distributed under the ISC License:

Copyright (c) for portions of Lucide are held by Cole Bemis 2013-2022 as part of Feather
(MIT). All other copyright (c) for Lucide are held by Lucide Contributors 2022.

Permission to use, copy, modify, and/or distribute this software for any purpose with or
without fee is hereby granted, provided that the above copyright notice and this permission
notice appear in all copies.

THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH REGARD TO THIS
SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL
THE AUTHOR BE LIABLE FOR ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY
DAMAGES WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF
CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE
OR PERFORMANCE OF THIS SOFTWARE.
"""

# Figure name: Lucide name. model: bot, python: code-xml, source: file-text, crm: database,
# request: message-circle-question, person: user-round, role: briefcase, date: calendar,
# quote: quote, pass: check, fail: x, right: circle-check, wrong: circle-x,
# verify: shield-check.
# Lucide draws on a 24-unit grid with a stroke 2 units wide. The figure's icons are small, so
# their stroke is a little lighter than that.
ICON_GRID, ICON_STROKE = 24, 1.9

ICONS = {
    "model": (
        (
            ("M", 12, 8),
            ("L", 12, 4),
            ("L", 8, 4),
        ),
        (
            ("M", 6, 8),
            ("L", 18, 8),
            ("C", 19.105, 8, 20, 8.895, 20, 10),
            ("L", 20, 18),
            ("C", 20, 19.105, 19.105, 20, 18, 20),
            ("L", 6, 20),
            ("C", 4.895, 20, 4, 19.105, 4, 18),
            ("L", 4, 10),
            ("C", 4, 8.895, 4.895, 8, 6, 8),
            ("Z",),
        ),
        (
            ("M", 2, 14),
            ("L", 4, 14),
        ),
        (
            ("M", 20, 14),
            ("L", 22, 14),
        ),
        (
            ("M", 15, 13),
            ("L", 15, 15),
        ),
        (
            ("M", 9, 13),
            ("L", 9, 15),
        ),
    ),
    "python": (
        (
            ("M", 18, 16),
            ("L", 22, 12),
            ("L", 18, 8),
        ),
        (
            ("M", 6, 8),
            ("L", 2, 12),
            ("L", 6, 16),
        ),
        (
            ("M", 14.5, 4),
            ("L", 9.5, 20),
        ),
    ),
    "source": (
        (
            ("M", 15, 2),
            ("L", 6, 2),
            ("C", 4.895, 2, 4, 2.895, 4, 4),
            ("L", 4, 20),
            ("C", 4, 21.105, 4.895, 22, 6, 22),
            ("L", 18, 22),
            ("C", 19.105, 22, 20, 21.105, 20, 20),
            ("L", 20, 7),
            ("Z",),
        ),
        (
            ("M", 14, 2),
            ("L", 14, 6),
            ("C", 14, 7.105, 14.895, 8, 16, 8),
            ("L", 20, 8),
        ),
        (
            ("M", 10, 9),
            ("L", 8, 9),
        ),
        (
            ("M", 16, 13),
            ("L", 8, 13),
        ),
        (
            ("M", 16, 17),
            ("L", 8, 17),
        ),
    ),
    "crm": (
        (
            ("M", 21, 5),
            ("C", 21, 6.657, 16.971, 8, 12, 8),
            ("C", 7.029, 8, 3, 6.657, 3, 5),
            ("C", 3, 3.343, 7.029, 2, 12, 2),
            ("C", 16.971, 2, 21, 3.343, 21, 5),
            ("Z",),
        ),
        (
            ("M", 3, 5),
            ("L", 3, 19),
            ("C", 3, 20.657, 7.029, 22, 12, 22),
            ("C", 16.971, 22, 21, 20.657, 21, 19),
            ("L", 21, 5),
        ),
        (
            ("M", 3, 12),
            ("C", 3, 13.657, 7.029, 15, 12, 15),
            ("C", 16.971, 15, 21, 13.657, 21, 12),
        ),
    ),
    "request": (
        (
            ("M", 7.9, 20),
            ("C", 11.843, 22.023, 16.672, 20.874, 19.282, 17.292),
            ("C", 21.892, 13.71, 21.505, 8.762, 18.372, 5.628),
            ("C", 15.238, 2.495, 10.29, 2.108, 6.708, 4.718),
            ("C", 3.126, 7.328, 1.977, 12.157, 4, 16.1),
            ("L", 2, 22),
            ("Z",),
        ),
        (
            ("M", 9.09, 9),
            ("C", 9.575, 7.62, 10.985, 6.791, 12.427, 7.039),
            ("C", 13.869, 7.286, 14.922, 8.537, 14.92, 10),
            ("C", 14.92, 12, 11.92, 13, 11.92, 13),
        ),
        (
            ("M", 12, 17),
            ("L", 12.01, 17),
        ),
    ),
    "person": (
        (
            ("M", 17, 8),
            ("C", 17, 10.761, 14.761, 13, 12, 13),
            ("C", 9.239, 13, 7, 10.761, 7, 8),
            ("C", 7, 5.239, 9.239, 3, 12, 3),
            ("C", 14.761, 3, 17, 5.239, 17, 8),
            ("Z",),
        ),
        (
            ("M", 20, 21),
            ("C", 20, 16.582, 16.418, 13, 12, 13),
            ("C", 7.582, 13, 4, 16.582, 4, 21),
        ),
    ),
    "role": (
        (
            ("M", 16, 20),
            ("L", 16, 4),
            ("C", 16, 2.895, 15.105, 2, 14, 2),
            ("L", 10, 2),
            ("C", 8.895, 2, 8, 2.895, 8, 4),
            ("L", 8, 20),
        ),
        (
            ("M", 4, 6),
            ("L", 20, 6),
            ("C", 21.105, 6, 22, 6.895, 22, 8),
            ("L", 22, 18),
            ("C", 22, 19.105, 21.105, 20, 20, 20),
            ("L", 4, 20),
            ("C", 2.895, 20, 2, 19.105, 2, 18),
            ("L", 2, 8),
            ("C", 2, 6.895, 2.895, 6, 4, 6),
            ("Z",),
        ),
    ),
    "date": (
        (
            ("M", 8, 2),
            ("L", 8, 6),
        ),
        (
            ("M", 16, 2),
            ("L", 16, 6),
        ),
        (
            ("M", 5, 4),
            ("L", 19, 4),
            ("C", 20.105, 4, 21, 4.895, 21, 6),
            ("L", 21, 20),
            ("C", 21, 21.105, 20.105, 22, 19, 22),
            ("L", 5, 22),
            ("C", 3.895, 22, 3, 21.105, 3, 20),
            ("L", 3, 6),
            ("C", 3, 4.895, 3.895, 4, 5, 4),
            ("Z",),
        ),
        (
            ("M", 3, 10),
            ("L", 21, 10),
        ),
    ),
    "quote": (
        (
            ("M", 16, 3),
            ("C", 14.895, 3, 14, 3.895, 14, 5),
            ("L", 14, 11),
            ("C", 14, 12.105, 14.895, 13, 16, 13),
            ("C", 16.552, 13, 17, 13.448, 17, 14),
            ("L", 17, 15),
            ("C", 17, 16.105, 16.105, 17, 15, 17),
            ("C", 14.448, 17, 14, 17.448, 14, 18),
            ("L", 14, 20),
            ("C", 14, 20.552, 14.448, 21, 15, 21),
            ("C", 18.314, 21, 21, 18.314, 21, 15),
            ("L", 21, 5),
            ("C", 21, 3.895, 20.105, 3, 19, 3),
            ("Z",),
        ),
        (
            ("M", 5, 3),
            ("C", 3.895, 3, 3, 3.895, 3, 5),
            ("L", 3, 11),
            ("C", 3, 12.105, 3.895, 13, 5, 13),
            ("C", 5.552, 13, 6, 13.448, 6, 14),
            ("L", 6, 15),
            ("C", 6, 16.105, 5.105, 17, 4, 17),
            ("C", 3.448, 17, 3, 17.448, 3, 18),
            ("L", 3, 20),
            ("C", 3, 20.552, 3.448, 21, 4, 21),
            ("C", 7.314, 21, 10, 18.314, 10, 15),
            ("L", 10, 5),
            ("C", 10, 3.895, 9.105, 3, 8, 3),
            ("Z",),
        ),
    ),
    "pass": (
        (
            ("M", 20, 6),
            ("L", 9, 17),
            ("L", 4, 12),
        ),
    ),
    "fail": (
        (
            ("M", 18, 6),
            ("L", 6, 18),
        ),
        (
            ("M", 6, 6),
            ("L", 18, 18),
        ),
    ),
    "right": (
        (
            ("M", 22, 12),
            ("C", 22, 17.523, 17.523, 22, 12, 22),
            ("C", 6.477, 22, 2, 17.523, 2, 12),
            ("C", 2, 6.477, 6.477, 2, 12, 2),
            ("C", 17.523, 2, 22, 6.477, 22, 12),
            ("Z",),
        ),
        (
            ("M", 9, 12),
            ("L", 11, 14),
            ("L", 15, 10),
        ),
    ),
    "wrong": (
        (
            ("M", 22, 12),
            ("C", 22, 17.523, 17.523, 22, 12, 22),
            ("C", 6.477, 22, 2, 17.523, 2, 12),
            ("C", 2, 6.477, 6.477, 2, 12, 2),
            ("C", 17.523, 2, 22, 6.477, 22, 12),
            ("Z",),
        ),
        (
            ("M", 15, 9),
            ("L", 9, 15),
        ),
        (
            ("M", 9, 9),
            ("L", 15, 15),
        ),
    ),
    "verify": (
        (
            ("M", 20, 13),
            ("C", 20, 18, 16.5, 20.5, 12.34, 21.95),
            ("C", 12.122, 22.024, 11.886, 22.02, 11.67, 21.94),
            ("C", 7.5, 20.5, 4, 18, 4, 13),
            ("L", 4, 6),
            ("C", 4, 5.448, 4.448, 5, 5, 5),
            ("C", 7, 5, 9.5, 3.8, 11.24, 2.28),
            ("C", 11.678, 1.906, 12.322, 1.906, 12.76, 2.28),
            ("C", 14.51, 3.81, 17, 5, 19, 5),
            ("C", 19.552, 5, 20, 5.448, 20, 6),
            ("Z",),
        ),
        (
            ("M", 9, 12),
            ("L", 11, 14),
            ("L", 15, 10),
        ),
    ),
}
