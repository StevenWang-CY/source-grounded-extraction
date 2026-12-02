"""Figures for the final report, drawn with ReportLab shapes.

Every figure is in color, and a color stands for related things in all of them. Green is the
model: a model call in the workflow figure, and the one-call workflows in the charts, where
the model does every step. Violet is Python code, and so the staged workflow, where Python
matches and decides. Orange is the new fact on its way into the CRM, and so an accepted case.

The workflow figure's drawing is in workflow_drawing.py, which the README figure shares. In
the charts a workflow also keeps its marker (an open circle for direct, a square for guided
direct, a filled circle for staged), so they still read in a grayscale print.
"""

from reportlab.graphics.shapes import (
    Circle,
    Drawing,
    Line,
    Path,
    Polygon,
    PolyLine,
    Rect,
    String,
)
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase.pdfmetrics import stringWidth
from workflow_drawing import WIDE, draw_wide
from workflow_icons import ICON_GRID, ICON_STROKE, ICONS

TEXT_WIDTH = 468
SMALL = 8
INK, NAVY, SLATE, FLOW = (HexColor(c) for c in ("#14181F", "#27334A", "#98A2AC", "#8AA4C4"))
SOFT = HexColor("#4A5361")
# The charts' grid, axis lines, and the pale band behind every other row.
GRID, AXIS, BAND = (HexColor(c) for c in ("#DDE2E9", "#5C6675", "#F3F5F7"))
# Each workflow's key, name, color, marker (filled, square), and line dash in the charts.
# The three colors stay distinct under simulated red-green color blindness.
SERIES = (
    ("direct", "Direct", HexColor("#008A17"), (False, False), [3, 2]),
    ("guided", "Guided direct", HexColor("#00B894"), (True, True), [1.6, 1.9]),
    ("staged", "Staged", HexColor("#6A4CE2"), (True, False), None),
)
# What happened to a review/reject case, with its fill, its outline, and its name in the key.
OUTCOMES = (
    ("accepted", HexColor("#E8762B"), None, "Accepted"),
    ("invalid", HexColor("#C5CAD3"), None, "Invalid response, nothing written"),
    ("held", white, HexColor("#98A2AC"), "Sent to review or rejected"),
)
# The workflow figure's colors. Green is a model call, lavender is Python code, and orange is
# the new fact, in one tint wherever it appears. Each style is (fill, stroke, stroke width).
STYLES = {
    "panel": (HexColor("#F3F5F7"), None, 0),
    "tile": (white, HexColor("#B9C0C9"), 0.5),
    "model": (HexColor("#BDE2C8"), NAVY, 0.6),
    "python": (HexColor("#E6DFF8"), NAVY, 0.6),
    "card": (white, None, 0),
    "chip": (white, NAVY, 0.6),
    "table_head": (HexColor("#E4E8EC"), None, 0),
    "outline": (None, NAVY, 0.6),
    "fact": (HexColor("#F6C292"), None, 0),
    "badge": (NAVY, None, 0),
    "open_badge": (white, NAVY, 0.6),
    "chosen": (NAVY, NAVY, 0.7),
    "option": (white, HexColor("#8A94A1"), 0.7),
}
# Text and icon colors: three inks, white on a dark fill, and the two marks.
TONES = {
    "ink": INK,
    "soft": SOFT,
    "mute": HexColor("#7C8591"),
    "white": white,
    "good": HexColor("#1E8E5A"),
    "bad": HexColor("#C8402F"),
}
# Thin lines: a rule, the dotted divider between two parts of one response, and the dash that
# stands for a result that was not returned. Each is (color, width, dash).
LINES = {
    "rule": (SLATE, 0.5, None),
    "divider": (SLATE, 0.6, [0.6, 1.7]),
    "missing": (HexColor("#7C8591"), 0.9, None),
}
# An arrow that was taken, and the faint one for a write that did not happen.
ARROWS = {"flow": (FLOW, None), "ghost": (HexColor("#C3CEDB"), [2.2, 1.8])}
ARROW_WIDTH, ARROW_HEAD = 1.4, 4.6
# How far a quarter circle's control points sit from its ends, as a share of the radius.
KAPPA = 0.5523


