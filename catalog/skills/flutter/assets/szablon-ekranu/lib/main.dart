// skill: flutter · danaco-id: danaco-id-0940 · program: flutter · plik: assets/szablon-ekranu/lib/main.dart
import 'package:flutter/material.dart';

import 'ekrany/pulpit.dart';
import 'komponenty/wiersz_rachunku.dart';
import 'motyw/motyw.dart';

void main() => runApp(const RachunkiApp());

const List<Rachunek> _przykladoweRachunki = [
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

class RachunkiApp extends StatelessWidget {
  const RachunkiApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Rachunki',
      debugShowCheckedModeBanner: false,
      theme: zbudujMotyw(Brightness.light),
      darkTheme: zbudujMotyw(Brightness.dark),
      home: Pulpit(
        stan: const PulpitDane(
          zostajeGrosze: 234050,
          rachunki: _przykladoweRachunki,
        ),
        onOplac: (_) {},
        onDodaj: () {},
        onPonow: () {},
      ),
    );
  }
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `flutter` · danaco-id-0940 · plik `assets/szablon-ekranu/lib/main.dart`
