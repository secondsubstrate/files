"""Counts for the registry entry and the page: python3 summary.py  ->  results/summary.json"""
import collections, csv, glob, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
CODES = ["result", "preliminary", "ongoing", "completed-no-result", "other"]


def load(rel):
    return list(csv.DictReader(open(os.path.join(HERE, rel), encoding="utf-8")))


def summary():
    ret = load("results/retellings.csv")
    cand = load("search/candidates.csv")
    hist = load("results/registry_history.csv")
    codes = collections.Counter(r["code"] for r in ret)
    status = collections.Counter(c["status"].split(":")[0].split(" (")[0] for c in cand)
    last = hist[-1]
    return {
        "date_of_collection": "2026-12-08",
        "published_result_found": False,
        "kill_criterion_a": "does not apply: no document with a number for the primary outcome was found (search/search_log.md)",
        "retellings": len(ret),
        "codes": {c: codes.get(c, 0) for c in CODES},
        "kill_criterion_b": "applies" if codes.get("result", 0) < 3 else "does not apply",
        "candidates": len(cand),
        "candidates_by_status": dict(sorted(status.items())),
        "registry_versions_compared": len(glob.glob(os.path.join(HERE, "registry", "history_v*.txt"))),
        "registry_rows_retained": len(hist),
        "registry_last_version": {k: last[k] for k in ["version", "submitted", "overall_status", "primary_completion", "study_completion", "enrollment"]},
        "primary_outcome_changed": any("primary_outcome" in r["changed"] for r in hist),
    }


if __name__ == "__main__":
    s = summary()
    json.dump(s, open(os.path.join(HERE, "results", "summary.json"), "w"), indent=2, ensure_ascii=False)
    print(json.dumps(s, indent=2, ensure_ascii=False))
