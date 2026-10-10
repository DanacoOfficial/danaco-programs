---
name: madlad
description: "madlad tłumaczy tekst offline modelem MADLAD-400 3B (Google, CTranslate2 int8, CPU) z dowolnego wykrytego języka na jeden z 493 kodów docelowych (--na pl, en, de, uk…), wiersz po wierszu z zachowaniem pustych wierszy, z pliku albo stdin; jakość dobra, ale wywołanie trwa od kilkunastu sekund do minuty. Używaj, gdy pada: przetłumacz z rzadkiego albo nieznanego języka, tłumaczenie na niemiecki, ukraiński, czeski i inne języki poza parą PL-EN, dokładniejsze tłumaczenie z polskiego na angielski offline. Szybkie EN-PL robi translateLocally, tekst do publikacji i redakcję eurollm, pliki PO i XLIFF translate-toolkit."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, model 2,9 GB z dysku, bez sieci); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0415
  program: madlad
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "MADLAD-400 3B (CTranslate2 int8, skrypt Danaco 10.10.2026)"
---

# madlad

MADLAD-400 to wielojęzyczny model tłumaczący z ponad 400 językami. Język źródłowy rozpoznaje sam,
docelowy podajesz znacznikiem `--na`. Program to krótki skrypt Danaco
(`tresci/madlad/program/madlad.py`), który każdy niepusty wiersz tłumaczy osobno w jednej partii.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `madlad` → `tresci/madlad/srodowisko/bin/python …/program/madlad.py` |
| model | `/danaco-nexus/danaco-programs/modele/dokumenty/madlad400-3b-mt-ct2-int8` (2,9 GB), zmienna `MADLAD_MODEL` |
| czas | ładowanie modelu i 1–3 zdania: 25–60 s z `--watki 4` (zależnie od obciążenia serwera) |
| naprawa 10.10.2026 | do wejścia dodano znacznik końca sekwencji `</s>` — wcześniej model powtarzał tłumaczenie dwa razy |
| kody wyjścia | 0 także przy złym kodzie języka — kontrola `scripts/kontrola.py` |

Kiedy co innego: szybkie tłumaczenie EN↔PL dużej ilości tekstu — `translateLocally` (ułamek
sekundy, na polski lepszy); tekst do publikacji, długi kontekst, redakcja — `eurollm`; pliki
tłumaczeń aplikacji — `translate-toolkit`.

## Opcje

| Opcja | Działanie |
|---|---|
| `--na KOD` | wymagany kod języka docelowego (`pl`, `en`, `de`, `uk`, `cs`, `fr`…; 493 znaczniki w słowniku modelu) |
| `--plik PLIK` | plik wejściowy; bez niej stdin |
| `--watki N` | wątki CTranslate2, domyślnie 16 — na współdzielonym serwerze podawaj 4–8 |
| `--wiazka N` | szerokość wiązki, domyślnie 4; 1 szybciej, gorszy dobór słów |

Limit wyniku to 512 tokenów na wiersz (stały w skrypcie): długi akapit w jednym wierszu zostanie
ucięty — dziel tekst na zdania albo krótkie akapity w osobnych wierszach.

## Przepisy

### Plik EN→PL: wiersze i puste wiersze zostają na miejscu

```bash przepis
printf 'Please send the updated invoice today.\n\nOur support team will contact you tomorrow.\n' > en.txt
madlad --na pl --plik en.txt --watki 4 > pl.txt
cat pl.txt
python3 "$SKILL_DIR/scripts/kontrola.py" wynik en.txt pl.txt
# oczekiwane: zaktualizowan
# oczekiwane: Nasz zespół wsparcia skontaktuje się z Tobą jutro.
# oczekiwane: wynik: bez uwag
# limit: 600
```

Jeden proces na cały plik: model ładuje się raz, a wiersze idą jedną partią. Osobne wywołanie na
każde zdanie płaci za ładowanie modelu za każdym razem.

### PL→EN i język spoza pary PL-EN

```bash przepis
printf 'Prosimy o pilny kontakt w sprawie zamówienia.\nFaktura jest płatna w ciągu 14 dni.\n' > pl.txt
madlad --na en --plik pl.txt --watki 4
madlad --na de --plik pl.txt --watki 4 | tail -1
# oczekiwane: Please contact us urgently
# oczekiwane: 14 Tage
# limit: 600
```

### Zły kod języka: kod wyjścia 0, wynik bezużyteczny

```bash przepis
python3 "$SKILL_DIR/scripts/kontrola.py" kod de
python3 "$SKILL_DIR/scripts/kontrola.py" kod ukr || echo "kod=$?"
echo "test" | madlad --na ukr --watki 4 > zly.txt && echo "madlad kod=0"
# oczekiwane: kod de: jest
# oczekiwane: kod ukr: brak; podobne: uk
# oczekiwane: kod=2
# oczekiwane: madlad kod=0
# limit: 600
```

Program nie sprawdza `--na`: nieznany znacznik daje śmieci z kodem 0. W skryptach sprawdzaj kod
przed wywołaniem (`kontrola.py kod`) i wynik po nim (`kontrola.py wynik`).

## Jakość

- Pomiar z 01.10.2026 (10 zdań biznesowo-prawnych, chrF2): PL→EN 81,2 (najlepszy z lokalnych),
  EN→PL 72,2 (`translateLocally` 83,2). Na polski wybieraj `translateLocally` albo `eurollm`.
- Model bywa niekonsekwentny w rzadszych językach (ukraińskie zdanie z rosyjskim „следующий”) —
  tekst w obcym języku przekazywany klientowi musi przejrzeć znający język albo `eurollm`.
- Kwoty i daty: porównaj liczby wejścia i wyjścia; model zamienia „czternastu dni” na „14 dni”.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zdanie powtórzone dwa razy | stara wersja skryptu bez `</s>` (przed 10.10.2026) albo inny serwer | `kontrola.py wynik`; aktualny skrypt |
| śmieci w wyniku, kod 0 | kod języka spoza słownika | `kontrola.py kod` przed wywołaniem |
| tłumaczenie ucięte w połowie | wiersz dłuższy niż 512 tokenów wyniku | dziel tekst na zdania |
| minuta na jedno zdanie | ładowanie modelu 2,9 GB i obciążenie serwera | wszystkie teksty w jednym pliku, jedno wywołanie |
| serwer zwalnia | 16 wątków domyślnie | `--watki 4`, `nice` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/kontrola.py` | przed wywołaniem do sprawdzenia kodu języka i po nim do kontroli liczby wierszy, pustych i powtórzonych tłumaczeń |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `madlad` · danaco-id-0415 · plik `SKILL.md`
