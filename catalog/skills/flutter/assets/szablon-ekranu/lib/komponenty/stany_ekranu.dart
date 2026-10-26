// skill: flutter · danaco-id: danaco-id-0940 · program: flutter · plik: assets/szablon-ekranu/lib/komponenty/stany_ekranu.dart
import 'package:flutter/material.dart';

import '../motyw/tokeny.dart';

class StanLadowania extends StatelessWidget {
  const StanLadowania({super.key, this.wiersze = 4});

  final int wiersze;

  @override
  Widget build(BuildContext context) {
    final kolor = Theme.of(context).colorScheme.outlineVariant;
    return Semantics(
      label: 'Wczytuję rachunki',
      liveRegion: true,
      child: ExcludeSemantics(
        child: Column(
          children: [
            for (var i = 0; i < wiersze; i++)
              Padding(
                padding: const EdgeInsets.symmetric(vertical: Odstep.m),
                child: Row(
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          _Blok(kolor: kolor, szerokosc: 160, wysokosc: 14),
                          const SizedBox(height: Odstep.s),
                          _Blok(kolor: kolor, szerokosc: 96, wysokosc: 12),
                        ],
                      ),
                    ),
                    _Blok(kolor: kolor, szerokosc: 64, wysokosc: 16),
                  ],
                ),
              ),
          ],
        ),
      ),
    );
  }
}

class _Blok extends StatelessWidget {
  const _Blok({
    required this.kolor,
    required this.szerokosc,
    required this.wysokosc,
  });

  final Color kolor;
  final double szerokosc;
  final double wysokosc;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: szerokosc,
      height: wysokosc,
      decoration: BoxDecoration(
        color: kolor,
        borderRadius: BorderRadius.circular(Promien.s / 2),
      ),
    );
  }
}

class StanPusty extends StatelessWidget {
  const StanPusty({
    super.key,
    required this.tytul,
    required this.opis,
    required this.akcja,
    required this.onAkcja,
  });

  final String tytul;
  final String opis;
  final String akcja;
  final VoidCallback onAkcja;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context);
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: Odstep.xxl),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Semantics(
            header: true,
            child: Text(tytul, style: t.textTheme.headlineMedium),
          ),
          const SizedBox(height: Odstep.s),
          Text(
            opis,
            style: t.textTheme.bodyLarge?.copyWith(
              color: t.colorScheme.onSurfaceVariant,
            ),
          ),
          const SizedBox(height: Odstep.l),
          FilledButton(onPressed: onAkcja, child: Text(akcja)),
        ],
      ),
    );
  }
}

class StanBledu extends StatelessWidget {
  const StanBledu({super.key, required this.komunikat, required this.onPonow});

  final String komunikat;
  final VoidCallback onPonow;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context);
    return Semantics(
      liveRegion: true,
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: Odstep.xxl),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Nie udało się wczytać rachunków',
              style: t.textTheme.headlineMedium,
            ),
            const SizedBox(height: Odstep.s),
            Text(
              komunikat,
              style: t.textTheme.bodyLarge?.copyWith(
                color: t.colorScheme.onSurfaceVariant,
              ),
            ),
            const SizedBox(height: Odstep.l),
            FilledButton(
              onPressed: onPonow,
              child: const Text('Spróbuj ponownie'),
            ),
          ],
        ),
      ),
    );
  }
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `flutter` · danaco-id-0940 · plik `assets/szablon-ekranu/lib/komponenty/stany_ekranu.dart`
