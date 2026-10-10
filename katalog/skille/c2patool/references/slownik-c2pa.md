---
skill: c2patool
danaco-id: danaco-id-0950
program: c2patool
plik: references/slownik-c2pa.md
temat: "Słownik manifestu C2PA: typy źródła i akcje"
---
# Słownik manifestu C2PA: typy źródła i akcje

Kiedy czytać ten plik: gdy układasz manifest JSON dla `c2patool` i musisz wybrać wartość
`digitalSourceType` (skąd pochodzi treść) albo nazwę akcji w `c2pa.actions` (co zrobiono z plikiem).

## Pola manifestu tworzącego

| Pole | Znaczenie |
|---|---|
| `claim_generator` | nazwa i wersja narzędzia, które składa manifest (`danaco-nexus/1.0`) |
| `title` | nazwa pliku albo materiału |
| `format` | typ MIME wyniku (`image/jpeg`, `image/png`, `image/webp`, `image/avif`, `video/mp4`) |
| `alg` | algorytm podpisu zgodny z kluczem (`es256` dla P-256) |
| `sign_cert` | plik PEM: certyfikat podpisujący, a za nim certyfikaty pośrednie (bez samopodpisanego leaf) |
| `private_key` | klucz prywatny PEM do `sign_cert` |
| `assertions` | lista asercji; najważniejsza `c2pa.actions` z listą `actions` |

Ścieżki w `sign_cert` i `private_key` są liczone względem katalogu bieżącego.

## `digitalSourceType` (słownik IPTC)

Pełny URI: `http://cv.iptc.org/newscodes/digitalsourcetype/<wartość>`.

| Wartość | Kiedy |
|---|---|
| `trainedAlgorithmicMedia` | cała treść z modelu generatywnego (sd-cpp, ComfyUI, synteza mowy, awatar) |
| `compositeWithTrainedAlgorithmicMedia` | zdjęcie lub nagranie z elementami z modelu (zamiana twarzy, wypełnienie generatywne) |
| `algorithmicMedia` | treść algorytmiczna bez uczenia maszynowego (grafika proceduralna) |
| `digitalCapture` | zdjęcie albo nagranie z urządzenia, bez udziału modelu |
| `digitalArt` | grafika cyfrowa wykonana ręcznie |
| `composite` | kompozycja z kilku źródeł bez udziału modelu |
| `dataDrivenMedia` | wizualizacja danych (wykres, pulpit) |

## Akcje `c2pa.actions`

| Akcja | Kiedy |
|---|---|
| `c2pa.created` | pierwsze powstanie treści (manifest tworzący, z `digitalSourceType`) |
| `c2pa.opened` | otwarcie istniejącego składnika do edycji |
| `c2pa.edited` | edycja ogólna |
| `c2pa.color_adjustments` | korekta barwy i tonów |
| `c2pa.cropped` | kadrowanie |
| `c2pa.resized` | zmiana rozmiaru |
| `c2pa.filtered` | filtr lub efekt |
| `c2pa.placed` | wstawienie innego składnika (logo, element) |
| `c2pa.published` | publikacja |

Manifest aktualizujący (`--update`) opisuje zmiany nieredakcyjne. W `c2patool` 0.27.22 manifest
`--update` z listą `actions` kończy się `invalid claim content`; z pustą listą `"assertions": []`
działa (sprawdzone 2026-10-10: stan `Trusted`, dwa manifesty). Edycję treści (kadr, kolor) zapisuj
jako nowy manifest z rodzicem `-p` i akcjami z tabeli powyżej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `c2patool` · danaco-id-0950 · plik `references/slownik-c2pa.md`
