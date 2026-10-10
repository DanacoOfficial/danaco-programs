---
name: phonemize
description: "Fonemizator phonemizer 3.3.2 (fork z backendem espeak) zamienia całe pliki tekstu na fonemy IPA w ponad 100 językach, także po polsku (-l pl), z separatorami głosek i słów, akcentem, zachowaną interpunkcją i tekstem źródłowym obok. Używaj zawsze, gdy trzeba przygotować dane do syntezy mowy albo trenowania modelu TTS, porównać wymowę wielu wierszy naraz, policzyć głoski albo zbudować słownik wymowy z listy słów. Pojedyncze zdanie, nagranie i SSML obsłuży espeak-ng, a identyfikatory fonemów modelu Piper – piper_phonemize."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0517
  program: phonemize
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "phonemizer-fork 3.3.2"
---

# phonemize: tekst na fonemy IPA wiersz po wierszu

`phonemize` to wiersz poleceń biblioteki phonemizer (pakiet `phonemizer-fork` 3.3.2) w środowisku
syntezy mowy `dzwiek/glos` (`/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko`). Polecenie w
`/danaco-nexus/danaco-programs/bin` jest dowiązaniem do skryptu tego środowiska. Backend `espeak`
korzysta z systemowej biblioteki `libespeak-ng.so.1` (eSpeak NG 1.52.0), więc fonemy są te same co
w `espeak-ng --ipa` i w lektorze Piper — różni się tylko postać wyniku: phonemize przetwarza całe
pliki, wiersz na wiersz, i pozwala ustawić separatory.

## Kiedy phonemize, a kiedy inny program

| Zadanie | Program |
|---|---|
| fonemy wielu wierszy z separatorami głosek i słów, dane dla TTS | `phonemize` (ten skill) |
| IPA jednego zdania, nagranie, SSML, wejście `[[…]]` | `espeak-ng` |
| identyfikatory fonemów modelu Piper (JSON z `phoneme_ids`) | `piper_phonemize` (opisany w skillu `piper`) |
| naturalny lektor | `piper`, `python-lektor-voxcpm` |

## Opcje sprawdzone na serwerze

| Opcja | Działanie |
|---|---|
| `-l pl` | język; bez niej `en-us` i polski tekst dostaje angielską wymowę. Lista: `phonemize -b espeak -L` |
| `-b espeak` | backend (domyślny); `espeak-mbrola` i `festival` nie działają (brak programów), `segments` wymaga własnego pliku reguł |
| `-p ' '`, `-w ' \| '` | separator głosek i słów; muszą się różnić, inaczej `fatal error: illegal separator` |
| `--strip` | bez końcowych separatorów |
| `--with-stress` | zostawia znaki akcentu `ˈ ˌ` (domyślnie usuwane) |
| `--preserve-punctuation` | zostawia interpunkcję (domyślnie usuwana) |
| `--prepend-text` | przed fonemami wypisuje tekst źródłowy i separator ` \| ` |
| `--preserve-empty-lines` | zachowuje puste wiersze, więc numer wiersza wyniku = numer wiersza wejścia |
| `--tie` | łącznik w głoskach wieloliterowych (`t͡s`); nie łączy się z `-p` |
| `--language-switch remove-flags` | usuwa znaczniki `(en)` przy słowach czytanych po angielsku |
| `-j N` | równoległe zadania |
| `-o PLIK` | zapis do pliku zamiast stdout |
| `-q` | bez ostrzeżeń na stderr |

`-V` (wersja) kończy się błędem `PackageNotFoundError: phonemizer` — pakiet nazywa się
`phonemizer-fork`. Wersję podaje Python środowiska (przepis niżej).

## Przepisy

**Fonemy z separatorami głosek i słów**

```bash przepis
echo 'Dzień dobry' | phonemize -l pl -b espeak -p ' ' -w ' | ' --strip -q
# oczekiwane: dʑ ɛ ɲ | d ɔ b r ɨ
```

**Plik wiersz na wiersz z tekstem źródłowym i akcentem**

```bash przepis
printf 'Dzień dobry\nZażółć gęślą jaźń\n' > teksty.txt
phonemize -l pl --strip --with-stress --prepend-text -q teksty.txt -o fonemy.txt
cat fonemy.txt
# oczekiwane: Zażółć gęślą jaźń | zˈaʒuwdʑ ɡˈɛɲɕlɔ̃ jˈaʑɲ
```

**Zachowana interpunkcja i puste wiersze (wyrównanie z plikiem źródłowym)**

```bash przepis
printf 'Ala ma kota, psa!\n\nFirma Danaco.\n' > zdania.txt
phonemize -l pl --preserve-punctuation --preserve-empty-lines -q zdania.txt > wynik.txt
wc -l < wynik.txt
sed -n 3p wynik.txt
# oczekiwane: 3
# oczekiwane: firma danatsɔ.
```

**Wersja programu**

```bash przepis
/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python -c 'import importlib.metadata as m; print(m.version("phonemizer-fork"))'
# oczekiwane: 3.3.2
```

**Wiele wierszy równolegle**

```bash przepis
seq 1 200 | sed 's/.*/Zdanie numer & do fonemizacji./' > duzo.txt
phonemize -l pl -j 4 -q duzo.txt | wc -l
# oczekiwane: 200
```

## Pułapki

- Bez `-l pl` tekst jest czytany po angielsku (`en-us`), bez błędu — zawsze podawaj język.
- Słowa uznane przez eSpeak za angielskie dostają znaczniki `(en)…(pl)` (polityka `keep-flags`);
  do danych treningowych dodaj `--language-switch remove-flags` albo `remove-utterance`.
- Liczby, kwoty i skróty są rozwijane regułami eSpeak („12,50 zł” → „przecinek … zet eł”). Normalizuj
  tekst przed fonemizacją; tabelę typowych odczytów ma skill `espeak-ng`.
- `--tie` i `-p` wykluczają się; separatory `-p`, `-w`, `-s` muszą być różne.
- eSpeak potrafi połączyć albo pominąć słowa; `--words-mismatch warn` wypisze takie wiersze,
  `remove` je usunie.
- 500 krótkich zdań z `-j 4` trwa około 2,2 s (10.10.2026, serwer mocno obciążony); start programu to
  około 0,7 s, więc fonemizuj pliki, a nie pojedyncze wiersze w pętli.
- Polecenie pochodzi ze środowiska `dzwiek/glos` jako zależność innego programu; przy przebudowie tego
  środowiska sprawdź, czy `phonemize` nadal istnieje (`command -v phonemize`).

## Ilustracje (bez uruchamiania w teście)

```bash
phonemize -l pl -b espeak -p ' ' -w ' | ' --strip korpus.txt -o fonemy.txt
phonemize -l de -q <<< 'Guten Tag'                      # inne języki: lista phonemize -b espeak -L
phonemize -l pl --tie -q <<< 'Ala ma kota'               # głoski wieloliterowe z łącznikiem
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `phonemize` · danaco-id-0517 · plik `SKILL.md`
