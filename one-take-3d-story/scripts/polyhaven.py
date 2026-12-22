"""Free CC0 3D models, textures and HDRIs from Poly Haven (polyhaven.com), straight into the project.

  python -I polyhaven.py search models "pine tree" --limit 10
  python -I polyhaven.py search hdris "night" --limit 10
  python -I polyhaven.py search textures "forest ground"
  python -I polyhaven.py get pine_tree_01 --to assets/polyhaven --res 1k            (a model: .blend with its textures)
  python -I polyhaven.py get moonless_golf --to assets/polyhaven --res 2k           (an HDRI: .exr)
  python -I polyhaven.py get forest_leaves_02 --to assets/polyhaven --res 1k        (a texture set: diffuse, normal, rough)
  add --dry-run to see the files and sizes without downloading.

Everything on Poly Haven is CC0: free for commercial use, no credit needed (crediting them is still nice).
Each download is logged in <to>/polyhaven_log.json (id, type, files, bytes) for assets.md.
Downloads over 150 MB per asset are refused unless --max-mb says otherwise.
Use 1k for props far from the camera, 2k for heroes and close-ups, 4k only when a close-up proves it is needed.
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request

API = "https://api.polyhaven.com"
UA = {"User-Agent": "blender-3d-short-skill/1.0"}
TYPES = {"models": "models", "hdris": "hdris", "textures": "textures"}


def get_json(path):
    req = urllib.request.Request(API + path, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def search(kind, query, limit):
    assets = get_json("/assets?t=" + TYPES[kind])
    words = [w for w in query.lower().split() if w]
    rows = []
    for aid, info in assets.items():
        hay = " ".join([aid, info.get("name", ""), " ".join(info.get("tags", [])), " ".join(info.get("categories", []))]).lower()
        score = sum(hay.count(w) for w in words)
        if words and not all(w in hay for w in words):
            continue
        rows.append((score, info.get("download_count", 0), aid, info.get("name", ""), info.get("categories", [])[:4]))
    rows.sort(key=lambda r: (-r[0], -r[1]))
    return [{"id": r[2], "name": r[3], "categories": r[4], "downloads": r[1]} for r in rows[:limit]]


def pick_files(kind, files, res):
    """Return {relative_path: (url, size)} for one asset."""
    out = {}

    def take(entry):
        out[os.path.basename(urllib.parse.urlparse(entry["url"]).path)] = (entry["url"], entry.get("size", 0))
        for rel, inc in entry.get("include", {}).items():
            out[rel] = (inc["url"], inc.get("size", 0))

    def best_res(d):
        if res in d:
            return d[res]
        keys = sorted(d.keys(), key=lambda k: int(k.rstrip("k")) if k.rstrip("k").isdigit() else 0)
        smaller = [k for k in keys if k.rstrip("k").isdigit() and int(k.rstrip("k")) <= int(res.rstrip("k"))]
        return d[(smaller or keys)[-1]]

    if kind == "hdris":
        r = best_res(files["hdri"])
        take(r.get("exr") or r.get("hdr"))
    elif kind == "models":
        # Some .blend files are huge (pine_tree_01 1k: 570 MB); take whichever format is smaller.
        options = []
        for fmt in ("gltf", "blend", "fbx"):
            if fmt in files:
                e = best_res(files[fmt]).get(fmt)
                if e:
                    size = e.get("size", 0) + sum(i.get("size", 0) for i in e.get("include", {}).values())
                    options.append((size, fmt, e))
        options.sort(key=lambda o: o[0])
        take(options[0][2])
    else:
        for m in ("Diffuse", "nor_gl", "Rough", "AO", "Displacement", "arm"):
            if m in files:
                r = best_res(files[m])
                take(r.get("jpg") or r.get("png") or next(iter(r.values())))
    return out


def get(aid, to, res, dry, max_mb=150):
    info = get_json("/info/" + urllib.parse.quote(aid))
    kind = {0: "hdris", 1: "textures", 2: "models"}[info["type"]]
    files = pick_files(kind, get_json("/files/" + urllib.parse.quote(aid)), res)
    folder = os.path.join(os.path.abspath(to), kind, aid)
    total = sum(s for _, s in files.values())
    plan = {"id": aid, "type": kind, "folder": folder, "files": len(files), "mb": round(total / 1e6, 1),
            "licence": "CC0 (polyhaven.com/license)"}
    if dry:
        plan["list"] = {k: round(s / 1e6, 2) for k, (u, s) in files.items()}
        return plan
    if total > max_mb * 1e6:
        plan["skipped"] = "over %d MB: pick a lower --res, another asset, or pass --max-mb" % max_mb
        return plan
    for rel, (url, size) in files.items():
        dst = os.path.join(folder, rel)
        if os.path.exists(dst) and (not size or os.path.getsize(dst) == size):
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=300) as r, open(dst + ".part", "wb") as fh:
            while True:
                chunk = r.read(1 << 20)
                if not chunk:
                    break
                fh.write(chunk)
        os.replace(dst + ".part", dst)
    main_file = next((os.path.join(folder, k) for k in files if k.endswith((".blend", ".gltf", ".exr", ".hdr"))), folder)
    plan["main"] = main_file
    log_path = os.path.join(os.path.abspath(to), "polyhaven_log.json")
    log = json.load(open(log_path, encoding="utf-8")) if os.path.exists(log_path) else []
    log = [e for e in log if e["id"] != aid] + [{k: plan[k] for k in ("id", "type", "main", "mb", "licence")}]
    json.dump(log, open(log_path, "w", encoding="utf-8"), indent=1)
    return plan


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("kind", choices=list(TYPES))
    s.add_argument("query", nargs="?", default="")
    s.add_argument("--limit", type=int, default=12)
    g = sub.add_parser("get")
    g.add_argument("ids", nargs="+")
    g.add_argument("--to", default="assets/polyhaven")
    g.add_argument("--res", default="1k")
    g.add_argument("--dry-run", action="store_true")
    g.add_argument("--max-mb", type=int, default=150, help="refuse one asset bigger than this")
    a = ap.parse_args()
    if a.cmd == "search":
        print(json.dumps(search(a.kind, a.query, a.limit), indent=1))
    else:
        print(json.dumps([get(i, os.path.expanduser(a.to), a.res, a.dry_run, a.max_mb) for i in a.ids], indent=1))


if __name__ == "__main__":
    sys.exit(main())
