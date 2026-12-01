"""Arrange approved comic panels into a wordless two-column PNG."""

import argparse
import hashlib
import io
import json
import re
from pathlib import Path

from PIL import Image, ImageOps


def collect_panels(folder, rows):
    positions = [f"r{row}-{side}" for row in range(1, rows + 1)
                 for side in ("left", "right")]
    panels = {}
    errors = []
    for path in sorted(folder.iterdir()):
        key = path.stem.lower()
        if not path.is_file() or not re.fullmatch(r"r\d+-(left|right)", key):
            continue
        if key not in positions:
            errors.append(f"Unexpected position: {path.name}")
        elif key in panels:
            errors.append(f"Duplicate {key}: {panels[key].name}, {path.name}")
        elif path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            panels[key] = path
        else:
            errors.append(f"Unsupported image: {path.name}")
    errors.extend(f"Missing: {key}" for key in positions if key not in panels)
    if errors:
        raise ValueError("\n".join(errors))
    return {key: panels[key] for key in positions}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def review_template(panels):
    return {
        "panels": {
            key: {"sha256": digest(path.read_bytes()), "condition": "",
                  "evidence": "", "status": "pending"}
            for key, path in panels.items()
        },
        "columns": {"left": "", "right": ""},
        "preview_sha256": "",
    }


def has_text(value):
    return isinstance(value, str) and bool(value.strip())


def assemble(folder, rows, output, review=None):
    panels = collect_panels(folder, rows)
    if output.suffix.lower() != ".png" or output.resolve() in {
        path.resolve() for path in panels.values()
    }:
        raise ValueError("Choose a separate .png output file.")
    if review is not None:
        records = review.get("panels") if isinstance(review, dict) else None
        if not isinstance(records, dict) or records.keys() != panels.keys():
            raise ValueError("Review must cover exactly the approved panel positions.")

    width, height, gutter = 768, 800, 12
    page = Image.new("RGB", (2 * width + gutter, rows * height + (rows - 1) * gutter), "white")
    for index, (key, path) in enumerate(panels.items()):
        data = path.read_bytes()
        if review is not None:
            record = records[key]
            if (not isinstance(record, dict) or record.get("status") != "passed"
                    or not has_text(record.get("condition"))
                    or not has_text(record.get("evidence"))
                    or record.get("sha256") != digest(data)):
                raise ValueError(f"{key}: missing, failed or stale visual review.")
        with Image.open(io.BytesIO(data)) as source:
            panel = ImageOps.contain(ImageOps.exif_transpose(source).convert("RGBA"),
                                     (width, height), Image.Resampling.LANCZOS)
        row, col = divmod(index, 2)
        x = col * (width + gutter) + (width - panel.width) // 2
        y = row * (height + gutter) + (height - panel.height) // 2
        page.paste(panel, (x, y), panel)
    encoded = io.BytesIO()
    page.save(encoded, format="PNG")
    result = encoded.getvalue()
    if review is not None:
        columns = review.get("columns")
        if (not isinstance(columns, dict)
                or not all(has_text(columns.get(side)) for side in ("left", "right"))
                or review.get("preview_sha256") != digest(result)):
            raise ValueError("Review both columns of the current preview before export.")
    with output.open("xb") as stream:
        stream.write(result)
    return digest(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--rows", type=int, required=True, choices=(2, 3, 4))
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--output", type=Path)
    target.add_argument("--start-review", type=Path, metavar="NEW.json")
    parser.add_argument("--review", type=Path, help="Require completed review for final export")
    args = parser.parse_args()
    try:
        if args.start_review is not None:
            if args.review or args.start_review.suffix.lower() != ".json":
                raise ValueError("Use --start-review with a new .json destination only.")
            template = review_template(collect_panels(args.folder, args.rows))
            with args.start_review.open("x", encoding="utf-8") as stream:
                json.dump(template, stream, indent=2)
        else:
            review = None
            if args.review:
                review = json.loads(args.review.read_text(encoding="utf-8-sig"))
                if not isinstance(review, dict):
                    raise ValueError("Expected a JSON review object.")
            checksum = assemble(args.folder, args.rows, args.output, review)
            print(f"{'Final' if args.review else 'Preview'} PNG SHA-256: {checksum}")
    except (ValueError, OSError) as exc:
        parser.exit(1, f"{exc}\n")
