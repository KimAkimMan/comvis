import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:mobile/features/detection/domain/animal_class.dart';
import 'package:mobile/features/detection/domain/confidence_threshold.dart';

void main() {
  test('Bundled labels and preprocessing IDs match the app classes', () {
    final labels = File('assets/models/labels.txt').readAsLinesSync();
    expect(labels, AnimalClass.values.map((animal) => animal.label).toList());
    final mapping = jsonDecode(
      File('../outputs/preprocessing/class_mapping.json').readAsStringSync(),
    ) as Map<String, dynamic>;
    final ids = mapping['class_to_id'] as Map<String, dynamic>;
    for (final animal in AnimalClass.values) {
      expect(ids[animal.label], animal.id);
      expect(AnimalClass.fromId(animal.id), animal);
    }
    expect(() => AnimalClass.fromId(-1), throwsArgumentError);
    expect(() => AnimalClass.fromId(3), throwsArgumentError);
  });

  test('Confidence control enforces percentage range and model scale', () {
    expect(ConfidenceThreshold.initial.value, 0.5);
    expect(ConfidenceThreshold(10).value, 0.1);
    expect(ConfidenceThreshold(90).value, 0.9);
    expect(ConfidenceThreshold(55).value, 0.55);
    for (final invalid in [-1, 0, 9, 12, 91, 100]) {
      expect(() => ConfidenceThreshold(invalid), throwsArgumentError);
    }
  });
}
