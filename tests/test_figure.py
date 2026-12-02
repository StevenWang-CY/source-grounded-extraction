"""The workflow figure shows one real test case. These tests tie what it shows to the saved run."""

import csv
import json
import sys
from datetime import date
from pathlib import Path

from crm_study.prompts import direct_messages, extraction_messages, verification_messages
from crm_study.schema import read_jsonl

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import workflow_drawing as drawing  # noqa: E402
from workflow_icons import ICONS  # noqa: E402

EXAMPLE = drawing.EXAMPLE
RUN = ROOT / "results/test"
QUOTE = " ".join(EXAMPLE["quote"])
CASE = next(c for c in read_jsonl(RUN / "cases.jsonl") if c["id"] == EXAMPLE["case"])


def saved(strategy):
    """The example case's saved execution for one workflow, with its steps by name."""
    execution = next(
        row
        for row in read_jsonl(RUN / "predictions.jsonl")
        if row["case_id"] == EXAMPLE["case"] and row["strategy"] == strategy and not row["repeat"]
    )
    return execution, {stage["stage"]: stage["output"] for stage in execution["stages"]}


def role(crm):
    fact = next(r for r in crm if r["name"] == EXAMPLE["subject"])["facts"]["role"]
    return fact["value"], fact["effective_date"]


def written_out(day):
    """A date the way the figure's description writes it, such as September 12, 2025."""
    value = date.fromisoformat(day)
    return f"{value:%B} {value.day}, {value.year}"


class Recorder:
    """A pen that draws nothing and remembers the words, icons, and arrows it was given."""

    def __init__(self):
        self.words, self.icons, self.arrows = [], [], []

    def text_width(self, value):
        # About the width of 8 pt text. The real pens measure with their own fonts.
        return 3.4 * len(value)

    def text(self, x, y, value, anchor="middle", tone="ink"):
        self.words.append(value)

    def title(self, x, y, name, note=None, anchor="start"):
        self.words += [name] + ([note] if note else [])

    def note(self, x, y, value):
        self.words.append(value)

    def digit(self, x, y, value, tone="white"):
        self.words.append(value)

    def icon(self, name, x, y, size, tone):
        self.icons.append(name)

    def arrow(self, start, end, kind="flow"):
        (x0, y0), (x1, y1) = start, end
        self.arrows.append(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5)

    def __getattr__(self, name):
        return lambda *args, **kwargs: None


def test_the_case_in_the_figure_is_the_saved_test_case():
    answer = next(a for a in read_jsonl(RUN / "answers.jsonl") if a["case_id"] == EXAMPLE["case"])
    assert QUOTE == " ".join(EXAMPLE["quote_narrow"])
    assert QUOTE in CASE["sources"][0]["text"]
    assert " ".join(EXAMPLE["request"]).lower() in CASE["query"].lower()
    assert role(CASE["crm"]) == EXAMPLE["crm"]
    # The answer key says which workflow was right.
    for name in ("direct", "staged"):
        decision, right, _ = EXAMPLE[name]
        assert right == (decision == answer["decision"])
    # The report says the case is one of those older than the CRM fact.
    with (RUN / "scores.csv").open() as file:
        rows = [row for row in csv.DictReader(file) if row["case_id"] == EXAMPLE["case"]]
    assert {row["condition"] for row in rows} == {"stale_update"}
    assert EXAMPLE["candidate"][1] < EXAMPLE["crm"][1]


