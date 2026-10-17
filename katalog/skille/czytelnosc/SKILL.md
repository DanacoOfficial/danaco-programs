---
name: czytelnosc
description: "Mierzy czytelność tekstu polskiego (FOG-PL, indeks Pisarka, przybliżona klasa trudności w skali Jasnopisu, odsetek słów 4+ sylabowych, słów rzadkich i nominalizacji, długość zdań i akapitów, śródtytuły i listy) i angielskiego (Flesch, Flesch-Kincaid, Gunning Fog, SMOG, Coleman-Liau, Dale-Chall), porównuje z progiem odbiorcy i wskazuje zdania oraz słowa do poprawy. Używaj zawsze, gdy pada: czy tekst jest zrozumiały, tekst jest za trudny, uprość tekst, które zdania poprawić, porównaj czytelność wersji, czytelność strony po angielsku, FOG albo Jasnopis."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0388
  program: czytelnosc
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0 (warsztat-copy 2026-10-01)"
---

# czytelnosc — czy odbiorca zrozumie tekst

Program liczy miary czytelności i mówi, **co** poprawić: najdłuższe słowa, zdania ponad 20 słów,
nominalizacje, słowa rzadkie. Język wykrywa sam (porównanie częstości słów PL/EN); `--pl` i `--en`
go wymuszają. Działa lokalnie, poniżej sekundy.

## Kiedy czytelnosc, a kiedy inny program

- **czytelnosc** — trudność tekstu dla odbiorcy, wskazanie zdań i słów do uproszczenia, EN i PL.
- **copy-styl** — styl: urzędowość, frazesy, powtórzenia; tekst może być czytelny i nadal urzędowy.
- **copy-analiza** — szybki przegląd całości (FOG-PL, CTA, SEO) w jednym raporcie.
- **fog-pl** — sama miara FOG-PL ze spaCy, bez rad.
- **synonimy** — krótsze, częstsze zamienniki słów wskazanych jako trudne lub rzadkie.

## Miary i progi

| Miara | Jak liczona | Odczyt |
|---|---|---|
| FOG-PL | 0,4 × (średnia długość zdania + % słów 4+ sylabowych) | ≤ 9 łatwy (B2C), 9–12 średni (B2B), 12–15 trudny, > 15 bardzo trudny |
| Pisarek (nowy) | √(ŚDZ² + %T²) / 2 | do porównań wersji |
| klasa Jasnopisu | przybliżenie z FOG-PL, 1–7 | B2C ≤ 2–3; **nie** jest wynikiem jasnopis.pl |
| słowa rzadkie | Zipf < 3 dla formy **i** lematu | ≤ 5–8% |
| nominalizacje | -anie, -enie, -cie, -ość, -cja, -stwo | ≤ 6% |
| EN: Flesch Reading Ease | textstat | ≥ 60 zwykły angielski; FK grade 6–8 dla konsumenta |

`--cel` ustawia próg: `szeroki` i `b2c` — FOG-PL 9 (Flesch 60), `b2b` — 12 (50), `ekspercki` — 15 (30).

## Zasady pracy

1. **Kod wyjścia nie mówi o progu.** „Cel: NIE SPEŁNIA” kończy się kodem 0; kod 1 jest tylko
   przy tekście bez zdań. W kontroli jakości czytaj `cel.spelnia` z `--json`.
2. **Patrz na obie składowe FOG-PL.** Tekst może mieć krótkie zdania (13 słów) i być bardzo trudny
   przez długie słowa (34% słów 4+ sylabowych) — wtedy skracanie zdań nic nie da.
3. **Nagłówki i punkty list liczą się jako zdania** i zaniżają średnią długość zdania. Mierz
   akapity treści osobno, a nagłówki oceniaj w `copy-naglowki`.
4. **Porównuj wersje tego samego tekstu**, nie teksty o różnych tematach — miary odzwierciedlają
   słownictwo dziedziny.

## Przepisy

Tekst B2B przed redakcją — trudny przez długie słowa, nie przez długość zdań:

```bash przepis
cat > przed.txt <<'EOF'
Nasza firma jest dynamicznie rozwijającym się liderem rynku usług księgowych, oferującym kompleksowe rozwiązania w zakresie prowadzenia pełnej księgowości oraz optymalizacji podatkowej dla przedsiębiorstw. W związku z powyższym uprzejmie informujemy, że dokonanie zgłoszenia jest możliwe za pośrednictwem formularza kontaktowego.

Dedykowany opiekun zapewnia profesjonalną obsługę na najwyższym poziomie. Gwarantujemy 100% satysfakcji i najniższe ceny na rynku!
EOF
czytelnosc przed.txt --cel szeroki
echo "kod $?"
# oczekiwane: średnio 13.2 słów/zdanie, słowa 4+ sylabowe: 34.0%
# oczekiwane: FOG-PL: 18.9
# oczekiwane: Cel „szeroki”: NIE SPEŁNIA
# oczekiwane: kod 0
```

