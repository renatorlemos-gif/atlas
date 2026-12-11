#!/usr/bin/env python3
"""
framework_check.py — Self-Verification and Health Check for globo-agentic-framework.

Validates:
  1. Unique and strictly sequential DEC IDs in DECISIONS.md (DEC-001 through DEC-046).
  2. No 0-byte files in the repository.
  3. No mojibake / double-encoded UTF-8 characters.
  4. Proper LF line endings on tracked text files.
  5. Valid relative links in markdown documentation.
  6. Frontmatter of artifact templates complies with schemas/ definitions.
  7. VERSION file matches the top version entry in CHANGELOG.md.

Zero external dependencies — standard library only.
"""

import os
import sys
import re
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def check_dec_ids(errors: list):
    """Verifies all DEC IDs in DECISIONS.md are unique and strictly sequential."""
    dec_file = REPO_ROOT / "DECISIONS.md"
    if not dec_file.is_file():
        errors.append("DECISIONS.md not found.")
        return

    content = dec_file.read_text(encoding="utf-8")
    dec_matches = re.findall(r"^## (DEC-\d{3})", content, re.MULTILINE)
    
    seen = set()
    numbers = []
    for d in dec_matches:
        if d in seen:
            errors.append(f"Duplicate DEC ID found: {d}")
        seen.add(d)
        num = int(d.split("-")[1])
        numbers.append(num)

    expected = list(range(1, len(numbers) + 1))
    if numbers != expected:
        errors.append(f"DEC IDs are not strictly sequential. Found: {numbers[:5]}...{numbers[-3:]}, Expected 1..{len(numbers)}")
    else:
        print(f"  [OK] DEC IDs: {len(numbers)} decisions strictly sequential (DEC-001 to DEC-{numbers[-1]:03d})")


def check_zero_byte_files(errors: list):
    """Verifies there are no 0-byte files in the repository."""
    empty_files = []
    for p in REPO_ROOT.rglob("*"):
        if ".git" in p.parts or "node_modules" in p.parts:
            continue
        if p.is_file() and p.stat().st_size == 0:
            empty_files.append(str(p.relative_to(REPO_ROOT)))

    if empty_files:
        errors.append(f"Found {len(empty_files)} empty (0-byte) files: {', '.join(empty_files[:5])}")
    else:
        print("  [OK] Zero-byte files: None found")


def check_mojibake(errors: list):
    """Verifies no double-encoded UTF-8 characters or UTF-8 BOM exist."""
    mojibake_regex = re.compile(r"(Ã[\u0080-\u00BF\u00A0-\u00FF]|â[\u20AC\u201A\u0192\u201E\u2026\u2020\u2021\u02C6\u2030\u0160\u2039\u0152\u017D\u2018\u2019\u201C\u201D\u2022\u2013\u2014])")
    corrupted = []
    bom_files = []
    for p in REPO_ROOT.rglob("*"):
        if ".git" in p.parts or "node_modules" in p.parts or p.name == "framework-overview.html":
            continue
        if p.is_file() and p.suffix in (".md", ".py", ".ps1", ".json", ".yml", ".yaml"):
            try:
                text = p.read_text(encoding="utf-8")
                if text.startswith("\ufeff"):
                    bom_files.append(str(p.relative_to(REPO_ROOT)))
                if mojibake_regex.search(text):
                    corrupted.append(str(p.relative_to(REPO_ROOT)))
            except UnicodeDecodeError:
                errors.append(f"File {p} is not valid UTF-8.")

    if bom_files:
        errors.append(f"UTF-8 BOM (\\ufeff) found in {len(bom_files)} file(s): {', '.join(bom_files)}")
    if corrupted:
        errors.append(f"Mojibake found in {len(corrupted)} file(s): {', '.join(corrupted)}")
    if not bom_files and not corrupted:
        print("  [OK] Encoding & Mojibake: Clean UTF-8 (no BOM) across all files")


