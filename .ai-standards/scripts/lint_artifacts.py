#!/usr/bin/env python3
"""
lint_artifacts.py — Deterministic Artifact Linter for Software Delivery Standards.

Validates:
  1. YAML Frontmatter presence and syntax
  2. Compliance with JSON schemas (required fields, canonical status, semver)
  3. Unique artifact IDs
  4. Naming convention with mandatory kebab-case slugs (DEC-024)
  5. Traceability reference resolution (trace links/IDs -> existing files)
  6. Respects documented exceptions in docs/governance/exceptions.md (downgrades to WARNING)

Zero external dependencies — standard library only.
"""

import os
import sys
import json
import re
import argparse
import urllib.parse
from pathlib import Path

# Canonical artifact directories and their expected types
FOLDER_TYPE_MAP = {
    "features": "feature",
    "specs": "user-story",
    "architecture": "adr",
    "data-models": "data-model",
    "ux": "user-journey",
    "security": "security-review",
    "feedback": "feedback",
    "runbooks": "runbook",
    "workarounds": "workaround",
    "troubleshooting": "troubleshooting",
}

# Canonical file naming regexes
NAMING_PATTERNS = {
    "feature": re.compile(r"^FEAT-\d{3}-[a-z0-9-]+(\.md)?$"),
    "user-story": re.compile(r"^US-\d{3}-[a-z0-9-]+(\.md)?$"),
    "acceptance-criteria": re.compile(r"^AC-\d{3}-[a-z0-9-]+(\.md)?$"),
    "adr": re.compile(r"^ADR-\d{3}-[a-z0-9-]+(\.md)?$"),
    "data-model": re.compile(r"^DM-\d{3}-[a-z0-9-]+(\.md)?$"),
    "user-journey": re.compile(r"^UJ-\d{3}-[a-z0-9-]+(\.md)?$"),
    "prd": re.compile(r"^PRD(-\d{3})?-[a-z0-9-]+(\.md)?$"),
    "requirements": re.compile(r"^REQUIREMENTS-[a-z0-9-]+(\.md)?$"),
    "discovery": re.compile(r"^DISCOVERY(-[a-z0-9-]+)?(\.md)?$"),
    "security-review": re.compile(r"^(SEC-\d{3}-|SECURITY-REVIEW-)[a-z0-9-]+(\.md)?$"),
    "feedback": re.compile(r"^FB-FEAT-\d{3}-[a-z0-9-]+(\.md)?$"),
    "runbook": re.compile(r"^RB-\d{3}-[a-z0-9-]+(\.md)?$"),
    "workaround": re.compile(r"^WA-\d{3}-[a-z0-9-]+(\.md)?$"),
    "troubleshooting": re.compile(r"^TS-\d{3}-[a-z0-9-]+(\.md)?$"),
    "operational-config": re.compile(r"^(CONFIGURATIONS(-[a-z0-9-]+)?|CFG-\d{3}-[a-z0-9-]+)(\.md)?$"),
}

CANONICAL_STATUSES = {
    "discovery": ["Draft", "Approved", "Obsoleto"],
    "requirements": ["Draft", "Approved", "Obsoleto"],
    "prd": ["Draft", "Approved", "Obsoleto"],
    "feature": ["Draft", "Triaged", "Approved", "Done", "Obsoleto"],
    "user-story": ["Draft", "Ready", "In_Progress", "Done", "Obsoleto"],
    "acceptance-criteria": ["Draft", "Ready", "Approved", "Obsoleto"],
    "adr": ["Draft", "Proposed", "Approved", "Superseded", "Obsoleto"],
    "data-model": ["Draft", "Proposed", "Approved", "Superseded", "Obsoleto"],
    "user-journey": ["Draft", "Review", "Approved", "Obsoleto"],
    "security-review": ["Draft", "In-Review", "Approved", "Changes-Requested", "Obsoleto"],
    "feedback": ["Draft", "Registered", "Processed", "Obsoleto"],
    "runbook": ["Draft", "Active", "Approved", "Deprecated", "Obsoleto"],
    "workaround": ["Draft", "Active", "Resolved", "Superseded", "Obsoleto"],
    "troubleshooting": ["Draft", "Active", "Approved", "Obsoleto"],
    "operational-config": ["Draft", "Active", "Approved", "Obsoleto"],
}


