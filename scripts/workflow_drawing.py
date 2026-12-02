"""The workflow figure, drawn once and rendered twice: in the report and in the README.

The figure follows one real test case through both workflows. Each function draws on a pen
whose y axis points down. A pen offers rect, top, bottom, circle, line, flow, dot, arrow,
icon, text, title, note, digit, and text_width, and maps the style names used here to its own
colors. Three hues carry meaning: one for a model call, one for Python code, and one for the
fact, which is marked where the source states it, where a step extracts it, and where the
CRM stores it.
"""

STEPS = (("Extract", "model"), ("Match", "python"), ("Verify", "model"), ("Decide", "python"))
DECISIONS = ("accept", "review", "reject")
MATCHES = ("matched", "ambiguous", "new")
SUPPORT = ("supported", "uncertain", "contradicted")
# Test case scenario-05-3 as it ran in results/test. tests/test_figure.py checks every value
# against the saved run. The quote is the sentence that states the fact: direct quoted exactly
# these words, and staged quoted the whole source, which contains them. Each check has an
# icon, a name, and whether the case passed it.
EXAMPLE = {
    "case": "scenario-05-3",
    "request": ("Role update for", "Lorenzo Mensah"),
    "quote": ("Lorenzo Mensah took up the COO post", "on September 12, 2025."),
    "quote_narrow": ("Lorenzo Mensah took up", "the COO post on", "September 12, 2025."),
    "subject": "Lorenzo Mensah",
    "crm": ("CEO", "2026-10-01"),
    "candidate": ("COO", "2025-09-12"),
    "match": "matched",
    "support": "supported",
    "checks": (
        ("quote", "source and quote", True),
        ("crm", "one record", True),
        ("verify", "supported", True),
        ("date", "newer than CRM", False),
    ),
    # Each workflow's decision, whether it was the right one, and what it did to the CRM.
    "direct": ("accept", False, "the older role replaced the newer one"),
    "staged": ("reject", True, "the CRM keeps the newer role"),
}
# What the figure shows, for a reader who cannot see it. The README and the design memo use
# the same words as their alt text.
DESCRIPTION = (
    "One test case followed through the two workflows. The case has a request for the role of "
    "Lorenzo Mensah, a source that says Lorenzo Mensah took up the COO post on September 12, "
    "2025, and a CRM record with the role CEO since October 1, 2026. Direct asks one model call "
    "to extract, match, verify, and decide. Its one response returned the fact and a match to "
    "one record, with no evidence label and no checks, and it accepted the update, so the older "
    "role replaced the newer one. Staged runs the same four steps one after another. Extract is a model call "
    "that reads the request and the source. Match is Python code that reads the CRM and found "
    "one record. Verify is a model call that reads the request and the source and found the "
    "evidence supported. Decide is Python code that reads all of it. Its checks passed for the "
    "source and the quote, the single record, and the support, and failed because the role is "
    "not newer than the one in the CRM. Staged rejected the update, so the CRM keeps the newer "
    "role."
)
# What the one direct response returned for the last two steps in the example case. It has no
# evidence label and lists no checks, so these say what is missing.
MISSING = {"Verify": "not returned", "Decide": "no checks returned"}
KEY = (("model", "Model call", 5), ("python", "Python code", 1.5))
FACT, RESULT = "The new fact from the source", "The result in this case"
WIDE = (468, 256)
NARROW = (176, 741)
# The height of a staged step's card and of one row of text inside it.
CARD_H, ROW = 62, 10.2
# A text baseline this far below a row's middle centers 8 pt text in the row.
DROP = 2.8
ICON = 8.4
# The space between two boxes that an arrow joins, and how far the arrow stops short of each.
GAP, CLEAR = 12.5, 1.5


def field(pen, x, y, icon, value, tone="ink"):
    """One value after the icon that names its kind. `y` is the middle of the row."""
    pen.icon(icon, x, y - ICON / 2, ICON, "soft")
    pen.text(x + ICON + 3.2, y + DROP, value, "start", tone)
    return x + ICON + 3.2 + pen.text_width(value)


def radio(pen, x, y, label, chosen):
    """One of a step's possible results. The one the example case got is filled."""
    pen.circle(x + 3, y, 2.5, "chosen" if chosen else "option")
    pen.text(x + 9.5, y + DROP, label, "start", "ink" if chosen else "mute")


def badge(pen, x, y, number, solid=True):
    """A step's number. A staged step has a solid badge, and a step inside the one direct call
    has an open one."""
    pen.circle(x, y, 4.6, "badge" if solid else "open_badge")
    pen.digit(x, y + 2.5, str(number), "white" if solid else "ink")


