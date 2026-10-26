// skill: flutter · danaco-id: danaco-id-0940 · program: flutter · plik: assets/szablon-ekranu/test/dostepnosc_test.dart
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:APLIKACJA/ekrany/pulpit.dart';
import 'package:APLIKACJA/komponenty/wiersz_rachunku.dart';

import 'pomoc/zrzut.dart';

const _stan = PulpitDane(
  zostajeGrosze: 234050,
  rachunki: [
    Rachunek(nazwa: 'Prąd', kwotaGrosze: 18740, dniDoTerminu: 1),
    Rachunek(nazwa: 'Czynsz', kwotaGrosze: 142000, dniDoTerminu: 5),
  ],
);

void main() {
  for (final jasnosc in Brightness.values) {
    testWidgets('pulpit spełnia wytyczne dostępności (${jasnosc.name})', (
      t,
    ) async {
      final uchwyt = t.ensureSemantics();
      t.view.physicalSize = const Size(780, 1688);
      t.view.devicePixelRatio = 2;
      addTearDown(t.view.reset);

      await t.pumpWidget(
        oprawa(
          Pulpit(stan: _stan, onOplac: (_) {}, onDodaj: () {}, onPonow: () {}),
          Wariant('a11y', jasnosc: jasnosc),
        ),
      );

      await expectLater(t, meetsGuideline(androidTapTargetGuideline));
      await expectLater(t, meetsGuideline(iOSTapTargetGuideline));
      await expectLater(t, meetsGuideline(labeledTapTargetGuideline));
      await expectLater(t, meetsGuideline(textContrastGuideline));
      uchwyt.dispose();
    });
  }

  testWidgets('przycisk Opłać wywołuje akcję dla właściwego rachunku', (
    t,
  ) async {
    final oplacone = <String>[];
    await t.pumpWidget(
      oprawa(
        Pulpit(
          stan: _stan,
          onOplac: (r) => oplacone.add(r.nazwa),
          onDodaj: () {},
          onPonow: () {},
        ),
        const Wariant('jasny'),
      ),
    );
    await t.tap(find.bySemanticsLabel('Opłać Czynsz'));
    expect(oplacone, ['Czynsz']);
  });
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `flutter` · danaco-id-0940 · plik `assets/szablon-ekranu/test/dostepnosc_test.dart`
