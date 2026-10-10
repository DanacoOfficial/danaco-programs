---
skill: python-tlumacz
danaco-id: danaco-id-0443
program: python-tlumacz
plik: references/api-argostranslate.md
temat: "API modułu argostranslate.translate w środowisku python-tlumacz: funkcje, klasy, hipotezy, tłumaczenie akapitów, ustawienia ARGOS_*, błędy"
---

# API Argos Translate w środowisku python-tlumacz

## Kiedy czytać ten plik

Czytaj go, gdy piszesz własny skrypt tłumaczący i potrzebujesz czegoś więcej niż `translate(tekst, 'pl', 'en')`:
alternatywnych hipotez, jednego obiektu tłumaczenia użytego wielokrotnie, sprawdzenia dostępnych języków, własnego
podziału na akapity albo zmiany ustawień silnika. Opis powstał z lektury kodu zainstalowanych modułów
`argostranslate.translate`, `argostranslate.settings` i `argostranslate.argospm` (Argos Translate 1.11).

## Spis treści

1. Funkcje modułu translate
2. Języki: Language i get_installed_languages
3. Obiekt tłumaczenia: translate i hypotheses
4. Droga tekstu: akapity, zdania, partie
5. Rodzaje tłumaczeń w module
6. Ustawienia środowiska
7. Błędy i jak je obsłużyć
8. Wzorce użycia

## 1. Funkcje modułu translate

Import: `import argostranslate.translate as translate`.

| Funkcja | Wynik | Uwagi |
|---|---|---|
| `translate(q, from_code, to_code)` | tekst przetłumaczony | wygodne dla jednego tekstu, za każdym razem szuka obiektu tłumaczenia |
| `get_translation_from_codes(from_code, to_code)` | obiekt tłumaczenia | użyj go wielokrotnie, zamiast wołać `translate` w pętli |
| `get_language_from_code(code)` | `Language` albo `None` | `None`, gdy języka nie zainstalowano |
| `get_installed_languages()` | lista `Language` | wynik zapamiętany (`lru_cache`); angielski jest pierwszy, reszta według nazwy |
| `load_installed_languages()` | to samo | przestarzałe od 1.2, używaj `get_installed_languages` |

Kody są dwuliterowe (ISO 639-1): `pl`, `en`. Na serwerze są tylko te dwa języki.

## 2. Języki: Language i get_installed_languages

Obiekt `Language` ma pola `code` i `name` oraz listy `translations_from` i `translations_to`. Metoda
`get_translation(to)` zwraca pierwsze tłumaczenie z tego języka na `to` albo `None`.

```python
import argostranslate.translate as translate

for jezyk in translate.get_installed_languages():
    print(jezyk.code, jezyk.name)
```

Dla każdego zainstalowanego języka istnieje też tłumaczenie tożsamościowe: `get_translation_from_codes("pl", "pl")`
zwraca obiekt, który oddaje tekst bez zmian. Gdy brak bezpośredniego tłumaczenia, moduł składa je łańcuchowo przez język
pośredni (tłumaczenie złożone). Przy samej parze pl i en nie jest to potrzebne.

## 3. Obiekt tłumaczenia: translate i hypotheses

Obiekt zwracany przez `get_translation_from_codes` ma dwie metody tłumaczące.

| Metoda | Wynik |
|---|---|
| `translate(input_text)` | najlepsze tłumaczenie jako `str` (pierwsza z hipotez) |
| `hypotheses(input_text, num_hypotheses=4)` | lista obiektów `Hypothesis` |

`Hypothesis` ma pola `value` (tekst) i `score` (suma ocen partii). Wyższa ocena oznacza lepszą hipotezę: tłumaczenia złożone
sortują je malejąco. Hipotezy przydają się do wyboru wariantu zdania krytycznego (na przykład z pominięciem
niepożądanego terminu).

```python
tlumaczenie = translate.get_translation_from_codes("pl", "en")
for hipoteza in tlumaczenie.hypotheses("Faktura została wysłana wczoraj.", 3):
    print(round(hipoteza.score, 2), hipoteza.value)
```

Metody statyczne `ITranslation.split_into_paragraphs(tekst)` i `ITranslation.combine_paragraphs(lista)` dzielą tekst po
znaku nowej linii i składają go z powrotem. Wywołanie `split_into_paragraphs('a\nb\n')` zwraca `['a', 'b', '']`:
końcowy znak nowej linii daje pusty akapit.

## 4. Droga tekstu: akapity, zdania, partie

1. Tekst jest dzielony po `\n` na akapity, a każdy akapit przetwarzany osobno.
2. Akapit jest dzielony na zdania sentencizerem wybranym zmienną `ARGOS_CHUNK_TYPE` (na serwerze `MINISBD`).
3. Zdania są tokenizowane i tłumaczone w partiach przez CTranslate2: wiązka `max(num_hypotheses, ARGOS_BEAM_SIZE)`,
   typ partii `tokens`, rozmiar `ARGOS_BATCH_SIZE`, kara za długość 0,2, zastępowanie słów nieznanych modelowi.
