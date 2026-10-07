---
skill: weasel
danaco-id: danaco-id-0915
program: weasel
plik: references/polecenia-i-siec.md
temat: "Polecenia weasel: clone, assets, run, document, dvc, pull, push; które wymagają sieci; kiedy dvc, just albo make; dokumentacja projektu"
---

# Polecenia weasel i dostęp do sieci

**Kiedy czytać ten plik.** Sięgnij po niego, gdy wybierasz podpolecenie `weasel`, planujesz pobranie szablonu lub zasobów z sieci, tworzysz dokumentację projektu albo zastanawiasz się, czy do Twojego zadania lepszy jest `dvc`, `just` lub `make`. Fakty z rejestru (Weasel 1.0, zweryfikowano 2026-10-01) i opisu w skillu `python-nlp-pl`.

## Podpolecenia

| Podpolecenie | Do czego | Sieć |
|---|---|---|
| `clone` | klonuje szablon projektu | tak, z GitHuba |
| `assets` | pobiera zasoby (dane) opisane w `project.yml` | tak |
| `run NAZWA` | uruchamia krok albo przepływ o podanej nazwie | nie |
| `run all` | uruchamia przepływ `all` | nie |
| `document` | tworzy README z opisu projektu | nie |
| `dvc` | tworzy konfigurację DVC | nie |
| `pull`, `push` | pobiera lub wysyła pamięć zdalną | zależnie od konfiguracji |

Wspólna pomoc: `weasel --help` i `weasel PODPOLECENIE --help`.

## Typowy przebieg

```
weasel assets && weasel run all
```

Polecenie wykonuje się w katalogu z `project.yml`: najpierw `assets` pobiera dane, potem `run all` uruchamia przepływ.

## Sieć

- `weasel assets` i `weasel clone` pobierają dane i szablony z sieci (GitHub).
- Na serwerze bez dostępu do sieci te polecenia nie zadziałają; przygotuj zasoby wcześniej i wskaż je jako pliki lokalne.
- `weasel run` działa lokalnie i nie potrzebuje sieci.

## Dokumentacja projektu

- `weasel document` tworzy README z opisu zawartego w `project.yml` (tytuł, opisy kroków).
- Aby README było czytelne, uzupełnij `title` i `help` kroków w pliku `project.yml`.

## DVC

- `weasel dvc` tworzy konfigurację DVC dla projektu.
- Do ogólnego potoku danych z wersjonowaniem użyj `dvc`.
- `weasel` pasuje do projektów opisanych w `project.yml`, zwłaszcza spaCy.

## Kiedy inne narzędzie

| Potrzeba | Narzędzie |
|---|---|
| ogólny potok danych z wersjonowaniem | `dvc` |
| zadania budowy | `just` albo `make` |
| polecenia spaCy (trening, ewaluacja, pakowanie) | `spacy` |
| kroki projektu ML z pomijaniem bez zmian | `weasel` |

## Kolejność poleceń w typowym zadaniu

1. `weasel clone` – pobranie szablonu, jeśli projekt startuje od szablonu.
2. `weasel assets` – pobranie danych opisanych w projekcie.
3. `weasel run all` – wykonanie przepływu; kolejne uruchomienia pomijają kroki bez zmian.
4. `weasel document` – opis projektu w README.
5. `weasel dvc` – konfiguracja DVC, jeśli dane mają być wersjonowane.

## Powiązane programy

- `spacy`: polecenie z podpoleceniem `project`, które korzysta z tej samej idei projektów.
- `just`, `make`: zadania budowy.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `weasel assets` kończy się błędem sieci | brak dostępu do sieci | przygotuj zasoby lokalnie |
| `weasel clone` nie pobiera szablonu | brak dostępu do GitHuba | skopiuj szablon ręcznie |
| README bez opisów | brak `title` i `help` w `project.yml` | uzupełnij opisy |
| polecenie nie widzi projektu | zły katalog | przejdź do katalogu z `project.yml` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `weasel` · danaco-id-0915 · plik `references/polecenia-i-siec.md`
