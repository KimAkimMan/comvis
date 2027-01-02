import 'package:go_router/go_router.dart';
import 'package:material_symbols_icons/symbols.dart';
import 'package:material_ui/material_ui.dart';
import 'package:mobile/core/config/app_config.dart';
import 'package:mobile/shared/widgets/scaffold_page.dart';

/// Bootstrap screen, replaced by the photo-first design in the UI milestone.
class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final textTheme = Theme.of(context).textTheme;
    return ScaffoldPage(
      title: AppConfig.name,
      children: [
        Text('Deteksi kucing besar', style: textTheme.displaySmall),
        const SizedBox(height: 12),
        Text(AppConfig.description, style: textTheme.bodyLarge),
        const SizedBox(height: 24),
        Text(
          'Aplikasi sedang disiapkan. Deteksi foto belum tersedia.',
          style: textTheme.bodyLarge,
        ),
        const SizedBox(height: 24),
        OutlinedButton.icon(
          onPressed: () => context.push('/about'),
          icon: const Icon(Symbols.info_rounded),
          label: const Text('Tentang Totol'),
        ),
      ],
    );
  }
}
