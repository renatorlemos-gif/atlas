#!/usr/bin/env python3
"""
validate_meeting_minutes.py — Deterministic validator for Meeting Minutes (Atas) v1.0 (DEC-054).

Validates a Markdown minutes file against schemas/meeting-minutes.schema.json rules:
  1. Frontmatter with the minimal v1.0 header (doc_type, schema_version, id, ...)
  2. Fixed `id` format (MTG-YYYY-MM-DD-<slug>) matching the filename and the `date`
  3. Status lifecycle (draft | approved) and approval fields consistency
  4. The seven mandatory H2 sections, with fixed titles and fixed order
  5. Item prefixes per section (D, R, P, Q, A), with no cross-section leakage
     ("Proposta nunca vira requisito") and unique item IDs

Usage:
  python scripts/validate_meeting_minutes.py <file.md|dir> [...]

Zero external dependencies — standard library only.
Also invoked by scripts/lint_artifacts.py for any file with `doc_type: meeting-minutes`.
"""

import re
import sys
from pathlib import Path

DOC_TYPE = "meeting-minutes"
SCHEMA_VERSION = "1.0"
STATUSES = ("draft", "approved")

REQUIRED_FIELDS = [
    "doc_type", "schema_version", "id", "title", "date",
    "project", "participants", "status", "source",
]

# (H2 title, item prefix) — fixed titles and fixed order.
SECTIONS = [
    ("Contexto e Objetivo", None),
    ("Decisões", "D"),
    ("Requisitos funcionais", "R"),
    ("Propostas em aberto", "P"),
    ("Dúvidas e pendências", "Q"),
    ("Ações", "A"),
    ("Contingências e riscos", None),
]

