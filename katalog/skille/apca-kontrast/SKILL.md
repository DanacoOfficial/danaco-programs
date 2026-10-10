---
name: apca-kontrast
description: "Liczy kontrast koloru tekstu na tle według APCA (wartość Lc, projekt WCAG 3) i podaje klasyfikację z minimalnym rozmiarem i grubością pisma; półprzezroczysty tekst miesza z tłem, nieznany kolor kończy kodem 2. Używaj zawsze, gdy pada: czy kolor tekstu marki jest czytelny na tle, kolor tekstu w trybie ciemnym, sprawdź paletę marki lub tokeny, kolor placeholdera, napis na przycisku, biały czy czarny tekst na kolorze marki, kontrast logo z tłem — także gdy użytkownik mówi tylko o czytelności kolorów. Formalny współczynnik WCAG 2 i audyt strony: pa11y, lighthouse; budowa palety: pastel, python-kolor."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0537
  program: apca-kontrast
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "apca-w3 0.1.9"
---

# apca-kontrast — kontrast tekstu i tła według APCA

APCA (Accessible Perceptual Contrast Algorithm) mierzy kontrast tak, jak widzi go oko: uwzględnia
polaryzację (jasne na ciemnym to co innego niż ciemne na jasnym) i to, że cienkie, małe litery
potrzebują więcej kontrastu niż duże i grube. Wynik Lc przekłada się więc wprost na decyzję
projektową „jaki najmniejszy rozmiar i jaka grubość pisma”, czego współczynnik WCAG 2 nie mówi.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `apca-kontrast` → Node, skrypt `/danaco-nexus/danaco-programs/web/biblioteki-dodatki/program/apca.mjs` |
| biblioteki | apca-w3 0.1.9, colorparsley |
| wejście | pary `TEKST TŁO` (dowolnie wiele): `#rgb`, `#rrggbb`, `#rrggbbaa`, `rgb()`, nazwy CSS |
| kody wyjścia | 0 — wszystkie pary policzone; 2 — nieznany kolor w którejś parze albo nieparzysta liczba argumentów |

Kolory pisz w apostrofach — bez nich powłoka potraktuje `#` jako początek komentarza.

## Kiedy apca-kontrast, a kiedy inny program

| Zadanie | Program |
|---|---|
| czytelność pary tekst–tło, dobór rozmiaru i grubości pisma | **apca-kontrast** |
| formalny współczynnik WCAG 2 (4,5:1) wymagany umową lub prawem, audyt całej strony | `pa11y`, `lighthouse` |
| budowa palety i skali tonalnej (OKLCh) | `python-kolor`, `pastel` |
| kolory dominujące ze zdjęcia | `okolors` |
| symulacja daltonizmu grafiki | `python-ocena` (daltonlens) |

APCA jest częścią projektu WCAG 3 i uzupełnia WCAG 2 — nie zastępuje go w dokumentach zgodności.
Progów nie przenoś między skalami: Lc 60 nie odpowiada żadnemu konkretnemu współczynnikowi WCAG 2.

## Jak czytać wynik

`#E8E6F0 na #0B0D14: Lc -92.1 -> tekst ciagly, najlepiej` — znak ujemny oznacza jasny tekst na
ciemnym tle; z progami porównuj wartość bezwzględną.

| \|Lc\| | Klasyfikacja programu | Zastosowanie |
|---|---|---|
| ≥ 90 | tekst ciągły, najlepiej | długi tekst w każdym rozmiarze |
| 75–90 | tekst ciągły (min. 18px/400) | tekst akapitu od 18 px |
| 60–75 | tekst treści (min. 16px/700, 24px/400) | krótki tekst, etykiety, przyciski |
| 45–60 | duże nagłówki (min. 36px/400, 24px/700) | nagłówki, logotyp słowny |
| 30–45 | tekst pomocniczy, placeholder | podpowiedzi, stopki, tekst nieistotny |
| 15–30 | elementy nietekstowe, obramowania | linie, ikony dekoracyjne, ramki pól |
| < 15 | za słaby kontrast | niewidoczne dla części odbiorców |

Kolejność ma znaczenie także dla wartości, nie tylko znaku: `#E8E6F0` na `#0B0D14` daje −92,1,
a odwrotnie 91,6 — to cecha modelu, nie błąd.

