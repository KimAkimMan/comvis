/// UI proposal from the design spec; not a measured model accuracy.
final class ConfidenceThreshold {
  factory ConfidenceThreshold(int percent) {
    if (percent < minPercent || percent > maxPercent || percent % step != 0) {
      throw ArgumentError.value(
        percent,
        'percent',
        'Expected 10–90 in steps of 5',
      );
    }
    return ConfidenceThreshold._(percent);
  }

  const ConfidenceThreshold._(this.percent);

  static const minPercent = 10;
  static const maxPercent = 90;
  static const step = 5;
  static const initial = ConfidenceThreshold._(50);

  final int percent;
  double get value => percent / 100;
}
