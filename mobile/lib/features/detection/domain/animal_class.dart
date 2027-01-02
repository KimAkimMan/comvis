/// IDs must match outputs/preprocessing/class_mapping.json and model labels.
enum AnimalClass {
  leopard(0, 'leopard', 'Leopard'),
  jaguar(1, 'jaguar', 'Jaguar'),
  cheetah(2, 'cheetah', 'Cheetah');

  const AnimalClass(this.id, this.label, this.displayName);

  final int id;
  final String label;
  final String displayName;

  static AnimalClass fromId(int id) => switch (id) {
    0 => leopard,
    1 => jaguar,
    2 => cheetah,
    _ => throw ArgumentError.value(id, 'id', 'Unknown animal class'),
  };
}