def parse_simple_yaml_frontmatter(content: str) -> tuple[dict | None, str, str | None]:
    """
    Parses simple YAML frontmatter between --- markers without external dependencies.
    Returns (data_dict, markdown_body, error_message).
    """
    if not content.startswith("---"):
        return None, content, "Missing opening '---' frontmatter delimiter"

    parts = content.split("---", 2)
    if len(parts) < 3:
        return None, content, "Missing closing '---' frontmatter delimiter"

    yaml_text = parts[1]
    body = parts[2]
    data = {}

    current_key = None
    in_subdict = None
    subdict_key = None

    lines = yaml_text.splitlines()
    for line_idx, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        indent = len(line) - len(line.lstrip())

        # Trace sub-object handling
        if in_subdict:
            if indent >= 2:
                # Key-value or list item inside subdict
                if stripped.startswith("- "):
                    item = stripped[2:].strip().strip("\"'")
                    if subdict_key and isinstance(data[in_subdict].get(subdict_key), list):
                        data[in_subdict][subdict_key].append(item)
                    continue

                if ":" in stripped:
                    k, v = stripped.split(":", 1)
                    k = k.strip()
                    v = v.strip().strip("\"'")
                    subdict_key = k
                    if v == "" or v == "[]":
                        data[in_subdict][k] = []
                    elif v.startswith("[") and v.endswith("]"):
                        inner = v[1:-1].strip()
                        items = [i.strip().strip("\"'") for i in inner.split(",") if i.strip()] if inner else []
                        data[in_subdict][k] = items
                    else:
                        data[in_subdict][k] = v
                    continue
            else:
                in_subdict = None
                subdict_key = None

        if ":" in stripped:
            k, v = stripped.split(":", 1)
            k = k.strip()
            v = v.strip()

            if v == "" and k in ("trace", "metadata"):
                in_subdict = k
                data[k] = {}
                continue

            if v.startswith("[") and v.endswith("]"):
                inner = v[1:-1].strip()
                items = [i.strip().strip("\"'") for i in inner.split(",") if i.strip()] if inner else []
                data[k] = items
            else:
                data[k] = v.strip("\"'")

    return data, body, None


def load_exceptions(root_dir: Path) -> list[str]:
    """Reads docs/governance/exceptions.md if present, returning mentioned rule/artifact strings."""
    exceptions_file = root_dir / "docs" / "governance" / "exceptions.md"
    if not exceptions_file.is_file():
        exceptions_file = root_dir / "governance" / "exceptions.md"

    if exceptions_file.is_file():
        try:
            return exceptions_file.read_text(encoding="utf-8").lower().splitlines()
        except Exception:
            pass
    return []


def is_excepted(identifier: str, exception_lines: list[str]) -> bool:
    """Checks if an artifact ID or issue is mentioned in exceptions.md."""
    target = identifier.lower()
    target_name = Path(identifier).name.lower()
    for line in exception_lines:
        if target in line or target_name in line:
            return True
    return False


