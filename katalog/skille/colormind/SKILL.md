---
name: colormind
description: "colormind domyka paletę pięciu barw z jednego lub dwóch kolorów marki przez publiczne API sieci Colormind (uczonej na paletach z fotografii, filmów i sztuki), z pozycjami do dobrania (-), modelami tematycznymi (-m), kilkoma propozycjami (-n), wynikiem JSON i próbnikiem PNG. Paczka daje skrypt paleta-z-kontrastem.py, który podmienia kolor marki na dokładny, liczy kontrast WCAG każdej barwy i wybiera wariant z najlepszym kontrastem tekstu. Używaj, gdy do barwy marki trzeba dobrać kolory dodatkowe, pokazać kilka propozycji palety do wyboru albo zrobić próbnik do moodboardu. Skale tonalne i kontrast dostępności to okolors, pastel i apca-kontrast, paleta z konkretnego zdjęcia to okolors."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (wymaga sieci); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0542
  program: colormind
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "API Colormind"
---

# colormind

Klient publicznego API Colormind: z jednego lub dwóch kolorów marki sieć neuronowa proponuje pięciobarwną paletę. Wynik jest losowy i zadany kolor wraca przesunięty, a rolę barw oraz kontrast musisz ustalić samodzielnie
(skrypt paczki robi to za Ciebie). Usługa działa po HTTP bez klucza i bez gwarancji dostępności.

## Kiedy colormind, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| kolory dodatkowe do barwy marki, kilka propozycji | `colormind` |
| paleta wyciągnięta z konkretnego zdjęcia lub logo | `okolors`, `magick` |
| skale tonalne, odcienie, rozjaśnianie i przyciemnianie | `pastel`, `okolors` |
| kontrast dostępności (APCA, WCAG) | `apca-kontrast` |
| pełny system kolorów marki z trybem ciemnym | tokeny projektowe, `style-dictionary` |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `colormind [KOLORY] [-m MODEL] [-n N] [--png PLIK] [--json] [--modele]` → `/danaco-nexus/danaco-programs/bin/colormind` |
| sieć | wymagana (API po HTTP); sprawdzone, że działa z serwera |
| pozycje | pięć miejsc; `-` oznacza miejsce do dobrania |
| modele | `ui` (domyślny), `default`, tematyczne (`colormind --modele`) |
| wynik | `--json`: tablica pięciu kolorów (przy `-n` tablica tablic); `--png`: próbnik 800×160 na propozycję |
| czas | około 1 s na wywołanie |

## Przepisy

### Paleta z jednego koloru marki

```bash przepis
colormind '#6d5ce8' --json > paleta.json
python3 -c "import json; p = json.load(open('paleta.json')); print(len(p), all(k.startswith('#') for k in p))"
# oczekiwane: 5 True
```

Pierwszy kolor wraca blisko zadanego, nie identyczny (`#6d5ce8` jako `#705ae5`); pozostałe cztery tworzą spójną paletę. Przy `-n 3` powstają trzy propozycje.

### Pozycje do dobrania i model

```bash przepis
colormind '#12112a' - - '#6d5ce8' - --json > poz.json
colormind '#6d5ce8' -m default --json > def.json
python3 -c "import json; print(len(json.load(open('poz.json'))), len(json.load(open('def.json'))))"
colormind --modele | head -2
# oczekiwane: 5 5
# oczekiwane: ui
# oczekiwane: default
```

Kolor na zadanej pozycji zostaje tylko jako wskazówka: sieć reinterpretuje całą paletę, więc w wyniku pozycje mogą różnić się od podanych.

### Próbnik PNG

```bash przepis
colormind '#6d5ce8' -n 2 --png paleta.png > /dev/null
magick identify -format '%wx%h\n' paleta.png
# oczekiwane: 800x320
```

Pięć swatchy po 160×160 px w wierszu, jeden wiersz na propozycję; plik około 650 B.

### Paleta z kontrolą kontrastu i dokładnym kolorem marki

```bash przepis
python3 $SKILL_DIR/scripts/paleta-z-kontrastem.py '#6d5ce8' -n 4 > raport.txt
head -1 raport.txt
grep -c "wariant wybrany spośród 4" raport.txt
# oczekiwane: #6d5ce8
# oczekiwane: 1
```

Skrypt wywołuje `colormind`, podmienia kolor marki na dokładny, liczy kontrast WCAG każdej barwy z bielą i czernią, wybiera wariant z największą liczbą barw przechodzących 4,5:1 i kończy się kodem 1, gdy sam akcent nie przechodzi.

### Zły format koloru

```bash przepis
python3 $SKILL_DIR/scripts/paleta-z-kontrastem.py 'nie-kolor' 2>&1 | grep -o "nie ma formatu #rrggbb" || true
colormind 'nie-kolor' 2>&1 | grep -o "ValueError" | head -1 || true
# oczekiwane: nie ma formatu #rrggbb
# oczekiwane: ValueError
```

Sam `colormind` nie waliduje koloru i kończy się surowym śladem Pythona; skrypt paczki odrzuca zły format czytelnym komunikatem.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ValueError: invalid literal for int()` | kolor spoza wzorca `#rrggbb` | waliduj `^#?[0-9a-fA-F]{6}$` albo użyj skryptu paczki |
| zadany kolor wraca przesunięty | sieć reinterpretuje paletę | podmień na dokładną barwę marki po wyborze |
| za każdym razem inny wynik | losowość sieci | `-n 3` lub `-n 5` i wybór; zapisz wybraną paletę |
| błąd połączenia lub brak odpowiedzi | publiczne API po HTTP bez gwarancji | ponów później, brak sieci kończy program błędem |
| nieznany model daje ślad Pythona | brak walidacji odpowiedzi | modele z `colormind --modele` |
| ładna paleta, a tekst nieczytelny | brak ról i kontrastu | skrypt paczki, `apca-kontrast` |

Role barw, kontrast, modele i ograniczenia: `references/dobor-palety.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/paleta-z-kontrastem.py` | paleta z dokładnym kolorem marki, kontrastem WCAG każdej barwy i wyborem najlepszego wariantu |
| `references/dobor-palety.md` | role barw, kontrast, modele, ograniczenia usługi, dalsze kroki |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `colormind` · danaco-id-0542 · plik `SKILL.md`