def test_the_figure_shows_what_each_workflow_did_with_the_case():
    direct, direct_steps = saved("direct")
    assert direct["workflow_version"] == "3" and not direct["error"]
    assert direct["prediction"]["decision"] == EXAMPLE["direct"][0] == "accept"
    assert direct["prediction"]["candidate"]["evidence"] == QUOTE
    # The one direct response returned a match, no evidence label, and no checks.
    assert direct["prediction"]["resolution"]["status"] == EXAMPLE["match"]
    assert "verification" not in direct_steps and "checks" not in direct["prediction"]
    assert set(drawing.MISSING) == {"Verify", "Decide"}
    assert direct_steps["crm_update"]["applied"]
    assert role(direct_steps["crm_update"]["crm"]) == EXAMPLE["candidate"]

    staged, steps = saved("staged")
    assert staged["workflow_version"] == "3" and not staged["error"]
    candidate = staged["prediction"]["candidate"]
    assert (candidate["value"], candidate["effective_date"]) == EXAMPLE["candidate"]
    assert candidate["subject"] == EXAMPLE["subject"] and QUOTE in candidate["evidence"]
    # Both workflows extracted the same fact and matched the same record.
    same = ("subject", "attribute", "value", "organization", "effective_date")
    assert all(candidate[key] == direct["prediction"]["candidate"][key] for key in same)
    matched = [execution["prediction"]["resolution"]["entity_id"] for execution in (direct, staged)]
    assert matched[0] == matched[1] is not None
    assert steps["resolution"]["status"] == EXAMPLE["match"]
    assert steps["verification"]["support"] == EXAMPLE["support"]
    decision = steps["decision"]
    assert decision["decision"] == EXAMPLE["staged"][0] == "reject"
    assert not steps["crm_update"]["applied"]
    assert role(steps["crm_update"]["crm"]) == EXAMPLE["crm"]
    # The four checks in the figure, in its order, and the rule that failed.
    checks = decision["checks"]
    passed = (
        checks["source_allowed"] and checks["quote_matches"],
        checks["resolution"] == "matched",
        checks["semantic_support"] == "supported" and checks["date_supported"],
        decision["reason"] != "stale_update",
    )
    assert passed == tuple(check[2] for check in EXAMPLE["checks"])


def test_each_step_reads_what_the_figure_says_it_reads():
    """Only the direct call is given the CRM records. The two staged calls never see them."""
    candidate, resolution = saved("staged")[0]["prediction"], saved("staged")[1]["resolution"]
    extraction = json.loads(extraction_messages(CASE)[1]["content"])
    verification = json.loads(
        verification_messages(CASE, candidate["candidate"], resolution)[1]["content"]
    )
    for task in (extraction, verification["task"]):
        assert "crm" not in task and {"query", "sources"} <= set(task)
    assert {"query", "sources", "crm"} <= set(json.loads(direct_messages(CASE)[1]["content"]))


def test_both_layouts_show_the_same_example():
    wide, narrow = Recorder(), Recorder()
    drawing.draw_wide(wide)
    drawing.draw_narrow(narrow)
    quotes = set(EXAMPLE["quote"]) | set(EXAMPLE["quote_narrow"])
    assert sorted(set(wide.words) - quotes) == sorted(set(narrow.words) - quotes)
    for pen in (wide, narrow):
        assert set(pen.icons) <= set(ICONS)
        # An arrow needs a shaft at least as long as its head.
        assert min(pen.arrows) >= 9.2


def test_the_saved_figures_and_their_description_show_the_example():
    shown = [EXAMPLE["subject"], *EXAMPLE["crm"], *EXAMPLE["candidate"]]
    shown += [check[1] for check in EXAMPLE["checks"]]
    for name, quote in (("fig-workflows", "quote"), ("fig-workflows-narrow", "quote_narrow")):
        svg = (ROOT / f"assets/{name}.svg").read_text()
        assert all(f">{words}<" in svg for words in (*shown, *EXAMPLE[quote])), name
    for words in (EXAMPLE["subject"], EXAMPLE["crm"][0], EXAMPLE["candidate"][0]):
        assert words in drawing.DESCRIPTION
    for day in (EXAMPLE["crm"][1], EXAMPLE["candidate"][1]):
        assert written_out(day) in drawing.DESCRIPTION


def test_the_documents_describe_the_figure_in_the_same_words():
    for name in ("README.md", "docs/design.md"):
        text = (ROOT / name).read_text()
        assert f'alt="{drawing.DESCRIPTION}"' in text
    assert f"`{EXAMPLE['case']}`" in (ROOT / "docs/design.md").read_text()
    assert f'default="{EXAMPLE["case"]}"' in (ROOT / "scripts/demo.py").read_text()
