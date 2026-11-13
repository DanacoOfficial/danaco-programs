---
skill: python-lektor-voxcpm
danaco-id: danaco-id-0526
program: python-lektor-voxcpm
plik: references/voice-cloning.md
temat: "Klon głosu z próbki: kiedy zamiast opisu, wymagania próbki, transkrypcja, sterowanie stylem"
---

# Klon głosu z próbki

## Kiedy czytać ten plik

Czytaj, gdy głos ma brzmieć jak konkretna osoba (głos marki, lektor kilku filmów serii, prowadzący kursu), albo gdy
Voice Design dał głos, który chcesz zachować na dłużej i powtórzyć w innym tekście.

Głos osoby trzeciej klonujesz wyłącznie za jej wyraźną zgodą; zgodę odnotuj w karcie głosu. Próbka własnego, wcześniej
wygenerowanego głosu (np. wybrany wariant z serii) nie wymaga niczyjej zgody i jest najbezpieczniejszym sposobem
na „ten sam głos w następnych tekstach”.

## Trzy tryby i kiedy który

| Tryb | Wywołanie | Kiedy |
|---|---|---|
| głos z opisu | opis w nawiasie przed tekstem, bez próbki | brak próbki, szukasz głosu; każdy tekst dostaje ten sam głos tylko przy tym samym ziarnie i opisie |
| klon ze sterowaniem stylu | `--probka` (opcjonalnie opis stylu w nawiasie) | barwa ma być z próbki, a tempo lub emocję zmieniasz opisem |
| klon najwyższej wierności | `--probka` i `--transkrypt` (ta sama próbka jako ciąg dalszy) | najdokładniejsze oddanie barwy i manier; transkrypt musi pasować do próbki |

Zmierzona różnica między trybem ze sterowaniem a trybem z transkrypcją na tej samej próbce i tym samym zdaniu:
`references/measurements.md` (wiersze klonów).

## Wymagania próbki

1. **Jedna osoba, bez muzyki i pogłosu.** Model naśladuje wszystko, co słyszy: szum i pogłos pokoju trafią do wyniku.
   Próbkę z szumem odszum wcześniej (`deep-filter`, paczka tego programu odsyła, nie dubluje).
2. **Mowa ciągła, kilka do kilkunastu sekund**, zdania pełne, bez „yyy” i śmiechu (liczby to praktyka, nie pomiar:
   sprawdź ocenę wariantu miarą). Częstotliwość 16 kHz wystarcza; wynik ma i tak 48 kHz.
3. **Transkrypcja dosłowna**: każde słowo, w tej samej pisowni i z liczbami słownie. Tryb z transkrypcją działa jak ciąg dalszy próbki (opis
   modelu), więc błąd w transkrypcji zaszkodzi najpierw początkowi wyniku (skutek oczekiwany, nie zmierzony w tej paczce). Transkrypcję zrób `whisperx`, a następnie
   przeczytaj i popraw ręcznie na słuch próbki.
4. **Poziom normalny**: bez przesteru i bez ciszy dłuższej niż 1 s na początku (`ocena_wariantow.sh` mierzy
   `cisza_poczatek_s` próbki, jeśli włożysz ją do katalogu oceny).

## Przepis pracy

1. Przygotuj próbkę (`sox próbka.wav -r 16000 -c 1 probka16.wav` wystarcza; mono, 16 kHz).
2. Zrób transkrypt i popraw go.
3. Wygeneruj serię dwóch trybów na tym samym zdaniu testowym i tych samych ziarnach (`scripts/seria_glosow.py`, wiersze
   z kolumnami próbka i transkrypcja).
4. Oceń (`scripts/ocena_wariantow.sh`): WER, CER, znaki polskie; podobieństwo barwy oceniasz słuchem człowieka,
   bo nie ma miary tej paczki, która by je liczyła, a miara jakości mowy (`CE`, `PQ`) nie mierzy podobieństwa.
5. Wybrany tryb i ziarno zapisz w karcie głosu i użyj w `lektor_voxcpm.py` (`--probka`, `--transkrypt`, `--seed`).

## Sterowanie stylem z próbką

Opis w nawiasie przed tekstem zmienia styl (tempo, emocję), a nie barwę: „(trochę szybciej, pogodnie)”. Zmieniaj
jeden aspekt naraz i porównuj tym samym ziarnem; po zmianie opisu zmieniają się też drobne cechy barwy, więc nie
mieszaj w jednym filmie zdań z różnych opisów bez odsłuchu na łączeniach.

## Najczęstsze błędy (przyczyny oczekiwane z działania modelu, poza ciszą na początku trybu z transkrypcją nie zmierzone)

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| początek wyniku powtarza słowa z próbki | transkrypt nie pasuje do próbki | popraw transkrypt, przytnij próbkę do pełnych zdań |
| szum lub pogłos pokoju w wyniku | próbka nie jest czysta | odszum (`deep-filter`) albo nagraj ponownie |
| barwa dryfuje między zdaniami | różne ziarna, opis tylko w niektórych zdaniach | jedno ziarno, ten sam opis w każdym zdaniu |
| wynik inny niż poprzednio | brak `--seed` | ustaw ziarno przed każdym zdaniem (robi to skrypt) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `references/voice-cloning.md`
