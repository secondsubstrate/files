"""Download the pinned inputs for Q-084b and check their SHA-256 (PROTOCOL.md, section 1).

Usage: python3 inputs.py          (first run ../q-084-worm-correlation-vs-distance/inputs.py: connectome, tables,
                                   atlas and the WormWideWeb JSON are read from that folder)
  -> inputs/dict_neuropal_label.jld2.bz2   the authors' 2023 NeuroPAL labels (Zenodo 10.5281/zenodo.8185377, 1.3 MB)
  -> inputs/processed_h5.tar.bz2           the authors' 2023 processed recordings (same record, 747 MB);
     inputs/processed_h5/<uid>-data.h5     only the 40 labelled recordings are extracted
  -> inputs/analysis_dict.jld2.bz2        the authors' analysis dictionary (same record, 114 MB); only two class
                                           lists are read from it (export_classes.jl -> inputs/classes_2023.json)
  -> inputs/labels_2023.json               the labels exported to JSON by export_labels.jl (needs Julia with JLD2;
                                           set JULIA="julia --project=<env>"); its hash is pinned as well
Nothing from these is redistributed in our repository. Licence of the record: CC BY 3.0 US.
"""
import hashlib
import importlib.util
import os
import shlex
import subprocess
import sys
import tarfile
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUTS = HERE / "inputs"
Q084 = HERE.parent / "q-084-worm-correlation-vs-distance"

_spec = importlib.util.spec_from_file_location("inputs084", Q084 / "inputs.py")
_q084 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_q084)
UIDS, HEAT = _q084.UIDS, _q084.HEAT

ZENODO = "https://zenodo.org/records/8185377/files/"
FILES = {"dict_neuropal_label.jld2.bz2": 1313076, "processed_h5.tar.bz2": 747188437,
         "analysis_dict.jld2.bz2": 113779214}  # the last: protocol change 1
