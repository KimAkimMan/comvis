import 'package:material_ui/material_ui.dart';
import 'package:mobile/app/theme/app_colors.dart';

abstract final class AppTypography {
  static const family = 'Manrope';

  static const brand = TextStyle(
    fontFamily: family,
    fontSize: 28,
    height: 36 / 28,
    fontWeight: FontWeight.w700,
    letterSpacing: 0,
  );

  static const textTheme = TextTheme(
    displaySmall: TextStyle(
      letterSpacing: 0,
      fontSize: 30,
      height: 38 / 30,
      fontWeight: FontWeight.w700,
    ),
    headlineSmall: TextStyle(
      letterSpacing: 0,
      fontSize: 24,
      height: 32 / 24,
      fontWeight: FontWeight.w700,
    ),
    titleLarge: TextStyle(
      letterSpacing: 0,
      fontSize: 18,
      height: 26 / 18,
      fontWeight: FontWeight.w600,
    ),
    bodyLarge: TextStyle(
      letterSpacing: 0,
      fontSize: 16,
      height: 24 / 16,
      fontWeight: FontWeight.w400,
    ),
    titleMedium: TextStyle(
      letterSpacing: 0,
      fontSize: 16,
      height: 24 / 16,
      fontWeight: FontWeight.w600,
    ),
    labelLarge: TextStyle(
      letterSpacing: 0,
      fontSize: 14,
      height: 20 / 14,
      fontWeight: FontWeight.w600,
    ),
    bodySmall: TextStyle(
      letterSpacing: 0,
      fontSize: 12,
      height: 18 / 12,
      fontWeight: FontWeight.w500,
    ),
  );

  static TextTheme get light => textTheme.apply(
    fontFamily: family,
    bodyColor: AppColors.ink,
    displayColor: AppColors.ink,
  );
}