class ArtifactLinter:
    def __init__(self, root_dir: Path, standards_dir: Path = None):
        self.root_dir = root_dir.resolve()
        if standards_dir:
            self.standards_dir = standards_dir.resolve()
        else:
            local_st = self.root_dir / ".ai-standards"
            self.standards_dir = local_st if local_st.is_dir() else self.root_dir

        self.exceptions_lines = load_exceptions(self.root_dir)
        self.artifacts = []  # list of dicts with metadata and file path
        self.issues = []     # list of issue dicts

    def add_issue(self, severity: str, file_path: Path, rule: str, message: str, identifier: str = None):
        """Records an issue. If covered by exceptions.md, downgrades ERROR to WARNING."""
        final_sev = severity
        check_ids = [i for i in (identifier, file_path.name) if i]
        if severity == "ERROR" and any(is_excepted(cid, self.exceptions_lines) for cid in check_ids):
            final_sev = "WARNING"
            message = f"[EXCEPTED] {message}"

        self.issues.append({
            "severity": final_sev,
            "file": str(file_path.relative_to(self.root_dir) if file_path.is_relative_to(self.root_dir) else file_path),
            "rule": rule,
            "message": message,
            "identifier": identifier or file_path.name
        })

    @staticmethod
    def _is_absolute_local_uri(target: str) -> bool:
        """Returns True if target is a local machine URI (file://) or OS-absolute path."""
        t = target.strip()
        if t.lower().startswith("file://"):
            return True
        if re.match(r"^[a-zA-Z]:[/\\]", t):
            return True
        if t.startswith(("/Users/", "/home/", "\\\\")):
            return True
        return False

    def validate_auxiliary_markdown(self, file_path: Path):
        """Checks non-frontmatter markdown files (e.g. AGENTS.md, README.md) for BOM and local machine URIs."""
        try:
            content = file_path.read_text(encoding="utf-8")
        except Exception:
            return

        if content.startswith("\ufeff"):
            self.add_issue(
                "ERROR", file_path, "UTF8_BOM_DETECTED",
                "File starts with a UTF-8 BOM (\\ufeff). Save as pure UTF-8 without BOM.",
                file_path.name
            )

        clean_body = re.sub(r"```.*?```", "", content, flags=re.DOTALL)
        for m in re.finditer(r"\[([^\]]*)\]\(([^)]+)\)", clean_body):
            target = m.group(2).strip()
            if self._is_absolute_local_uri(target):
                self.add_issue(
                    "ERROR", file_path, "ABSOLUTE_LOCAL_LINK",
                    f"Markdown link '{target}' uses an absolute local machine URI/path. Use relative repository paths only.",
                    file_path.name
                )

    def scan_artifacts(self):
        """Scans all markdown files in docs/ and templates/."""
        agents_md = self.root_dir / "AGENTS.md"
        if agents_md.is_file():
            self.validate_auxiliary_markdown(agents_md)

        search_dirs = [
            self.root_dir / "docs",
            self.root_dir / "templates"
        ]

        found_files = []
        for s_dir in search_dirs:
            if s_dir.is_dir():
                for p in s_dir.rglob("*.md"):
                    # Ignore .ai-standards internal copies or local overlays
                    if ".ai-standards" in p.parts or ".ai-standards.local" in p.parts:
                        continue
                    # Ignore project blueprints
                    if "templates" in p.parts and "project" in p.parts:
                        continue
                    # Auxiliary markdown files: check BOM and local URIs, but skip frontmatter schema linting
                    if "governance" in p.parts or "inputs" in p.parts or p.name in (
                        "README.md", "BACKLOG.md", "BACKLOG-ITEM.md", "INFRASTRUCTURE.md", "exceptions.md"
                    ):
                        if "templates" not in p.parts:
                            self.validate_auxiliary_markdown(p)
                        continue
                    found_files.append(p)

        for file_path in found_files:
            try:
                content = file_path.read_text(encoding="utf-8")
            except Exception as e:
                self.add_issue("ERROR", file_path, "READ_ERROR", f"Could not read file: {e}")
                continue

            if content.startswith("\ufeff"):
                self.add_issue(
                    "ERROR", file_path, "UTF8_BOM_DETECTED",
                    "File starts with a UTF-8 BOM (\\ufeff). Save as pure UTF-8 without BOM.",
                    file_path.name
                )
                content = content.lstrip("\ufeff")

            fm, body, err = parse_simple_yaml_frontmatter(content)
            if err:
                self.add_issue("ERROR", file_path, "FRONTMATTER_MISSING", err)
                continue

            # Meeting Minutes (DEC-054) use their own minimal schema (doc_type), validated separately
            if fm.get("doc_type") == "meeting-minutes":
                from validate_meeting_minutes import validate_minutes
                is_tpl = "templates" in file_path.parts
                for code, msg in validate_minutes(content, file_path.name, is_tpl):
                    self.add_issue("ERROR", file_path, f"MINUTES_{code}", msg, fm.get("id"))
                continue

            # Ignore stubs with status: planned
            if fm.get("status") == "planned":
                continue

            self.artifacts.append({
                "path": file_path,
                "frontmatter": fm,
                "body": body
            })

    def validate_artifact(self, item):
        file_path: Path = item["path"]
        fm: dict = item["frontmatter"]
        body: str = item["body"]
        art_id = fm.get("id")
        art_type = fm.get("type")
        is_template = "templates" in file_path.parts

        # 1. Required core fields
        required_fields = ["id", "type", "title", "status", "version", "owner", "created_at", "updated_at", "trace"]
        for f in required_fields:
            if f not in fm or not fm[f]:
                self.add_issue("ERROR", file_path, "SCHEMA_REQUIRED", f"Missing required frontmatter field: '{f}'", art_id)

        if not art_type:
            return

        # 2. Canonical Status Validation
        valid_statuses = CANONICAL_STATUSES.get(art_type, [])
        status = fm.get("status")
        if status and valid_statuses and status not in valid_statuses:
            self.add_issue(
                "ERROR", file_path, "INVALID_STATUS",
                f"Status '{status}' is invalid for type '{art_type}'. Allowed: {', '.join(valid_statuses)}",
                art_id
            )

        # 3. SemVer Validation
        version = fm.get("version")
        if version and not re.match(r"^\d+\.\d+\.\d+$", str(version)):
            self.add_issue("ERROR", file_path, "INVALID_SEMVER", f"Version '{version}' must follow SemVer (e.g. 1.0.0)", art_id)

        # 4. Naming convention and Slug (DEC-024)
        if art_type in NAMING_PATTERNS and not is_template:
            pattern = NAMING_PATTERNS[art_type]
            if not pattern.match(file_path.name):
                self.add_issue(
                    "ERROR", file_path, "NAMING_CONVENTION",
                    f"Filename '{file_path.name}' violates mandatory naming pattern with slug for type '{art_type}'.",
                    art_id
                )

        # 5. Trace validation
        trace = fm.get("trace")
        if isinstance(trace, dict):
            # 5a. Canonical upstream trace check for PRDs
            if art_type == "prd" and not is_template:
                for req_key in ("discovery",):
                    raw_val = trace.get(req_key)
                    val_str = raw_val[0] if isinstance(raw_val, list) and raw_val else (raw_val if isinstance(raw_val, str) else "")
                    if not val_str:
                        self.add_issue(
                            "ERROR", file_path, "INVALID_CANONICAL_TRACE",
                            f"PRD 'trace.{req_key}' cannot be empty; it must reference the canonical '{req_key.upper()}' artifact (unless excepted in exceptions.md).",
                            art_id
                        )
                    elif "inputs/" in val_str.replace("\\", "/"):
                        self.add_issue(
                            "ERROR", file_path, "INVALID_CANONICAL_TRACE",
                            f"PRD 'trace.{req_key}' ('{val_str}') points to raw 'inputs/' instead of the canonical '{req_key.upper()}' artifact (unless excepted in exceptions.md).",
                            val_str
                        )

            # 5b. Trace reference resolution and local URI check
            for rel_type, targets in trace.items():
                if isinstance(targets, str) and targets:
                    targets = [targets]
                elif not isinstance(targets, list):
                    continue

                for target in targets:
                    if not target or target.startswith("[") or "slug" in target:
                        continue  # template placeholders

                    if self._is_absolute_local_uri(target):
                        self.add_issue(
                            "ERROR", file_path, "ABSOLUTE_LOCAL_LINK",
                            f"Trace reference '{target}' ({rel_type}) uses an absolute local machine URI/path. Use relative repository paths only.",
                            target
                        )
                        continue

                    resolved = False
                    target_path = self.root_dir / target
                    if target_path.exists():
                        resolved = True
                    else:
                        for other in self.artifacts:
                            if other["frontmatter"].get("id") == target or other["path"].name == Path(target).name:
                                resolved = True
                                break

                    if not resolved:
                        self.add_issue(
                            "ERROR", file_path, "UNRESOLVED_TRACE",
                            f"Trace reference '{target}' ({rel_type}) could not be resolved to an existing artifact.",
                            target
                        )

        # 6. Body Markdown links validation (prohibit file:/// and broken relative links)
        clean_body = re.sub(r"```.*?```", "", body, flags=re.DOTALL)
        for m in re.finditer(r"\[([^\]]*)\]\(([^)]+)\)", clean_body):
            target = m.group(2).strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            if target.startswith("[") or "<" in target or "slug" in target:
                continue  # template placeholder

            if self._is_absolute_local_uri(target):
                self.add_issue(
                    "ERROR", file_path, "ABSOLUTE_LOCAL_LINK",
                    f"Markdown link '{target}' uses an absolute local machine URI/path. Use relative repository paths only.",
                    art_id
                )
                continue

            if not is_template:
                target_clean = target.split("#")[0].strip()
                if not target_clean:
                    continue
                rel_from_file = (file_path.parent / target_clean).resolve()
                rel_from_root = (self.root_dir / target_clean).resolve()
                if not rel_from_file.exists() and not rel_from_root.exists():
                    self.add_issue(
                        "ERROR", file_path, "BROKEN_MARKDOWN_LINK",
                        f"Markdown link target '{target}' does not resolve to an existing file in the repository.",
                        target_clean
                    )

        # 6b. Inline code references to upstream/peer docs/ artifacts (catches slug mismatches like `docs/ux/UJ-001-wrong-slug.md`)
        if not is_template:
            checked_Subdirs = "product|ux|architecture|security|features|feedback|operations" if art_type in ("user-story", "feedback", "runbook", "workaround", "troubleshooting", "operational-config") else "product|ux|architecture|security|feedback|operations"
            inline_pattern = rf"`(docs/(?:{checked_Subdirs})/[A-Za-z0-9_./-]+\.[a-zA-Z0-9]+)`"
            for m in re.finditer(inline_pattern, clean_body):
                ref_path = m.group(1).strip()
                if any(tok in ref_path for tok in ("<", ">", "slug", "XXX", "00X")):
                    continue
                if not (self.root_dir / ref_path).resolve().exists():
                    self.add_issue(
                        "ERROR", file_path, "BROKEN_MARKDOWN_LINK",
                        f"Inline artifact reference '{ref_path}' does not resolve to an existing file in the repository (check for slug mismatch).",
                        ref_path
                    )

    def validate_id_uniqueness(self):
        """Ensures all artifact IDs are globally unique."""
        seen_ids = {}
        for item in self.artifacts:
            art_id = item["frontmatter"].get("id")
            if not art_id or art_id.startswith("[") or "XXX" in art_id:
                continue

            if "templates" in item["path"].parts:
                continue

            if art_id in seen_ids:
                prev_file = seen_ids[art_id]
                self.add_issue(
                    "ERROR", item["path"], "DUPLICATE_ID",
                    f"Artifact ID '{art_id}' is already used by {prev_file}.",
                    art_id
                )
            else:
                seen_ids[art_id] = item["path"]

    def validate_backlog_consistency(self):
        """
        Validates consistency between docs/product/BACKLOG.md and artifacts in docs/features/ and docs/specs/.
        Ensures that:
        1. If a Feature is marked as 'Done' in BACKLOG.md, all its User Stories must have status 'Done'.
        2. If all User Stories of a Feature are 'Done', but the Feature in BACKLOG.md is not 'Done', emit a warning (Atomic DoD Closure pending).
        3. (WIP=1 enforcement) If User Stories for a lower priority Feature are 'Ready', while higher priority Features are still pending (not 'Done'), emit an error.
        """
        backlog_file = self.root_dir / "docs" / "product" / "BACKLOG.md"
        if not backlog_file.is_file():
            backlog_file = self.root_dir / "BACKLOG.md"
        if not backlog_file.is_file():
            return

        try:
            content = backlog_file.read_text(encoding="utf-8", errors="replace")
        except Exception:
            return

        # Parse markdown tables
        lines = content.splitlines()
        header_cols = None
        id_idx = None
        status_idx = None
        features_in_backlog = []  # list of dict: {"id": feat_id, "status": status_clean, "line": line_idx}

        for line_idx, line in enumerate(lines, 1):
            stripped = line.strip()
            if not stripped.startswith("|") or not stripped.endswith("|"):
                continue

            raw_cols = [c.strip() for c in stripped.split("|")[1:-1]]
            if not raw_cols:
                continue

            # Check if this is a header row containing ID/Feature and Status (use word boundary so 'prioridade' does not match 'id')
            col_lowers = [c.lower() for c in raw_cols]
            if any(re.search(r"\b(id|feature)\b", c) for c in col_lowers) and any("status" in c for c in col_lowers):
                header_cols = raw_cols
                id_idx = next((i for i, c in enumerate(col_lowers) if re.search(r"\b(id|feature)\b", c)), None)
                status_idx = next((i for i, c in enumerate(col_lowers) if "status" in c), None)
                continue

            # Skip delimiter rows (e.g. |:---:|:---:|...)
            if all(re.match(r"^:?-+:?$", c) for c in raw_cols):
                continue

            if id_idx is not None and status_idx is not None:
                if len(raw_cols) > max(id_idx, status_idx):
                    feat_match = re.search(r"\b(FEAT-\d{3})\b", raw_cols[id_idx])
                    if feat_match:
                        feat_id = feat_match.group(1)
                        # Clean markdown bold/italics
                        status_clean = re.sub(r"[*_`]", "", raw_cols[status_idx]).strip()
                        features_in_backlog.append({
                            "id": feat_id,
                            "status": status_clean,
                            "line": line_idx
                        })

        if not features_in_backlog:
            return

        # Map user stories to their features
        stories_by_feature = {}
        for item in self.artifacts:
            if item.get("frontmatter", {}).get("type") == "user-story":
                fm = item["frontmatter"]
                us_id = fm.get("id", "UNKNOWN")
                us_status = fm.get("status", "")
                trace = fm.get("trace", {})
                feat_ref = str(trace.get("feature", ""))
                feat_match = re.search(r"\b(FEAT-\d{3})\b", feat_ref)
                if feat_match:
                    f_id = feat_match.group(1)
                    stories_by_feature.setdefault(f_id, []).append({
                        "id": us_id,
                        "status": us_status,
                        "path": item["path"]
                    })

        # 1 & 2: Check status consistency for each feature in backlog
        done_keywords = {"done", "concluído", "concluido", "entregue"}
        for feat in features_in_backlog:
            f_id = feat["id"]
            f_status = feat["status"]
            f_status_lower = f_status.lower()
            stories = stories_by_feature.get(f_id, [])

            is_feat_done = any(k in f_status_lower for k in done_keywords)

            if is_feat_done and stories:
                # If feature is Done, all stories must be Done
                for s in stories:
                    if s["status"] != "Done":
                        self.add_issue(
                            "ERROR", backlog_file, "BACKLOG_STATUS_MISMATCH",
                            f"Feature '{f_id}' is marked as '{f_status}' in BACKLOG.md, but associated User Story '{s['id']}' ({s['path'].name}) has status '{s['status']}' (expected 'Done').",
                            f_id
                        )
            elif not is_feat_done and stories:
                # If all stories are Done, feature in backlog should be closed (Atomic DoD Closure)
                if all(s["status"] == "Done" for s in stories):
                    self.add_issue(
                        "WARNING", backlog_file, "BACKLOG_FEATURE_NOT_CLOSED",
                        f"All User Stories for Feature '{f_id}' are marked as 'Done', but '{f_id}' has status '{f_status}' in BACKLOG.md. Complete the Atomic DoD Closure by updating its status to 'Done'.",
                        f_id
                    )

        # 3. WIP=1 Enforcement across features
        # If a feature later in the backlog has stories in 'Ready', earlier features must be Done
        earlier_pending_feature = None
        for feat in features_in_backlog:
            f_id = feat["id"]
            f_status = feat["status"]
            is_feat_done = any(k in f_status.lower() for k in done_keywords)
            stories = stories_by_feature.get(f_id, [])
            has_ready_stories = any(s["status"] == "Ready" for s in stories)

            if has_ready_stories and earlier_pending_feature:
                self.add_issue(
                    "ERROR", backlog_file, "WIP_LIMIT_VIOLATION",
                    f"Feature '{f_id}' has User Stories with status 'Ready', while higher-priority Feature '{earlier_pending_feature}' is still pending in BACKLOG.md (violates WIP=1 from DEC-028 and the Atomic DoD Closure).",
                    f_id
                )

            # If this feature is not done, it becomes a pending blocker for any subsequent feature
            if not is_feat_done and not earlier_pending_feature:
                earlier_pending_feature = f_id

    def validate_orphan_inputs(self):
        """
        Emits a WARNING (ORPHAN_INPUT_FILE) when files exist in docs/product/inputs/
        that are not referenced in the 'trace' block (e.g., 'trace.inputs' in DISCOVERY.md
        or FB-FEAT-XXX) of any scanned artifact (DEC-055).
        """
        inputs_dir = self.root_dir / "docs" / "product" / "inputs"
        if not inputs_dir.is_dir():
            return

        ignored_names = {"readme.md", "thumbs.db", "desktop.ini"}
        input_files = [
            p for p in sorted(inputs_dir.rglob("*"))
            if p.is_file() and not p.name.startswith(".") and p.name.lower() not in ignored_names
        ]
        if not input_files:
            return

        referenced_paths = set()
        referenced_names = set()
        for item in self.artifacts:
            if "templates" in item["path"].parts:
                continue
            trace = item.get("frontmatter", {}).get("trace")
            if not isinstance(trace, dict):
                continue
            for targets in trace.values():
                if isinstance(targets, str) and targets:
                    target_list = [targets]
                elif isinstance(targets, list):
                    target_list = [t for t in targets if isinstance(t, str) and t]
                else:
                    continue
                for raw_ref in target_list:
                    clean_ref = urllib.parse.unquote(raw_ref.strip())
                    if not clean_ref:
                        continue
                    referenced_names.add(Path(clean_ref).name)
                    referenced_paths.add((self.root_dir / clean_ref).resolve())
                    referenced_paths.add((item["path"].parent / clean_ref).resolve())

        for inp in input_files:
            inp_resolved = inp.resolve()
            if inp_resolved not in referenced_paths and inp.name not in referenced_names:
                rel_input = inp.relative_to(self.root_dir).as_posix()
                self.add_issue(
                    "WARNING",
                    inp,
                    "ORPHAN_INPUT_FILE",
                    f"Input file '{rel_input}' is not referenced in 'trace.inputs' of DISCOVERY.md or FB-FEAT-XXX (or any artifact trace).",
                    inp.name
                )

    def run(self) -> list[dict]:
        self.scan_artifacts()
        for item in self.artifacts:
            self.validate_artifact(item)
        self.validate_id_uniqueness()
        self.validate_backlog_consistency()
        self.validate_orphan_inputs()
        return self.issues