def card(pen, x, y, w, number, name, owner):
    """A staged step's box: its number, its name, and who runs it. Returns the first row's middle.

    A model call has round corners and Python code has square ones, so the two also differ
    in a grayscale print.
    """
    radius, head = (6 if owner == "model" else 1.5), 15
    pen.rect(x, y, w, CARD_H, "card", radius)
    pen.top(x, y, w, head, owner, radius)
    pen.rect(x, y, w, CARD_H, "outline", radius)
    badge(pen, x + 9, y + head / 2, number)
    pen.text(x + 17, y + head / 2 + DROP, name, "start")
    pen.icon(owner, x + w - 14.5, y + head / 2 - 4.8, 9.6, "ink")
    return y + head + 3.4 + ROW / 2


def step(pen, x, y, w, number, name, owner):
    """A staged step with the result it returned for the example case."""
    e = EXAMPLE
    first = card(pen, x, y, w, number, name, owner)
    rows = [first + ROW * index for index in range(4)]
    room = x + w - 3
    if name == "Extract":
        pen.rect(x + 3, rows[1] - ROW / 2, min(w, 74) - 6, ROW * 2, "fact", 1.5)
        fields = ("person", e["subject"]), ("role", e["candidate"][0]), ("date", e["candidate"][1])
        for row, (icon, value) in zip(rows, (*fields, ("quote", "exact quote"))):
            assert field(pen, x + 5, row, icon, value) <= room, f"{value!r} does not fit"
    elif name in ("Match", "Verify"):
        icon, title, options, chosen = {
            "Match": ("crm", "CRM record", MATCHES, e["match"]),
            "Verify": ("verify", "evidence", SUPPORT, e["support"]),
        }[name]
        assert field(pen, x + 5, rows[0], icon, title, "soft") <= room, f"{title!r} does not fit"
        for row, label in zip(rows[1:], options):
            assert x + 15.5 + pen.text_width(label) <= room, f"{label!r} does not fit"
            radio(pen, x + 6, row, label, label == chosen)
    else:
        for row, (icon, label, passed) in zip(rows, e["checks"]):
            assert field(pen, x + 5, row, icon, label) <= x + w - 15, f"{label!r} does not fit"
            mark, tone = ("pass", "good") if passed else ("fail", "bad")
            pen.icon(mark, x + w - 12.5, row - 4, 8, tone)


def returned(pen, x, y, name):
    """What the one direct response returned for a step in the example case, starting at x.

    It returned the same fact and the same match as staged. It has no evidence label and lists
    no checks, so the last two steps show a dash and what is missing. Returns the right edge.
    """
    if name == "Extract":
        role, day = EXAMPLE["candidate"]
        width = pen.text_width(role) + pen.text_width(day) + 13
        pen.rect(x - 1, y - 5.6, width, 11.2, "fact", 1.5)
        pen.text(x + 2.5, y + DROP, role, "start")
        pen.text(x + width - 4.5, y + DROP, day, "end")
        return x - 1 + width
    if name == "Match":
        radio(pen, x, y, EXAMPLE["match"], True)
        return x + 9.5 + pen.text_width(EXAMPLE["match"])
    pen.line(x + 0.5, y, x + 5.5, y, "missing")
    pen.text(x + 9.5, y + DROP, MISSING[name], "start", "mute")
    return x + 9.5 + pen.text_width(MISSING[name])


def selector(pen, x, y, w, chosen):
    """The decision: the three possible ones, with the example case's filled. Returns accept's middle."""
    row, last = 12, len(DECISIONS) - 1
    pen.rect(x, y, w, row * 3, "card", 4)
    for index, name in enumerate(DECISIONS):
        top = y + index * row
        if name == chosen:
            shape = pen.top if index == 0 else pen.bottom if index == last else pen.rect
            shape(x, top, w, row, "chosen", 4 if index in (0, last) else 0)
        elif index and DECISIONS[index - 1] != chosen:
            pen.line(x, top, x + w, top, "rule")
        tone = "white" if name == chosen else "soft"
        pen.text(x + w / 2, top + row / 2 + DROP, name, "middle", tone)
    pen.rect(x, y, w, row * 3, "outline", 4)
    return y + row / 2


