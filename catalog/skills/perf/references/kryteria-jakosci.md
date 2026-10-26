---
skill: perf
danaco-id: danaco-id-0812
program: perf
plik: references/kryteria-jakosci.md
temat: "Po czym poznać dobrą i słabą diagnozę wydajności: progi liczbowe i lista kontrolna przed oddaniem raportu"
---

# Kryteria jakości diagnozy wydajności

## Kiedy czytać ten plik

Przed oddaniem raportu i przy ocenie cudzej diagnozy.

## Progi

| Cecha | Wynik dobry | Wynik słaby |
|---|---|---|
| powtórzenia pomiaru | co najmniej 5; błąd `task-clock` podany | jedno uruchomienie |
| próbki profilu | co najmniej 300 | kilkadziesiąt (zbyt krótkie nagranie) |
| widoczność symboli | twoje funkcje z nazwami; poniżej 10% próbek w `[unknown]` i samych adresach | gorąca ścieżka tylko z adresami |
| rodzaj czasu | własny i łączny podane oddzielnie | jedna kolumna bez opisu |
| hipoteza | zdanie z liczbą (IPC, wykorzystanie, chybienia) | „pewnie pamięć” |
| zysk | stosunek, błąd, werdykt istotności, te same dane | „szybciej” |
| miara zysku | dopasowana do przyczyny (cykle dla CPU, zegar dla czekania) | zawsze zegar |
| poprawność | wynik programu identyczny, test przechodzi | niesprawdzona |
| obciążenie serwera | `uptime` w raporcie przy ponad 8 | pominięte |
| zakres | własny program próbny; na systemie tylko odczyt do 10 s | `perf record -p` na usłudze produkcyjnej |

## Lista kontrolna przed oddaniem

- [ ] Objaw ma liczbę i polecenie odtwarzające.
- [ ] Pomiar `perf stat -r` z błędem; hipoteza jednym zdaniem.
- [ ] Profil odpowiedni do hipotezy (CPU `perf record`, czekanie `offcputime-bpfcc`).
- [ ] W raporcie widać nazwy funkcji programu; przy liściu w bibliotece nagrano `-d`.
- [ ] Jedna poprawka naraz; opis, dlaczego usuwa gorącą ścieżkę.
- [ ] Pomiar „po” tym samym poleceniem; `porownaj-pomiary.py` dołączony.
- [ ] Wynik programu przed i po identyczny.
- [ ] Gorąca funkcja zniknęła z profilu „po” albo wskazano następną.
- [ ] Pliki robocze (`perf.data`, `.folded`, zbudowane próby) usunięte z `$TMPDIR`.
- [ ] Ograniczenia: wersje, flagi kompilacji, obciążenie serwera.

## Ocena cudzej diagnozy w trzech pytaniach

1. Jaka liczba uzasadnia hipotezę (procesor, pamięć, czekanie)?
2. Które 3 funkcje stoją w profilu na szczycie i czy to są funkcje programu?
3. O ile razy i z jakim błędem poprawka zmniejszyła cykle (lub zegar dla czekania)?

Brak odpowiedzi na którekolwiek pytanie oznacza diagnozę niepełną.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `perf` · danaco-id-0812 · plik `references/kryteria-jakosci.md`
