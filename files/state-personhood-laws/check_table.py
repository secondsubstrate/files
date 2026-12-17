"""Validate data/texts.csv for Q-034 against the reading rules (the page's section "How we read them";
the working document READING_RULES.md is not published).

Usage: python3 check_table.py [path]   (exit code 1 on errors)
"""
import csv
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT = HERE / "data" / "texts.csv"
ANSWERS = {
    "A": "names-software-or-machines",
    "B1": "names-AI-defined-covers",
    "B2": "names-AI-defined-excludes",
    "B3": "names-AI-defined-unclear",
    "C": "names-AI-undefined",
    "D": "silent",
}
STATUSES = {"enacted", "pending", "died"}
REQUIRED = ["state", "instrument", "citation", "status", "dates", "scope", "operative_text",
            "ai_definition", "answer", "answer_label", "source_url", "status_url", "checked"]
MACHINE_WORDS = ("software", "algorithm", "computer hardware", "machine")


def _excludes_machines(text):
    """True if the operative text itself names software, algorithms, hardware or machines."""
    low = text.lower()
    return any(w in low for w in MACHINE_WORDS)


def validate(rows):
    errors = []
    seen = set()
    for i, r in enumerate(rows):
        where = r.get("state") or f"row {i + 1}"
        for key in REQUIRED:
            if not (r.get(key) or "").strip():
                errors.append(f"{where}: empty '{key}'")
        if where in seen:
            errors.append(f"{where}: duplicate state")
        seen.add(where)
        ans = r.get("answer")
        if ans not in ANSWERS:
            errors.append(f"{where}: answer must be one of {sorted(ANSWERS)}")
        elif r.get("answer_label") != ANSWERS[ans]:
            errors.append(f"{where}: answer_label must be '{ANSWERS[ans]}' for {ans}")
        if r.get("status") not in STATUSES:
            errors.append(f"{where}: status must be one of {sorted(STATUSES)}")
        for k in ("source_url", "status_url"):
            if not (r.get(k) or "").startswith("https://"):
                errors.append(f"{where}: {k} must be https")
        try:
            date.fromisoformat(r.get("checked", ""))
        except ValueError:
            errors.append(f"{where}: bad checked date")
        text = r.get("operative_text", "")
        # Rule 1 of READING_RULES.md: naming programs or machines wins.
        if _excludes_machines(text) and ans != "A":
            errors.append(f"{where}: text names software/machines, so the answer must be A")
        if ans == "A" and not _excludes_machines(text):
            errors.append(f"{where}: answer A but the text names no software/machines")
        names_ai = "artificial intelligence" in text.lower() or "ai system" in text.lower()
        if ans in ("B1", "B2", "B3", "C") and not names_ai:
            errors.append(f"{where}: answer {ans} but the text does not name AI")
        if ans == "D" and names_ai:
            errors.append(f"{where}: answer D but the text names AI")
        defn = (r.get("ai_definition") or "").lower()
        if ans.startswith("B") and (defn.startswith("none") or defn.startswith("not needed")):
            errors.append(f"{where}: answer {ans} needs an AI definition")
        if ans == "C" and not defn.startswith("none"):
            errors.append(f"{where}: answer C means no applicable AI definition")
    return errors


def load(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def summary(rows):
    out = {}
    for r in rows:
        out.setdefault((r["status"], r["answer"]), []).append(r["state"])
    return out


def main(argv):
    path = Path(argv[1]) if len(argv) > 1 else DEFAULT
    rows = load(path)
    errors = validate(rows)
    for e in errors:
        print(e)
    if errors:
        return 1
    for (status, ans), states in sorted(summary(rows).items()):
        print(f"{status:8} {ans:3} {ANSWERS[ans]:28} {', '.join(states)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