## Przepisy

### 1. Para kolorów marki i odwrócona polaryzacja

```bash przepis
apca-kontrast '#E8E6F0' '#0B0D14' '#0B0D14' '#E8E6F0'
# oczekiwane: Lc -92.1 -> tekst ciagly, najlepiej
# oczekiwane: Lc 91.6
```

### 2. Audyt palety z pliku i lista par do poprawy

Paleta systemu projektowego to zwykle kilkanaście par tekst–tło (tekst główny, pomocniczy, odnośnik,
przycisk, komunikat błędu, tryb ciemny). Trzymaj je w pliku w projekcie i powtarzaj audyt po każdej
zmianie koloru.

```bash przepis
cat > pary.txt <<'EOF'
#1F2937 #FFFFFF
#6B7280 #FFFFFF
#9CA3AF #FFFFFF
#7C5CFF #0B0D14
#E0662A #FFFFFF
EOF
while read -r tekst tlo; do apca-kontrast "$tekst" "$tlo"; done < pary.txt | tee audyt.txt
grep -cE 'pomocniczy|nietekstowe|za slaby' audyt.txt
# oczekiwane: #1F2937 na #FFFFFF: Lc 101.
# oczekiwane: 2
```

Wiersze z klasyfikacją „pomocniczy”, „nietekstowe” albo „za slaby” to pary, których nie wolno użyć
dla tekstu treści — przyciemnij kolor (krok L w OKLCh, `python-kolor`) i policz ponownie.

### 3. Biały czy czarny tekst na kolorze marki

```bash przepis
for tekst in '#FFFFFF' '#000000'; do apca-kontrast "$tekst" '#E0662A'; done
# oczekiwane: #FFFFFF na #E0662A: Lc -66.7
# oczekiwane: #000000 na #E0662A: Lc 42.8 -> tekst pomocniczy
```

Wybierz kolor z większym |Lc| — tu biały (66,7 wobec 42,8), choć intuicja podpowiada czarny. Gdy oba są poniżej 60, kolor marki nie nadaje się na tło tekstu
treści — użyj go jako akcentu albo zmień jego jasność.

### 4. Półprzezroczysty tekst i nieznany kolor

```bash przepis
apca-kontrast '#00000080' '#FFFFFF'
apca-kontrast '#1F2937' '#FFFFFF' 'szary' '#FFFFFF' 2>&1 || echo "kod=$?"
# oczekiwane: Lc 67.4 -> tekst tresci (min. 16px/700, 24px/400) (tekst zmieszany z tlem: alfa 0.50)
# oczekiwane: blad: nieznany kolor szary
# oczekiwane: kod=2
```

Tekst z kanałem alfa program miesza z tłem przed pomiarem. Przezroczystości tła nie da się
uwzględnić bez wiedzy, co leży pod spodem — program ją pomija i wypisuje uwagę; wtedy policz kolor
tła wynikowego sam i podaj go bez alfy. Literówka w kolorze kończy się kodem 2, ale pozostałe pary
są liczone, więc w pętli sprawdzaj kod i stderr.

## Pułapki

- Tekst na zdjęciu albo gradiencie: zmierz kolor tekstu względem najjaśniejszego i najciemniejszego
  miejsca pod napisem; gorszy wynik decyduje (próbki: `magick obraz.png -crop … -format '%[pixel:p{0,0}]' info:`).
- Grubość ma znaczenie: Lc 62 wystarcza dla 16 px pogrubionych, a dla 16 px zwykłych już nie.
  Zapisz w dokumentacji palety rozmiar i wagę, przy których para jest dozwolona.
- Odnośnik w tekście sprawdzaj dwa razy: względem tła i względem otaczającego tekstu; gdy różnica
  między nimi jest mała, odnośnik musi mieć podkreślenie.
- Komunikaty błędu i sukcesu nie mogą polegać tylko na kolorze — dodaj ikonę albo słowo.
- Logo i ikony to „elementy nietekstowe”: wystarcza im |Lc| ≥ 30, ale logotyp słowny w małym
  rozmiarze (nagłówek strony) oceniaj jak tekst.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `apca-kontrast` · danaco-id-0537 · plik `SKILL.md`
