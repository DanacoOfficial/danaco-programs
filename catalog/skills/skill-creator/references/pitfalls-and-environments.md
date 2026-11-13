---
skill: skill-creator
danaco-id: danaco-id-1195
program: skill-creator
plik: references/pitfalls-and-environments.md
temat: "Środowiska (Claude.ai, Cowork, serwer Danaco), aktualizacja istniejącego skilla, pakowanie i pułapki"
---

# Środowiska pracy, aktualizacja skilla i pułapki

## Kiedy czytać ten plik

Czytaj go, gdy pracujesz w środowisku innym niż Danaco Code CLI z podagentami (Claude.ai bez podagentów, Cowork bez
przeglądarki), gdy aktualizujesz skill już istniejący, gdy pakujesz paczkę do pliku `.skill` albo gdy
przebieg budowy skilla zatrzymuje się na błędzie, którego przyczyny nie widać od razu.

## Spis treści

1. Claude.ai: co się zmienia
2. Cowork: co się zmienia
3. Aktualizacja istniejącego skilla
4. Pakowanie i przekazanie
5. Serwer Danaco: ograniczenia pracy
6. Diagnostyka błędów walidacji

## 1. Claude.ai: co się zmienia

W Claude.ai rdzeń pracy jest ten sam (szkic, test, przegląd, poprawki, powtórzenie), ale ponieważ nie ma
podagentów, zmienia się mechanika:

| Element | Sposób pracy w Claude.ai |
|---|---|
| uruchamianie przypadków | brak równoległości: dla każdego przypadku przeczytaj `SKILL.md` i wykonaj zadanie samodzielnie, jeden po drugim; to mniej rygorystyczne (autor jest też wykonawcą i ma pełny kontekst), ale użyteczne jako próba rozsądku; przegląd człowieka to uzupełnia; przebiegów bazowych nie robisz |
| przegląd wyników | gdy nie można otworzyć przeglądarki (brak ekranu, serwer zdalny), pomiń przeglądarkę; pokaż wyniki w rozmowie: dla każdego przypadku zapytanie i wynik; plik, który użytkownik ma zobaczyć (na przykład `.docx`, `.xlsx`), zapisz w systemie plików i powiedz, gdzie leży; poproś o uwagi w rozmowie |
| benchmark | pomijasz, bo opiera się na porównaniach z bazą, które bez podagentów nie mają sensu; skup się na uwagach jakościowych |
| pętla iteracji | ta sama: popraw, uruchom przypadki, poproś o uwagi, bez przeglądarki pośrodku; katalogi iteracji można nadal prowadzić w systemie plików |
| optymalizacja opisu | wymaga polecenia `claude -p`, dostępnego tylko w Danaco Code CLI; w Claude.ai pomiń |
| porównanie ślepe | wymaga podagentów; pomiń |
| pakowanie | skrypt `package_skill.py` działa wszędzie, gdzie jest Python i system plików; plik `.skill` użytkownik pobiera |

## 2. Cowork: co się zmienia

W Cowork podagenci są dostępni, więc główny przepływ działa w całości: równoległe przypadki, przebiegi bazowe,
ocena. Jeśli występują poważne problemy z limitami czasu, można uruchamiać zapytania testowe szeregowo.
Poza tym:

- Brak przeglądarki i ekranu: tworząc przeglądarkę wyników, użyj `--static <ścieżka-wyniku>`, żeby zapisać
  samodzielny plik HTML zamiast uruchamiać serwer, a potem zaproponuj odnośnik, który użytkownik może otworzyć.
- Środowisko Cowork zniechęca do tworzenia przeglądarki po testach, więc po przebiegach zawsze ją wygeneruj
  przez `generate_review.py` (a nie własnym HTML) i pokaż człowiekowi przykłady, zanim sam ocenisz wyniki i
  zaczniesz poprawiać skill. Człowiek ma zobaczyć wyniki jak najszybciej.
- Uwagi działają inaczej: bez działającego serwera przycisk „Submit All Reviews” pobiera `feedback.json`
  jako plik. Wczytaj go stamtąd (może być potrzebna prośba o dostęp).
- Pakowanie działa, bo `package_skill.py` potrzebuje tylko Pythona i systemu plików.
- Optymalizacja opisu (`run_loop.py`, `run_eval.py`) działa w Cowork, bo używa `claude -p` przez podproces,
  a nie przeglądarki; zostaw ją na sam koniec, gdy skill jest gotowy i użytkownik się zgadza.

