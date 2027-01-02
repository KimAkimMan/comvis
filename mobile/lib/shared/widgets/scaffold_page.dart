import 'package:material_ui/material_ui.dart';

/// Temporary, scrollable shell while the feature screens are being built.
class ScaffoldPage extends StatelessWidget {
  const ScaffoldPage({required this.title, required this.children, super.key});

  final String title;
  final List<Widget> children;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(title)),
      body: SafeArea(
        child: ListView(padding: const EdgeInsets.all(20), children: children),
      ),
    );
  }
}
