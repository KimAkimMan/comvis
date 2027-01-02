#!/usr/bin/env sh
set -eu

cd "$(dirname "$0")/.."
flutter pub get
dart format --output=none --set-exit-if-changed lib test
flutter analyze --no-pub
flutter test --no-pub