W obu środowiskach do wyniku pętli ewaluacji nie należy stosować polecenia `/skill-test` ani innego skilla
testującego; metoda prowadzi test sama, według kroków z sekcji 5 pliku `SKILL.md` i z `references/evaluation-and-review.md`.

## 3. Aktualizacja istniejącego skilla

Użytkownik może prosić o aktualizację skilla, a nie o stworzenie nowego. Wtedy:

- **Zachowaj pierwotną nazwę.** Zanotuj nazwę katalogu skilla i pole `name` we frontmatterze i używaj ich bez
  zmian. Jeśli zainstalowany skill nazywa się `research-helper`, plik wynikowy to `research-helper.skill`,
  a nie `research-helper-v2`.
- **Skopiuj skill do miejsca zapisywalnego przed edycją.** Ścieżka zainstalowanego skilla może być tylko do
  odczytu. Skopiuj skill do katalogu roboczego, edytuj tam i pakuj z kopii.
- **Przy ręcznym pakowaniu najpierw przygotuj paczkę w katalogu tymczasowym**, potem skopiuj do katalogu
  wynikowego: bezpośredni zapis może się nie udać z powodu uprawnień.
- **Baza porównawcza** dla poprawianego skilla to jego stara wersja: przed edycją zrób migawkę
  (`cp -r <ścieżka-skilla> <workspace>/skill-snapshot/`) i skieruj tam przebieg bazowy (katalog wyników
  `old_skill/outputs/`).

## 4. Pakowanie i przekazanie

Pakowanie paczki do pliku `.skill`:

```bash
python -m scripts.package_skill <katalog-skilla>
```

Skrypt uruchamia się z katalogu programu `skill-creator`. Gdy dostępne jest narzędzie przekazywania plików
użytkownikowi (`present_files`, a w Cowork zdalnym `SendUserFile`), wyślij nim powstały plik `.skill`: karta
pliku pokazuje przycisk „Save skill”, jeśli organizacja użytkownika pozwala na tworzenie skilli, a kliknięcie
instaluje skill w profilu. Gdy żadnego z tych narzędzi nie ma, pomiń ten krok.

## 5. Serwer Danaco: ograniczenia pracy

Na serwerze danaco-nexus obowiązują dodatkowe ograniczenia, wynikające z układu katalogów:

| Ograniczenie | Skutek dla pracy z `skill-creator` |
|---|---|
| `/danaco-nexus/danaco-programs` tylko do odczytu przy pracy | skrypty z `agenci/skill-creator/app` uruchamiasz, ale nie zapisujesz w ich katalogu; wyniki kieruj do `$TMPDIR` albo katalogu projektu |
| pliki tymczasowe w `$TMPDIR` | katalog roboczy `<skill>-workspace/` i plik HTML przeglądu zakładaj tam |
| skille katalogu leżą w `catalog/skills/<nazwa>` | paczka skilla programu Danaco powstaje w tym katalogu, a nie w `~` |
| pełna kontrola standardu | `danaco-skill-test`; `skill-creator waliduj` sprawdza tylko budowę |

Zwróć uwagę, że przepisy w `SKILL.md` operują na katalogu bieżącym (puste środowisko testowe) i nigdy nie
zapisują w katalogu programu.

## 6. Diagnostyka błędów walidacji

| Zgłoszenie | Sprawdź | Poprawka |
|---|---|---|
| nieznany klucz we frontmatterze | czy to jeden z: `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools` | przenieś pole własne do `metadata` |
| `name` odrzucony | małe litery z myślnikami, do 64 znaków, równe nazwie katalogu | popraw nazwę katalogu albo pola |
| `description` odrzucony | do 1024 znaków, brak `<` i `>` | skróć, usuń nawiasy ostre (zapisuj opis jako tekst bez znaczników) |
| opis w kilku wierszach | czytnik MCP czyta frontmatter wierszami | zapisz opis w jednym wierszu, w cudzysłowie |
| skill nie wywołuje się | `description` nie wskazuje sytuacji | dopisz konteksty i zwroty zlecenia (`SKILL.md`, sekcja 4.3) |
| paczka za duża w jednym pliku | `SKILL.md` ponad 500 wierszy | rozdziel na `references/` z odnośnikami |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `skill-creator` · danaco-id-1195 · plik `references/pitfalls-and-environments.md`
