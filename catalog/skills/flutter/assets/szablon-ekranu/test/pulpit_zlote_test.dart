// skill: flutter · danaco-id: danaco-id-0940 · program: flutter · plik: assets/szablon-ekranu/test/pulpit_zlote_test.dart
import 'package:flutter_test/flutter_test.dart';

import 'package:APLIKACJA/ekrany/pulpit.dart';
import 'package:APLIKACJA/komponenty/wiersz_rachunku.dart';

import 'pomoc/zrzut.dart';

const _rachunki = [
  Rachunek(nazwa: 'Prąd', kwotaGrosze: 18740, dniDoTerminu: 1),
  Rachunek(nazwa: 'Czynsz', kwotaGrosze: 142000, dniDoTerminu: 5),
  Rachunek(nazwa: 'Internet', kwotaGrosze: 5900, dniDoTerminu: 9),
  Rachunek(
    nazwa: 'Telefon',
    kwotaGrosze: 4900,
    dniDoTerminu: 0,
    oplacony: true,
  ),
];

Pulpit _pulpit(StanPulpitu stan) =>
    Pulpit(stan: stan, onOplac: (_) {}, onDodaj: () {}, onPonow: () {});

void main() {
  final stany = <String, StanPulpitu>{
    'dane': const PulpitDane(zostajeGrosze: 234050, rachunki: _rachunki),
    'ladowanie': const PulpitLadowanie(),
    'pusty': const PulpitPusty(),
    'blad': const PulpitBlad(
      'Brak połączenia z siecią. Sprawdź internet i spróbuj jeszcze raz.',
    ),
  };

  for (final MapEntry(key: nazwa, value: stan) in stany.entries) {
    for (final w in wariantyTelefonu) {
      final tylkoMotywy = nazwa != 'dane';
      if (tylkoMotywy && !{'jasny', 'ciemny'}.contains(w.nazwa)) {
        continue;
      }
      testWidgets('pulpit $nazwa, ${w.nazwa}', (t) async {
        await zrzutEkranu(t, _pulpit(stan), 'pulpit_$nazwa', wariant: w);
      });
    }
  }

  testWidgets('pulpit na tablecie ma ograniczoną szerokość treści', (t) async {
    await zrzutEkranu(
      t,
      _pulpit(const PulpitDane(zostajeGrosze: 234050, rachunki: _rachunki)),
      'pulpit_dane',
      wariant: const Wariant('tablet', rozmiar: tablet),
    );
  });
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `flutter` · danaco-id-0940 · plik `assets/szablon-ekranu/test/pulpit_zlote_test.dart`
