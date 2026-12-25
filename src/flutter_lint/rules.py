"""Static policy checks enforcing flutter.md standards (FLT001–FLT007)."""

from __future__ import annotations

import re
from pathlib import Path

from flutter_lint.core import (
    Finding,
    Severity,
    check_artifacts,
    filter_suppressed,
    parse_suppressions,
)

_UNPINNED_DEP_RE = re.compile(r"^\s{2}([a-zA-Z0-9_]+)\s*:\s*['\"]?(\^|any|>=|>)")
_CONTROLLER_RE = re.compile(
    r"\b(TextEditingController|AnimationController|ScrollController|FocusNode|TabController)\s*\("
)
_HTTP_IN_BUILD_RE = re.compile(r"\b(?:http\.(?:get|post|put|delete)|Dio\s*\()")
_PRIVATE_BUILD_HELPER_RE = re.compile(r"\bWidget\s+_build[A-Za-z0-9_]*\s*\(")
_PRINT_RE = re.compile(r"(?<![A-Za-z0-9_])print\s*\(")
_BARE_IGNORE_RE = re.compile(r"//\s*ignore(?:_for_file)?:\s*[^/\n]+$")


def is_flutter_file(path: Path) -> bool:
    """Return True for Dart source files and pubspec.yaml."""
    return path.suffix.lower() == ".dart" or path.name == "pubspec.yaml"


def _check_pubspec(path: Path, source: str) -> list[Finding]:
    """FLT001: production dependencies must be pinned without `^` (dev_dependencies may use `^`)."""
    findings: list[Finding] = []
    section = ""
    for idx, line in enumerate(source.splitlines(), start=1):
        if line and not line.startswith((" ", "#", "\t")):
            section = line.split(":", 1)[0].strip()
            continue
        if section != "dependencies":
            continue
        m = _UNPINNED_DEP_RE.match(line)
        if m:
            pkg = m.group(1)
            findings.append(
                Finding(
                    rule="FLT001",
                    severity=Severity.ERROR,
                    path=path,
                    line=idx,
                    col=1,
                    message=(
                        f"Production dependency `{pkg}` uses `{m.group(2)}`; "
                        "pin exact patch version"
                    ),
                )
            )
    return findings


def _check_dart(path: Path, source: str) -> list[Finding]:
    findings: list[Finding] = []
    posix = path.as_posix().lower()
    is_test = "/test/" in posix or path.name.endswith("_test.dart")
    lines = source.splitlines()

    if not is_test and _CONTROLLER_RE.search(source) and ".dispose()" not in source:
        first_line = next(
            (i for i, ln in enumerate(lines, start=1) if _CONTROLLER_RE.search(ln)),
            1,
        )
        findings.append(
            Finding(
                rule="FLT004",
                severity=Severity.ERROR,
                path=path,
                line=first_line,
                col=1,
                message="Controller/FocusNode allocated without matching `.dispose()` in this file",
            )
        )

    in_init_state = False
    in_build = False
    brace_depth = 0
    for idx, line in enumerate(lines, start=1):
        if "void initState(" in line:
            in_init_state = True
            brace_depth = 0
        elif "Widget build(" in line:
            in_build = True
            brace_depth = 0

        if in_init_state or in_build:
            brace_depth += line.count("{") - line.count("}")
            if in_init_state and "setState(" in line and "addPostFrameCallback" not in line:
                findings.append(
                    Finding(
                        rule="FLT002",
                        severity=Severity.ERROR,
                        path=path,
                        line=idx,
                        col=1,
                        message=(
                            "Never call `setState()` in `initState()`; use `addPostFrameCallback`"
                        ),
                    )
                )
            if in_build and _HTTP_IN_BUILD_RE.search(line):
                findings.append(
                    Finding(
                        rule="FLT003",
                        severity=Severity.ERROR,
                        path=path,
                        line=idx,
                        col=1,
                        message="Avoid network calls inside `build()`; move to controller/provider",
                    )
                )
            if brace_depth <= 0 and "}" in line:
                in_init_state = False
                in_build = False

        if not is_test and _PRIVATE_BUILD_HELPER_RE.search(line):
            findings.append(
                Finding(
                    rule="FLT005",
                    severity=Severity.WARNING,
                    path=path,
                    line=idx,
                    col=1,
                    message=(
                        "Prefer extracting a `StatelessWidget` class over `Widget _build*()` helper"
                    ),
                )
            )
        if not is_test and _PRINT_RE.search(line):
            findings.append(
                Finding(
                    rule="FLT006",
                    severity=Severity.WARNING,
                    path=path,
                    line=idx,
                    col=1,
                    message="Avoid `print()` in production Dart code; use a logger",
                )
            )
        if _BARE_IGNORE_RE.search(line) and "--" not in line:
            findings.append(
                Finding(
                    rule="FLT007",
                    severity=Severity.WARNING,
                    path=path,
                    line=idx,
                    col=1,
                    message="`// ignore:` directive should include `-- reason`",
                )
            )
    return findings


def check_file(path: Path) -> list[Finding]:
    """Run all flutter-lint checks on *path*."""
    try:
        source = path.read_text(encoding="utf-8")
    except OSError:
        return []
    supps, malformed = parse_suppressions(source)
    findings = [
        Finding(rule="SUPP001", severity=Severity.ERROR, path=path, line=ln, col=1, message=m)
        for ln, m in malformed
    ]
    findings.extend(check_artifacts(path, source, "HYG001"))
    if path.name == "pubspec.yaml":
        findings.extend(_check_pubspec(path, source))
    elif path.suffix.lower() == ".dart":
        findings.extend(_check_dart(path, source))
    return filter_suppressed(findings, supps)
