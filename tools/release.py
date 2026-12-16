"""Build deterministic releases and verify them with the game's actual client."""
import base64
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import zipfile

from pixel_coloring.persistence.database import Database
from pixel_coloring.services import catalog_index as ci, ed25519, packs
from pixel_coloring.services.pack_manager import PackManager

ROOT = Path("store")
OUT = Path("dist")
BASE = "https://github.com/Teknoloji-Filozoflari/Pixel_Color_Game_Store/releases/download/"
INDEX = OUT / ci.INDEX_NAME


def read(name):
    return json.loads((ROOT / (name + ".json")).read_text("utf-8"))


def check_signature(raw, key):
    public = ed25519.public_key(key).hex()
    sig = base64.b64encode(ed25519.sign(key, raw))
    ci.load_verified(raw, sig, [public])
    try:
        ci.load_verified(raw + b" ", sig, [public])
    except ci.CatalogIndexError:
        return public, sig
    raise ValueError("modified index was accepted")


def build():
    OUT.mkdir(exist_ok=True)
    index = read("manifest")
    index.update(serial=int(os.environ["SERIAL"]), base_url=BASE + "content-v1/",
                 catalog=read("catalog"), titles=read("titles"), translations=read("translations"))
    by_id = {e["id"]: e for e in index["catalog"]}
    ci.parse(json.dumps(index).encode())
    seen = set()
    for p in index["packs"]:
        if p["file"] != f"pack-{p['id'][4:]}-v{p['version']}.zip":
            raise ValueError(p["file"])
        dest = OUT / p["file"]
        with zipfile.ZipFile(dest, "w") as z:
            for pid in sorted(p["painting_ids"]):
                if pid in seen or by_id[pid]["category"] != p["category"]:
                    raise ValueError(pid)
                seen.add(pid)
                name = pid + ".pcolor"
                source = ROOT / "paintings" / name
                with zipfile.ZipFile(source) as level:
                    meta = json.loads(level.read("metadata.json"))
                    if level.testzip() or any(meta[k] != by_id[pid][k] for k in ("id", "width", "height")):
                        raise ValueError(pid)
                info = zipfile.ZipInfo(name)
                info.external_attr = 0o644 << 16
                z.writestr(info, source.read_bytes())
        if dest.stat().st_size != p["bytes"] or hashlib.sha256(dest.read_bytes()).hexdigest() != p["sha256"]:
            raise ValueError(f"Update version and checksum before publishing {dest}")
    if seen != set(by_id) or seen != {f.stem for f in (ROOT / "paintings").glob("*.pcolor")}:
        raise ValueError("Unlisted content")
    raw = (json.dumps(index, ensure_ascii=False, indent=1) + "\n").encode()
    if len(raw) > ci.MAX_INDEX_BYTES:
        raise ValueError("index too large")
    check_signature(raw, os.urandom(32))
    INDEX.write_bytes(raw)
    print("Verified", len(seen), "levels and", len(index["packs"]), "packs")


def smoke():
    index = ci.parse(INDEX.read_bytes())
    ci.apply(index)
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        db = Database(root / "progress.sqlite3")
        manager = PackManager(root, db)
        for p in index["packs"]:
            pid = p["id"]
            manager.download_and_install(pid)
            if not manager.is_installed(pid) or manager.needs_update(pid):
                raise ValueError(pid)
            print("Downloaded and installed", pid, flush=True)
        sample = index["packs"][-1]
        sample["version"] += 1
        ci.apply(index)
        assert manager.needs_update(sample["id"])
        manager.download_and_install(sample["id"])
        assert not manager.needs_update(sample["id"])
        print("Update test passed")


def sign():
    key = bytes.fromhex(os.environ["CATALOG_SIGNING_KEY"].strip())
    if len(key) != 32:
        raise ValueError("Expected 32-byte Ed25519 seed")
    public, sig = check_signature(INDEX.read_bytes(), key)
    (OUT / "catalog-index.json.sig").write_bytes(sig + b"\n")
    (OUT / "catalog-public-key.txt").write_text(public + "\n")
    print("Public verification key", public)


if __name__ == "__main__":
    {"build": build, "smoke": smoke, "sign": sign}[sys.argv[1]]()
