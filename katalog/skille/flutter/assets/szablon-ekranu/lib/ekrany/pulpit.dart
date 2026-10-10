// skill: flutter · danaco-id: danaco-id-0940 · program: flutter · plik: assets/szablon-ekranu/lib/ekrany/pulpit.dart
import 'package:flutter/material.dart';

import '../komponenty/stany_ekranu.dart';
import '../komponenty/wiersz_rachunku.dart';
import '../motyw/tokeny.dart';

sealed class StanPulpitu {
  const StanPulpitu();
}

class PulpitLadowanie extends StanPulpitu {
  const PulpitLadowanie();
}

class PulpitPusty extends StanPulpitu {
  const PulpitPusty();
}

class PulpitBlad extends StanPulpitu {
  const PulpitBlad(this.komunikat);
  final String komunikat;
}

class PulpitDane extends StanPulpitu {
  const PulpitDane({required this.zostajeGrosze, required this.rachunki});
  final int zostajeGrosze;
  final List<Rachunek> rachunki;
}

class Pulpit extends StatelessWidget {
  const Pulpit({
    super.key,
    required this.stan,
    required this.onOplac,
    required this.onDodaj,
    required this.onPonow,
  });

  final StanPulpitu stan;
  final ValueChanged<Rachunek> onOplac;
  final VoidCallback onDodaj;
  final VoidCallback onPonow;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context);
    return Scaffold(
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(
              maxWidth: Rozmiar.szerokoscTresci,
            ),
            child: ListView(
              padding: const EdgeInsets.fromLTRB(
                Odstep.l,
                Odstep.l,
                Odstep.l,
                Odstep.xxl,
              ),
              children: [
                Semantics(
                  header: true,
                  child: Text(
                    'Październik',
                    style: t.textTheme.labelLarge?.copyWith(
                      color: t.colorScheme.onSurfaceVariant,
                    ),
                  ),
                ),
                const SizedBox(height: Odstep.s),
                ..._tresc(context, t),
              ],
            ),
          ),
        ),
      ),
    );
  }

  List<Widget> _tresc(BuildContext context, ThemeData t) {
    return switch (stan) {
      PulpitLadowanie() => [
        Text('Do końca miesiąca zostaje', style: t.textTheme.titleLarge),
        const SizedBox(height: Odstep.l),
        const StanLadowania(),
      ],
      PulpitPusty() => [
        StanPusty(
          tytul: 'Żadnego rachunku w tym miesiącu',
          opis: 'Dodaj pierwszy rachunek, a pokażemy, ile zostaje Ci do końca miesiąca.',
          akcja: 'Dodaj rachunek',
          onAkcja: onDodaj,
        ),
      ],
      PulpitBlad(:final komunikat) => [
        StanBledu(komunikat: komunikat, onPonow: onPonow),
      ],
      PulpitDane(:final zostajeGrosze, :final rachunki) => [
        Text('Do końca miesiąca zostaje', style: t.textTheme.titleLarge),
        const SizedBox(height: Odstep.xs),
        Semantics(
          label: formatujKwote(zostajeGrosze),
          excludeSemantics: true,
          child: FittedBox(
            fit: BoxFit.scaleDown,
            alignment: Alignment.centerLeft,
            child: Text(
              formatujKwote(zostajeGrosze),
              style: t.textTheme.displayLarge?.copyWith(
                color: t.colorScheme.primary,
                fontFeatures: const [FontFeature.tabularFigures()],
              ),
            ),
          ),
        ),
        const SizedBox(height: Odstep.l),
        FilledButton(onPressed: onDodaj, child: const Text('Dodaj rachunek')),
        const SizedBox(height: Odstep.xl),
        Semantics(
          header: true,
          child: Text('Najbliższe terminy', style: t.textTheme.titleLarge),
        ),
        const SizedBox(height: Odstep.s),
        for (var i = 0; i < rachunki.length; i++) ...[
          if (i > 0) const Divider(),
          WierszRachunku(
            rachunek: rachunki[i],
            onOplac: () => onOplac(rachunki[i]),
          ),
        ],
      ],
    };
  }
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `flutter` · danaco-id-0940 · plik `assets/szablon-ekranu/lib/ekrany/pulpit.dart`
