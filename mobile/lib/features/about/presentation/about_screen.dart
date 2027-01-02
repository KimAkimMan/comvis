import 'package:material_ui/material_ui.dart';
import 'package:mobile/core/config/app_config.dart';
import 'package:mobile/shared/widgets/scaffold_page.dart';

class AboutScreen extends StatelessWidget {
  const AboutScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final textTheme = Theme.of(context).textTheme;
    return ScaffoldPage(
      title: 'Tentang Totol',
      children: [
        Text(AppConfig.name, style: textTheme.headlineSmall),
        const SizedBox(height: 12),
        Text(AppConfig.description, style: textTheme.bodyLarge),
        const SizedBox(height: 24),
        Text(
          'Pemrosesan foto direncanakan berjalan di perangkat. '
          'Model deteksi belum disertakan dalam versi persiapan ini.',
          style: textTheme.bodyLarge,
        ),
      ],
    );
  }
}