HASHES = {
    "analysis_dict.jld2.bz2": "caa9b1fe305878433761fae392f0def7edf83fb5dcd2ee71b42881dc7bed6078",
    "classes_2023.json": "224d47f1d0b4d242374b304879fc931e6628c31f5e1e41615cd08246d7462468",
    "dict_neuropal_label.jld2.bz2": "9ae16d2316e605f90bdbf0fab9ae9f29b1b7a90d1041a7abaecb96e14b62f023",
    "processed_h5.tar.bz2": "be43aea0a7913eefceddb4a764a0778cb0b5b5a8e1f8e6e5e909ed3145edbeda",
    "labels_2023.json": "2a34046f41fff4555fe4c018aacdbd5b45cbde1cd197779f7394e8364112e63e",
    "processed_h5/2022-06-14-01-data.h5": "1fd8ad58efc35d638b2c67463933c28eb9d06b1907accd43b93dcaedd6c93375",
    "processed_h5/2022-06-14-07-data.h5": "c79a4bb98cd6dd4edecb4a0ff490390f4bfd912ff15bdac67b2eee85644f1d01",
    "processed_h5/2022-06-14-13-data.h5": "5ae55a6d5a74d879a697ae6fcbee218578be066d26961370212d85d362ae4631",
    "processed_h5/2022-06-28-01-data.h5": "3fd6db9261631e1b91a1f2b391a7b2430e69648427288411fffa88b0aa8100e3",
    "processed_h5/2022-06-28-07-data.h5": "60a160116b2be8e2229b195cb8cb4d37d245e2d04fce7b876b3b251117e3e90d",
    "processed_h5/2022-07-15-06-data.h5": "d04bd5aadc623e777b0608033158b0ce3b7063cf7afc7740810600f595927448",
    "processed_h5/2022-07-15-12-data.h5": "9a60e4b8a90e657cdb08b5e5f92612df557f357347d9a1337fc45b58bfad47ba",
    "processed_h5/2022-07-20-01-data.h5": "d46c535c2622d8fd7ac9002a03c3f444cb77ecd45b42e13bb58c4c4f22329c8d",
    "processed_h5/2022-07-26-01-data.h5": "28e585af9cb59d81c8368bb949350294f1e88fcbcecb5f2faefcb8a53427f0be",
    "processed_h5/2022-08-02-01-data.h5": "877e1e4a38a0236b483f3ced21a6f8e810c6c6329fc3b5725b493ae0b1ce7983",
    "processed_h5/2022-12-21-06-data.h5": "684c94a7784a257531bce88a3c16ebd1872f664024a64d2fb7a1220fc62cea25",
    "processed_h5/2023-01-05-01-data.h5": "5bb31d05a9c8c3abb1cab2b5de7aa8942b03248067d2c8f8154aed3f26d0c51e",
    "processed_h5/2023-01-05-18-data.h5": "72084cdb2fb2125f09fb0f209f1ecec73ecb041db2b041f703dee318acdf6301",
    "processed_h5/2023-01-06-01-data.h5": "bd3f6c29133ab77e6610bfc9a0f42e1fbdce745d57af9c26e1f22e269a05d96b",
    "processed_h5/2023-01-06-08-data.h5": "82add7a788c2096b6ea33375b940e9c709731bfbf6157df0c7cd2972dada9b2f",
    "processed_h5/2023-01-06-15-data.h5": "6dab321fba72592b2a4806ecbcbc1e681c415c51a5944fe0c931c9514315667c",
    "processed_h5/2023-01-09-08-data.h5": "57806a81cf21938dc7eb55a519200b30c4bf19135c3b7a52f2a2a81eae805627",
    "processed_h5/2023-01-09-15-data.h5": "366b35417a4b8d7052909ac89af17c7a70a9be7b4b364c45327a90bd59336ccb",
    "processed_h5/2023-01-09-22-data.h5": "ab3664fe94309006588d61b6bdf8c05868bece35e786ca812b962ec7c0e24562",
    "processed_h5/2023-01-09-28-data.h5": "0cc0c7471d242e83fdd9385543dae611b083264f813e4fa1e0e8db496e51b216",
    "processed_h5/2023-01-10-07-data.h5": "628caa4fbd65c9666b4fd911a2b4afd4a222ee9d2a15801c0af2ecd65a59f59d",
    "processed_h5/2023-01-10-14-data.h5": "532a1116b9858fdbbbac06caa3c4e2895f6638bdcdd274f1d113bab5d28d08cd",
    "processed_h5/2023-01-13-07-data.h5": "8aba5ec197fa73c841113cdb2000f10cebb91c3ef99fa653c980676602b418d1",
    "processed_h5/2023-01-16-01-data.h5": "d2c64ecfbf537206067cbe112339d0958a772736bf6c2abf19ffb9c364ddce18",
    "processed_h5/2023-01-16-08-data.h5": "bfd6250ef8fe0c821813ce77bb46c6739d24de1b9031c3722ece91be8e3f5433",
    "processed_h5/2023-01-16-15-data.h5": "8615e407b232e4dd33d07f317766784f2b08b81b1f66a255d1a2b7f4a46d6023",
    "processed_h5/2023-01-16-22-data.h5": "e2e6f25acbec8848137c2f9509f425e32c7474376aea29e197a9cbf0e5f9f225",
    "processed_h5/2023-01-17-01-data.h5": "0632fde8c5694007a3d4d4c0efd9183312cd3154f0cabaa2c1530b8bbfe3e88b",
    "processed_h5/2023-01-17-07-data.h5": "533c3edeb6fddfa658bf68b88fd2e1fa042e6392bbbd7cad13aa65913b251788",
    "processed_h5/2023-01-17-14-data.h5": "d2988f7e9a8a14dc27e336262f209bd162290036c809f3de5cb678db580f7e2f",
    "processed_h5/2023-01-18-01-data.h5": "5445b987a684670057644508a9fb7a8219003ce25e1a06aa2c83624722bf17b0",
    "processed_h5/2023-01-19-01-data.h5": "1b2e20bd0991bd72aafb98b9df2c24a5582baf4027b20781f414fefa8cfc7b02",
    "processed_h5/2023-01-19-08-data.h5": "ef3e624451edb1368dfe7487cd1f09a418108c43f9f82674652047a66b063e4d",
    "processed_h5/2023-01-19-15-data.h5": "832d5a15e82d7e59f6151c7ddce1a8bc218196a52d7f11332e21368f0dfa8150",
    "processed_h5/2023-01-19-22-data.h5": "c79b47c67b1efcd298cb0f4589c158cd772e8694c0092a88962a4f2b283217a8",
    "processed_h5/2023-01-23-01-data.h5": "d73d2779b6b8d4677fcf472d75576015bfc13bb631d8b85a71cf573e80b58ab5",
    "processed_h5/2023-01-23-08-data.h5": "e27179d20192ed54e25f74b60e128f54b1ee55e5a103948b52424801a5c0a5ba",
    "processed_h5/2023-01-23-15-data.h5": "81f0f913c7af300ee85408ae7683aa64ff575dd59ff9b7578cb34d038ac81f02",
    "processed_h5/2023-01-23-21-data.h5": "bd76d2aacc2549c5ec58500a510929a2ec4212c1727284ac4b52a8039725afa0",
    "processed_h5/2023-03-07-01-data.h5": "0ab0edab362e9bdf2c43cc9c1c278d6d5f5254ddbdaa1a180712069291676acb",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url, dest, tries=20):
    """Resumable download (Range requests), so a slow link can be retried."""
    for k in range(tries):
        have = dest.stat().st_size if dest.exists() else 0
        req = urllib.request.Request(url, headers={"User-Agent": "curl/8.7.1", "Range": f"bytes={have}-"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r, open(dest, "ab") as f:
                while chunk := r.read(1 << 16):
                    f.write(chunk)
            return
        except Exception as e:
            print("retry", dest.name, e, flush=True)
            time.sleep(10)
    sys.exit(f"could not download {url}")


def main():
    INPUTS.mkdir(exist_ok=True)
    for name, size in FILES.items():
        p = INPUTS / name
        if not p.exists() or p.stat().st_size < size:
            print("downloading", name, flush=True)
            fetch(ZENODO + name, p)
    jld2 = INPUTS / "dict_neuropal_label.jld2"
    if not jld2.exists():
        subprocess.run(f"bzcat {shlex.quote(str(jld2))}.bz2 > {shlex.quote(str(jld2))}", shell=True, check=True)
    ad = INPUTS / "analysis_dict.jld2"
    if not ad.exists():
        subprocess.run(f"bzcat {shlex.quote(str(ad))}.bz2 > {shlex.quote(str(ad))}", shell=True, check=True)
    classes = INPUTS / "classes_2023.json"
    if not classes.exists():
        julia = shlex.split(os.environ.get("JULIA", "julia"))
        subprocess.run(julia + [str(HERE / "export_classes.jl"), str(ad), str(classes)], check=True)
    labels = INPUTS / "labels_2023.json"
    if not labels.exists():
        julia = shlex.split(os.environ.get("JULIA", "julia"))
        subprocess.run(julia + [str(HERE / "export_labels.jl"), str(jld2), str(labels)], check=True)
    out = INPUTS / "processed_h5"
    want = {f"processed_h5/{u}-data.h5" for u in UIDS}
    if not out.exists() or len(list(out.glob("*-data.h5"))) != len(UIDS):
        with tarfile.open(INPUTS / "processed_h5.tar.bz2", "r:bz2") as t:
            t.extractall(INPUTS, members=[m for m in t if m.name in want], filter="data")
    rels = list(FILES) + ["labels_2023.json", "classes_2023.json"] + sorted(want)
    if "--print-hashes" in sys.argv:
        for rel in rels:
            print(f'    "{rel}": "{sha256(INPUTS / rel)}",')
        return
    bad = [rel for rel in rels if HASHES.get(rel) != sha256(INPUTS / rel)]
    if bad:
        sys.exit("hash mismatch: " + ", ".join(bad))
    print("inputs ok:", len(HASHES), "files checked")


if __name__ == "__main__":
    main()
