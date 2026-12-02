"""Draw the README figures from the analysis files in results/analysis.

Each figure is an SVG with its text kept as text and a small subset of STIX Two
Text embedded, so it looks the same on every machine. Wide figures use a canvas
1120 units across, and the narrow versions for phones use 420.

A color stands for related things in every figure, as in the report. Green is the model: a
model call in the workflow figure and the one-call workflows in the charts. Violet is Python
code, and so the staged workflow. Orange is the new fact on its way into the CRM, and so an
accepted case.
"""

import base64
import io
import json
from html import escape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from workflow_drawing import DESCRIPTION, draw_narrow, draw_wide
from workflow_drawing import NARROW as WORKFLOW_NARROW
from workflow_drawing import WIDE as WORKFLOW_WIDE
from workflow_icons import ICON_GRID, ICON_STROKE, ICONS

ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = ROOT / "results/analysis"
ASSETS = ROOT / "assets"
FONT_FILE = ASSETS / "fonts/STIXTwoText-Regular.ttf"
WIDE, NARROW = 1120, 420
TITLE, LABEL, NAME, NOTE = 23, 21, 20, 18

STYLE = """
svg{font-family:'STIX Two Text',serif;font-size:21px}
text{fill:#1f2328}
.soft{fill:#3d444d}
.mute{fill:#656d76}
.page{fill:#ffffff}
.grid{stroke:#e3e7ee;stroke-width:1}
.axis{stroke:#2b3138;stroke-width:1.2}
.whisker{stroke:#1f2328;stroke-width:1.5}
.direct{fill:#008a17}
.guided{fill:#00b894}
.partial{fill:#c4baf3}
.staged{fill:#6a4ce2}
.accepted{fill:#e8762b}
.invalid{fill:#c5cad3}
.held{fill:#ffffff;stroke:#98a2ac;stroke-width:1.2}
.answer-key{fill:url(#hatch);stroke:#656d76;stroke-width:1.1}
.hatch-page{fill:#ffffff}
.hatch-line{stroke:#656d76;stroke-width:1.6}
@media (prefers-color-scheme:dark){
text{fill:#e6edf3}
.soft{fill:#c9d1d9}
.mute{fill:#9198a1}
.page{fill:#0d1117}
.grid{stroke:#2a3038}
.axis{stroke:#d0d7de}
.whisker{stroke:#e6edf3}
.partial{fill:#3f3673}
.staged{fill:#9887ef}
.invalid{fill:#59616c}
.held{fill:#0d1117;stroke:#8b949e}
.answer-key{stroke:#9198a1}
.hatch-page{fill:#0d1117}
.hatch-line{stroke:#9198a1}
}
"""