class Canvas:
    """A drawing with the two fonts and a few helpers shared by the charts."""

    def __init__(self, height: float, normal: str, bold: str):
        self.drawing = Drawing(TEXT_WIDTH, height)
        self.normal, self.bold = normal, bold

    def text(self, x, y, value, size=SMALL, anchor="middle", bold=False, color=INK):
        font = self.bold if bold else self.normal
        self.drawing.add(
            String(x, y, value, fontName=font, fontSize=size, fillColor=color, textAnchor=anchor)
        )

    def line(self, x0, y0, x1, y1, width=0.6, color=AXIS, dash=None):
        self.drawing.add(
            Line(x0, y0, x1, y1, strokeColor=color, strokeWidth=width, strokeDashArray=dash)
        )

    def band(self, x, y, width, height):
        """A pale band that ties a row's name to its marks."""
        self.drawing.add(Rect(x, y, width, height, rx=2, ry=2, fillColor=BAND, strokeColor=None))

    def marker(self, x, y, color, filled: bool, square=False, radius=2.9):
        """A workflow's marker. A filled one has a thin white ring, so it stays clear on a line."""
        look = {
            "fillColor": color if filled else white,
            "strokeColor": white if filled else color,
            "strokeWidth": 0.7 if filled else 1.2,
        }
        if square:
            side = radius * 1.9
            self.drawing.add(Rect(x - side / 2, y - side / 2, side, side, rx=0.6, ry=0.6, **look))
        else:
            self.drawing.add(Circle(x, y, radius + (0.35 if filled else 0), **look))

    def legend(self, x, y, keys=("direct", "staged"), dashed=False):
        """Each workflow's marker on a short piece of its line, then its name."""
        for key, label, color, look, dash in SERIES:
            if key in keys:
                self.line(x, y + 2.8, x + 16, y + 2.8, 1.2, color, dash if dashed else None)
                self.marker(x + 8, y + 2.8, color, *look)
                self.text(x + 21, y, label, anchor="start")
                x += 21 + stringWidth(label, self.normal, SMALL) + 16
        return x


