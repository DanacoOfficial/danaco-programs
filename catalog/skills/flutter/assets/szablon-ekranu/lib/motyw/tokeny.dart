// skill: flutter · danaco-id: danaco-id-0940 · program: flutter · plik: assets/szablon-ekranu/lib/motyw/tokeny.dart
import 'package:flutter/material.dart';

abstract final class Odstep {
  static const double xs = 4;
  static const double s = 8;
  static const double m = 16;
  static const double l = 24;
  static const double xl = 32;
  static const double xxl = 48;
}

abstract final class Promien {
  static const double s = 10;
  static const double m = 16;
  static const double l = 28;
}

abstract final class Rozmiar {
  static const double celDotyku = 48;
  static const double szerokoscTresci = 560;
}

abstract final class KoloryMarki {
  static const Color atrament = Color(0xFF0E5A4B);
  static const Color papier = Color(0xFFF6F3EC);
  static const Color nocZielen = Color(0xFF0C1714);
}

@immutable
class KoloryStanu extends ThemeExtension<KoloryStanu> {
  const KoloryStanu({
    required this.pilne,
    required this.pilneTlo,
    required this.oplacone,
  });

  final Color pilne;
  final Color pilneTlo;
  final Color oplacone;

  static const jasny = KoloryStanu(
    pilne: Color(0xFF8A3B00),
    pilneTlo: Color(0xFFFBE7CF),
    oplacone: Color(0xFF3F6B5F),
  );

  static const ciemny = KoloryStanu(
    pilne: Color(0xFFFFC38A),
    pilneTlo: Color(0xFF3A2614),
    oplacone: Color(0xFF8FC2B3),
  );

  @override
  KoloryStanu copyWith({Color? pilne, Color? pilneTlo, Color? oplacone}) =>
      KoloryStanu(
        pilne: pilne ?? this.pilne,
        pilneTlo: pilneTlo ?? this.pilneTlo,
        oplacone: oplacone ?? this.oplacone,
      );

  @override
  KoloryStanu lerp(ThemeExtension<KoloryStanu>? other, double t) {
    if (other is! KoloryStanu) return this;
    return KoloryStanu(
      pilne: Color.lerp(pilne, other.pilne, t)!,
      pilneTlo: Color.lerp(pilneTlo, other.pilneTlo, t)!,
      oplacone: Color.lerp(oplacone, other.oplacone, t)!,
    );
  }
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `flutter` · danaco-id-0940 · plik `assets/szablon-ekranu/lib/motyw/tokeny.dart`