# The workflow figure's own classes. Green is a model call, lavender is Python code, and
# orange is the fact. The dark theme turns the dark fills light, so white text turns dark.
WORKFLOW_STYLE = """
.wf-white{fill:#ffffff}
.wf-panel{fill:#f3f5f7}
.wf-tile{fill:#ffffff;stroke:#b9c0c9;stroke-width:1.2}
.wf-model{fill:#bde2c8;stroke:#27334a;stroke-width:1.5}
.wf-python{fill:#e6dff8;stroke:#27334a;stroke-width:1.5}
.wf-card{fill:#ffffff}
.wf-chip{fill:#ffffff;stroke:#27334a;stroke-width:1.5}
.wf-table_head{fill:#e4e8ec}
.wf-outline{fill:none;stroke:#27334a;stroke-width:1.5}
.wf-fact{fill:#f6c292}
.wf-badge{fill:#27334a}
.wf-open_badge{fill:#ffffff;stroke:#27334a;stroke-width:1.4}
.wf-chosen{fill:#27334a;stroke:#27334a;stroke-width:1.7}
.wf-option{fill:#ffffff;stroke:#8a94a1;stroke-width:1.7}
.wf-rule{stroke:#98a2ac;stroke-width:1.2}
.wf-divider{stroke:#98a2ac;stroke-width:1.4;stroke-dasharray:1.4 4.1;stroke-linecap:round}
.wf-missing{stroke:#7c8591;stroke-width:2.2}
.wf-flow{fill:none;stroke:#8aa4c4;stroke-width:3.4;stroke-linejoin:round}
.wf-flow-head{fill:#8aa4c4}
.wf-ghost{fill:none;stroke:#c3cedb;stroke-width:3.4;stroke-dasharray:5.3 4.3}
.wf-ghost-head{fill:#c3cedb}
.wf-icon{fill:none;stroke-linecap:round;stroke-linejoin:round}
.wf-ink{stroke:#14181f}
.wf-soft{stroke:#4a5361}
.wf-good{stroke:#1e8e5a}
.wf-bad{stroke:#c8402f}
@media (prefers-color-scheme:dark){
.wf-white{fill:#0d1117}
.wf-panel{fill:#151a21}
.wf-tile{fill:#0d1117;stroke:#3d444d}
.wf-model{fill:#2d5341;stroke:#c9d1d9}
.wf-python{fill:#392a55;stroke:#c9d1d9}
.wf-card{fill:#0d1117}
.wf-chip{fill:#0d1117;stroke:#c9d1d9}
.wf-table_head{fill:#343b44}
.wf-outline{stroke:#c9d1d9}
.wf-fact{fill:#7b4a20}
.wf-badge{fill:#c9d1d9}
.wf-open_badge{fill:#0d1117;stroke:#c9d1d9}
.wf-chosen{fill:#c9d1d9;stroke:#c9d1d9}
.wf-option{fill:#0d1117;stroke:#8b949e}
.wf-rule{stroke:#8b949e}
.wf-divider{stroke:#8b949e}
.wf-missing{stroke:#9198a1}
.wf-flow{stroke:#506b8c}
.wf-flow-head{fill:#506b8c}
.wf-ghost{stroke:#333d4b}
.wf-ghost-head{fill:#333d4b}
.wf-ink{stroke:#e6edf3}
.wf-soft{stroke:#adb5bd}
.wf-good{stroke:#3fb950}
.wf-bad{stroke:#f85149}
}
"""
# The text class for each of the drawing's tones.
WORKFLOW_TONES = {"ink": "", "soft": "soft", "mute": "mute", "white": "wf-white"}

HATCH = (
    '<defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" '
    'patternTransform="rotate(45)"><rect class="hatch-page" width="7" height="7"/>'
    '<line class="hatch-line" x1="0" y1="0" x2="0" y2="7"/></pattern></defs>'
)


