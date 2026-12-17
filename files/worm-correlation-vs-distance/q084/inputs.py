"""Download the pinned inputs for Q-084 and check their SHA-256 (PROTOCOL.md, section 1).

Usage: python3 inputs.py
  -> inputs/neuropal_label.json.bz2       NeuroPAL labels of the 40 labelled recordings of Atanas, Kim et al. 2023
                                           (Zenodo record 19388374, a version of 10.5281/zenodo.8150515)
  -> inputs/traces/<uid>.json.bz2         WormWideWeb JSON export of each of those 40 recordings
                                           (neural traces; about 112 MB in total)
  -> inputs/witvliet_2020_7.json, inputs/witvliet_2020_8.json, inputs/witvliet_table_s1.csv
                                           Witvliet et al. 2021 adult datasets 7 and 8 and the cell-type table,
                                           as copied in the authors' ConnectomePlot.jl (commit 9d34707)
  -> inputs/neuron_class_all.csv          neuron -> class, D/V, L/R reference of the authors' NeuroPALData.jl (commit 3ed50ef)
  -> inputs/atlas.csv                     Skuhersky et al. 2022 neuron-position atlas (as in Q-030, Q-077)
Nothing from these is redistributed in our repository.
"""
import hashlib
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUTS = HERE / "inputs"

LABEL_URL = "https://zenodo.org/records/19388374/files/neuropal_label.json.bz2"
TRACE_URL = "https://wormwideweb.org/activity/api/data/download/atanas_kim_2023-{uid}/"
CP = "https://raw.githubusercontent.com/flavell-lab/ConnectomePlot.jl/9d34707bd13cb48938815e61a9e041d89a7a7629/data/"
NPD = ("https://raw.githubusercontent.com/flavell-lab/NeuroPALData.jl/3ed50ef17cda9ace0fa41cf69e04109c8dc0a448/"
       "src/reference/neuron_class_all.csv")
ATLAS_URL = ("https://raw.githubusercontent.com/bluevex/elegans-atlas/"
             "65967d8abc38027ca69cdac18024052d168b8575/LowResAtlasWithHighResHeadsAndTails.csv")

# The 40 recordings with NeuroPAL labels: 21 baseline + 19 heat (the list of the authors' notebook
# "connectome analysis", cell 8; the same 40 uids are the keys of neuropal_label.json).
UIDS = sorted("""
2022-06-14-01 2022-06-14-07 2022-06-14-13 2022-06-28-01 2022-06-28-07 2022-07-15-06 2022-07-15-12
2022-07-20-01 2022-07-26-01 2022-08-02-01 2023-01-09-28 2023-01-17-01 2023-01-19-01 2023-01-19-08
2023-01-19-15 2023-01-19-22 2023-01-23-01 2023-01-23-08 2023-01-23-15 2023-01-23-21 2023-03-07-01
2022-12-21-06 2023-01-05-01 2023-01-05-18 2023-01-06-01 2023-01-06-08 2023-01-06-15 2023-01-09-08
2023-01-09-15 2023-01-09-22 2023-01-10-07 2023-01-10-14 2023-01-13-07 2023-01-16-01 2023-01-16-08
2023-01-16-15 2023-01-16-22 2023-01-17-07 2023-01-17-14 2023-01-18-01
""".split())
HEAT = set("""
2022-12-21-06 2023-01-05-01 2023-01-05-18 2023-01-06-01 2023-01-06-08 2023-01-06-15 2023-01-09-08
2023-01-09-15 2023-01-09-22 2023-01-10-07 2023-01-10-14 2023-01-13-07 2023-01-16-01 2023-01-16-08
2023-01-16-15 2023-01-16-22 2023-01-17-07 2023-01-17-14 2023-01-18-01
""".split())

