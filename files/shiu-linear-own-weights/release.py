"""Record the release of the Q-043 preregistration and, later, its archive snapshot.

python3 release.py release            write release/prereg-manifest.json: UTC time, SHA-256 of the page
                                      source and of every released file (run when the page is published)
python3 release.py snapshot URL UTC   record the archive snapshot (address and capture time); linear_analysis.py
                                      refuses to run without it
"""

import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
Q032 = HERE / "q032" if (HERE / "q032").exists() else HERE.parent / "q-032-shiu-screen-baselines"
OUT = HERE / "release" / "prereg-manifest.json"
PAGE = HERE.parent.parent / "site" / "content" / "articles" / "shiu-linear-preregistration.md"
FILES = ["FILES.txt", "LICENSE", "README.md", "linear_analysis.py", "linear.py", "release.py", "test_q043.py",
         "requirements.txt", "run_all.sh"]
SCORING = {"linear.py": HERE / "linear.py", "linear_analysis.py": HERE / "linear_analysis.py",
           **{f"q032/{n}": Q032 / n for n in ("metrics.py", "predictors.py", "analysis.py", "build_table.py")}}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    if sys.argv[1:2] == ["release"]:
        OUT.parent.mkdir(exist_ok=True)
        m = {"released_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
             "page_source": {"path": "site/content/articles/shiu-linear-preregistration.md", "sha256": sha(PAGE)},
             "files": {f: sha(HERE / f) for f in FILES},
             "scoring_code_sha256": {k: sha(p) for k, p in SCORING.items()}}
    elif sys.argv[1:2] == ["snapshot"] and len(sys.argv) == 4:
        m = json.loads(OUT.read_text())
        m["snapshot"] = {"url": sys.argv[2], "captured_utc": sys.argv[3],
                         "recorded_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
    else:
        raise SystemExit(__doc__)
    OUT.write_text(json.dumps(m, indent=1) + "\n")
    print(OUT.read_text())


if __name__ == "__main__":
    main()