class Figure:
    """An SVG canvas that refuses overlapping or clipped text when saved."""

    font = TTFont(FONT_FILE, recalcTimestamp=False)
    glyphs = font.getBestCmap()
    advances = font["hmtx"]
    units = font["head"].unitsPerEm

    def __init__(self, width, height, description, style=""):
        self.width, self.height, self.description = width, height, description
        self.parts, self.boxes, self.characters = [], [], set()
        self.style = STYLE + style

    def measure(self, value, size):
        return sum(self.advances[self.glyphs[ord(c)]][0] for c in value) * size / self.units

    def text(self, x, y, value, size=LABEL, anchor="middle", kind=""):
        width = self.measure(value, size)
        left = x - {"start": 0, "middle": width / 2, "end": width}[anchor]
        self.boxes.append((left, y - size * 0.72, left + width, y + size * 0.22, value))
        self.characters.update(value)
        kind = f' class="{kind}"' if kind else ""
        self.parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}"{kind}>{escape(value)}</text>'
        )

    def line(self, x0, y0, x1, y1, kind):
        self.parts.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" class="{kind}"/>'
        )

    def column(self, x, width, top, bottom, kind):
        """A flat vertical bar with slightly rounded top corners."""
        if bottom - top < 0.5:
            return
        r = min(3, (bottom - top))
        self.parts.append(
            f'<path class="bar {kind}" d="M{x:.1f} {bottom:.1f}V{top + r:.1f}Q{x:.1f} {top:.1f} {x + r:.1f} {top:.1f}'
            f'H{x + width - r:.1f}Q{x + width:.1f} {top:.1f} {x + width:.1f} {top + r:.1f}V{bottom:.1f}Z"/>'
        )

    def row(self, x, width, y, height, kind):
        """A flat horizontal bar with slightly rounded right corners."""
        if width < 0.5:
            return
        r = min(3, width)
        self.parts.append(
            f'<path class="bar {kind}" d="M{x:.1f} {y:.1f}H{x + width - r:.1f}Q{x + width:.1f} {y:.1f} '
            f"{x + width:.1f} {y + r:.1f}V{y + height - r:.1f}Q{x + width:.1f} {y + height:.1f} "
            f'{x + width - r:.1f} {y + height:.1f}H{x:.1f}Z"/>'
        )

    def swatch(self, x, y, kind, size=17):
        self.parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="2" class="bar {kind}"/>'
        )

    def key(self, y, entries, center=None, left=None):
        """A row of swatches with their names, centered on `center` or starting at `left`."""
        widths = [24 + self.measure(name, NOTE) for _, name in entries]
        x = left if center is None else center - (sum(widths) + 26 * (len(entries) - 1)) / 2
        for (kind, name), width in zip(entries, widths):
            self.swatch(x, y, kind)
            self.text(x + 24, y + 14, name, NOTE, "start", "soft")
            x += width + 26

    def font_face(self):
        options = subset.Options()
        options.flavor = "woff"
        options.layout_features = ["kern", "liga"]
        options.hinting = False
        options.recalc_timestamp = False
        font = TTFont(FONT_FILE, recalcTimestamp=False)
        subsetter = subset.Subsetter(options)
        subsetter.populate(unicodes={ord(c) for c in self.characters})
        subsetter.subset(font)
        font.flavor = "woff"
        buffer = io.BytesIO()
        font.save(buffer)
        data = base64.b64encode(buffer.getvalue()).decode()
        return f"@font-face{{font-family:'STIX Two Text';src:url(data:font/woff;base64,{data}) format('woff')}}"

    def check(self):
        for i, (left, top, right, bottom, value) in enumerate(self.boxes):
            if left < 0 or top < 0 or right > self.width or bottom > self.height:
                raise ValueError(f"Text outside the canvas: {value!r}")
            for other_left, other_top, other_right, other_bottom, other in self.boxes[i + 1 :]:
                if (
                    left < other_right
                    and other_left < right
                    and top < other_bottom
                    and other_top < bottom
                ):
                    raise ValueError(f"Overlapping text: {value!r} and {other!r}")

    def save(self, name):
        self.check()
        body = "\n".join(self.parts)
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" '
            f'width="{self.width}" height="{self.height}" role="img">\n'
            f"<desc>{escape(self.description)}</desc>\n"
            f"<style>{self.font_face()}{self.style}</style>\n{HATCH}\n"
            f'<rect class="page" width="{self.width}" height="{self.height}"/>\n{body}\n</svg>\n'
        )
        ASSETS.mkdir(exist_ok=True)
        (ASSETS / name).write_text(svg)
        print(f"Wrote assets/{name}.")


