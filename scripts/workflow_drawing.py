"""The workflow figure, drawn once and rendered twice: in the report and in the README.

Each function draws on a pen whose y axis points down. A pen offers rect, line, flow, dot,
arrow, text, title, note, and text_width, and maps the style names used here to its own colors. Three hues
carry meaning: one for a model call, one for Python code, and one for the fact, which is
marked where a source states it, where it passes between steps, and where the CRM stores it.
"""

STEPS = (("Extract", "model"), ("Match", "python"), ("Verify", "model"), ("Decide", "python"))
DECISIONS = ("accept", "review", "reject")
KEY = (
    ("model", "Model call", 4),
    ("python", "Python code", 1),
    ("fact", "The fact being updated", 1),
)
WIDE = (468, 130)
NARROW = (176, 392)
PAGE_W, PAGE_H, TABLE_W, TABLE_ROW = 17, 22, 34, 6
# A text baseline this far below a box's middle centers 8 pt text in the box.
DROP = 2.8
# How far from the case the line into the two workflows splits.
JOINT = 8


def pages(pen, x, y):
    """The source documents: two small pages, with the quoted evidence marked on the front one."""
    pen.rect(x, y, PAGE_W, PAGE_H, "page", 1.5)
    x, y = x + 5, y + 4
    pen.rect(x, y, PAGE_W, PAGE_H, "page", 1.5)
    for index in range(5):
        top = y + 4 + index * 3.3
        if index == 2:
            pen.rect(x + 2.5, top - 1.1, PAGE_W - 6.5, 2.4, "fact", 0.6)
        else:
            pen.line(x + 2.5, top, x + PAGE_W - (2.5 if index % 2 else 5.5), top, "ink_line")


def table(pen, x, y, written=False):
    """The CRM: a small table of records. `written` marks the value that was just saved."""
    split = x + TABLE_W * 0.42
    pen.rect(x, y, TABLE_W, TABLE_ROW * 4, "table", 1.5)
    pen.rect(x, y, TABLE_W, TABLE_ROW, "table_head", 1.5)
    if written:
        pen.rect(split, y + TABLE_ROW * 2, x + TABLE_W - split, TABLE_ROW, "fact", 0)
    for index in range(1, 4):
        pen.line(x, y + TABLE_ROW * index, x + TABLE_W, y + TABLE_ROW * index, "rule")
    pen.line(split, y, split, y + TABLE_ROW * 4, "rule")
    pen.rect(x, y, TABLE_W, TABLE_ROW * 4, "outline", 1.5)


def labeled(pen, x, y, w, h, name, kind, radius):
    """A box with its name centered inside. A name that does not fit is refused."""
    assert pen.text_width(name) <= w - 6, f"{name!r} does not fit its box"
    pen.rect(x, y, w, h, kind, radius)
    pen.text(x + w / 2, y + h / 2 + DROP, name)


def step(pen, x, y, w, h, name, owner):
    """One step that runs on its own. A model call is rounded and Python code is square."""
    labeled(pen, x, y, w, h, name, owner, 8 if owner == "model" else 1.5)


def chip(pen, x, y, w, h, name, radius):
    labeled(pen, x, y, w, h, name, "chip", radius)


def carry(pen, start, end):
    """An arrow that carries the fact from one step to the next."""
    pen.arrow(start, end)
    (x0, y0), (x1, y1) = start, end
    length = max(abs(x1 - x0), abs(y1 - y0))
    x = (x0 + x1) / 2 - 2 * (x1 - x0) / length
    y = (y0 + y1) / 2 - 2 * (y1 - y0) / length
    pen.rect(x - 3.5, y - 2.6, 7, 5.2, "fact", 1)


def fork(pen, start, first, second):
    """One line out of the case that splits at a dot into an arrow for each workflow.

    The case as a whole feeds both workflows, so neither arrow starts beside one of its parts.
    """
    (x0, y0), (x1, y1), (x2, y2) = start, first, second
    if y1 == y2:
        joint, turns = (x0, y0 + JOINT), ((x1, y0 + JOINT), (x2, y0 + JOINT))
    else:
        joint, turns = (x0 + JOINT, y0), ((x0 + JOINT, y1), (x0 + JOINT, y2))
    pen.flow(start, joint)
    pen.flow(*turns)
    pen.dot(*joint)
    pen.arrow(turns[0], first)
    pen.arrow(turns[1], second)


def key(pen, x, y, entries=KEY):
    for kind, name, radius in entries:
        pen.rect(x, y - 7, 13, 8, kind, radius)
        pen.text(x + 18, y, name, anchor="start")
        x += 18 + pen.text_width(name) + 18