Wersja po redakcji spełnia próg szerokiego odbiorcy:

```bash przepis
printf 'Prowadzimy księgowość 140 firmom z Krakowa. Rozliczamy VAT, ZUS i płace – Ty zajmujesz się klientami.\n\nMasz jednego opiekuna, który odbiera telefon. Odpowiadamy w ciągu 4 godzin roboczych.\n\nUmów bezpłatną rozmowę – sprawdzimy, ile możesz zaoszczędzić na podatkach.\n' > po.txt
czytelnosc po.txt --cel szeroki
# oczekiwane: FOG-PL: 8.6
# oczekiwane: Cel „szeroki”: SPEŁNIA
```

Które zdania poprawić najpierw — każde z FOG i listą trudnych słów:

```bash przepis
printf 'Oferujemy kompleksowe rozwiązania w zakresie optymalizacji podatkowej przedsiębiorstw. Zadzwoń do nas.\n' > t.txt
czytelnosc t.txt --zdania | grep '^  \['
# oczekiwane: [ 28.2] (8 sł.)
# oczekiwane: trudne: Oferujemy, kompleksowe, rozwiązania, optymalizacji, podatkowej
```

Kontrola jakości: kod 1, gdy tekst nie spełnia celu (program sam tego nie robi):

```bash przepis
printf 'W związku z koniecznością przeprowadzenia optymalizacji infrastrukturalnej uprzejmie informujemy o czasowym zawieszeniu funkcjonowania.\n' > t.txt
czytelnosc t.txt --cel b2c --json > wynik.json
if python3 -c "import json, sys; w = json.load(open('wynik.json')); print('FOG-PL', w['fog_pl']); sys.exit(0 if w['cel']['spelnia'] else 1)"; then echo "kontrola: przechodzi"; else echo "kontrola: odrzucony"; fi
# oczekiwane: kontrola: odrzucony
```

Tekst angielski — język wykryty automatycznie:

```bash przepis
echo "Our comprehensive, enterprise-grade solution leverages cutting-edge technology to facilitate seamless integration. Get started today." | czytelnosc -
echo "Connect your tools in minutes. No code, no IT ticket." | czytelnosc -
# oczekiwane: Flesch -23.9, FK grade 18.3
# oczekiwane: Rare words: leverages
# oczekiwane: Flesch 91.8, FK grade 1.7
```

## Opcje

| Opcja | Działanie |
|---|---|
| `plik` albo `-` | tekst UTF-8 (domyślnie stdin) |
| `--tekst "…"` | tekst wprost |
| `--cel szeroki\|b2c\|b2b\|ekspercki` | porównanie z progiem i rady |
| `--zdania` | każde zdanie: `[FOG] (liczba słów) treść trudne: … rzadkie: …` |
| `--pl` / `--en` | wymuszenie języka |
| `--json` | `fog_pl`, `pisarek`, `klasa_jasnopis_przyblizona`, `proc_slow_trudnych_4plus_sylab`, `proc_slow_rzadkich`, `nominalizacje`, `zdania_ponad_20_slow`, `najdluzsze_slowa`, `cel{odbiorca, prog_fog_pl, spelnia}`, `rady` |

## Pułapki

- Ścieżka do nieistniejącego pliku jest mierzona jako tekst (np. „opsi.txt” daje FOG-PL bliski
  zera). Sprawdź liczbę słów w pierwszym wierszu raportu.
- Klasa Jasnopisu to przybliżenie z FOG-PL; do porównań wersji, nie do cytowania jako wynik
  serwisu jasnopis.pl.
- Bardzo krótki tekst daje skrajne wyniki (EN: „Kup kawę.” z `--en` → Flesch 120); mierz akapity.
- Bez argumentów program czyta stdin i w terminalu czeka na tekst.

## Weryfikacja wyniku

Cel odbiorcy spełniony (FOG-PL ≤ 9 dla B2C, ≤ 12 dla B2B), akapity do 60 słów, śródtytuł co
150–300 słów, zdania z `--zdania` o najwyższym FOG przepisane. Zapisz `--json` przed i po.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `czytelnosc` · danaco-id-0388 · plik `SKILL.md`