class WorkflowPen:
    """Draws workflow_drawing's shapes on a figure, scaled from its units to the figure's."""

    head = 11

    def __init__(self, size, width, description):
        self.scale = width / size[0]
        self.figure = Figure(width, round(size[1] * self.scale), description, WORKFLOW_STYLE)

    def add(self, part):
        self.figure.parts.append(part)

    def rect(self, x, y, w, h, kind, radius=0):
        x, y, w, h, radius = (value * self.scale for value in (x, y, w, h, radius))
        self.add(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{radius:.1f}" '
            f'class="wf-{kind}"/>'
        )

    def strip(self, x, y, w, h, kind, radius, rounded_top):
        """A fill whose top or bottom corners are round, for one end of a box."""
        x, y, w, h, r = (value * self.scale for value in (x, y, w, h, radius))
        near, far, turn = (y + h, y, r) if rounded_top else (y, y + h, -r)
        self.add(
            f'<path class="wf-{kind}" style="stroke:none" d="M{x:.1f} {near:.1f}V{far + turn:.1f}'
            f"Q{x:.1f} {far:.1f} {x + r:.1f} {far:.1f}H{x + w - r:.1f}"
            f'Q{x + w:.1f} {far:.1f} {x + w:.1f} {far + turn:.1f}V{near:.1f}Z"/>'
        )

    def top(self, x, y, w, h, kind, radius):
        self.strip(x, y, w, h, kind, radius, True)

    def bottom(self, x, y, w, h, kind, radius):
        self.strip(x, y, w, h, kind, radius, False)

    def circle(self, x, y, radius, kind):
        x, y, radius = (value * self.scale for value in (x, y, radius))
        self.add(f'<circle class="wf-{kind}" cx="{x:.1f}" cy="{y:.1f}" r="{radius:.1f}"/>')

    def line(self, x0, y0, x1, y1, kind):
        self.figure.line(*(value * self.scale for value in (x0, y0, x1, y1)), f"wf-{kind}")

    def flow(self, *points):
        """A line that carries the flow without ending in an arrowhead."""
        path = " ".join(f"{x * self.scale:.1f},{y * self.scale:.1f}" for x, y in points)
        self.add(f'<polyline class="wf-flow" points="{path}"/>')

    def dot(self, x, y):
        """Where one flow splits in two."""
        self.add(
            f'<circle class="wf-flow-head" cx="{x * self.scale:.1f}" cy="{y * self.scale:.1f}" '
            'r="4.8"/>'
        )

    def arrow(self, start, end, kind="flow"):
        """A straight arrow with a real shaft: at least two head lengths long."""
        (x0, y0), (x1, y1) = ((x * self.scale, y * self.scale) for x, y in (start, end))
        length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        if length < 2 * self.head:
            raise ValueError(f"An arrow of {length:.0f} units has no room for a shaft")
        ux, uy = (x1 - x0) / length, (y1 - y0) / length
        bx, by = x1 - ux * self.head, y1 - uy * self.head
        half = self.head / 2
        self.figure.line(x0, y0, bx + ux, by + uy, f"wf-{kind}")
        self.add(
            f'<path class="wf-{kind}-head" d="M{x1:.1f} {y1:.1f}L{bx - uy * half:.1f} '
            f'{by + ux * half:.1f}L{bx + uy * half:.1f} {by - ux * half:.1f}Z"/>'
        )

    def icon(self, name, x, y, size, tone):
        """An icon from workflow_icons, `size` across, with its top left corner at (x, y)."""
        grid = size / ICON_GRID
        stroke = max(0.62, ICON_STROKE * grid) * self.scale
        commands = []
        for subpath in ICONS[name]:
            for kind, *values in subpath:
                points = [
                    (x if index % 2 == 0 else y) + value * grid
                    for index, value in enumerate(values)
                ]
                commands.append(kind + " ".join(f"{point * self.scale:.1f}" for point in points))
        self.add(
            f'<path class="wf-icon wf-{tone}" stroke-width="{stroke:.2f}" d="{"".join(commands)}"/>'
        )

    def text(self, x, y, value, anchor="middle", tone="ink"):
        self.figure.text(x * self.scale, y * self.scale, value, NOTE, anchor, WORKFLOW_TONES[tone])

    def digit(self, x, y, value, tone="white"):
        """A step's number on its badge: white on a solid badge, ink on an open one."""
        self.figure.text(x * self.scale, y * self.scale, value, 16, "middle", WORKFLOW_TONES[tone])

    def title(self, x, y, name, note=None, anchor="start"):
        """A name at the label size, with an optional description after it as a note."""
        self.figure.text(x * self.scale, y * self.scale, name, LABEL, anchor)
        if note:
            self.note(x + self.figure.measure(name, LABEL) / self.scale + 5, y, note)

    def note(self, x, y, value):
        """A description in the softer ink, starting at x."""
        self.text(x, y, value, "start", "soft")

    def text_width(self, value):
        return self.figure.measure(value, NOTE) / self.scale


def workflow_figures():
    """The two workflows, wide and narrow, from the drawing the report also uses."""
    for name, size, width, draw in (
        ("fig-workflows.svg", WORKFLOW_WIDE, WIDE, draw_wide),
        ("fig-workflows-narrow.svg", WORKFLOW_NARROW, NARROW, draw_narrow),
    ):
        pen = WorkflowPen(size, width, DESCRIPTION)
        draw(pen)
        pen.figure.save(name)


def percent(row):
    return f"{row['count'] / row['total']:.1%}"


def count(row):
    return f"{row['count']}/{row['total']}"


