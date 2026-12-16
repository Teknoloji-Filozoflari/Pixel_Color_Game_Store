"""One-time import from the pinned Pixel_Color_Game checkout."""
import json
import hashlib
import shutil
import sys
import zipfile
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(name, value):
    (Path("store") / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    src = Path(sys.argv[1]).resolve()
    res = src / "src/pixel_coloring/resources"
    sys.path.insert(0, str(src / "tools/catalog"))
    import build_index

    index = build_index.build(1)
    packs = index["packs"]
    dst = Path("store/paintings")
    dst.mkdir(parents=True, exist_ok=False)
    ids = set()
    for p in packs:
        archive = Path(p["file"])
        with zipfile.ZipFile(archive, "w") as z:
            for pid in sorted(p["painting_ids"]):
                if pid in ids:
                    raise ValueError(pid)
                ids.add(pid)
                name = pid + ".pcolor"
                source = res / "paintings" / name
                with zipfile.ZipFile(source) as level:
                    if level.testzip() or json.loads(level.read("metadata.json"))["id"] != pid:
                        raise ValueError(pid)
                shutil.copyfile(source, dst / name)
                info = zipfile.ZipInfo(name)
                info.external_attr = 0o644 << 16
                z.writestr(info, source.read_bytes())
        if archive.stat().st_size != p["bytes"] or hashlib.sha256(archive.read_bytes()).hexdigest() != p["sha256"]:
            raise ValueError(f"archive mismatch: {archive}")
        print(p["id"], p["painting_count"], p["sha256"])
        previews = res / "packs/previews" / p["id"]
        if previews.exists():
            shutil.copytree(previews, Path("store/previews") / p["id"])
    if len(packs) != 13 or len(ids) != 1173 or ids != {x["id"] for x in index["catalog"]}:
        raise ValueError("unexpected source inventory")
    for key in ("catalog", "titles", "translations"):
        write(key + ".json", index[key])
    write("manifest.json", {"schema": index["schema"], "packs": packs, "category_order": index["category_order"]})
    print("Verified", len(packs), "archives and", len(ids), "levels")


if __name__ == "__main__":
    main()