def check_eol_lf(errors: list):
    """Verifies that tracked text files use LF line endings."""
    crlf_files = []
    for p in REPO_ROOT.rglob("*"):
        if ".git" in p.parts or "node_modules" in p.parts or p.name == "framework-overview.html":
            continue
        # Allow .ps1 to use CRLF on Windows if configured, but check .md, .py, .json, .yml
        if p.is_file() and p.suffix in (".md", ".py", ".json", ".yml", ".yaml", ".sh"):
            try:
                data = p.read_bytes()
                if b"\r\n" in data:
                    crlf_files.append(str(p.relative_to(REPO_ROOT)))
            except Exception:
                pass

    if crlf_files:
        errors.append(f"Found CRLF line endings in {len(crlf_files)} files: {', '.join(crlf_files[:5])}")
    else:
        print("  [OK] Line Endings: Pure LF across all specification and code files")


def check_relative_links(errors: list):
    """Verifies relative markdown links point to existing files (and prohibits file:// URIs)."""
    link_regex = re.compile(r"(?<!`)\[([^\]]+)\]\(([^)]+)\)(?!`)")
    broken_links = []
    for p in REPO_ROOT.rglob("*.md"):
        if ".git" in p.parts or ".ai-standards" in p.parts:
            continue
        try:
            content = p.read_text(encoding="utf-8")
        except Exception:
            continue

        clean_content = re.sub(r"```.*?```", "", content, flags=re.DOTALL)

        for m in link_regex.finditer(clean_content):
            target = m.group(2).strip()
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            if target.startswith("[") or "<" in target or "slug" in target:
                continue
            if target.lower().startswith("file://"):
                broken_links.append(f"{p.relative_to(REPO_ROOT)} -> {target} (forbidden file:// URI)")
                continue
            if "#" in target:
                target = target.split("#")[0]
            if not target:
                continue

            resolved = (p.parent / target).resolve()
            if not resolved.exists():
                broken_links.append(f"{p.relative_to(REPO_ROOT)} -> {target}")

    if broken_links:
        errors.append(f"Broken relative markdown links found: {', '.join(broken_links[:5])}")
    else:
        print("  [OK] Markdown Links: All relative links resolvable")


def check_template_frontmatter(errors: list):
    """Validates frontmatter in templates/ against linter logic."""
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    try:
        from lint_artifacts import ArtifactLinter
        linter = ArtifactLinter(REPO_ROOT)
        issues = linter.run()
        lint_errors = [i for i in issues if i["severity"] == "ERROR"]
        if lint_errors:
            errors.append(f"Artifact linter failed with {len(lint_errors)} error(s): {lint_errors[0]['message']} in {lint_errors[0]['file']}")
        else:
            print(f"  [OK] Template Frontmatter: All {len(linter.artifacts)} templates pass schema and frontmatter linting")
    except Exception as e:
        errors.append(f"Could not run artifact linter: {e}")


def check_version_consistency(errors: list):
    """Verifies VERSION matches top release entry in CHANGELOG.md."""
    v_file = REPO_ROOT / "VERSION"
    c_file = REPO_ROOT / "CHANGELOG.md"
    if not v_file.is_file() or not c_file.is_file():
        errors.append("VERSION or CHANGELOG.md missing.")
        return

    ver = v_file.read_text(encoding="utf-8").strip()
    changelog = c_file.read_text(encoding="utf-8")

    # Match first released version header, e.g. ## [0.5.0]
    match = re.search(r"^## \[([0-9]+\.[0-9]+\.[0-9]+)\]", changelog, re.MULTILINE)
    if not match:
        errors.append("Could not find a released version header '## [X.Y.Z]' in CHANGELOG.md")
    else:
        cl_ver = match.group(1)
        if ver != cl_ver:
            errors.append(f"Version mismatch: VERSION file has '{ver}', but CHANGELOG top release is '{cl_ver}'")
        else:
            print(f"  [OK] Version Consistency: VERSION ({ver}) matches CHANGELOG top entry ({cl_ver})")


def main():
    print(f"\n=======================================================")
    print(f"  globo-agentic-framework — Self-Verification CI Check")
    print(f"=======================================================\n")

    errors = []
    check_dec_ids(errors)
    check_zero_byte_files(errors)
    check_mojibake(errors)
    check_eol_lf(errors)
    check_relative_links(errors)
    check_template_frontmatter(errors)
    check_version_consistency(errors)

    print()
    if errors:
        print(f"[FAIL] {len(errors)} framework verification failure(s):")
        for err in errors:
            print(f"  - {err}")
        print()
        sys.exit(1)
    else:
        print("[SUCCESS] All framework self-verification checks passed!\n")
        sys.exit(0)


if __name__ == "__main__":
    main()