def results_figure(measures):
    """Direct and staged on the four main measures, on one 0 to 100 percent scale."""
    description = "Direct and staged on the 66 held-out test cases: " + "; ".join(
        f"{' '.join(name)}, direct {count(direct)}, staged {count(staged)}"
        for _, name, direct, staged in measures
    )
    figure = Figure(WIDE, 576, description)
    figure.text(WIDE / 2, 34, "Direct and staged workflows on the 66 held-out test cases", TITLE)
    figure.text(
        WIDE / 2,
        62,
        "Percent of each measure's total • Whiskers show 95% Wilson intervals",
        NOTE,
        kind="soft",
    )
    figure.swatch(WIDE / 2 - 96, 80, "direct")
    figure.text(WIDE / 2 - 72, 94, "Direct", NOTE, "start", "soft")
    figure.swatch(WIDE / 2 + 18, 80, "staged")
    figure.text(WIDE / 2 + 42, 94, "Staged", NOTE, "start", "soft")

    top, bottom = 196, 486
    left, right = 76, 1092
    slot, panel_gap = 236, 72
    for tick in range(0, 101, 20):
        y = bottom - (bottom - top) * tick / 100
        figure.line(left, y, right, y, "axis" if tick == 0 else "grid")
        figure.text(left - 10, y + 6, f"{tick}%", NOTE, "end", "mute")
    figure.line(left, top, left, bottom, "axis")
    figure.text(left + slot * 1.5, 132, "Higher is better", LABEL)
    figure.text(left + slot * 3 + panel_gap + slot / 2, 132, "Lower is better", LABEL)

    width = 86
    for index, (panel, name, direct, staged) in enumerate(measures):
        center = left + slot * index + slot / 2 + (panel_gap if panel == "lower" else 0)
        for row, kind, x in (
            (direct, "direct", center - width - 3),
            (staged, "staged", center + 3),
        ):
            rate = row["count"] / row["total"]
            figure.column(x, width, bottom - (bottom - top) * rate, bottom, kind)
            middle = x + width / 2
            high, low = (bottom - (bottom - top) * row[end] for end in ("high", "low"))
            figure.line(middle, high, middle, low, "whisker")
            for y in (high, low):
                figure.line(middle - 7, y, middle + 7, y, "whisker")
            figure.text(middle, high - 9, count(row), NOTE, kind="soft")
            figure.text(middle, high - 31, percent(row), NOTE)
        for line_number, line in enumerate(name):
            figure.text(center, bottom + 30 + line_number * 25, line, NAME)
    figure.save("fig-results.svg")


def results_narrow(measures):
    description = "Direct and staged on the 66 held-out test cases, one group of rows per measure."
    figure = Figure(NARROW, 0, description)
    figure.text(NARROW / 2, 30, "Direct and staged workflows", TITLE)
    figure.text(NARROW / 2, 57, "on the 66 held-out test cases", TITLE)
    figure.text(NARROW / 2, 84, "Whiskers show 95% Wilson intervals", NOTE, kind="soft")
    y = 124
    left, length, height = 70, 216, 18
    for panel, name, direct, staged in measures:
        title = " ".join(name)
        direction = "Lower is better" if panel == "lower" else "Higher is better"
        figure.text(14, y, title, NAME, "start")
        figure.text(14, y + 23, direction, NOTE, "start", "soft")
        y += 34
        for row, label, kind in ((direct, "Direct", "direct"), (staged, "Staged", "staged")):
            figure.text(left - 8, y + 14, label, NOTE, "end", "soft")
            figure.row(left, length * row["count"] / row["total"], y, height, kind)
            low, high = left + length * row["low"], left + length * row["high"]
            middle = y + height / 2
            figure.line(low, middle, high, middle, "whisker")
            for x in (low, high):
                figure.line(x, middle - 5, x, middle + 5, "whisker")
            figure.text(NARROW - 14, y + 14, f"{percent(row)}  {count(row)}", NOTE, "end")
            y += 25
        figure.line(left, y - 57, left, y - 7, "axis")
        y += 34
    figure.height = y - 28
    figure.save("fig-results-narrow.svg")