ID_RE = re.compile(r"^MTG-(\d{4})-(\d{2})-(\d{2})-[a-z0-9]+(-[a-z0-9]+)*$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
H2_RE = re.compile(r"^##\s+(.+?)\s*$")
ITEM_RE = re.compile(r"^\s*(?:[-*]\s+|\|\s*)\**([A-Z]\d+)\b")


def _split_sections(body: str):
    """Returns ordered list of (title, [lines]) for each H2 found (ignores fenced code)."""
    sections = []
    in_fence = False
    for line in body.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
        m = None if in_fence else H2_RE.match(line)
        if m:
            sections.append((m.group(1), []))
        elif sections:
            sections[-1][1].append(line)
    return sections


def validate_minutes(content: str, file_name: str = "", is_template: bool = False) -> list[tuple[str, str]]:
    """
    Validates minutes content. Returns a list of (code, message) errors (empty if valid).
    When `is_template` is True, placeholder values (e.g. id/date) are tolerated.
    """
    from lint_artifacts import parse_simple_yaml_frontmatter  # lazy: avoids circular import

    errors: list[tuple[str, str]] = []
    fm, body, err = parse_simple_yaml_frontmatter(content.lstrip("\ufeff"))
    if err or fm is None:
        return [("FRONTMATTER_MISSING", err or "Invalid frontmatter")]

    # 1. Required fields
    for f in REQUIRED_FIELDS:
        if f not in fm or fm[f] in ("", [], None):
            errors.append(("SCHEMA_REQUIRED", f"Missing required frontmatter field: '{f}'"))

    if fm.get("doc_type") and fm["doc_type"] != DOC_TYPE:
        errors.append(("INVALID_DOC_TYPE", f"doc_type must be '{DOC_TYPE}'"))
    if fm.get("schema_version") and str(fm["schema_version"]) != SCHEMA_VERSION:
        errors.append(("INVALID_SCHEMA_VERSION", f"schema_version must be '{SCHEMA_VERSION}'"))

    status = fm.get("status")
    if status and status not in STATUSES:
        errors.append(("INVALID_STATUS", f"status '{status}' invalid. Allowed: {', '.join(STATUSES)}"))

    if not isinstance(fm.get("participants", []), list):
        errors.append(("INVALID_PARTICIPANTS", "participants must be a list: [Nome A, Nome B]"))

    # 2. Format checks (relaxed for templates, which carry placeholders)
    if not is_template:
        art_id = str(fm.get("id", ""))
        m = ID_RE.match(art_id) if art_id else None
        if art_id and not m:
            errors.append(("INVALID_ID", f"id '{art_id}' must match MTG-YYYY-MM-DD-<kebab-slug>"))
        date = str(fm.get("date", ""))
        if date and not ISO_DATE_RE.match(date):
            errors.append(("INVALID_DATE", f"date '{date}' must be ISO YYYY-MM-DD"))
        if m and date and date != f"{m.group(1)}-{m.group(2)}-{m.group(3)}":
            errors.append(("ID_DATE_MISMATCH", f"date '{date}' differs from the date embedded in id '{art_id}'"))
        if art_id and file_name and file_name != f"{art_id}.md":
            errors.append(("NAMING_CONVENTION", f"Filename '{file_name}' must be '{art_id}.md'"))
        project = str(fm.get("project", ""))
        if project and not SLUG_RE.match(project):
            errors.append(("INVALID_PROJECT", f"project '{project}' must be a kebab-case slug"))

        # 3. Approval consistency
        if status == "approved":
            if not fm.get("approved_by"):
                errors.append(("APPROVAL_REQUIRED", "status 'approved' requires 'approved_by'"))
            ap = str(fm.get("approved_at", ""))
            if not ISO_DATE_RE.match(ap):
                errors.append(("APPROVAL_REQUIRED", "status 'approved' requires 'approved_at' (YYYY-MM-DD)"))
            elif date and ISO_DATE_RE.match(date) and ap < date:
                errors.append(("APPROVAL_DATE", "approved_at cannot precede the meeting date"))
        elif status == "draft" and (fm.get("approved_by") or fm.get("approved_at")):
            errors.append(("APPROVAL_ON_DRAFT", "draft minutes must not carry approved_by/approved_at"))

    # 4. Fixed sections, fixed order
    found = _split_sections(body)
    found_titles = [t for t, _ in found]
    expected_titles = [t for t, _ in SECTIONS]
    if found_titles != expected_titles:
        errors.append((
            "SECTIONS_MISMATCH",
            f"H2 sections must be exactly, in order: {expected_titles}. Found: {found_titles}",
        ))
        return errors

    # 5. Item prefixes, uniqueness and non-empty sections
    seen_ids: set[str] = set()
    all_prefixes = {p for _, p in SECTIONS if p}
    for (title, prefix), (_, lines) in zip(SECTIONS, found):
        if not any(l.strip() for l in lines):
            errors.append(("EMPTY_SECTION", f"Section '{title}' is empty. Write 'Nenhum registrado.' if applicable"))
        for line in lines:
            m = ITEM_RE.match(line)
            if not m:
                continue
            item = m.group(1)
            if item[0] not in all_prefixes:
                continue
            if prefix is None or item[0] != prefix:
                hint = " (proposal must never become a requirement)" if (item[0] == "P" and prefix == "R") else ""
                errors.append(("ITEM_PREFIX", f"Item '{item}' not allowed in section '{title}'{hint}"))
            if item in seen_ids:
                errors.append(("DUPLICATE_ITEM", f"Item ID '{item}' is duplicated"))
            seen_ids.add(item)

    return errors


def validate_file(path: Path) -> list[tuple[str, str]]:
    is_template = "templates" in path.parts
    return validate_minutes(path.read_text(encoding="utf-8"), path.name, is_template)


def main(argv: list[str]) -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    if not argv:
        print(__doc__)
        return 2
    files: list[Path] = []
    for a in argv:
        p = Path(a)
        files.extend(sorted(p.rglob("*.md")) if p.is_dir() else [p])
    failed = 0
    for f in files:
        errs = validate_file(f)
        if errs:
            failed += 1
            for code, msg in errs:
                print(f"[ERROR] {f}: {code}: {msg}")
        else:
            print(f"[OK] {f}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
