#!/usr/bin/env python3
"""Assemble the GitHub Pages site into ``_site/``.

Copies the static ``site/`` assets and generates a compact reverse index that
the redirect pages consume. The index maps each database to its ids to the list
of Mathlib declarations that reference that id::

    {"wikidata": {"Q83478": ["AddGroup", "Group"]}, "stacks": {...}, ...}

Most ids map to a single declaration; some (e.g. additive/multiplicative twins)
map to several, which the redirect page turns into a disambiguation list.

The index is read from ``citations.jsonl``, the Literature Links annotations of
Mathlib's citations and cross-reference tags, or, while that file is not yet
here, from the older ``crossrefs.json``.

The output is written with a ``.bmp`` extension so GitHub Pages gzip-compresses
it (the body is still JSON); this mirrors doc-gen4's ``declaration-data.bmp``.
"""

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_JSONL = ROOT / "citations.jsonl"
SRC_JSON = ROOT / "crossrefs.json"
SITE_SRC = ROOT / "site"
OUT_DIR = ROOT / "_site"
DATA_NAME = "crossrefs.bmp"


def refs_of_citations(text):
    """Yield ``(db, id, decl)`` for each cross-reference tag in ``citations.jsonl``.

    A tag's annotation has one subject end, the database entry, with no
    ``citation`` and with the tag as its only identifier, under the database's
    short name, and one object end, the declaration. The annotations of
    bibliography citations, which have a ``citation``, are skipped.
    """
    for line in text.splitlines():
        if not line.strip():
            continue
        annotation = json.loads(line)
        subject, obj = annotation["subject"], annotation["object"]
        if len(subject) != 1 or len(obj) != 1 or "citation" in subject[0]:
            continue
        ids = subject[0].get("identifiers", {})
        decl = obj[0].get("location", {}).get("declaration")
        if len(ids) != 1 or decl is None:
            continue
        [(db, rid)] = ids.items()
        yield db, rid, decl


def refs_of_crossrefs(data):
    """Yield ``(db, id, decl)`` for each reference in ``crossrefs.json``."""
    for entry in data["entries"]:
        for ref in entry["refs"]:
            yield ref["db"], ref["id"], entry["decl"]


def build_index(refs):
    """Reverse ``(db, id, decl)`` references into ``{db: {id: [decl, ...]}}``."""
    index = {}
    for db, rid, decl in refs:
        decls = index.setdefault(db, {}).setdefault(rid, [])
        if decl not in decls:
            decls.append(decl)
    # Sort everything for deterministic output (stable diffs, reproducible builds).
    return {
        db: {rid: sorted(decls) for rid, decls in sorted(ids.items())}
        for db, ids in sorted(index.items())
    }


def read_refs():
    """The references of ``citations.jsonl``, or of ``crossrefs.json`` without it."""
    if SRC_JSONL.exists():
        return SRC_JSONL.name, list(refs_of_citations(SRC_JSONL.read_text(encoding="utf-8")))
    data = json.loads(SRC_JSON.read_text(encoding="utf-8"))
    return SRC_JSON.name, list(refs_of_crossrefs(data))


def main():
    source, refs = read_refs()
    index = build_index(refs)

    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    shutil.copytree(SITE_SRC, OUT_DIR)
    (OUT_DIR / DATA_NAME).write_text(
        json.dumps(index, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    n_ids = sum(len(ids) for ids in index.values())
    n_multi = sum(1 for ids in index.values() for d in ids.values() if len(d) > 1)
    print(
        f"Built {OUT_DIR.relative_to(ROOT)}/ from {source}: {n_ids} ids across "
        f"{len(index)} databases ({n_multi} map to multiple declarations)."
    )


if __name__ == "__main__":
    main()
