import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:mobile/app/app.dart';

void main() {
  testWidgets('Boots in Indonesian and opens About without a model', (
    tester,
  ) async {
    await tester.pumpWidget(const ProviderScope(child: TotolApp()));
    await tester.pumpAndSettle();
    expect(find.text('Deteksi kucing besar'), findsOneWidget);
    expect(
      find.text('Aplikasi sedang disiapkan. Deteksi foto belum tersedia.'),
      findsOneWidget,
    );
    await tester.tap(find.text('Tentang Totol'));
    await tester.pumpAndSettle();
    expect(
      find.textContaining('Model deteksi belum disertakan'),
      findsOneWidget,
    );
    expect(find.byType(BackButton), findsOneWidget);
    await tester.tap(find.byType(BackButton));
    await tester.pumpAndSettle();
    expect(find.text('Deteksi kucing besar'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('Shell remains scrollable at 320px with 200% text', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(320, 720);
    tester.view.devicePixelRatio = 1;
    tester.platformDispatcher.textScaleFactorTestValue = 2;
    addTearDown(() {
      tester.view.resetPhysicalSize();
      tester.view.resetDevicePixelRatio();
      tester.platformDispatcher.clearTextScaleFactorTestValue();
    });
    await tester.pumpWidget(const ProviderScope(child: TotolApp()));
    await tester.pumpAndSettle();
    await tester.scrollUntilVisible(find.text('Tentang Totol'), 160);
    await tester.tap(find.text('Tentang Totol'));
    await tester.pumpAndSettle();
    expect(
      find.textContaining('Model deteksi belum disertakan'),
      findsOneWidget,
    );
    expect(tester.takeException(), isNull);
  });
}
