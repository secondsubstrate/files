"""Download the PNAS authors' database.xls (pinned commit) into raw/ and verify it.

The file is not committed or republished (repository terms: research and verification only,
cite the article and the repository). Run: python3 fetch_data.py
"""
import hashlib
import pathlib
import sys
import urllib.request

COMMIT = "f0bc623e455e7d3fce43c6a93fa581cfb6120f85"
URL = f"https://raw.githubusercontent.com/jbernacer/Divergent-philosophical-attitudes-of-neuroscientists/{COMMIT}/database.xls"
GIT_BLOB_SHA1 = "538b963a5f2f1f6216995fc37e958f4f532d3ff0"
SHA256 = "e0cdd649e3517088455ba838170444777bb74551b5f074a463265241dbd54a31"  # recorded at first download 2026-12-07
HERE = pathlib.Path(__file__).resolve().parent
DEST = HERE / "raw" / "database.xls"


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def verify(data: bytes) -> None:
    if git_blob_sha1(data) != GIT_BLOB_SHA1:
        sys.exit("database.xls: git blob SHA-1 does not match the pinned commit")
    if SHA256 and hashlib.sha256(data).hexdigest() != SHA256:
        sys.exit("database.xls: SHA-256 does not match")


def main() -> None:
    if not DEST.exists():
        DEST.parent.mkdir(exist_ok=True)
        with urllib.request.urlopen(URL, timeout=60) as r:
            DEST.write_bytes(r.read())
    data = DEST.read_bytes()
    verify(data)
    print("ok", len(data), "bytes, sha256", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
