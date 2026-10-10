---
name: epubcheck
description: "Waliduje pliki EPUB 2 i 3 według specyfikacji W3C (EPUBCheck 5.4, oficjalny walidator wymagany przez dystrybutorów): kontener, OPF, XHTML, nawigacja, odwołania, metadane; raport tekstowy, JSON albo XML, kod 1 przy błędach, z --failonwarnings także przy ostrzeżeniach; sprawdza też rozpakowany katalog EPUB. Używaj zawsze, gdy trzeba sprawdzić e-book przed wysyłką do Legimi, Empik, Publio, Amazon KDP albo Apple Books, po każdej konwersji do EPUB, przy błędzie odrzucenia pliku przez sklep, także gdy użytkownik nie wymienia epubcheck. Dostępność publikacji ocenia ace."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0399
  program: epubcheck
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "5.4.0"
---

# epubcheck

Sklepy odrzucają EPUB z błędami, a część z nich także z ostrzeżeniami. Kod wyjścia bez
`--failonwarnings` reaguje tylko na błędy — w skryptach i przed wysyłką używaj tej opcji albo
czytaj wiersz `Messages:`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `epubcheck PLIK [opcje]` → nakładka w `/danaco-nexus/danaco-programs/bin` (JDK 21) |
| wersja | `EPUBCheck v5.4.0` (`epubcheck --version`) |
| czas | 2–3 s na małą książkę (start JVM) |
| kody wyjścia | 0 brak błędów; 1 błędy (z `--failonwarnings` także ostrzeżenia) |

## Przepisy

### Poprawny EPUB 3 i podsumowanie

```bash przepis
python3 "$SKILL_DIR/scripts/epub_probny.py" ksiazka.epub
epubcheck ksiazka.epub 2>&1 | grep -E "No errors|Messages"
# oczekiwane: No errors or warnings detected.
# oczekiwane: Messages: 0 fatals / 0 errors / 0 warnings / 0 infos
```

### Ostrzeżenie: kod 0 bez opcji, kod 1 z --failonwarnings

```bash przepis
python3 "$SKILL_DIR/scripts/epub_probny.py" w.epub --wada uuid
epubcheck w.epub 2>&1 | grep -E '^WARNING' | cut -c1-40
epubcheck w.epub >/dev/null 2>&1 && echo "bez opcji: kod 0"
epubcheck w.epub --failonwarnings >/dev/null 2>&1 || echo "z --failonwarnings: kod $?"
# oczekiwane: WARNING(OPF-085)
# oczekiwane: bez opcji: kod 0
# oczekiwane: z --failonwarnings: kod 1
```

### Raport JSON do skryptu

```bash przepis
python3 "$SKILL_DIR/scripts/epub_probny.py" z.epub --wada nav
epubcheck z.epub --json raport.json >/dev/null 2>&1 || true
jq -r '.messages[] | "\(.severity) \(.ID) \(.locations[0].path)"' raport.json
jq '.checker.nFatal + .checker.nError' raport.json
# oczekiwane: ERROR RSC-005 EPUB/package.opf
# oczekiwane: 1
```

`--json -` wypisuje raport na standardowe wyjście; `--out plik.xml` daje raport XML. W JSON i XML
każdy rodzaj komunikatu jest domyślnie ograniczony do 25 wystąpień (`--maxOfEachMessage unlimited`).

### Rozpakowany katalog EPUB

```bash przepis
python3 "$SKILL_DIR/scripts/epub_probny.py" ksiazka --katalog
epubcheck ksiazka --mode exp --save 2>&1 | grep Messages
ls ksiazka.epub
# oczekiwane: 0 errors
# oczekiwane: ksiazka.epub
```

Katalog sprawdzaj z `--mode exp`; `--save` pakuje go przy tym poprawnie do `ksiazka.epub` (mimetype
jako pierwszy, nieskompresowany) — wygodniej niż ręczny `zip`.

## Najczęstsze komunikaty

| Kod | Znaczenie | Naprawa |
|---|---|---|
| `RSC-005` w XHTML: `element "header" not allowed` | HTML5 w EPUB 2 | `ebook-convert … --epub-version 3` |
| `RSC-005` w OPF: `Exactly one manifest item must declare the "nav" property` | brak spisu treści EPUB 3 | dodaj `nav.xhtml` z `properties="nav"` |
| `RSC-005`: `dcterms:modified illegal syntax` | zła data modyfikacji | `RRRR-MM-DDThh:mm:ssZ` |
| `OPF-085` (ostrzeżenie) | identyfikator `urn:uuid:` nie jest UUID | poprawny UUID albo ISBN |
| `NAV-011` (ostrzeżenie) | spis treści poza kolejnością czytania | przypisy poza spisem treści |
| `RSC-012` | odwołanie do nieistniejącej kotwicy | popraw `href` |
| `RSC-007` | brak pliku z manifestu | dodaj plik albo usuń wpis |

## Pułapki

- Kod 0 nie znaczy „bez uwag” — ostrzeżenia go nie zmieniają; sprawdzaj `Messages:` albo
  `--failonwarnings`.
- Komunikaty idą na standardowe wyjście błędów razem z podsumowaniem; do `grep` przekieruj `2>&1`.
- Katalog bez `--mode exp` jest odrzucany jako nie-EPUB.
- EPUBCheck nie ocenia dostępności (WCAG, metadane `schema:accessibility*`) — po zerowym wyniku
  uruchom `ace`.
- Profil specjalny (słowniki, indeksy, edupub) wybiera `--profile`.

Kiedy co innego: dostępność — `ace`; konwersja i poprawa formatu — `ebook-convert`, `pandoc`;
metadane — `ebook-meta`.

## Pliki paczki

- `scripts/epub_probny.py` — minimalny poprawny EPUB 3 albo z jedną wadą (`--wada uuid|nav|data`),
  także jako rozpakowany katalog; sięgnij, gdy trzeba sprawdzić działanie walidatora albo
  pokazać wzorcową strukturę EPUB 3.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `epubcheck` · danaco-id-0399 · plik `SKILL.md`