def draw_wide(pen):
    """Both workflows between the case on the left and the decision on the right."""
    margin, side, gap, box = 1, 46, 26, 46
    lane, second = 52, 60
    bottom = second + lane
    xs = [margin + side + gap + index * (box + gap) for index in range(4)]
    left, right = xs[0], xs[3] + box
    panel_x, panel_w = left - gap / 2, right - left + gap
    rows = (33, second + 33)
    decide_x = right + gap
    crm_x = decide_x + side + gap

    # The case: the source documents and the CRM records.
    pen.rect(margin, 0.5, side, bottom - 1, "group", 6)
    middle = margin + side / 2
    pen.title(middle, 12, "Case", anchor="middle")
    pages(pen, middle - (PAGE_W + 5) / 2, 20)
    pen.text(middle, 56, "Sources")
    table(pen, middle - TABLE_W / 2, 67)
    pen.text(middle, 102, "CRM")

    # Direct: one model call that holds all four steps.
    pen.rect(panel_x, 0, panel_w, lane, "panel", 7)
    pen.title(panel_x + 9, 12, "Direct", "one model call")
    pen.rect(left, rows[0] - 13, right - left, 26, "model", 8)
    for x, (name, _) in zip(xs, STEPS):
        chip(pen, x + 5, rows[0] - 8, box - 10, 16, name, 3)

    # Staged: the same steps, one box each.
    pen.rect(panel_x, second, panel_w, lane, "panel", 7)
    pen.title(panel_x + 9, second + 12, "Staged", "two model calls and two Python steps")
    for index, (x, (name, owner)) in enumerate(zip(xs, STEPS)):
        step(pen, x, rows[1] - 12, box, 24, name, owner)
        if index:
            carry(pen, (xs[index - 1] + box + 1.5, rows[1]), (x - 1.5, rows[1]))

    # The decision. Only accept reaches the CRM.
    pen.rect(decide_x, 0.5, side, bottom - 1, "group", 6)
    pen.title(decide_x + side / 2, 12, "Decision", anchor="middle")
    chips = [bottom / 2 + 8 + offset for offset in (-17, 0, 17)]
    for y, name in zip(chips, DECISIONS):
        chip(pen, decide_x + 6, y - 7, side - 12, 14, name, 7)
    table(pen, crm_x, chips[0] - TABLE_ROW * 2.5, written=True)
    pen.text(crm_x + TABLE_W / 2, chips[0] + TABLE_ROW * 1.5 + 11, "CRM")

    fork(pen, (margin + side + 1, bottom / 2), (left - 1.5, rows[0]), (left - 1.5, rows[1]))
    for y in rows:
        pen.arrow((right + 1.5, y), (decide_x - 1.5, y))
    carry(pen, (decide_x + side + 1.5, chips[0]), (crm_x - 1.5, chips[0]))
    key(pen, panel_x, WIDE[1] - 2.6)


def draw_narrow(pen):
    """The same figure for a narrow screen: the two workflows run down the page side by side."""
    width = NARROW[0]
    margin, gap, box_w, box_h, between = 1, 14, 56, 22, 20
    column = (width - 2 * margin - 8) / 2
    lefts = (margin, width - margin - column)
    mids = [x + column / 2 for x in lefts]

    # The case.
    case_h = 46
    pen.rect(margin, 0.5, width - 2 * margin, case_h, "group", 6)
    pen.title(9, case_h / 2 + 3.5, "Case")
    pages(pen, 40, 10)
    pen.text(66, case_h / 2 + 3.5, "Sources", anchor="start")
    table(pen, 104, case_h / 2 - TABLE_ROW * 2 + 0.5)
    pen.text(142, case_h / 2 + 3.5, "CRM", anchor="start")

    # The two workflows.
    top = case_h + 0.5 + between
    first = top + 40
    ys = [first + index * (box_h + between) for index in range(4)]
    panel_h = ys[3] + box_h + 9 - top
    notes = (("one model call",), ("two model calls,", "two Python steps"))
    for x, name, lines in zip(lefts, ("Direct", "Staged"), notes):
        pen.rect(x, top, column, panel_h, "panel", 7)
        pen.title(x + 9, top + 12, name)
        for index, line in enumerate(lines):
            assert pen.text_width(line) <= column - 16, f"{line!r} does not fit its column"
            pen.note(x + 9, top + 22.5 + index * 9.5, line)
        middle = x + column / 2
        pen.arrow((middle, top + panel_h + 1.5), (middle, top + panel_h + gap - 1.5))
    fork(pen, (width / 2, case_h + 1.5), (mids[0], top - 1.5), (mids[1], top - 1.5))
    pen.rect(mids[0] - box_w / 2, ys[0] - 2, box_w, ys[3] + box_h - ys[0] + 4, "model", 8)
    for index, (y, (name, owner)) in enumerate(zip(ys, STEPS)):
        chip(pen, mids[0] - box_w / 2 + 5, y + 3, box_w - 10, box_h - 6, name, 3)
        step(pen, mids[1] - box_w / 2, y, box_w, box_h, name, owner)
        if index:
            carry(pen, (mids[1], ys[index - 1] + box_h + 1.5), (mids[1], y - 1.5))

    # The decision. Only accept reaches the CRM.
    decide_y, decide_h = top + panel_h + gap, 30
    pen.rect(margin, decide_y, width - 2 * margin, decide_h, "group", 6)
    pen.title(9, decide_y + decide_h / 2 + 3.5, "Decision")
    chip_w = 34
    chips = [56 + index * (chip_w + 6) for index in range(3)]
    for x, name in zip(chips, DECISIONS):
        chip(pen, x, decide_y + 8, chip_w, 14, name, 7)
    accept = chips[0] + chip_w / 2
    crm_y = decide_y + decide_h + between
    carry(pen, (accept, decide_y + decide_h + 1.5), (accept, crm_y - 1.5))
    table(pen, accept - TABLE_W / 2, crm_y, written=True)
    pen.text(accept + TABLE_W / 2 + 6, crm_y + TABLE_ROW * 2 + DROP, "CRM", anchor="start")

    y = crm_y + TABLE_ROW * 4 + 18
    key(pen, margin, y, KEY[:2])
    key(pen, margin, y + 14, KEY[2:])
