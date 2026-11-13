---
skill: audiocpp-audiocpp-gguf
danaco-id: danaco-id-0485
program: audiocpp-audiocpp_gguf
plik: references/conversion-and-quantization.md
temat: "Konwersja wag modeli dźwięku do GGUF: opcje input output type family root, typy kwantyzacji, keep-type, sidecar, specyfikacja rodziny, pamięć i miejsce zapisu"
---

# Konwersja wag do GGUF i kwantyzacja

## Kiedy czytać ten plik

Czytaj go, gdy zamieniasz wagi modelu dźwięku (safetensors, PyTorch) na GGUF dla audio.cpp, gdy wybierasz typ kwantyzacji i porównujesz jakość, gdy konwersja kończy
się błędem specyfikacji rodziny albo gdy planujesz pamięć i miejsce zapisu. Podgląd istniejących plików opisuje `references/package-inspection.md`.

## Składnia

```
audiocpp-audiocpp_gguf --input PLIK --output PLIK.gguf --type TYP --family RODZINA
audiocpp-audiocpp_gguf --input nazwa=PLIK --input nazwa=PLIK --output PAKIET.gguf --type TYP --family RODZINA --root KATALOG_MODELU
audiocpp-audiocpp_gguf --inspect PLIK.gguf
```

Przykłady:

```bash
audiocpp-audiocpp_gguf --input model.safetensors --output model-q8_0.gguf --type q8_0 --family kokoro_tts
audiocpp-audiocpp_gguf --input enc=encoder.safetensors --input dec=decoder.safetensors \
  --output pakiet-q4_k.gguf --type q4_k --family RODZINA --root KATALOG_MODELU
```

Opcji spoza tego pliku nie dopisuj z pamięci; sprawdź `--help`.

## Opcje

| Opcja | Działanie |
|---|---|
| `--input PLIK` lub `--input nazwa=PLIK` | plik wag źródłowych; wielokrotna z nazwami komponentów |
| `--output PLIK` | plik GGUF wynikowy |
| `--type TYP` | typ kwantyzacji |
| `--family RODZINA` | rodzina modelu, wymagająca specyfikacji w `src/model_specs` |
| `--root KATALOG` | katalog modelu źródłowego |
| `--keep-type wzorzec=typ` | zostawia wybrane warstwy w podanym typie, na przykład `f16` |
| `--exclude-prefix PREFIKS` | pomija tensory o danym prefiksie |
| `--sidecar` | dołącza pliki towarzyszące, na przykład tokenizer |
| `--overwrite` | pozwala nadpisać istniejący plik wynikowy |
| `--allow-missing-model-spec` | pozwala na brak specyfikacji rodziny; tylko do prób |
| `--inspect PLIK` | opis pliku GGUF bez konwersji |

## Typy kwantyzacji

Dostępne typy: `orig`, `f16`, `bf16`, `q8_0` oraz rodzina `q2_k` do `q6_k` (w tym `q4_k`).

| Typ | Praktyka |
|---|---|
| `orig` | typ źródłowy bez zmiany |
| `f16`, `bf16` | połowa precyzji, punkt odniesienia do porównań |
| `q8_0` | niemal bez straty jakości |
| `q4_k` | około 3,5 razy mniejszy od f16, z zauważalną, ale zwykle akceptowalną stratą |
| `q2_k` | najmniejszy, największa strata jakości |

Zalecana droga: najpierw `q8_0`, porównaj wynik odsłuchem i metryką, potem schodź do niższych typów. Wrażliwe warstwy zostaw w wyższej precyzji opcją `--keep-type`.

## Specyfikacja rodziny

Rodzina musi mieć specyfikację w `/danaco-nexus/danaco-programs/audio/audio-cpp/src/model_specs/RODZINA.json`. Bez niej program zatrzymuje konwersję. Opcja
`--allow-missing-model-spec` wyłącznie do prób przekazuje decyzję wykonawcy, bo wynik może nie ładować się w audio.cpp. Układ plików pakietu wynikowego opisuje
`src/docs/models/RODZINA.md` (tabela "Model directory").

## Pamięć i miejsce zapisu

- Konwersja dużego modelu potrzebuje pamięci rzędu rozmiaru wag w pełnej precyzji; sprawdź `free -g` przed uruchomieniem.
- Wynik zapisuj w katalogu projektu albo w `$TMPDIR`. Katalog `/danaco-nexus/danaco-programs/models` wymaga uprawnień grupy zapisu i nie jest miejscem prób.
- Plik wynikowy duży, więc sprawdź wolne miejsce (`df -h`) w miejscu zapisu przed startem.
- Nie nadpisuj istniejących wag bez wyraźnego polecenia; `--overwrite` stosuj świadomie.

## Kontrola po konwersji

1. Opisz plik wynikowy (`--inspect`): liczba tensorów, rodzina specyfikacji, typ.
2. Porównaj rozmiar z oczekiwanym dla typu.
3. Uruchom krótkie zadanie modelem poleceniem `audiocpp-audiocpp_cli` i odsłuchaj wynik.
4. Zapisz w raporcie typ, rozmiar, rodzinę i wynik porównania jakości.

## Wagi na serwerze

Na serwerze nie ma innych wag źródłowych niż pakiet MiniMax Music 3 (już w GGUF) oraz pakiety lektora. Zlecenie konwersji wymaga więc dostarczenia oryginalnych wag
i specyfikacji rodziny; bez nich program nie ma czego konwertować.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `audiocpp-audiocpp-gguf` · danaco-id-0485 · plik `references/conversion-and-quantization.md`
