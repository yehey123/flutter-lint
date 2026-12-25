"""Tests for flutter-lint rules."""

from __future__ import annotations

from pathlib import Path

from flutter_lint.rules import check_file


def test_pubspec_pinning_and_dart_rules(tmp_path: Path) -> None:
    pub = tmp_path / "pubspec.yaml"
    pub.write_text(
        "name: app\ndependencies:\n  dio: ^5.4.0\n  intl: 0.19.0\n"
        "dev_dependencies:\n  flutter_lints: ^5.0.0\n",
        encoding="utf-8",
    )
    assert [f.rule for f in check_file(pub)] == ["FLT001"]

    dart = tmp_path / "lib/home.dart"
    dart.parent.mkdir(parents=True, exist_ok=True)
    dart.write_text(
        "class HomeState {\n"
        "  final ctrl = TextEditingController();\n"
        "  void initState() {\n"
        "    setState(() {});\n"
        "  }\n"
        "  Widget build(ctx) {\n"
        "    http.get(uri);\n"
        "    print('debug');\n"
        "    return const SizedBox();\n"
        "  }\n"
        "  Widget _buildHeader() => const SizedBox();\n"
        "}\n",
        encoding="utf-8",
    )
    rules = [f.rule for f in check_file(dart)]
    assert {"FLT002", "FLT003", "FLT004", "FLT005", "FLT006"} <= set(rules)
