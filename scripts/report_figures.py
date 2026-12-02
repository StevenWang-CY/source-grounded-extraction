"""Figures for the final report, drawn with ReportLab shapes.

The workflow figure is in color. Its drawing is in workflow_drawing.py, which the README
figure shares. The charts are black and white: open circles are the direct workflow, open
squares are guided direct, and filled circles are the staged workflow in every chart, so
they also read in a grayscale print.
"""

from reportlab.graphics.shapes import Circle, Drawing, Line, Polygon, PolyLine, Rect, String
from reportlab.lib.colors import HexColor, black, white
from reportlab.pdfbase.pdfmetrics import stringWidth
from workflow_drawing import WIDE, draw_wide

TEXT_WIDTH = 468
GRAY = HexColor("#D9D9D9")
GRID = HexColor("#BFBFBF")
SMALL = 8
# Each workflow's key, name, marker (filled, square), and line dash in the charts.
SERIES = (
    ("direct", "Direct", (False, False), [2.5, 2]),
    ("guided", "Guided direct", (False, True), [0.8, 1.8]),
    ("staged", "Staged", (True, False), None),
)
# What happened to a review/reject case, with its fill and its name in the key.
OUTCOMES = (
    ("accepted", black, "Accepted"),
    ("invalid", GRAY, "Invalid response, nothing written"),
    ("held", white, "Sent to review or rejected"),
)
# The workflow figure's colors. Green is a model call, lavender is Python code, and orange is
# the fact. Each style is (fill, stroke, stroke width, dash).
INK, NAVY, SLATE, FLOW = (HexColor(c) for c in ("#14181F", "#27334A", "#98A2AC", "#8AA4C4"))
STYLES = {
    "panel": (HexColor("#F3F5F7"), None, 0, None),
    "group": (None, HexColor("#5C6675"), 0.6, [2.5, 2]),
    "model": (HexColor("#BDE2C8"), NAVY, 0.6, None),
    "python": (HexColor("#EDE8F9"), NAVY, 0.6, None),
    "chip": (white, NAVY, 0.6, None),
    "page": (white, NAVY, 0.5, None),
    "table": (white, None, 0, None),
    "table_head": (HexColor("#E4E8EC"), None, 0, None),
    "outline": (None, NAVY, 0.5, None),
    "fact": (HexColor("#F2A765"), None, 0, None),
}
LINES = {"ink_line": (SLATE, 0.6), "rule": (SLATE, 0.5)}
ARROW_WIDTH, ARROW_HEAD = 1.4, 4.6


class Canvas:
    """A drawing with the two fonts and a few helpers shared by the figures."""

    def __init__(self, height: float, normal: str, bold: str):
        self.drawing = Drawing(TEXT_WIDTH, height)
        self.normal, self.bold = normal, bold

    def text(self, x, y, value, size=SMALL, anchor="middle", bold=False):
        font = self.bold if bold else self.normal
        self.drawing.add(
            String(x, y, value, fontName=font, fontSize=size, fillColor=black, textAnchor=anchor)
        )

    def line(self, x0, y0, x1, y1, width=0.6, color=black, dash=None):
        self.drawing.add(
            Line(x0, y0, x1, y1, strokeColor=color, strokeWidth=width, strokeDashArray=dash)
        )

    def marker(self, x, y, filled: bool, square=False, radius=2.6):
        look = {"fillColor": black if filled else white, "strokeColor": black, "strokeWidth": 0.8}
        if square:
            side = radius * 1.8
            self.drawing.add(Rect(x - side / 2, y - side / 2, side, side, **look))
        else:
            self.drawing.add(Circle(x, y, radius, **look))

    def legend(self, x, y, keys=("direct", "staged")):
        for key, label, look, _ in SERIES:
            if key in keys:
                self.marker(x, y + 2.6, *look)
                self.text(x + 7, y, label, anchor="start")
                x += 7 + stringWidth(label, self.normal, SMALL) + 16


