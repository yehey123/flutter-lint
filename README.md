# flutter-lint

Flutter & Dart quality gate aligned with `flutter.md` — combines `dart format`, `flutter analyze` (strict preset in `presets/analysis_options.yaml`), and custom static checks (`FLT001–007`: `pubspec.yaml` production pinning, `setState` in `initState`, network calls in `build`, undisposed controllers, `Widget _build*()` helpers, `print()`).
