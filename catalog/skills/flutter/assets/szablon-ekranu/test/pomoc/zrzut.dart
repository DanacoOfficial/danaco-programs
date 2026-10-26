// skill: flutter · danaco-id: danaco-id-0940 · program: flutter · plik: assets/szablon-ekranu/test/pomoc/zrzut.dart
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:APLIKACJA/motyw/motyw.dart';

class Wariant {
  const Wariant(
    this.nazwa, {
    this.jasnosc = Brightness.light,
    this.skalaTekstu = 1.0,
    this.rozmiar = const Size(390, 844),
  });

  final String nazwa;
  final Brightness jasnosc;
  final double skalaTekstu;
  final Size rozmiar;
}

const List<Wariant> wariantyTelefonu = [
  Wariant('jasny'),
  Wariant('ciemny', jasnosc: Brightness.dark),
  Wariant('tekst-200', skalaTekstu: 2.0),
  Wariant('waski-320', rozmiar: Size(320, 640)),
];

const Size tablet = Size(834, 1112);

Widget oprawa(Widget ekran, Wariant w) {
  return MaterialApp(
    debugShowCheckedModeBanner: false,
    theme: zbudujMotyw(w.jasnosc),
    home: MediaQuery.withClampedTextScaling(
      minScaleFactor: w.skalaTekstu,
      maxScaleFactor: w.skalaTekstu,
      child: ekran,
    ),
  );
}

Future<void> zrzutEkranu(
  WidgetTester t,
  Widget ekran,
  String nazwa, {
  Wariant wariant = const Wariant('jasny'),
}) async {
  const gestoscPikseli = 2.0;
  t.view.physicalSize = wariant.rozmiar * gestoscPikseli;
  t.view.devicePixelRatio = gestoscPikseli;
  addTearDown(t.view.reset);

  await t.pumpWidget(oprawa(ekran, wariant));
  await t.pump();
  expect(
    t.takeException(),
    isNull,
    reason: 'przepełnienie lub błąd rysowania: $nazwa/${wariant.nazwa}',
  );
  await expectLater(
    find.byType(MaterialApp),
    matchesGoldenFile('zlote/${nazwa}_${wariant.nazwa}.png'),
  );
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `flutter` · danaco-id-0940 · plik `assets/szablon-ekranu/test/pomoc/zrzut.dart`