def main():
    parser = argparse.ArgumentParser(description="Deterministic Artifact Linter for Software Delivery Standards.")
    parser.add_argument("--root", "-r", default=".", help="Project root directory (default: current directory)")
    parser.add_argument("--standards", "-s", default=None, help="Directory containing .ai-standards")
    parser.add_argument("--format", "-f", choices=["text", "json"], default="text", help="Output format")
    args = parser.parse_args()

    root_path = Path(args.root).resolve()
    standards_path = Path(args.standards).resolve() if args.standards else None

    linter = ArtifactLinter(root_path, standards_path)
    issues = linter.run()

    errors = [i for i in issues if i["severity"] == "ERROR"]
    warnings = [i for i in issues if i["severity"] == "WARNING"]

    if args.format == "json":
        print(json.dumps({
            "root": str(root_path),
            "artifacts_scanned": len(linter.artifacts),
            "error_count": len(errors),
            "warning_count": len(warnings),
            "issues": issues
        }, indent=2, ensure_ascii=False))
    else:
        print(f"\n=== Artifact Linter: {root_path.name} ===")
        print(f"Artifacts scanned: {len(linter.artifacts)}")
        print(f"Errors: {len(errors)}, Warnings: {len(warnings)}\n")

        if issues:
            for issue in issues:
                color = "ERROR" if issue["severity"] == "ERROR" else "WARN"
                print(f"[{color}] {issue['file']} ({issue['rule']}): {issue['message']}")
            print()

        if errors:
            print(f"[FAILED] {len(errors)} error(s) found. Check standards compliance.\n")
        else:
            print("[PASSED] All artifacts conform to schemas and naming rules.\n")

    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