def crm_table(pen, x, y, w, role, date, written):
    """The CRM record's role and its date after a workflow ran. `written` marks a new value."""
    head, body = 11, 2 * ROW + 1
    pen.rect(x, y, w, head + body, "card", 2)
    pen.top(x, y, w, head, "table_head", 2)
    if written:
        pen.bottom(x, y + head, w, body, "fact", 2)
    pen.line(x, y + head, x + w, y + head, "rule")
    pen.rect(x, y, w, head + body, "outline", 2)
    pen.icon("crm", x + w / 2 - 12.5, y + 1.7, 7.6, "soft")
    pen.text(x + w / 2 + 5.5, y + head / 2 + DROP, "CRM", "middle", "soft")
    pen.text(x + w / 2, y + head + ROW / 2 + DROP + 0.4, role)
    pen.text(x + w / 2, y + head + ROW * 1.5 + DROP + 0.2, date)


def outcome(pen, x, y, name):
    """A workflow's decision for the example case and the CRM record after it.

    Only accept writes to the CRM, so its arrow is faint when the decision was another one.
    """
    decision = EXAMPLE[name][0]
    width, table_w = 40, 43
    accept = selector(pen, x, y, width, decision)
    table_x = x + width + GAP
    kind = "flow" if decision == "accept" else "ghost"
    pen.arrow((x + width + CLEAR, accept), (table_x - CLEAR, accept), kind)
    written = decision == "accept"
    crm_table(pen, table_x, y + 0.5, table_w, *EXAMPLE["candidate" if written else "crm"], written)
    return table_x + table_w


def verdict(pen, x, y, name):
    """What a workflow's decision did to the CRM in the example case, ending at x."""
    _, right, words = EXAMPLE[name]
    mark, tone = ("right", "good") if right else ("wrong", "bad")
    pen.icon(mark, x - pen.text_width(words) - 12.5, y - 7.6, 9.4, tone)
    pen.text(x, y, words, "end", "soft")


def tile(pen, x, y, w, h, icon, label, cell):
    """One part of the case: its icon and name, with room beside them for the real content."""
    assert pen.text_width(label) <= cell - 4, f"{label!r} does not fit its cell"
    pen.rect(x, y, w, h, "tile", 4)
    pen.icon(icon, x + cell / 2 - 5.5, y + h / 2 - 10.9, 11, "ink")
    pen.text(x + cell / 2, y + h / 2 + 9.7, label, "middle", "soft")
    return x + cell


def quotation(pen, x, y, lines, pitch):
    """The sentence the source states, marked the way a highlighter would mark it."""
    for index, line in enumerate(lines):
        middle = y + index * pitch
        pen.rect(x + 1, middle - 4.9, pen.text_width(line) + 5, 9.8, "fact", 1.2)
        pen.text(x + 3.5, middle + DROP, line, "start")


def record(pen, x, first, second):
    """The CRM record as the case gives it: the person, the role, and the role's date."""
    field(pen, x, first, "person", EXAMPLE["subject"])
    after = field(pen, x, second, "role", EXAMPLE["crm"][0])
    return field(pen, after + 8, second, "date", EXAMPLE["crm"][1])


def key_kinds(pen, x, y):
    """Who runs a step: the model or Python code."""
    for kind, name, radius in KEY:
        pen.rect(x, y - 8.4, 15, 11, kind, radius)
        pen.icon(kind, x + 3.4, y - 7, 8.2, "ink")
        pen.text(x + 20, y, name, "start")
        x += 20 + pen.text_width(name) + 16
    return x


def key_fact(pen, x, y):
    pen.rect(x, y - 7.2, 13, 8.6, "fact", 1.5)
    pen.text(x + 18, y, FACT, "start")
    return x + 18 + pen.text_width(FACT) + 16


def key_result(pen, x, y):
    pen.circle(x + 3, y - 2.9, 2.5, "chosen")
    pen.text(x + 9.5, y, RESULT, "start")


