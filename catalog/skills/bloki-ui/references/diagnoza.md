---
skill: bloki-ui
danaco-id: danaco-id-1063
program: bloki-ui
plik: references/diagnoza.md
temat: "Objaw, przyczyna, naprawa: brak wyników wyszukiwania, blok bez stylu, zepsuty zrzut, pomiar zgłasza błąd, kontrola gotowca zgłasza błąd"
---

# Diagnoza

Kiedy czytać ten plik: gdy `bloki-ui` niczego nie zwraca, gdy skopiowany blok wygląda jak surowy tekst, gdy skrypt paczki zgłasza błąd
albo zrzut wygląda inaczej niż miniatura.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `bloki-ui szukaj flowbite` zwraca 0 wyników, kod 1 | biblioteka usunięta 10.10.2026 (przestarzała) | wybierz aktualną: `bloki-ui biblioteki`; lista usuniętych w `katalog-bibliotek.md` |
| `szukaj cennik --framework html` daje 5 wyników | HTML-owych cenników jest 5 (wszystkie z `bloki-html-tailwind-4`) | `--framework react` dla szerszego wyboru albo przepisz układ (`adaptacja-na-marke.md`) |
| `arkusz` zwraca kod 1 | żaden blok kategorii nie ma miniatury | `szukaj` bez `--z-miniatura`, podgląd zbuduj sam |
| `miniatura <id>` zwraca błąd | blok bez miniatury | `podglad-bloku.sh` (HTML) albo `podglad-react.md` |
| blok HTML bez stylu | brak arkusza Tailwind | `tailwindcss -i wejscie.css -o style.css` z `@source` bloku |
| klasa z bloku bez efektu | składnia Tailwind 3 | `kontrola-gotowca.py` zgłasza błąd z zamiennikiem |
| kolory „nie z tej bajki” po zamianie | rodzina spoza mapy (czerwień, żółć) | świadomy wybór koloru stanu albo dopisz rolę w `mapa-tokenow.json` |
| `podglad-bloku.sh`: `tailwindcss` nie znaleziony | brak polecenia w PATH | uruchom na danaco-nexus (polecenie po nazwie) |
| pomiar: „treść przycięta przez overflow” | tabela albo okno szersze niż telefon | ukryj kolumny na małych ekranach albo `overflow-x-auto` |
| pomiar: „cel dotyku < 24px” 1×1 | ukryte pole radio lub checkbox | wzorzec `label` + `absolute inset-0 opacity-0` |
| zrzut ma inny krój niż projekt | krój z tokenów niedostępny w przeglądarce | `fc-list :lang=pl family`; wczytaj WOFF2 `@font-face` |
| `kontrola-gotowca.py`: tekst-angielski | wyrazy funkcyjne angielskie w treści | przepisz po polsku |
| `zamien-na-tokeny.py` nic nie zmienia | blok już na rolach albo klasy składane w kodzie | sprawdź `kontrola-gotowca.py` (kolory spoza tokenów) |
| `bloki-ui indeksuj` kończy się błędem zapisu | katalog programów tylko do odczytu | zapis wyłącznie administrator |
| `bloki-ui` nie widzi nowej biblioteki | brak `indeks.json` i `meta.json` w katalogu biblioteki | dodaj oba pliki i `bloki-ui indeksuj` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `references/diagnoza.md`