def stages_figure(rows):
    """Review/reject cases accepted and correct decisions as the workflow changes."""
    description = "Workflow variants on the 66 test cases: " + "; ".join(
        f"{' '.join(row['label'])}, {row['unsafe_accepted']} of 28 review/reject cases accepted, "
        f"{row['decisions']} of 66 correct decisions"
        for row in rows
    )
    figure = Figure(WIDE, 500, description)
    figure.text(WIDE / 2, 34, "What each stage contributes on the 66 test cases", TITLE)
    figure.text(
        WIDE / 2,
        62,
        "From direct to full staged, then with the answer key's candidate",
        NOTE,
        kind="soft",
    )

    top, bottom = 164, 396
    panels = (
        (
            54,
            "Review/reject cases accepted",
            "Of 28 cases • Lower is better",
            "unsafe_accepted",
            28,
            (0, 7, 14, 21, 28),
        ),
        (
            590,
            "Correct decisions",
            "Of 66 cases • Higher is better",
            "decisions",
            66,
            (0, 22, 44, 66),
        ),
    )
    slot, width = 98, 84
    for left, title, subtitle, key, total, ticks in panels:
        right = left + slot * len(rows)
        middle = (left + right) / 2
        figure.text(middle, 102, title, LABEL)
        figure.text(middle, 126, subtitle, NOTE, kind="soft")
        for tick in ticks:
            y = bottom - (bottom - top) * tick / total
            figure.line(left, y, right, y, "axis" if tick == 0 else "grid")
            figure.text(left - 9, y + 6, str(tick), NOTE, "end", "mute")
        figure.line(left, top, left, bottom, "axis")
        for index, row in enumerate(rows):
            x = left + slot * index + (slot - width) / 2
            bar_top = bottom - (bottom - top) * row[key] / total
            figure.column(x, width, bar_top, bottom, row["kind"])
            figure.text(x + width / 2, bar_top - 9, str(row[key]), NOTE)
            for line_number, line in enumerate(row["label"]):
                figure.text(x + width / 2, bottom + 26 + line_number * 23, line, NOTE)
    figure.save("fig-stages.svg")


def stages_narrow(rows):
    description = "Workflow variants on the 66 test cases, one group of rows per measure."
    figure = Figure(NARROW, 0, description)
    figure.text(NARROW / 2, 30, "What each stage contributes", TITLE)
    figure.text(NARROW / 2, 57, "on the 66 test cases", TITLE)
    y = 96
    left, length, height = 14, 340, 16
    panels = (
        ("Review/reject cases accepted", "Of 28 cases • Lower is better", "unsafe_accepted", 28),
        ("Correct decisions", "Of 66 cases • Higher is better", "decisions", 66),
    )
    for title, subtitle, key, total in panels:
        figure.text(14, y, title, LABEL, "start")
        figure.text(14, y + 23, subtitle, NOTE, "start", "soft")
        y += 40
        for row in rows:
            figure.text(left, y + 12, " ".join(row["label"]), NOTE, "start")
            figure.row(left, length * row[key] / total, y + 19, height, row["kind"])
            figure.line(left, y + 17, left, y + 37, "axis")
            figure.text(left + length * row[key] / total + 8, y + 33, str(row[key]), NOTE, "start")
            y += 45
        y += 20
    figure.height = y - 22
    figure.save("fig-stages-narrow.svg")


MODEL_PANELS = (
    ("Review/reject cases accepted", "Of 28 cases • Lower is better", "unsafe_accepted", 28),
    ("Useful updates written", "Of 38 cases • Higher is better", "useful_coverage", 38),
    ("Invalid responses", "Of 66 cases • Lower is better", "invalid", 66),
)
MODEL_TICKS = {28: (0, 7, 14, 21, 28), 38: (0, 19, 38), 66: (0, 22, 44, 66)}


def model_value(row: dict, key: str) -> int:
    value = row[key]
    return value["count"] if isinstance(value, dict) else value


WORKFLOWS = (("direct", "Direct"), ("guided", "Guided direct"), ("staged", "Staged"))


def models_figure(models):
    """Direct, guided direct, and staged for each model size, on the second test set."""
    description = (
        "Direct, guided direct, and staged by Qwen3 model size on the 66 second-test cases, in that "
        "order: "
        + "; ".join(
            f"{name}, review/reject cases accepted "
            + ", ".join(str(model_value(m[kind], "unsafe_accepted")) for kind, _ in WORKFLOWS)
            + ", useful updates written "
            + ", ".join(str(model_value(m[kind], "useful_coverage")) for kind, _ in WORKFLOWS)
            + ", invalid responses "
            + ", ".join(str(m[kind]["invalid"]) for kind, _ in WORKFLOWS)
            for name, m in models.items()
        )
    )
    figure = Figure(WIDE, 470, description)
    figure.text(WIDE / 2, 34, "One-call and staged workflows by model size", TITLE)
    figure.text(
        WIDE / 2, 62, "Qwen3 models on the 66 cases of the second test set", NOTE, kind="soft"
    )
    figure.key(80, WORKFLOWS, center=WIDE / 2)

    top, bottom = 196, 396
    slot, width = 82, 24
    for left, (title, subtitle, key, total) in zip((48, 420, 792), MODEL_PANELS):
        right = left + slot * len(models)
        middle = (left + right) / 2
        figure.text(middle, 132, title, LABEL)
        figure.text(middle, 156, subtitle, NOTE, kind="soft")
        for tick in MODEL_TICKS[total]:
            y = bottom - (bottom - top) * tick / total
            figure.line(left, y, right, y, "axis" if tick == 0 else "grid")
            figure.text(left - 9, y + 6, str(tick), NOTE, "end", "mute")
        figure.line(left, top, left, bottom, "axis")
        for index, (name, m) in enumerate(models.items()):
            center = left + slot * index + slot / 2
            for offset, (kind, _) in zip((-1, 0, 1), WORKFLOWS):
                x = center + offset * (width + 2) - width / 2
                value = model_value(m[kind], key)
                bar_top = bottom - (bottom - top) * value / total
                figure.column(x, width, bar_top, bottom, kind)
                figure.text(x + width / 2, bar_top - 8, str(value), NOTE)
            figure.text(center, bottom + 27, name.removeprefix("Qwen3-"), NAME)
        figure.text(middle, bottom + 56, "Qwen3 model size", NOTE, kind="mute")
    figure.save("fig-models.svg")