class ReportPen:
    """Draws workflow_drawing's shapes in a ReportLab drawing, whose y axis points up."""

    def __init__(self, width, height, normal, bold):
        self.drawing = Drawing(width, height)
        self.height, self.normal, self.bold = height, normal, bold

    def rect(self, x, y, w, h, kind, radius=0):
        fill, stroke, width, dash = STYLES[kind]
        self.drawing.add(
            Rect(
                x,
                self.height - y - h,
                w,
                h,
                rx=radius,
                ry=radius,
                fillColor=fill,
                strokeColor=stroke,
                strokeWidth=width,
                strokeDashArray=dash,
            )
        )

    def line(self, x0, y0, x1, y1, kind):
        color, width = LINES[kind]
        self.drawing.add(
            Line(x0, self.height - y0, x1, self.height - y1, strokeColor=color, strokeWidth=width)
        )

    def flow(self, *points):
        """A line that carries the flow without ending in an arrowhead."""
        flat = [c for x, y in points for c in (x, self.height - y)]
        self.drawing.add(PolyLine(flat, strokeColor=FLOW, strokeWidth=ARROW_WIDTH))

    def dot(self, x, y):
        """Where one flow splits in two."""
        self.drawing.add(
            Circle(x, self.height - y, 2, fillColor=FLOW, strokeColor=FLOW, strokeWidth=0)
        )

    def arrow(self, start, end):
        """A straight arrow with a real shaft: at least two head lengths long."""
        (x0, y0), (x1, y1) = start, end
        length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        assert length >= 2 * ARROW_HEAD, f"An arrow of {length:.1f} pt has no room for a shaft"
        ux, uy = (x1 - x0) / length, (y1 - y0) / length
        bx, by = x1 - ux * ARROW_HEAD, y1 - uy * ARROW_HEAD
        half = ARROW_HEAD / 2

        def point(x, y):
            return [x, self.height - y]

        self.drawing.add(
            PolyLine(
                point(x0, y0) + point(bx + ux * 0.3, by + uy * 0.3),
                strokeColor=FLOW,
                strokeWidth=ARROW_WIDTH,
            )
        )
        self.drawing.add(
            Polygon(
                point(x1, y1)
                + point(bx - uy * half, by + ux * half)
                + point(bx + uy * half, by - ux * half),
                fillColor=FLOW,
                strokeColor=FLOW,
                strokeWidth=0,
            )
        )

    def text(self, x, y, value, anchor="middle"):
        self.drawing.add(
            String(
                x,
                self.height - y,
                value,
                fontName=self.normal,
                fontSize=SMALL,
                fillColor=INK,
                textAnchor=anchor,
            )
        )

    def title(self, x, y, name, note=None, anchor="start"):
        """A bold name, with an optional description after it in the regular weight."""
        self.drawing.add(
            String(
                x,
                self.height - y,
                name,
                fontName=self.bold,
                fontSize=8.5,
                fillColor=INK,
                textAnchor=anchor,
            )
        )
        if note:
            self.note(x + stringWidth(name, self.bold, 8.5) + 5, y, note)

    def note(self, x, y, value):
        """A description in the regular weight, starting at x."""
        self.text(x, y, value, "start")

    def text_width(self, value):
        return stringWidth(value, self.normal, SMALL)


def workflow_figure(normal, bold):
    """The two workflows, between a case on the left and the decision on the right."""
    pen = ReportPen(*WIDE, normal, bold)
    draw_wide(pen)
    return pen.drawing


def results_figure(panels, normal, bold):
    """Direct and staged on the main measures for each set of cases, with 95% intervals.

    `panels` maps a panel title to {measure: (direct, staged)}, where each value has the
    keys count, total, low, and high. The last measure is the one where lower is better.
    """
    measures = list(next(iter(panels.values())))
    row_height, top_pad = 25, 30
    height = top_pad + row_height * len(measures) + 26
    canvas = Canvas(height, normal, bold)
    label_width, gap = 132, 12
    width = (TEXT_WIDTH - label_width - gap * (len(panels) - 1)) / len(panels)
    bottom = 24
    top = bottom + row_height * len(measures)

    for row, measure in enumerate(measures):
        y = top - row_height * (row + 0.5)
        lines = measure.split("\n")
        for index, line in enumerate(lines):
            canvas.text(0, y + (len(lines) - 1) * 4.5 - 2.8 - index * 9, line, anchor="start")
    for column, (title, values) in enumerate(panels.items()):
        left = label_width + column * (width + gap)
        canvas.text(left + width / 2, top + 9, title, 8.5, bold=True)
        for tick in (0, 25, 50, 75, 100):
            x = left + width * tick / 100
            canvas.line(x, bottom, x, top, 0.4, GRID)
            if tick % 50 == 0:
                anchor = {0: "start", 50: "middle", 100: "end"}[tick]
                canvas.text(x, bottom - 9, f"{tick}%", anchor=anchor)
        canvas.line(left, bottom, left + width, bottom, 0.6)
        # A rule above the measure where lower is better.
        canvas.line(
            left, bottom + row_height, left + width, bottom + row_height, 0.4, black, [1.5, 1.5]
        )
        for row, measure in enumerate(measures):
            center = top - row_height * (row + 0.5)
            for value, filled, offset in zip(values[measure], (False, True), (4.6, -4.6)):
                y = center + offset
                low, high = left + width * value["low"], left + width * value["high"]
                canvas.line(low, y, high, y, 0.8)
                for x in (low, high):
                    canvas.line(x, y - 2, x, y + 2, 0.8)
                canvas.marker(left + width * value["count"] / value["total"], y, filled)
    canvas.legend(0, 2)
    return canvas.drawing


