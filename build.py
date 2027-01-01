"""Generate static GitHub Pages catalog from mod files. No third-party dependencies."""
import json, shutil, re, hashlib, subprocess, base64, binascii
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "_site"
CATEGORIES = {"Performance", "Utility", "Visual", "Modpack", "Other"}
LOADERS = {"Fabric", "Forge", "NeoForge", "Quilt", "Other"}
if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()
shutil.copyfile(ROOT / "index.html", OUT / "index.html")
(OUT / ".nojekyll").touch()
(OUT / "mods").mkdir()
mods = []
catalog = {}
try:
    records = json.loads((ROOT / "mods.json").read_text(encoding="utf-8-sig"))
    if not isinstance(records, list):
        raise ValueError("mods.json must contain an array.")
    for record in records:
        if isinstance(record, dict) and isinstance(record.get("file"), str):
            catalog[record["file"]] = record
except (OSError, ValueError, UnicodeError) as exc:
    raise SystemExit(f"Cannot read mods.json: {exc}")

for p in sorted((ROOT / "mods").rglob("*")):
    if not p.is_file() or p.is_symlink() or p.suffix.lower() not in {".jar", ".zip", ".mrpack"}:
        continue
    rel = p.relative_to(ROOT)
    dest = OUT / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(p, dest)
    metadata_path = p.with_name(p.name + ".json")
    meta = {}
    if metadata_path.is_file():
        try:
            meta = json.loads(metadata_path.read_text(encoding="utf-8-sig"))
            if not isinstance(meta, dict):
                raise ValueError("JSON must be an object.")
        except (ValueError, UnicodeError) as exc:
            print(f"Warning: {metadata_path.name}: {exc}")
            meta = {}
    meta.update(catalog.get(p.relative_to(ROOT / "mods").as_posix(), {}))
    def field(key, default="", maximum=450):
        value = meta.get(key)
        return (value.strip() or default)[:maximum] if isinstance(value, str) else default
    loader = field("loader")
    if loader not in LOADERS:
        loader = next((loader for loader in ("NeoForge", "Fabric", "Forge", "Quilt") if loader.lower() in p.name.lower()), "Other")
    cat = field("category")
    if cat not in CATEGORIES:
        cat = "Modpack" if p.suffix.lower() == ".mrpack" else "Other"
    mc = field("mc")
    if not mc:
        match = re.search(r"(?<!\d)1\.\d{1,2}(?:\.\d{1,2})?(?!\d)", p.stem)
        mc = match.group(0) if match else "Not specified"
    try:
        date = subprocess.check_output(["git", "log", "-1", "--format=%cI", "--", str(rel)], cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.SubprocessError):
        date = ""
    if not date:
        date = datetime.fromtimestamp(p.stat().st_mtime, timezone.utc).isoformat()
    def items(key, limit):
        value = meta.get(key)
        return [v.strip()[:100] for v in value[:limit] if isinstance(v, str) and v.strip()] if isinstance(value, list) else []
    icon = ""
    for ext in (".png", ".webp", ".jpg", ".jpeg"):
        candidate = p.with_name(p.name + ext)
        if candidate.is_file() and not candidate.is_symlink() and candidate.stat().st_size <= 2 * 1024 * 1024:
            icon_rel = candidate.relative_to(ROOT)
            shutil.copyfile(candidate, OUT / icon_rel)
            icon = quote(icon_rel.as_posix(), safe="/")
            break
    embedded = meta.get("iconData")
    if isinstance(embedded, str):
        match = re.fullmatch(r"data:image/(png|jpeg|webp);base64,([A-Za-z0-9+/=]+)", embedded)
        if match and len(match.group(2)) <= 2_800_000:
            try:
                raw = base64.b64decode(match.group(2), validate=True)
                extension = match.group(1)
                valid = (extension == "png" and raw.startswith(b"\x89PNG\r\n\x1a\n")) or (extension == "jpeg" and raw.startswith(b"\xff\xd8\xff")) or (extension == "webp" and raw.startswith(b"RIFF") and raw[8:12] == b"WEBP")
                if valid and len(raw) <= 2 * 1024 * 1024:
                    folder = OUT / "mods" / "_icons"
                    folder.mkdir(exist_ok=True)
                    image_name = hashlib.sha256(raw).hexdigest()[:24] + "." + extension
                    (folder / image_name).write_bytes(raw)
                    icon = "mods/_icons/" + image_name
            except (ValueError, binascii.Error):
                pass
    mods.append({
        "name": field("name", p.stem, 80),
        "description": field("description"),
        "features": items("features", 5),
        "tags": items("tags", 5),
        "icon": icon,
        "mc": mc,
        "version": field("version", "", 35),
        "loader": loader,
        "category": cat,
        "filename": p.name,
        "path": quote(rel.as_posix(), safe="/"),
        "size": p.stat().st_size,
        "uploaded": date,
    })
(OUT / "catalog.json").write_text(json.dumps({"mods": mods}, ensure_ascii=False, indent=2), encoding="utf-8")
missing = set(catalog) - {p.relative_to(ROOT / "mods").as_posix() for p in (ROOT / "mods").rglob("*") if p.is_file()}
for name in sorted(missing):
    print(f"Warning: missing mod file: {name}")
print(f"Built {len(mods)} mods in {OUT}")