HASHES = {
    "neuropal_label.json.bz2": "b371e3dae9a0f78c6f6b9ba63c7076a55aa8fccecb650f579f53918d10402684",
    "witvliet_2020_7.json": "350b247214763fe6b5a89b76a95cc018f7551c0446ad6501bd9c4774fb05fbae",
    "witvliet_2020_8.json": "465aeb3c1f42d84273023cef8e5f5d8ebbcf63248550b2219db68fccb9787033",
    "witvliet_table_s1.csv": "3794fef4e7829c23460ea3c3dc4478e908616b18cf243787baabe0fa8f40af95",
    "neuron_class_all.csv": "f7a7dbf94b92a492ff9b5c1564015f49374338e6f2c5affc98309ce72365e65e",
    "atlas.csv": "bb45477c58f1a6a920fb7a9dcf800bd1d0b2c0e347311fa6745eed6c923f49d7",
    "traces/2022-06-14-01.json.bz2": "7caa614afdb21751456fc60075e2cd6807368a74cee3a5f5b132d5b7a7addd4d",
    "traces/2022-06-14-07.json.bz2": "5d3aefa200086c1e78809060d035bc33dbcd63fb712b9517ddbea034ceed89db",
    "traces/2022-06-14-13.json.bz2": "fd10a7adb7127a9d3df13bcbc6d1a0336b64fa6baa5faed6ad8dfe47bdf33cf5",
    "traces/2022-06-28-01.json.bz2": "af98e01378adfab8867d0121bec63e5a5019e4a7c21616ea5843965453e75782",
    "traces/2022-06-28-07.json.bz2": "a0d915a38468db405b83573d4894a05a119eb64b75107cd14c446132baf994f7",
    "traces/2022-07-15-06.json.bz2": "0e9c084937b57849fadd01c28736f767d084b1379ff7ec30fc210b7b954c0fd0",
    "traces/2022-07-15-12.json.bz2": "c162326856f76811588927736aaba0547cc1ab689426ffd4b5a81c069bf35d27",
    "traces/2022-07-20-01.json.bz2": "5c0748a42c97c2bf0f2fad914eed05a0b4085fd817af17ac47fab50aa6d953dc",
    "traces/2022-07-26-01.json.bz2": "d00e85fefbd5ccbdb2ff7e5787ee552472e6eaa64a2e94513f72b43e36c4d1f9",
    "traces/2022-08-02-01.json.bz2": "4cfffe12db7ae375a1d63ab6935dab38ac284810cc51f45cd66bdb3e54d0c012",
    "traces/2022-12-21-06.json.bz2": "5df9b447c9ed04ad604c8e5c7465bd7b9fe777b518eec320915ee60680dd8be8",
    "traces/2023-01-05-01.json.bz2": "05a0ced619cf97759c40a89f60833e4f2000d68e1b5b56e9e0406449daa2d0b9",
    "traces/2023-01-05-18.json.bz2": "76054d10daf71d2b06e471f41e0c094b851e78ed6308bf37ccf83821eedef723",
    "traces/2023-01-06-01.json.bz2": "4ed2aa2b53efb40556d788ed8d0103a1ceb2889ceea89d6d686364d223ca7771",
    "traces/2023-01-06-08.json.bz2": "5f97e606ed6c99ee6be89d2d1d65cf311ade0fa8e45ad094eb5a52e4060e6315",
    "traces/2023-01-06-15.json.bz2": "aabb9dcfd7c722574f506e0038bcf0ffada7274b94e677b00f6ee0b6513484ea",
    "traces/2023-01-09-08.json.bz2": "1aa69131d630a42b626ba068acb1384651ad46081cd8ce07225e48555b343073",
    "traces/2023-01-09-15.json.bz2": "61a38a741426184c8226dcc1bd009c3e7541d807962ad682f575da630560618f",
    "traces/2023-01-09-22.json.bz2": "cce8a14f65212f066fe1a50ca65b982fd0caa4456ef15019202b2cf5003b7008",
    "traces/2023-01-09-28.json.bz2": "65d3f66e3c78c21afc9ae8d8953c8a55b16262396c2037c08b14776029de8abf",
    "traces/2023-01-10-07.json.bz2": "b9d47c6cc374550f99178c052ce186e7100dcd42946d9f0e901e7842391c7cbe",
    "traces/2023-01-10-14.json.bz2": "2f88236503e9a2a004da635e201b729e141b5b79a55636641db747405076c6b3",
    "traces/2023-01-13-07.json.bz2": "f803a2fa1ea11872d9318c1b5fc81e9b309d006741f8819a487fc2ec82b62c28",
    "traces/2023-01-16-01.json.bz2": "d54719c330d8668fa68c462eefa0fd3d98b94db0e8f6ce4e60fea756cecb7c22",
    "traces/2023-01-16-08.json.bz2": "5a75a7bb3192b9a5ffc7a31534df5f0319a5029419d173faf77ba39a6f7b5221",
    "traces/2023-01-16-15.json.bz2": "acac11c619b9b87870e75f002692c37c87336faae2f7fa77f97374a0ffc6ad36",
    "traces/2023-01-16-22.json.bz2": "cfa0f84930c568f45b46c8437cbe5936104672401186c336bddb223c31c2e6a8",
    "traces/2023-01-17-01.json.bz2": "f2193e775f461972e5ef855f7b1fb0dce775d9646aa78541db36e855b791c5e6",
    "traces/2023-01-17-07.json.bz2": "2d1eb2f74a8921c6b33bf48d028835b472c806aad5dc425136b8d05b8d0a4ddb",
    "traces/2023-01-17-14.json.bz2": "04f8dcc4ce2da9cb5ade5c337c2b0b852a3dc08d18f830f37c86ba00c2d975a3",
    "traces/2023-01-18-01.json.bz2": "81a1ae5456df8aed70947566f02eac9a67d8ff8764bec46129150aad0c1a8a3d",
    "traces/2023-01-19-01.json.bz2": "da27cde930d68046410f28ff9eea99a9f592c39d5992f5ba3eb41e97438ea81f",
    "traces/2023-01-19-08.json.bz2": "85a562a2147dfaaa64be937da28332b51a0da3fa1e52f3ccb1de5ecdfdb7e249",
    "traces/2023-01-19-15.json.bz2": "edf63029855521d7a6d5db339ac201b0b4e622f874529ce1847d741a80a6c7b7",
    "traces/2023-01-19-22.json.bz2": "bcabfe6d2914011ae01c46cf867acd29a4ee72f31513c46f751b5855f504615f",
    "traces/2023-01-23-01.json.bz2": "3e3819c141086d4c56dc21d526668bb22f1ae6ca95e10636c5fbe2f8cca85b9b",
    "traces/2023-01-23-08.json.bz2": "51f9ca6ed7902e4af1b5e9cb342bf0608ee89bf8bd02ed750c29cf13f4220ead",
    "traces/2023-01-23-15.json.bz2": "92065d86daf1fedb77c673d877e716df1d35c91158136c534ee38c86a42a3e39",
    "traces/2023-01-23-21.json.bz2": "f34c194049a1be6ac767a245465b762d9191200bcf8739047bcca08568489f1f",
    "traces/2023-03-07-01.json.bz2": "1fc1d0234389245d4292d9679f94a870afd632c96dfa96cf92456de1803cdd38",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url, dest, tries=6):
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "curl/8.7.1"})
            with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
                while chunk := r.read(1 << 16):
                    f.write(chunk)
            tmp.rename(dest)
            return
        except Exception as e:  # network hiccups: retry with a pause
            print("retry", dest.name, e)
            time.sleep(10 * (k + 1))
    sys.exit(f"could not download {url}")


def targets():
    t = {"neuropal_label.json.bz2": LABEL_URL,
         "witvliet_2020_7.json": CP + "witvliet_2020_7.json",
         "witvliet_2020_8.json": CP + "witvliet_2020_8.json",
         "witvliet_table_s1.csv": CP + "witvliet_table_s1.csv",
         "neuron_class_all.csv": NPD,
         "atlas.csv": ATLAS_URL}
    for uid in UIDS:
        t[f"traces/{uid}.json.bz2"] = TRACE_URL.format(uid=uid)
    return t


def main():
    INPUTS.mkdir(exist_ok=True)
    for rel, url in targets().items():
        if not (INPUTS / rel).exists():
            print("downloading", rel, flush=True)
            fetch(url, INPUTS / rel)
    if "--print-hashes" in sys.argv:
        for rel in targets():
            print(f'    "{rel}": "{sha256(INPUTS / rel)}",')
        return
    bad = [rel for rel in targets() if HASHES.get(rel) != sha256(INPUTS / rel)]
    if bad:
        sys.exit("hash mismatch: " + ", ".join(bad))
    print("inputs ok:", len(HASHES), "files checked")


if __name__ == "__main__":
    main()
