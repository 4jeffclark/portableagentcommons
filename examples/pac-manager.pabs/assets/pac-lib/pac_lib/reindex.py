"""Regenerate persona layer lists and optionally a package index."""

from __future__ import annotations

import json
from pathlib import Path

from .validate import DIR_LAYERS, FILE_LAYERS, LAYERS, PACKAGE_LISTS, _layer_disk


def _read_manifest(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: manifest is not a JSON object")
    return data


def _dump(data: dict) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def _item_name(location: str) -> str:
    name = Path(location).name
    if name.endswith(".md"):
        name = name[:-3]
    return name


def reindex_persona(path: str | Path, write: bool = False) -> dict:
    root = Path(path).resolve()
    manifest_path = root / "manifest.json"
    data = _read_manifest(manifest_path)
    if data.get("kind") != "persona":
        raise ValueError(f"{manifest_path}: not a persona manifest")
    for layer in LAYERS:
        previous = data.get(layer) if isinstance(data.get(layer), list) else []
        by_loc = {
            item.get("location"): item
            for item in previous
            if isinstance(item, dict) and isinstance(item.get("location"), str)
        }
        disk = sorted(_layer_disk(root, layer))
        kept = []
        seen = set()
        for item in previous:
            if not isinstance(item, dict):
                continue
            loc = item.get("location")
            if loc in disk and loc not in seen:
                kept.append(item)
                seen.add(loc)
        for loc in disk:
            if loc in seen:
                continue
            entry = {"name": _item_name(loc), "location": loc}
            old = by_loc.get(loc)
            if isinstance(old, dict) and old.get("description"):
                entry["description"] = old["description"]
            kept.append(entry)
            seen.add(loc)
        data[layer] = kept
    text = _dump(data)
    if write:
        manifest_path.write_text(text, encoding="utf-8")
    return {"path": str(manifest_path), "written": write, "manifest": data, "text": text}


def _units_from(payload: object) -> dict[str, list]:
    if isinstance(payload, dict) and any(k in payload for k in PACKAGE_LISTS):
        out = {}
        for key in PACKAGE_LISTS:
            items = payload.get(key, [])
            if not isinstance(items, list):
                raise ValueError(f"{key} must be a list")
            out[key] = items
        return out
    if isinstance(payload, list):
        out = {key: [] for key in PACKAGE_LISTS}
        singular = {"workspace": "workspaces", "persona": "personas", "project": "projects"}
        for item in payload:
            if not isinstance(item, dict):
                raise ValueError("each unit must be an object")
            kind = item.get("type") or item.get("kind")
            key = singular.get(kind)
            if key is None:
                raise ValueError(f"unknown unit type: {kind}")
            out[key].append({"name": item.get("name"), "location": item.get("location")})
        return out
    raise ValueError("units file must be an object of lists or a list of units")


def reindex_package(path: str | Path, units_file: str | Path, write: bool = False) -> dict:
    root = Path(path).resolve()
    manifest_path = root / "manifest.json"
    data = _read_manifest(manifest_path)
    if data.get("kind") != "package":
        raise ValueError(f"{manifest_path}: not a package manifest")
    payload = json.loads(Path(units_file).read_text(encoding="utf-8"))
    units = _units_from(payload)
    for key in PACKAGE_LISTS:
        cleaned = []
        for item in units[key]:
            if not isinstance(item, dict) or not item.get("name") or not item.get("location"):
                raise ValueError(f"{key} entries need name and location")
            cleaned.append({"name": item["name"], "location": item["location"]})
        data[key] = cleaned
    text = _dump(data)
    if write:
        manifest_path.write_text(text, encoding="utf-8")
    return {"path": str(manifest_path), "written": write, "manifest": data, "text": text}
