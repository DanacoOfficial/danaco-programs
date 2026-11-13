---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/kryteria-jakosci.md
temat: "Po czym poznać dobrą i słabą diagnozę z dziennika: progi liczbowe i lista kontrolna przed oddaniem"
---

# Kryteria jakości diagnozy

## Kiedy czytać ten plik

Przed oddaniem raportu i wtedy, gdy nie wiesz, czy wynik wystarcza do wniosku.

## Dobra i słaba diagnoza

| Cecha | Słaba | Dobra |
|---|---|---|
| Okno | „w ostatnich logach" | `2026-10-10 21:00 do 21:30 UTC`, rozruch podany |
| Liczba | „sporo błędów" | „3068 wpisów `err` z jednej usługi w 21:47 do 23:16, 2074 w samej godzinie 22:00" |
| Sprawca | usługa z najdłuższym wynikiem | pierwszy błąd w kolejności czasu, potwierdzony drugim źródłem |
| Dowód | opis własnymi słowami | 2 do 5 wierszy z czasem, jednostką i treścią, po masce sekretów |
| Przyczyna | „problem z pamięcią" | „globalny OOM (CONSTRAINT_NONE) zabił `chrome-headless`, UID 1001, o 21:13:01" |
| Naprawa | „zrestartuj" | co zmienić, gdzie, z jakim skutkiem, kto to robi; na produkcji tylko propozycja |
| Potwierdzenie | „działa" | to samo zapytanie po zmianie: 0 wpisów sprawcy w oknie N minut |
| Sekrety | wklejone | zamaskowane (`***`) |
| Granice | brak | co dziennik pokazuje, a czego nie (metryki, pliki logów aplikacji) |

## Progi liczbowe

| Miara | Próg | Dlaczego |
|---|---|---|
| wiersze wklejone do raportu | najwyżej 40 na raport, 2 do 5 na twierdzenie | dowód, nie zrzut |
| długość wiersza w raporcie | do 220 znaków, ucięte po masce | czytelność, mniej sekretów |
| okno w raporcie | podane w UTC z dokładnością do minuty | powtarzalność |
| źródła w rankingu | 3 do 8 | więcej to szum |
| drugie źródło dowodu | co najmniej 1 (jądro, `systemctl show`, `sar`, plik logu) | dziennik pokazuje zapis, nie rzeczywistość |
| kolejność | pierwszy błąd wskazany z czasem co do sekundy | łańcuch przyczynowy |
| potwierdzenie po naprawie | co najmniej 3 cykle pracy usługi albo 30 minut | jedna cisza to przypadek |
| polecenia zapisujące do dziennika produkcji | 0 | tylko odczyt |

## Lista kontrolna przed oddaniem

1. Wywołania miały `sudo` (danaco-nexus) albo konto z grupą `adm` (danaco-kvm-gra2); pusty wynik nie został uznany za brak błędów.
2. Okno, rozruch i strefa (UTC) podane jawnie; format `-o short-iso` albo `-o json`.
3. Liczby policzone (`statystyka-bledow.sh`, `wc -l`), nie oszacowane z ekranu.
4. Wskazano pierwszy błąd (`pierwszy-blad.sh`), a nie tylko najczęstszy.
5. Sprawdzono jądro (`-k`) w oknie, nawet gdy objaw dotyczy usługi.
6. Rozróżniono przyczynę od skutku i od szumu; szum opisano osobno.
7. Każde twierdzenie ma cytat; wiersze przeszły przez `maskuj-sekrety.sh`.
8. Jest drugie źródło dowodu albo wyraźne „hipoteza, brakuje: ...".
9. Naprawa i potwierdzenie rozdzielone; na produkcji naprawa to propozycja, jeśli wymaga zmiany usługi.
10. Nie uruchomiono `--vacuum-*`, `--rotate` ani zmian usług; próby tylko na `danaco-proba-*`, usunięte.
11. Raport trzyma układ: objaw, dowód, przyczyna, naprawa, potwierdzenie (`references/raport-diagnozy.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/kryteria-jakosci.md`