class ReportPen:
    """Draws workflow_drawing's shapes in a ReportLab drawing, whose y axis points up."""

    def __init__(self, width, height, normal, bold):
        self.drawing = Drawing(width, height)
        self.height, self.normal, self.bold = height, normal, bold

    def rect(self, x, y, w, h, kind, radius=0):
        fill, stroke, width = STYLES[kind]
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
            )
        )

    def strip(self, x, y, w, h, kind, radius, rounded_top):
        """A fill whose top or bottom corners are round, for one end of a box."""
        k = radius * (1 - KAPPA)
        # Start at the square end, go around the round end, and come back.
        near, far = (y + h, y) if rounded_top else (y, y + h)
        turn = radius if rounded_top else -radius
        bend = k if rounded_top else -k
        shape = Path(fillColor=STYLES[kind][0], strokeColor=None, strokeWidth=0)

        def up(value):
            return self.height - value

        shape.moveTo(x, up(near))
        shape.lineTo(x, up(far + turn))
        shape.curveTo(x, up(far + bend), x + k, up(far), x + radius, up(far))
        shape.lineTo(x + w - radius, up(far))
        shape.curveTo(x + w - k, up(far), x + w, up(far + bend), x + w, up(far + turn))
        shape.lineTo(x + w, up(near))
        shape.closePath()
        self.drawing.add(shape)

    def top(self, x, y, w, h, kind, radius):
        self.strip(x, y, w, h, kind, radius, True)

    def bottom(self, x, y, w, h, kind, radius):
        self.strip(x, y, w, h, kind, radius, False)

    def circle(self, x, y, radius, kind):
        fill, stroke, width = STYLES[kind]
        self.drawing.add(
            Circle(
                x, self.height - y, radius, fillColor=fill, strokeColor=stroke, strokeWidth=width
            )
        )

    def line(self, x0, y0, x1, y1, kind):
        color, width, dash = LINES[kind]
        self.drawing.add(
            Line(
                x0,
                self.height - y0,
                x1,
                self.height - y1,
                strokeColor=color,
                strokeWidth=width,
                strokeDashArray=dash,
                strokeLineCap=1 if dash else 0,
            )
        )

    def flow(self, *points):
        """A line that carries the flow without ending in an arrowhead."""
        flat = [c for x, y in points for c in (x, self.height - y)]
        self.drawing.add(
            PolyLine(flat, strokeColor=FLOW, strokeWidth=ARROW_WIDTH, strokeLineJoin=1)
        )

    def dot(self, x, y):
        """Where one flow splits in two."""
        self.drawing.add(
            Circle(x, self.height - y, 2, fillColor=FLOW, strokeColor=FLOW, strokeWidth=0)
        )

    def arrow(self, start, end, kind="flow"):
        """A straight arrow with a real shaft: at least two head lengths long."""
        color, dash = ARROWS[kind]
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
                strokeColor=color,
                strokeWidth=ARROW_WIDTH,
                strokeDashArray=dash,
            )
        )
        self.drawing.add(
            Polygon(
                point(x1, y1)
                + point(bx - uy * half, by + ux * half)
                + point(bx + uy * half, by - ux * half),
                fillColor=color,
                strokeColor=color,
                strokeWidth=0,
            )
        )

    def icon(self, name, x, y, size, tone):
        """An icon from workflow_icons, `size` across, with its top left corner at (x, y)."""
        scale = size / ICON_GRID
        shape = Path(
            fillColor=None,
            strokeColor=TONES[tone],
            strokeWidth=max(0.62, ICON_STROKE * scale),
            strokeLineCap=1,
            strokeLineJoin=1,
        )
        for subpath in ICONS[name]:
            for kind, *values in subpath:
                points = [
                    x + v * scale if index % 2 == 0 else self.height - y - v * scale
                    for index, v in enumerate(values)
                ]
                if kind == "M":
                    shape.moveTo(*points)
                elif kind == "L":
                    shape.lineTo(*points)
                elif kind == "C":
                    shape.curveTo(*points)
                else:
                    shape.closePath()
        self.drawing.add(shape)

    def text(self, x, y, value, anchor="middle", tone="ink"):
        self.drawing.add(
            String(
                x,
                self.height - y,
                value,
                fontName=self.normal,
                fontSize=SMALL,
                fillColor=TONES[tone],
                textAnchor=anchor,
            )
        )

    def digit(self, x, y, value, tone="white"):
        """A step's number on its badge: white on a solid badge, ink on an open one."""
        self.drawing.add(
            String(
                x,
                self.height - y,
                value,
                fontName=self.bold,
                fontSize=7.2,
                fillColor=TONES[tone],
                textAnchor="middle",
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
        """A description in the softer ink, starting at x."""
        self.text(x, y, value, "start", "soft")

    def text_width(self, value):
        return stringWidth(value, self.normal, SMALL)


def workflow_figure(normal, bold):
    """One test case through the two workflows, from the case to the CRM record after it."""
    pen = ReportPen(*WIDE, normal, bold)
    draw_wide(pen)
    return pen.drawing


def results_figure(panels, normal, bold):
    """Direct and staged on the main measures for each set of cases, with 95% intervals.

    `panels` maps a panel title to {measure: (direct, staged)}, where each value has the
    keys count, total, low, and high. The last measure is the one where lower is better.
    """
    measures = list(next(iter(panels.values())))
    row_height, apart = 25, 6
    bottom = 25
    top = bottom + row_height * len(measures) + apart
    canvas = Canvas(top + 16, normal, bold)
    label_width, gap = 132, 12
    width = (TEXT_WIDTH - label_width - gap * (len(panels) - 1)) / len(panels)
    looks = [(color, look) for key, _, color, look, _ in SERIES if key != "guided"]

    def middle(row):
        """The middle of a row. The measure where lower is better sits a little apart."""
        return top - row_height * (row + 0.5) - (apart if row == len(measures) - 1 else 0)

    for row, measure in enumerate(measures):
        y = middle(row)
        if row % 2 == 0:
            canvas.band(0, y - row_height / 2 + 1, TEXT_WIDTH, row_height - 2)
        lines = measure.split("\n")
        for index, line in enumerate(lines):
            canvas.text(5, y + (len(lines) - 1) * 4.5 - 2.8 - index * 9, line, anchor="start")
    for column, (title, values) in enumerate(panels.items()):
        left = label_width + column * (width + gap)
        canvas.text(left + width / 2, top + 6, title, 8.5, bold=True)
        for tick in (0, 25, 50, 75, 100):
            x = left + width * tick / 100
            canvas.line(x, bottom, x, top, 0.5, GRID)
            if tick % 50 == 0:
                anchor = {0: "start", 50: "middle", 100: "end"}[tick]
                canvas.text(x, bottom - 9.5, f"{tick}%", anchor=anchor, color=SOFT)
        canvas.line(left, bottom, left + width, bottom, 0.6)
        for row, measure in enumerate(measures):
            for value, (color, look), offset in zip(values[measure], looks, (4.7, -4.7)):
                y = middle(row) + offset
                low, high = left + width * value["low"], left + width * value["high"]
                canvas.line(low, y, high, y, 1.1, color)
                for x in (low, high):
                    canvas.line(x, y - 2, x, y + 2, 1.1, color)
                canvas.marker(left + width * value["count"] / value["total"], y, color, *look)
    canvas.legend(5, 2)
    return canvas.drawing


def models_figure(models, panels, normal, bold):
    """The workflows for each model size, one small panel per measure.

    `models` maps a model label to {"direct": row, "guided": row, "staged": row}. `panels`
    lists (title, note, function from a row to its value, axis maximum, ticks).
    """
    height = 150
    canvas = Canvas(height, normal, bold)
    gap, left_pad = 30, 20
    width = (TEXT_WIDTH - left_pad - gap * (len(panels) - 1)) / len(panels) - 4
    bottom, top = 36, height - 30
    names = list(models)
    for column, (title, note, value, maximum, ticks) in enumerate(panels):
        left = left_pad + column * (width + gap)
        canvas.text(left + width / 2, height - 9, title, 8.5, bold=True)
        canvas.text(left + width / 2, height - 19, note, color=SOFT)
        for tick in ticks:
            y = bottom + (top - bottom) * tick / maximum
            if tick:
                canvas.line(left, y, left + width, y, 0.5, GRID)
            canvas.text(left - 4, y - 2.8, str(tick), anchor="end", color=SOFT)
        canvas.line(left, bottom, left + width, bottom, 0.6)
        step = width / len(names)
        for method, _, color, look, dash in SERIES:
            points = []
            for index, name in enumerate(names):
                x = left + step * (index + 0.5)
                y = bottom + (top - bottom) * value(models[name][method]) / maximum
                points += [x, y]
            canvas.drawing.add(
                PolyLine(
                    points,
                    strokeColor=color,
                    strokeWidth=1.3,
                    strokeDashArray=dash,
                    strokeLineJoin=1,
                    strokeLineCap=1,
                )
            )
            for x, y in zip(points[::2], points[1::2]):
                canvas.marker(x, y, color, *look)
        for index, name in enumerate(names):
            canvas.text(left + step * (index + 0.5), bottom - 10, name, color=SOFT)
    canvas.legend(left_pad, 6, [key for key, *_ in SERIES], dashed=True)
    canvas.text(TEXT_WIDTH - 4, 6, "Horizontal axis: Qwen3 model size", anchor="end", color=SOFT)
    return canvas.drawing


def kinds_figure(kinds, workflows, normal, bold):
    """Every review/reject case as one square, by kind of case and workflow.

    `kinds` maps a kind's name to {"expected": "review" or "reject", "cases": n, and for each
    workflow {"accepted": a, "invalid": i, "held": h}}.
    """
    row, size, pitch, label_width = 10.4, 6.4, 8, 176
    groups = (
        ("review", "Cases that should go to review"),
        ("reject", "Cases that should be rejected"),
    )
    lines = sum(1 + sum(k["expected"] == group for k in kinds.values()) for group, _ in groups)
    total_y = 20
    bottom = total_y + 12
    top = bottom + lines * row + 4 * (len(groups) - 1)
    canvas = Canvas(top + 15, normal, bold)
    drawing = canvas.drawing
    column = (TEXT_WIDTH - label_width) / len(workflows)
    starts = [label_width + index * column for index in range(len(workflows))]

    def square(x, y, fill, stroke):
        inset = 0.25 if stroke else 0
        drawing.add(
            Rect(
                x + inset,
                y + inset,
                size - 2 * inset,
                size - 2 * inset,
                rx=1.1,
                ry=1.1,
                fillColor=fill,
                strokeColor=stroke,
                strokeWidth=0.5,
            )
        )

    for x, name in zip(starts, workflows):
        canvas.text(x, top + 5.2, name, 8.5, "start", True)
    canvas.line(0, top + 1, TEXT_WIDTH, top + 1, 0.6)
    y = top
    striped = False
    for group, title in groups:
        y -= row if group == groups[0][0] else row + 4
        canvas.text(0, y + 2.2, title, anchor="start", bold=True)
        for name, kind in kinds.items():
            if kind["expected"] != group:
                continue
            y -= row
            striped = not striped
            if striped:
                canvas.band(0, y - 0.6, TEXT_WIDTH, row)
            canvas.text(8, y + 2.2, name, anchor="start")
            for start, workflow in zip(starts, workflows):
                x = start
                for outcome, fill, stroke, _ in OUTCOMES:
                    for _ in range(kind[workflow].get(outcome, 0)):
                        square(x, y + 1.4, fill, stroke)
                        x += pitch
    canvas.line(0, bottom - 2, TEXT_WIDTH, bottom - 2, 0.6)
    cases = sum(kind["cases"] for kind in kinds.values())
    canvas.text(0, total_y, f"Accepted, of all {cases} cases", anchor="start")
    for start, workflow in zip(starts, workflows):
        accepted = sum(kind[workflow].get("accepted", 0) for kind in kinds.values())
        canvas.text(start, total_y, f"{accepted} of {cases}", anchor="start", bold=True)
    x = label_width
    for _, fill, stroke, name in OUTCOMES:
        square(x, 2, fill, stroke)
        canvas.text(x + size + 4, 2.6, name, anchor="start")
        x += size + 4 + stringWidth(name, normal, SMALL) + 14
    return drawing
