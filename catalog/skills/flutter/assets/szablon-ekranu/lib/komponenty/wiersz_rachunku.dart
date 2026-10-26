// skill: flutter · danaco-id: danaco-id-0940 · program: flutter · plik: assets/szablon-ekranu/lib/komponenty/wiersz_rachunku.dart
import 'package:flutter/material.dart';

import '../motyw/tokeny.dart';

class Rachunek {
  const Rachunek({
    required this.nazwa,
    required this.kwotaGrosze,
    required this.dniDoTerminu,
    this.oplacony = false,
  });

  final String nazwa;
  final int kwotaGrosze;
  final int dniDoTerminu;
  final bool oplacony;
}

String formatujKwote(int grosze) {
  final zl = grosze ~/ 100;
  final gr = (grosze % 100).toString().padLeft(2, '0');
  final tekst = zl.toString();
  final bufor = StringBuffer();
  for (var i = 0; i < tekst.length; i++) {
    if (i > 0 && (tekst.length - i) % 3 == 0) bufor.write(' ');
    bufor.write(tekst[i]);
  }
  return '$bufor,$gr zł';
}

String opisTerminu(Rachunek r) {
  if (r.oplacony) return 'opłacony';
  if (r.dniDoTerminu == 0) return 'termin dzisiaj';
  if (r.dniDoTerminu == 1) return 'termin jutro';
  return 'termin za ${r.dniDoTerminu} dni';
}

class WierszRachunku extends StatelessWidget {
  const WierszRachunku({
    super.key,
    required this.rachunek,
    required this.onOplac,
  });

  final Rachunek rachunek;
  final VoidCallback onOplac;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context);
    final stan = t.extension<KoloryStanu>()!;
    final pilne = !rachunek.oplacony && rachunek.dniDoTerminu <= 2;
    final kolorTerminu = rachunek.oplacony
        ? stan.oplacone
        : pilne
        ? stan.pilne
        : t.colorScheme.onSurfaceVariant;

    final duzyTekst = MediaQuery.textScalerOf(context).scale(1) > 1.3;
    final waskiEkran = MediaQuery.sizeOf(context).width < 360;

    final opis = Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(rachunek.nazwa, style: t.textTheme.titleMedium),
        const SizedBox(height: Odstep.xs),
        Container(
          padding: pilne
              ? const EdgeInsets.symmetric(
                  horizontal: Odstep.s,
                  vertical: Odstep.xs,
                )
              : EdgeInsets.zero,
          decoration: pilne
              ? BoxDecoration(
                  color: stan.pilneTlo,
                  borderRadius: BorderRadius.circular(Promien.s),
                )
              : null,
          child: Text(
            opisTerminu(rachunek),
            style: t.textTheme.labelMedium?.copyWith(color: kolorTerminu),
          ),
        ),
      ],
    );

    final kwota = Text(
      formatujKwote(rachunek.kwotaGrosze),
      style: t.textTheme.titleMedium?.copyWith(
        fontFeatures: const [FontFeature.tabularFigures()],
      ),
    );

    final przycisk = rachunek.oplacony
        ? null
        : TextButton(
            onPressed: onOplac,
            child: Semantics(
              label: 'Opłać ${rachunek.nazwa}',
              excludeSemantics: true,
              child: const Text('Opłać'),
            ),
          );

    return Semantics(
      container: true,
      label:
          '${rachunek.nazwa}, ${formatujKwote(rachunek.kwotaGrosze)}, ${opisTerminu(rachunek)}',
      child: ConstrainedBox(
        constraints: const BoxConstraints(
          minHeight: Rozmiar.celDotyku + Odstep.l,
        ),
        child: Padding(
          padding: const EdgeInsets.symmetric(vertical: Odstep.s + Odstep.xs),
          child: (duzyTekst || waskiEkran)
              ? Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    opis,
                    const SizedBox(height: Odstep.s),
                    Wrap(
                      alignment: WrapAlignment.spaceBetween,
                      crossAxisAlignment: WrapCrossAlignment.center,
                      runSpacing: Odstep.xs,
                      children: [kwota, ?przycisk],
                    ),
                  ],
                )
              : Row(
                  children: [
                    Expanded(child: opis),
                    const SizedBox(width: Odstep.m),
                    kwota,
                    const SizedBox(width: Odstep.s),
                    SizedBox(width: 72, child: przycisk),
                  ],
                ),
        ),
      ),
    );
  }
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `flutter` · danaco-id-0940 · plik `assets/szablon-ekranu/lib/komponenty/wiersz_rachunku.dart`