def models_figure(models, panels, normal, bold):
    """The workflows for each model size, one small panel per measure.

    `models` maps a model label to {"direct": row, "guided": row, "staged": row}. `panels`
    lists (title, note, function from a row to its value, axis maximum, ticks).
    """
    height = 148
    canvas = Canvas(height, normal, bold)
    gap, left_pad = 30, 20
    width = (TEXT_WIDTH - left_pad - gap * (len(panels) - 1)) / len(panels) - 4
    bottom, top = 34, height - 30
    names = list(models)
    for column, (title, note, value, maximum, ticks) in enumerate(panels):
        left = left_pad + column * (width + gap)
        canvas.text(left + width / 2, height - 9, title, 8.5, bold=True)
        canvas.text(left + width / 2, height - 19, note)
        for tick in ticks:
            y = bottom + (top - bottom) * tick / maximum
            canvas.line(left, y, left + width, y, 0.4, GRID)
            canvas.text(left - 4, y - 2.8, str(tick), anchor="end")
        canvas.line(left, bottom, left + width, bottom, 0.6)
        canvas.line(left, bottom, left, top, 0.6)
        step = width / len(names)
        for method, _, look, dash in SERIES:
            points = []
            for index, name in enumerate(names):
                x = left + step * (index + 0.5)
                y = bottom + (top - bottom) * value(models[name][method]) / maximum
                points += [x, y]
            canvas.drawing.add(
                PolyLine(points, strokeColor=black, strokeWidth=0.8, strokeDashArray=dash)
            )
            for x, y in zip(points[::2], points[1::2]):
                canvas.marker(x, y, *look)
        for index, name in enumerate(names):
            canvas.text(left + step * (index + 0.5), bottom - 10, name)
    canvas.text(left_pad + (TEXT_WIDTH - left_pad) / 2, 10, "Qwen3 model size")
    canvas.legend(left_pad, 8, [key for key, *_ in SERIES])
    return canvas.drawing


def kinds_figure(kinds, workflows, normal, bold):
    """Every review/reject case as one square, by kind of case and workflow.

    `kinds` maps a kind's name to {"expected": "review" or "reject", "cases": n, and for each
    workflow {"accepted": a, "invalid": i, "held": h}}.
    """
    row, size, pitch, label_width = 10.2, 6.2, 7.8, 176
    groups = (
        ("review", "Cases that should go to review"),
        ("reject", "Cases that should be rejected"),
    )
    lines = sum(1 + sum(k["expected"] == group for k in kinds.values()) for group, _ in groups)
    total_y = 19
    bottom = total_y + 12
    top = bottom + lines * row + 3 * (len(groups) - 1)
    canvas = Canvas(top + 14, normal, bold)
    drawing = canvas.drawing
    column = (TEXT_WIDTH - label_width) / len(workflows)
    starts = [label_width + index * column for index in range(len(workflows))]

    def square(x, y, fill):
        drawing.add(Rect(x, y, size, size, fillColor=fill, strokeColor=black, strokeWidth=0.5))

    for x, name in zip(starts, workflows):
        canvas.text(x, top + 5, name, 8.5, "start", True)
    canvas.line(0, top + 1, TEXT_WIDTH, top + 1, 0.5)
    y = top
    for group, title in groups:
        y -= row if group == groups[0][0] else row + 3
        canvas.text(0, y + 2, title, anchor="start", bold=True)
        for name, kind in kinds.items():
            if kind["expected"] != group:
                continue
            y -= row
            canvas.text(8, y + 2, name, anchor="start")
            for start, workflow in zip(starts, workflows):
                x = start
                for outcome, fill, _ in OUTCOMES:
                    for _ in range(kind[workflow].get(outcome, 0)):
                        square(x, y + 1.2, fill)
                        x += pitch
    canvas.line(0, bottom - 2, TEXT_WIDTH, bottom - 2, 0.5)
    cases = sum(kind["cases"] for kind in kinds.values())
    canvas.text(0, total_y, f"Accepted, of all {cases} cases", anchor="start")
    for start, workflow in zip(starts, workflows):
        accepted = sum(kind[workflow].get("accepted", 0) for kind in kinds.values())
        canvas.text(start, total_y, f"{accepted} of {cases}", anchor="start")
    x = label_width
    for _, fill, name in OUTCOMES:
        square(x, 2, fill)
        canvas.text(x + size + 4, 2.6, name, anchor="start")
        x += size + 4 + stringWidth(name, normal, SMALL) + 14
    return drawing