4. Tokeny są składane w tekst, a na początku usuwana jest spacja dodana przez tokenizator.
5. Akapity są łączone znakiem `\n`, a z początku wyniku obcinane są wszystkie znaki nowej linii.

Konsekwencje: układ wierszy jest zachowany, początkowe puste wiersze znikają, a zdania są tłumaczone niezależnie od siebie.
Model translatora CTranslate2 ładuje się leniwie przy pierwszym tłumaczeniu danego obiektu, dlatego pierwsze wywołanie
w procesie trwa około 2 s, a kolejne są szybkie.

## 5. Rodzaje tłumaczeń w module

| Klasa | Zastosowanie |
|---|---|
| `PackageTranslation` | tłumaczenie lokalnym modelem pakietu; to ono działa na serwerze |
| `CachedTranslation` | opakowanie z pamięcią akapitów z poprzedniego wywołania; działa dla wszystkich zainstalowanych par |
| `IdentityTranslation` | język na ten sam język, oddaje tekst bez zmian |
| `CompositeTranslation` | łańcuch dwóch tłumaczeń przez język pośredni |
| `RemoteTranslation`, `FewShotTranslation` | usługi zewnętrzne (LibreTranslate, model OpenAI); wysyłają tekst poza serwer, nie używać |

Pamięć `CachedTranslation` zawiera akapity z ostatniego wywołania. Pomaga przy wielokrotnym tłumaczeniu prawie tego
samego tekstu, na przykład dokumentu z niewielką zmianą na końcu. Nie zastępuje własnego słownika zdań w przetwarzaniu
wsadowym, który robi `scripts/tlumacz-wsadowo.py`.

## 6. Ustawienia środowiska

Moduł `argostranslate.settings` czyta zmienne środowiska przy imporcie, więc ustaw je przed `import`.

| Atrybut | Zmienna | Domyślnie na serwerze |
|---|---|---|
| `device` | `ARGOS_DEVICE_TYPE` | `cpu` (ustawia opakowanie) |
| `chunk_type` | `ARGOS_CHUNK_TYPE` | `MINISBD` (ustawia opakowanie) |
| `package_data_dir` | `ARGOS_PACKAGES_DIR` | `/danaco-nexus/danaco-programs/modele/dokumenty/argos-translate` (ustawia opakowanie) |
| `beam_size` | `ARGOS_BEAM_SIZE` | 4 |
| `batch_size` | `ARGOS_BATCH_SIZE` | 32 |
| `inter_threads` | `ARGOS_INTER_THREADS` | 1 |
| `intra_threads` | `ARGOS_INTRA_THREADS` | 0 |
| `compute_type` | `ARGOS_COMPUTE_TYPE` | `auto` |

Zmienna środowiska ma pierwszeństwo przed plikiem `settings.json` w katalogu konfiguracji. Import `settings` tworzy katalogi
danych, konfiguracji i pamięci podręcznej według `XDG_DATA_HOME`, `XDG_CONFIG_HOME` i `XDG_CACHE_HOME`. Zgodnie z zasadami
serwera nie zapisuje się w katalogu domowym: przy `Permission denied` w `~/.local` lub `~/.config` ustaw te zmienne na
katalog w `$TMPDIR`. Zmiennej `ARGOS_MODEL_PROVIDER` nie zmieniaj: wartości `LIBRETRANSLATE` i `OPENAI` kierują tekst
do usług zewnętrznych.

## 7. Błędy i jak je obsłużyć

| Sytuacja | Zachowanie | Obsługa |
|---|---|---|
| kod języka niezainstalowany w `get_translation_from_codes` | `AttributeError`, bo `get_language_from_code` zwraca `None` | sprawdź kod przez `get_language_from_code` przed użyciem |
| brak par języków | `get_translation` zwraca `None` | sprawdź wynik na `None` |
| tekst pusty | pusty wynik | pomiń puste wiersze przed tłumaczeniem |
| znaczniki Markdown lub HTML w tekście | rozjechane znaczniki | tłumacz czysty tekst |
| `Permission denied` w katalogu domowym | import `settings` próbuje utworzyć katalogi | ustaw zmienne `XDG_*` |

## 8. Wzorce użycia

Sprawdzenie języków przed tłumaczeniem:

```python
zrodlowy = translate.get_language_from_code("pl")
docelowy = translate.get_language_from_code("en")
if zrodlowy is None or docelowy is None:
    raise SystemExit("język nie jest zainstalowany")
tlumaczenie = zrodlowy.get_translation(docelowy)
```

Tłumaczenie listy zdań jednym obiektem, z zachowaniem pustych wierszy:

```python
wyniki = [tlumaczenie.translate(zdanie) if zdanie.strip() else "" for zdanie in zdania]
```

Gotowa wersja z liczeniem unikalnych zdań i czasu: `scripts/tlumacz-wsadowo.py`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-tlumacz` · danaco-id-0443 · plik `references/api-argostranslate.md`
