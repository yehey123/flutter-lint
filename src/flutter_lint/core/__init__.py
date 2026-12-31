"""Shared finding model, suppressions, reporters, diff filter, and hook IO for flutter-lint."""

from flutter_lint.core.artifacts import (
    _ARTIFACT_RE,
    check_artifacts,
)
from flutter_lint.core.diff import (
    _HUNK_RE,
    _run_git_diff,
    changed_lines_from_git,
    filter_by_diff,
)
from flutter_lint.core.hook import (
    HookResult,
    _blocking_lines,
    _extract_hook_path,
    hook_result,
)
from flutter_lint.core.models import (
    Finding,
    Severity,
)
from flutter_lint.core.reporters import (
    format_github,
    format_text,
    rel_path,
)
from flutter_lint.core.suppression import (
    _SUPP_FULL,
    _SUPP_PREFIX,
    filter_suppressed,
    parse_suppressions,
)

__all__ = [
    "_SUPP_PREFIX",
    "_SUPP_FULL",
    "_HUNK_RE",
    "_ARTIFACT_RE",
    "Severity",
    "Finding",
    "parse_suppressions",
    "check_artifacts",
    "filter_suppressed",
    "_run_git_diff",
    "changed_lines_from_git",
    "filter_by_diff",
    "rel_path",
    "format_text",
    "format_github",
    "_blocking_lines",
    "_extract_hook_path",
    "HookResult",
    "hook_result",
]
