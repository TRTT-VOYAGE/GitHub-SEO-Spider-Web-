"""Deterministic, local quality checks for public Spider Web pull requests."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

from jsonschema.validators import validator_for

ROOT = Path(__file__).resolve().parents[1]
SECRET_PATTERNS = (
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
)
MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
FENCE = re.compile(r"^\s*([\x60]{3,}|~{3,})")


def changed_paths(base: str, head: str) -> list[Path]:
    result = subprocess.run(
        ["git", "diff", "--name-only", "--diff-filter=ACMRT", f"{base}...{head}"],
        cwd=ROOT, check=True, capture_output=True, text=True,
    )
    return [ROOT / item for item in result.stdout.splitlines() if item.strip()]


def find_secret_markers(content: str) -> list[str]:
    return [pattern.pattern for pattern in SECRET_PATTERNS if pattern.search(content)]


def validate_markdown_text(content: str, source: Path, root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    active_fence: tuple[str, int] | None = None
    for line in content.splitlines():
        match = FENCE.match(line)
        if not match:
            continue
        token = match.group(1)
        marker, width = token[0], len(token)
        if active_fence is None:
            active_fence = (marker, width)
        elif marker == active_fence[0] and width >= active_fence[1]:
            active_fence = None
    if active_fence is not None:
        errors.append(f"{source}: unclosed Markdown code fence")

    for match in MARKDOWN_LINK.finditer(content):
        target = match.group(1).strip()
        if target.startswith("<") and ">" in target:
            target = target[1:target.index(">")]
        else:
            target = target.split()[0] if target else ""
        if not target or target.startswith("#"):
            continue
        parsed = urlsplit(target)
        if parsed.scheme or parsed.netloc:
            continue
        relative = unquote(parsed.path)
        if not relative:
            continue
        candidate = (source.parent / relative).resolve() if not relative.startswith("/") else (root / relative.lstrip("/")).resolve()
        try:
            candidate.relative_to(root.resolve())
        except ValueError:
            errors.append(f"{source}: link escapes repository boundary: {target}")
            continue
        if not candidate.exists():
            errors.append(f"{source}: missing local link target: {target}")
    return errors


def run(base: str, head: str) -> int:
    errors: list[str] = []
    schema_files = sorted((ROOT / "schemas").rglob("*.json"))
    if not schema_files:
        errors.append("schemas/: no JSON schema files found")
    for path in schema_files:
        try:
            schema = json.loads(path.read_text(encoding="utf-8"))
            validator_for(schema).check_schema(schema)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{path.relative_to(ROOT)}: invalid JSON Schema: {exc}")
    if not errors:
        print(f"PASS: validated {len(schema_files)} JSON schema files")

    files = changed_paths(base, head)
    for path in files:
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if find_secret_markers(text):
            errors.append(f"{path.relative_to(ROOT)}: possible credential/private-key marker detected")
        if path.suffix.lower() in {".md", ".markdown"}:
            errors.extend(validate_markdown_text(text, path.relative_to(ROOT), ROOT))

    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print(f"PASS: public-boundary scan checked {len(files)} changed paths")
    print("PASS: changed Markdown files have balanced fences and valid local links")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", required=True)
    args = parser.parse_args()
    return run(args.base, args.head)


if __name__ == "__main__":
    raise SystemExit(main())
