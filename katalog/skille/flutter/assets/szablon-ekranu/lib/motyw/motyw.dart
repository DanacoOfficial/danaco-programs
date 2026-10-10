// skill: flutter · danaco-id: danaco-id-0940 · program: flutter · plik: assets/szablon-ekranu/lib/motyw/motyw.dart
import 'package:flutter/material.dart';

import 'tokeny.dart';

const String _kroj = 'Figtree';

TextStyle _styl(
  double rozmiar,
  double waga,
  double wysokosc, {
  double odstepLiter = 0,
}) {
  return TextStyle(
    fontFamily: _kroj,
    fontSize: rozmiar,
    fontWeight: FontWeight.values[((waga / 100).round() - 1).clamp(0, 8)],
    fontVariations: [FontVariation('wght', waga)],
    height: wysokosc,
    letterSpacing: odstepLiter,
  );
}

TextTheme _pismo() => TextTheme(
  displayLarge: _styl(56, 800, 1.0, odstepLiter: -1.5),
  headlineMedium: _styl(28, 700, 1.2, odstepLiter: -0.3),
  titleLarge: _styl(22, 700, 1.25),
  titleMedium: _styl(16, 650, 1.3),
  bodyLarge: _styl(16, 450, 1.45),
  bodyMedium: _styl(14, 450, 1.45),
  labelLarge: _styl(14, 650, 1.2, odstepLiter: 0.1),
  labelMedium: _styl(12, 600, 1.2, odstepLiter: 0.3),
);

ThemeData zbudujMotyw(Brightness jasnosc) {
  final ciemny = jasnosc == Brightness.dark;
  final schemat =
      ColorScheme.fromSeed(
        seedColor: KoloryMarki.atrament,
        brightness: jasnosc,
      ).copyWith(
        primary: ciemny ? const Color(0xFF7FD6BF) : KoloryMarki.atrament,
        onPrimary: ciemny ? const Color(0xFF00382D) : Colors.white,
        surface: ciemny ? KoloryMarki.nocZielen : KoloryMarki.papier,
        onSurface: ciemny ? const Color(0xFFE6EDEA) : const Color(0xFF16201D),
        onSurfaceVariant: ciemny
            ? const Color(0xFFA9B8B3)
            : const Color(0xFF55615D),
        outlineVariant: ciemny
            ? const Color(0xFF2A3A35)
            : const Color(0xFFD8D2C4),
      );

  return ThemeData(
    useMaterial3: true,
    colorScheme: schemat,
    scaffoldBackgroundColor: schemat.surface,
    textTheme: _pismo().apply(
      bodyColor: schemat.onSurface,
      displayColor: schemat.onSurface,
    ),
    extensions: [ciemny ? KoloryStanu.ciemny : KoloryStanu.jasny],
    dividerTheme: DividerThemeData(
      color: schemat.outlineVariant,
      thickness: 1,
      space: 1,
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        minimumSize: const Size(Rozmiar.celDotyku, Rozmiar.celDotyku),
        padding: const EdgeInsets.symmetric(
          horizontal: Odstep.l,
          vertical: Odstep.m - Odstep.xs,
        ),
        shape: const StadiumBorder(),
        textStyle: _styl(15, 700, 1.2, odstepLiter: 0.1),
      ),
    ),
    textButtonTheme: TextButtonThemeData(
      style: TextButton.styleFrom(
        minimumSize: const Size(Rozmiar.celDotyku, Rozmiar.celDotyku),
        textStyle: _styl(14, 650, 1.2),
      ),
    ),
    appBarTheme: AppBarTheme(
      backgroundColor: schemat.surface,
      surfaceTintColor: Colors.transparent,
      elevation: 0,
      scrolledUnderElevation: 0,
    ),
  );
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `flutter` · danaco-id-0940 · plik `assets/szablon-ekranu/lib/motyw/motyw.dart`
