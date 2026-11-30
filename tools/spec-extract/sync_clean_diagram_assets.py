#!/usr/bin/env python3
"""Sync approved clean PNG diagrams into every MkDocs/CHM asset source."""

from __future__ import annotations

import argparse
import json
import posixpath
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
IMAGE_REFERENCE = re.compile(
    r"\]\((?P<url>[^)]*assets/diagrams/(?P<name>[^\s)]+\.png))\)"
)


def resolve(manifest: Path, value: str) -> Path:
    return (manifest.parent / value).resolve()


def validate_png(path: Path) -> None:
    if not path.is_file() or path.read_bytes()[:8] != PNG_SIGNATURE:
        raise ValueError(f"Invalid or missing PNG: {path}")


def referenced_images(reference_root: Path) -> set[str]:
    names: set[str] = set()
    for markdown in reference_root.rglob("*.md"):
        text = markdown.read_text(encoding="utf-8")
        names.update(match.group("name") for match in IMAGE_REFERENCE.finditer(text))
    return names


def validate_locale_routes(reference_root: Path) -> None:
    for locale in ("ru", "en"):
        locale_root = reference_root / locale
        for markdown in locale_root.rglob("*.md"):
            relative_page = markdown.relative_to(locale_root).with_suffix(".html")
            if locale == "en":
                relative_page = Path("en") / relative_page
            page_directory = relative_page.parent.as_posix()
            text = markdown.read_text(encoding="utf-8")
            for match in IMAGE_REFERENCE.finditer(text):
                url = urlsplit(match.group("url"))
                target = posixpath.normpath(
                    posixpath.join(page_directory, url.path)
                )
                expected = f"assets/diagrams/{match.group('name')}"
                if target != expected:
                    raise ValueError(
                        f"Wrong {locale} diagram route in {markdown}: "
                        f"{match.group('url')} resolves to {target}, expected {expected}"
                    )


def expected_files(manifest: Path, data: dict) -> dict[str, Path]:
    canonical_dir = resolve(manifest, data["canonical_dir"])
    canonical = sorted(canonical_dir.glob("SPEC-*.png"))
    expected_count = int(data["canonical_count"])
    if len(canonical) != expected_count:
        raise ValueError(
            f"Expected {expected_count} canonical PNGs in {canonical_dir}, "
            f"found {len(canonical)}"
        )
    files = {path.name: path for path in canonical}
    for item_id, source_dir in data["split_sources"].items():
        directory = resolve(manifest, source_dir)
        parts = sorted(directory.glob(f"{item_id}-part*.png"))
        if len(parts) < 2:
            raise ValueError(f"Expected split PNGs for {item_id} in {directory}")
        for part in parts:
            validate_png(part)
            files[part.name] = part
        files.pop(f"{item_id}.png", None)
    for path in files.values():
        validate_png(path)
    return files


def synchronize(manifest: Path, check_only: bool = False) -> tuple[int, int]:
    data = json.loads(manifest.read_text(encoding="utf-8"))
    files = expected_files(manifest, data)
    destinations = [resolve(manifest, value) for value in data["destinations"]]
    split_ids = set(data["split_sources"])
    for destination in destinations:
        if not check_only:
            destination.mkdir(parents=True, exist_ok=True)
        for name, source in files.items():
            target = destination / name
            if check_only:
                if not target.is_file() or target.read_bytes() != source.read_bytes():
                    raise ValueError(f"Stale or missing synchronized diagram: {target}")
            else:
                shutil.copy2(source, target)
        for item_id in split_ids:
            stale_single = destination / f"{item_id}.png"
            if stale_single.exists():
                if check_only:
                    raise ValueError(f"Obsolete single-image diagram remains: {stale_single}")
                stale_single.unlink()

    reference_root = resolve(manifest, data["reference_root"])
    validate_locale_routes(reference_root)
    references = referenced_images(reference_root)
    missing = sorted(name for name in references if not (destinations[-1] / name).is_file())
    if missing:
        raise ValueError("Markdown references missing diagrams: " + ", ".join(missing))
    return len(files), len(references)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path(__file__).resolve().parents[2]
        / "docs/chm/generated/chm-diagram-assets.json",
    )
    parser.add_argument("--check", action="store_true", help="validate without copying")
    args = parser.parse_args()
    count, references = synchronize(args.manifest.resolve(), check_only=args.check)
    action = "validated" if args.check else "synchronized"
    print(f"{action}: {count} approved PNG files; {references} Markdown references")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