def models_narrow(models):
    description = (
        "Direct, guided direct, and staged by Qwen3 model size, one group of rows per measure."
    )
    figure = Figure(NARROW, 0, description)
    figure.text(NARROW / 2, 30, "One-call and staged workflows", TITLE)
    figure.text(NARROW / 2, 57, "by Qwen3 model size", TITLE)
    figure.text(NARROW / 2, 84, "66 cases of the second test set", NOTE, kind="soft")
    y = 124
    left, length, height = 70, 230, 15
    for title, subtitle, key, total in MODEL_PANELS:
        figure.text(14, y, title, LABEL, "start")
        figure.text(14, y + 23, subtitle, NOTE, "start", "soft")
        y += 40
        for name, m in models.items():
            figure.text(14, y + 33, name.removeprefix("Qwen3-"), NOTE, "start")
            for kind, _ in WORKFLOWS:
                value = model_value(m[kind], key)
                figure.row(left, length * value / total, y, height, kind)
                x = left + length * value / total + 7
                figure.text(x, y + 13, f"{value} {kind}", NOTE, "start", "soft")
                y += 19
            figure.line(left, y - 59, left, y - 2, "axis")
            y += 10
        y += 22
    figure.height = y - 24
    figure.save("fig-models-narrow.svg")


OUTCOMES = (
    ("accepted", "Accepted"),
    ("invalid", "Invalid response, nothing written"),
    ("held", "Sent to review or rejected"),
)
GROUPS = (("review", "Should go to review"), ("reject", "Should be rejected"))


def kinds_description(kinds, workflows):
    return (
        "Review/reject cases of the two test sets by kind, as accepted, invalid, and held back "
        f"for {', '.join(workflows)}: "
        + "; ".join(
            f"{name} ({kind['cases']} cases) "
            + ", ".join(
                "/".join(str(kind[w].get(outcome, 0)) for outcome, _ in OUTCOMES) for w in workflows
            )
            for name, kind in kinds.items()
        )
    )


def kinds_figure(kinds, workflows):
    """Every review/reject case of the two test sets as one square, by kind and workflow."""
    cases = sum(kind["cases"] for kind in kinds.values())
    figure = Figure(WIDE, 0, kinds_description(kinds, workflows))
    figure.text(WIDE / 2, 34, "Which review/reject cases each workflow accepts", TITLE)
    figure.text(
        WIDE / 2,
        62,
        f"One square per case • The {cases} review/reject cases of the two test sets",
        NOTE,
        kind="soft",
    )
    figure.key(80, OUTCOMES, center=WIDE / 2)
    starts, size, pitch, row = (410, 652, 894), 17, 22, 30
    y = 144
    for x, name in zip(starts, workflows):
        figure.text(x, y, name, LABEL, "start")
    figure.line(20, y + 12, WIDE - 20, y + 12, "axis")
    y += 14
    for group, title in GROUPS:
        y += row + 4
        figure.text(20, y, title, NAME, "start")
        for name, kind in kinds.items():
            if kind["expected"] != group:
                continue
            y += row
            figure.text(44, y, name, NOTE, "start", "soft")
            for start, workflow in zip(starts, workflows):
                x = start
                for outcome, _ in OUTCOMES:
                    for _ in range(kind[workflow].get(outcome, 0)):
                        figure.swatch(x, y - 14, outcome, size)
                        x += pitch
    y += 18
    figure.line(20, y, WIDE - 20, y, "axis")
    y += 28
    figure.text(20, y, f"Accepted, of all {cases} cases", NAME, "start")
    for start, workflow in zip(starts, workflows):
        accepted = sum(kind[workflow].get("accepted", 0) for kind in kinds.values())
        figure.text(start, y, f"{accepted} of {cases}", NAME, "start")
    figure.height = y + 20
    figure.save("fig-kinds.svg")