def draw_wide(pen):
    """One test case through both workflows: the case on top, then direct, then staged."""
    width = WIDE[0]
    e = EXAMPLE
    trunk, lane_x = 6, 13
    widths = (74, 62, 63, 88)
    xs = [28]
    for w in widths[:-1]:
        xs.append(xs[-1] + w + GAP)
    mids = [x + w / 2 for x, w in zip(xs, widths)]
    right = xs[-1] + widths[-1]
    outcome_x = right + GAP

    # The case: the request, the source with its quoted sentence, and the CRM record.
    case_h = 50
    pen.rect(0, 0, width, case_h, "panel", 7)
    pen.title(9, 11.5, "Case", "what both workflows are given")
    top, h = 16, 28.5
    first, second = top + 9.6, top + 20.2
    x = tile(pen, 8, top, 104, h, "request", "Request", 37)
    for y, line in zip((first, second), e["request"]):
        pen.text(x + 2, y + DROP, line, "start")
    x = tile(pen, 119, top, 191, h, "source", "Source", 35)
    quotation(pen, x, first, e["quote"], second - first)
    x = tile(pen, 317, top, 143, h, "crm", "CRM record", 49)
    assert record(pen, x + 3, first, second) <= 317 + 143 - 4, "The CRM record does not fit"

    # Direct: one model call that is asked for all four steps. Its card spans the four staged
    # steps below it and shows what the one response returned for each.
    y0, lane_h = case_h + 8, 60
    pen.rect(lane_x, y0, width - lane_x, lane_h, "panel", 7)
    pen.title(lane_x + 9, y0 + 11.5, "Direct", "one model call for all four steps")
    verdict(pen, width - 7, y0 + 11.5, "direct")
    direct_y, head, height = y0 + 37, 15, 32
    top, left = direct_y - height / 2, xs[0]
    pen.rect(left, top, right - left, height, "card", 6)
    pen.top(left, top, right - left, head, "model", 6)
    for index, (x, (name, _)) in enumerate(zip(xs, STEPS)):
        badge(pen, x + 9, top + head / 2, index + 1, solid=False)
        pen.text(x + 17, top + head / 2 + DROP, name, "start")
        edge = right if name == STEPS[-1][0] else xs[index + 1] - GAP / 2
        if index:
            pen.line(x - GAP / 2, top + head + 3, x - GAP / 2, top + height - 3, "divider")
        end = returned(pen, x + 6, top + head + (height - head) / 2, name)
        assert end <= edge - 2.5, f"What direct returned for {name} does not fit"
    pen.icon("model", right - 14.5, top + head / 2 - 4.8, 9.6, "ink")
    pen.rect(left, top, right - left, height, "outline", 6)
    pen.arrow((right + CLEAR, direct_y), (outcome_x - CLEAR, direct_y))
    assert outcome(pen, outcome_x, direct_y - 18, "direct") <= width - 5, "The outcome does not fit"

    # Staged: the same steps one after another, each with the result it returned.
    y0 += lane_h + 8
    pen.rect(lane_x, y0, width - lane_x, 112, "panel", 7)
    pen.title(lane_x + 9, y0 + 11.5, "Staged", "two model calls and two Python steps")
    verdict(pen, width - 7, y0 + 11.5, "staged")
    above, cards = y0 + 21.5, y0 + 32.5
    below, middle = cards + CARD_H + 11, cards + CARD_H / 2
    for index, (x, w, (name, owner)) in enumerate(zip(xs, widths, STEPS)):
        step(pen, x, cards, w, index + 1, name, owner)
        if index:
            pen.arrow((x - GAP + CLEAR, middle), (x - CLEAR, middle))
    pen.arrow((right + CLEAR, middle), (outcome_x - CLEAR, middle))
    outcome(pen, outcome_x, middle - 18, "staged")

    # The case reaches both workflows. In staged, each step reads only the parts it needs:
    # the request and the sources come in from above, and the CRM from below.
    pen.flow((trunk, case_h + CLEAR), (trunk, below), (lane_x + 2.5, below))
    pen.flow((trunk, above), (lane_x + 2.5, above))
    pen.arrow((trunk, direct_y), (xs[0] - CLEAR, direct_y))
    pen.dot(trunk, direct_y)
    pen.dot(trunk, above)
    rails = (
        (above, cards - CLEAR, ("request", "source"), (0, 2, 3)),
        (below, cards + CARD_H + CLEAR, ("crm",), (1, 3)),
    )
    for rail, edge, names, columns in rails:
        x = lane_x + 4.5
        for name in names:
            pen.icon(name, x, rail - 4.6, 9.2, "ink")
            x += 11
        last = mids[columns[-1]]
        pen.flow((x + 1, rail), (last, rail))
        for column in columns:
            pen.arrow((mids[column], rail), (mids[column], edge))
            if mids[column] != last:
                pen.dot(mids[column], rail)

    y = WIDE[1] - 3
    key_result(pen, key_fact(pen, key_kinds(pen, lane_x, y), y), y)