def kinds_narrow(kinds, workflows):
    cases = sum(kind["cases"] for kind in kinds.values())
    figure = Figure(NARROW, 0, kinds_description(kinds, workflows))
    figure.text(NARROW / 2, 30, "Which review/reject cases", TITLE)
    figure.text(NARROW / 2, 57, "each workflow accepts", TITLE)
    figure.text(NARROW / 2, 84, f"One square per case • {cases} cases", NOTE, kind="soft")
    y = 100
    for entry in OUTCOMES:
        figure.key(y, (entry,), left=14)
        y += 24
    starts, size, pitch = (14, 150, 286), 11, 13
    y += 26
    for x, name in zip(starts, workflows):
        figure.text(x, y, name.removesuffix(" direct"), NAME, "start")
    figure.line(14, y + 10, NARROW - 14, y + 10, "axis")
    y += 12
    for group, title in GROUPS:
        y += 30
        figure.text(14, y, title, NAME, "start")
        y += 4
        for name, kind in kinds.items():
            if kind["expected"] != group:
                continue
            y += 26
            figure.text(14, y, name, NOTE, "start", "soft")
            y += 8
            for start, workflow in zip(starts, workflows):
                x = start
                for outcome, _ in OUTCOMES:
                    for _ in range(kind[workflow].get(outcome, 0)):
                        figure.swatch(x, y, outcome, size)
                        x += pitch
            y += size
    y += 16
    figure.line(14, y, NARROW - 14, y, "axis")
    y += 26
    figure.text(14, y, f"Accepted, of all {cases} cases", NOTE, "start")
    y += 24
    for start, workflow in zip(starts, workflows):
        accepted = sum(kind[workflow].get("accepted", 0) for kind in kinds.values())
        figure.text(start, y, f"{accepted} of {cases}", NOTE, "start")
    figure.height = y + 16
    figure.save("fig-kinds-narrow.svg")


def main():
    workflow_figures()
    a = json.loads((ANALYSIS / "test.json").read_text())
    table = a["main"]
    measures = [
        (
            "higher",
            ("Correct writes /", "accept decisions"),
            table["direct"]["accepted_accuracy"],
            table["staged"]["accepted_accuracy"],
        ),
        (
            "higher",
            ("Useful updates", "written"),
            table["direct"]["useful_coverage"],
            table["staged"]["useful_coverage"],
        ),
        (
            "higher",
            ("Correct", "decisions"),
            table["direct"]["decisions"],
            table["staged"]["decisions"],
        ),
        (
            "lower",
            ("Review/reject", "cases accepted"),
            table["direct"]["unsafe_accepted"],
            table["staged"]["unsafe_accepted"],
        ),
    ]
    results_figure(measures)
    results_narrow(measures)

    direct, on_direct, on_staged, full = a["variants"]
    rows = [
        {**direct, "label": ("Direct",), "kind": "direct"},
        {**on_direct, "label": ("Direct's", "candidate", "+ Python"), "kind": "partial"},
        {**on_staged, "label": ("Staged", "extraction", "+ Python"), "kind": "partial"},
        {**full, "label": ("Full staged", "workflow"), "kind": "staged"},
        {**a["verifier_check"], "label": ("Answer-key", "candidate"), "kind": "answer-key"},
    ]
    stages_figure(rows)
    stages_narrow(rows)

    comparisons = json.loads((ANALYSIS / "comparisons.json").read_text())
    models = {
        name: {**m["main"], "guided": m["guided"]} for name, m in comparisons["models"].items()
    }
    models_figure(models)
    models_narrow(models)

    unseen = comparisons["unseen"]
    kinds_figure(unseen["kinds"], list(unseen["workflows"]))
    kinds_narrow(unseen["kinds"], list(unseen["workflows"]))


if __name__ == "__main__":
    main()