def draw_narrow(pen):
    """The same figure for a narrow screen: the staged steps run down the page."""
    width = NARROW[0]
    e = EXAMPLE
    trunk, lane_x = 5, 11
    outcome_x, outcome_h = 46, 36

    # The case.
    top, h = 16, 28.5
    tall = h + ROW + 0.4
    case_h = top + h + 4 + tall + 4 + h + 6
    pen.rect(0, 0, width, case_h, "panel", 7)
    pen.title(9, 11.5, "Case", "what both workflows are given")
    x = tile(pen, 8, top, width - 16, h, "request", "Request", 37)
    for y, line in zip((top + 9.6, top + 20.2), e["request"]):
        pen.text(x + 2, y + DROP, line, "start")
    top += h + 4
    x = tile(pen, 8, top, width - 16, tall, "source", "Source", 35)
    quotation(pen, x, top + 9.6, e["quote_narrow"], 10.6)
    top += tall + 4
    x = tile(pen, 8, top, width - 16, h, "crm", "CRM record", 49)
    assert record(pen, x + 3, top + 9.6, top + 20.2) <= width - 12, "The CRM record does not fit"

    # Direct. The card lists the four steps down the page with what the one response returned.
    y0 = case_h + 8
    head, pitch = 15, 11.6
    box_x, box_y, box_w, box_h = 20, y0 + 19, width - 26, head + 4 * pitch + 5
    result_y = box_y + box_h + GAP
    lane_h = result_y + outcome_h + 21 - y0
    pen.rect(lane_x, y0, width - lane_x, lane_h, "panel", 7)
    pen.title(lane_x + 9, y0 + 11.5, "Direct")
    pen.rect(box_x, box_y, box_w, box_h, "card", 6)
    pen.top(box_x, box_y, box_w, head, "model", 6)
    pen.text(box_x + 7, box_y + head / 2 + DROP, "one model call for all four steps", "start")
    pen.icon("model", box_x + box_w - 14.5, box_y + head / 2 - 4.8, 9.6, "ink")
    for index, (name, _) in enumerate(STEPS):
        y = box_y + head + 2.5 + pitch * (index + 0.5)
        badge(pen, box_x + 9, y, index + 1, solid=False)
        pen.text(box_x + 17, y + DROP, name, "start")
        assert returned(pen, box_x + 58, y, name) <= box_x + box_w - 3, f"{name} does not fit"
    pen.rect(box_x, box_y, box_w, box_h, "outline", 6)
    middle = outcome_x + 20
    pen.arrow((middle, box_y + box_h + CLEAR), (middle, result_y - CLEAR))
    outcome(pen, outcome_x, result_y, "direct")
    verdict(pen, width - 7, result_y + outcome_h + 14.5, "direct")
    direct_y = box_y + box_h / 2

    # Staged.
    y0 += lane_h + 8
    head, cards, card_x, card_w = y0 + 31, y0 + 44, 36, 117
    tops = [cards + index * (CARD_H + GAP) for index in range(4)]
    result_y = tops[3] + CARD_H + GAP
    lane_h = result_y + outcome_h + 21 - y0
    pen.rect(lane_x, y0, width - lane_x, lane_h, "panel", 7)
    pen.title(lane_x + 9, y0 + 11.5, "Staged")
    pen.note(lane_x + 9, y0 + 21.5, "two model calls and two Python steps")
    for index, (top, (name, owner)) in enumerate(zip(tops, STEPS)):
        step(pen, card_x, top, card_w, index + 1, name, owner)
        if index:
            x = card_x + card_w / 2
            pen.arrow((x, top - GAP + CLEAR), (x, top - CLEAR))
    pen.arrow((middle, tops[3] + CARD_H + CLEAR), (middle, result_y - CLEAR))
    outcome(pen, outcome_x, result_y, "staged")
    verdict(pen, width - 7, result_y + outcome_h + 14.5, "staged")

    # The case reaches both workflows. In staged, the request and the sources come down the
    # left side and the CRM down the right, each to the steps that read it.
    left, right = 24, width - 12
    pen.flow((trunk, case_h + CLEAR), (trunk, head), (right, head), (right, head + 3.5))
    pen.arrow((trunk, direct_y), (box_x - CLEAR, direct_y))
    pen.dot(trunk, direct_y)
    pen.flow((left, head), (left, head + 3.5))
    pen.dot(left, head)
    pen.icon("request", left - 9.7, head + 4.6, 9.2, "ink")
    pen.icon("source", left + 0.5, head + 4.6, 9.2, "ink")
    pen.icon("crm", right - 4.6, head + 4.6, 9.2, "ink")
    rails = ((left, card_x - CLEAR, (0, 2, 3)), (right, card_x + card_w + CLEAR, (1, 3)))
    for x, edge, rows in rails:
        last = tops[rows[-1]] + 7.5
        pen.flow((x, head + 15), (x, last))
        for row in rows:
            y = tops[row] + 7.5
            pen.arrow((x, y), (edge, y))
            if y != last:
                pen.dot(x, y)

    y = y0 + lane_h + 15
    key_kinds(pen, lane_x, y)
    key_fact(pen, lane_x, y + 13.5)
    key_result(pen, lane_x, y + 27)
    assert abs(y + 30 - NARROW[1]) < 1, f"The narrow figure is {y + 30:.1f} units high"
