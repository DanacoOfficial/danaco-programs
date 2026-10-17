---
name: c2patool
description: "Osadza, odczytuje i weryfikuje podpisane kryptograficznie manifesty C2PA (Content Credentials) w JPEG, PNG, WebP, AVIF, MP4 i innych plikach (c2patool 0.27.22): oznaczenie treści z modelu AI (trainedAlgorithmicMedia), łańcuch edycji z rodzicem, weryfikacja Valid, Trusted albo Invalid z własną kotwicą zaufania, manifest osobno (sidecar). Używaj zawsze, gdy grafika, film albo głos z AI idzie do publikacji i ma być oznaczony, gdy trzeba sprawdzić Content Credentials w pliku od klienta albo wykryć zmianę pliku po podpisie. Zwykłe pola autora i praw bez podpisu zapisuje exiftool."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: "danaco-id-0950"
  program: "c2patool"
  dziedzina: "obraz"
  plik: "SKILL.md"
  wersja-programu: "0.27.22"
---

# c2patool

Narzędzie referencyjne standardu C2PA. Manifest to podpisany blok danych (JUMBF) wewnątrz pliku:
kto i czym utworzył treść, jakie były kolejne edycje i jaki jest typ źródła (zdjęcie, grafika,
model AI). Podpis obejmuje skrót danych obrazu, więc każda zmiana bajtów po podpisie jest wykrywana.

## Kiedy `c2patool`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| oznaczenie obrazu lub filmu z AI przed publikacją | `c2patool -m manifest.json` jako ostatni krok |
| sprawdzenie Content Credentials pliku od klienta | `c2patool PLIK` i `trust --trust_anchors` |
| autor, prawa, opis bez podpisu | `exiftool`, `exiv2` |
| widoczny napis „wygenerowano przez AI” na obrazie | `magick` — C2PA jest niewidoczny |
| własny certyfikat testowy | `openssl` (skrypt paczki) |

## Instalacja i wywołanie

| Element | Wartość |
|---|---|
| polecenie | `c2patool` → `/danaco-nexus/danaco-programs/grafika/c2patool/program/c2patool/c2patool` |
| wersja | 0.27.22 (silnik `c2pa-rs` 0.90.22 widoczny w `claim_generator_info`) |
| tryb | CPU, bez okna; podpis i odczyt w dziesiątkach milisekund |
| ustawienia | `--settings plik.toml` albo `$XDG_CONFIG_HOME/c2pa/c2pa.toml` |

```bash
c2patool WEJŚCIE -m manifest.json -o WYJŚCIE -f      # podpis
c2patool PLIK                                        # odczyt (JSON)
c2patool PLIK trust --trust_anchors ca-cert.pem      # odczyt z kotwicą zaufania
# opcja-spoza-pomocy: --trust_anchors — c2patool trust --help
```

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-m PLIK`, `-c JSON` | definicja manifestu z pliku albo z wiersza poleceń |
| `-o PLIK`, `-f` | wynik, nadpisanie istniejącego |
| `-p RODZIC` | poprzednia wersja pliku jako składnik `parentOf` (łańcuch edycji) |
| `--create TYP`, `--update` | intencja „nowa treść” z typem źródła albo manifest aktualizujący |
| `-s` | manifest w osobnym pliku `.c2pa`, oryginał bajtowo nietknięty |
| `--external-manifest PLIK` | walidacja względem zewnętrznego `.c2pa` |
| `--info`, `--tree`, `--certs`, `-d` | podsumowanie, drzewo manifestów, łańcuch certyfikatów PEM, pełny zapis C2PA |
| `-i -o KATALOG` | raport składników (JSON, miniatura) do katalogu |
| `--settings PLIK` | ustawienia TOML, np. bez miniatury w manifeście |
| `trust --trust_anchors PEM` | weryfikacja z własną kotwicą; zmienna `C2PATOOL_TRUST_ANCHORS` |

## Zasady i pułapki

1. **Trzy stany weryfikacji.** `Invalid` — podpis albo skrót danych się nie zgadza; `Valid` —
   kryptograficznie poprawny, wystawca nieznany (`signingCredential.untrusted`); `Trusted` — łańcuch
   do zaufanej kotwicy. Kontrola publikacji wymaga `Trusted`, nie samego `Valid`.
2. **Podpisuj ostatni plik łańcucha.** Każdy enkoder (`magick`, `vips`, `cwebp`, `ffmpeg`) usuwa
   manifest całkowicie (`Error: No claim found`), a zmiana samych metadanych **unieważnia** go:
   sprawdzone 2026-10-10 — `exiftool -Comment=x` na podpisanym JPEG i PNG dał `Invalid`
   (`assertion.dataHash.mismatch`). Metadane (`exiftool`, `exiv2`) zapisuj przed podpisem.
3. **Edycja po podpisie = nowy manifest z rodzicem.** Edytuj, potem `c2patool nowy.jpg -m m2.json
   -p stary.jpg` — wynik ma dwa manifesty i zachowaną historię.
4. **Certyfikat samopodpisany jest odrzucany** (`the certificate was self-signed`). Potrzebne jest CA
   i certyfikat podpisujący; `sign_cert` = leaf, potem CA. Do testów: `scripts/certyfikat-testowy.sh`.
   Klucz testowy nigdy nie podpisuje materiału klienta — u odbiorcy będzie zawsze `untrusted`.
5. **Miniatura w manifeście waży najwięcej.** JPEG 640 px (81 KB) z domyślną miniaturą: manifest
   103 KB, plik 184 KB; bez miniatury (`[builder.thumbnail] enabled = false`) manifest 13 KB.
6. **`--update` z akcjami nie działa w 0.27.22** (`invalid claim content`); z `"assertions": []`
   działa. Zmiany treści opisuj manifestem z `-p`.
7. **Plik bez manifestu** daje `Error: No claim found` i kod ≠ 0 — to wynik, nie awaria.
8. `c2patool ... --info | head` przerywa potok i program zgłasza panikę `Broken pipe` — czytaj całe
   wyjście albo przekieruj do pliku.
9. `c2patool init` pobiera publiczne listy zaufania z sieci; w pracy wewnętrznej wystarczy własna
   kotwica (`trust --trust_anchors`).

## Przepisy

Każdy przepis tworzy testowy łańcuch certyfikatów skryptem paczki i kopiuje zdjęcie z zasobów
serwera.

### 1. Oznaczenie grafiki z AI i weryfikacja z własną kotwicą

```bash przepis
# opcja-spoza-pomocy: --trust_anchors — c2patool trust --help
bash "$SKILL_DIR/scripts/certyfikat-testowy.sh"
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--2IBUMom1I.jpg grafika.jpg
bash "$SKILL_DIR/scripts/manifest.sh" grafika.jpg image/jpeg c2pa.created trainedAlgorithmicMedia > m1.json
c2patool grafika.jpg -m m1.json -o grafika-c2pa.jpg -f > /dev/null
c2patool grafika-c2pa.jpg | jq -r '.validation_state'
c2patool grafika-c2pa.jpg trust --trust_anchors ca-cert.pem | jq -r '.validation_state'
c2patool grafika-c2pa.jpg | grep -o 'trainedAlgorithmicMedia' | head -1
# oczekiwane: Valid
# oczekiwane: Trusted
# oczekiwane: trainedAlgorithmicMedia
```

### 2. Manifest bez miniatury na stronę WWW i podgląd struktury

```bash przepis
# opcja-spoza-pomocy: --trust_anchors — c2patool trust --help
bash "$SKILL_DIR/scripts/certyfikat-testowy.sh"
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--2IBUMom1I.jpg zdj.jpg
bash "$SKILL_DIR/scripts/manifest.sh" zdj.jpg image/jpeg c2pa.created digitalCapture > m1.json
printf '[builder.thumbnail]\nenabled = false\n' > c2pa.toml
c2patool zdj.jpg -m m1.json -o z-miniatura.jpg -f > /dev/null
c2patool zdj.jpg -m m1.json -o z-lekki.jpg -f --settings c2pa.toml > /dev/null
test "$(stat -c %s z-lekki.jpg)" -lt "$(stat -c %s z-miniatura.jpg)" && echo bez-miniatury-mniejszy
c2patool z-lekki.jpg --info > info.txt; grep -o 'Manifest store size' info.txt
c2patool z-lekki.jpg --tree > drzewo.txt; grep -o 'c2pa.actions' drzewo.txt | head -1
# oczekiwane: bez-miniatury-mniejszy
# oczekiwane: Manifest store size
# oczekiwane: c2pa.actions
```

### 3. Edycja po podpisie: enkoder usuwa manifest, nowy manifest z rodzicem

```bash przepis
# opcja-spoza-pomocy: --trust_anchors — c2patool trust --help
bash "$SKILL_DIR/scripts/certyfikat-testowy.sh"
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--6JlGcHl-w.jpg v0.jpg
bash "$SKILL_DIR/scripts/manifest.sh" v1.jpg image/jpeg c2pa.created trainedAlgorithmicMedia > m1.json
bash "$SKILL_DIR/scripts/manifest.sh" v2.jpg image/jpeg c2pa.cropped > m2.json
c2patool v0.jpg -m m1.json -o v1.jpg -f > /dev/null
vips crop v1.jpg v2-surowy.jpg 50 50 400 300
c2patool v2-surowy.jpg 2>&1 | tail -1 || true
c2patool v2-surowy.jpg -m m2.json -p v1.jpg -o v2.jpg -f > /dev/null
c2patool v2.jpg trust --trust_anchors ca-cert.pem | jq -r '"\(.validation_state) manifesty=\(.manifests|length)"'
# oczekiwane: No claim found
# oczekiwane: Trusted manifesty=2
```

Oryginał z AI jest składnikiem `parentOf`, więc
odbiorca widzi pełną historię.

### 4. Wykrycie zmiany pliku po podpisie (także samych metadanych)

```bash przepis
# opcja-spoza-pomocy: --trust_anchors — c2patool trust --help
bash "$SKILL_DIR/scripts/certyfikat-testowy.sh"
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--SDX4KWIbA.jpg obraz.png
bash "$SKILL_DIR/scripts/manifest.sh" obraz.png image/png c2pa.created digitalArt > m1.json
c2patool obraz.png -m m1.json -o podpisany.png -f > /dev/null
cp podpisany.png zmieniony.png
exiftool -q -overwrite_original -Comment="dopisek" zmieniony.png
c2patool zmieniony.png trust --trust_anchors ca-cert.pem > wynik.json
jq -r '.validation_state' wynik.json
grep -o 'assertion.dataHash.mismatch' wynik.json | head -1
# oczekiwane: Invalid
# oczekiwane: assertion.dataHash.mismatch
```

### 5. Manifest osobno (sidecar) i manifest aktualizujący

```bash przepis
# opcja-spoza-pomocy: --trust_anchors — c2patool trust --help
bash "$SKILL_DIR/scripts/certyfikat-testowy.sh"
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--Tn3E5ZtfQ.jpg oryginal.jpg
bash "$SKILL_DIR/scripts/manifest.sh" oryginal.jpg image/jpeg c2pa.created digitalCapture > m1.json
c2patool oryginal.jpg -m m1.json -s -o kopia.jpg -f > /dev/null
cmp oryginal.jpg kopia.jpg && echo obraz-bajtowo-nietkniety
c2patool kopia.jpg --external-manifest kopia.c2pa trust --trust_anchors ca-cert.pem | jq -r .validation_state
c2patool oryginal.jpg -m m1.json -o osadzony.jpg -f > /dev/null
printf '{"claim_generator": "danaco-nexus/1.0", "alg": "es256", "sign_cert": "cert.pem", "private_key": "klucz.pem", "assertions": []}\n' > aktualizacja.json
c2patool osadzony.jpg -m aktualizacja.json --update -o aktualny.jpg -f > /dev/null
c2patool aktualny.jpg trust --trust_anchors ca-cert.pem | jq -r '"aktualizacja \(.validation_state) \(.manifests|length)"'
# oczekiwane: obraz-bajtowo-nietkniety
# oczekiwane: Trusted
# oczekiwane: aktualizacja Trusted 2
```

### 6. Kto podpisał — kontrola certyfikatu niezależnym programem

```bash przepis
# opcja-spoza-pomocy: --trust_anchors — c2patool trust --help
bash "$SKILL_DIR/scripts/certyfikat-testowy.sh"
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/--Jy_8mvs4E.jpg f.jpg
c2patool f.jpg -c '{"claim_generator": "danaco-nexus/1.0", "alg": "es256", "sign_cert": "cert.pem", "private_key": "klucz.pem", "assertions": []}' --create digitalCapture -o s.jpg -f > /dev/null
c2patool s.jpg --certs > lancuch.pem
openssl x509 -in lancuch.pem -noout -subject -enddate
# oczekiwane: CN=Danaco Signer
# oczekiwane: notAfter=
```

`--create TYP` ustawia typ źródła bez pisania listy akcji; `-c` podaje manifest w wierszu poleceń.

## Typowy przepływ publikacji treści z AI

1. Generacja (`sd-cpp`, ComfyUI), retusz, kadr, eksport i kompresja (`cwebp`, `avifenc`, `jpegoptim`).
2. Metadane opisowe (`exiftool`) — jeszcze przed podpisem.
3. `c2patool ... -m` z `c2pa.created` i `trainedAlgorithmicMedia` (kolejne wersje z `-p`), na stronę
   z `--settings` bez miniatury.
4. Kontrola `trust --trust_anchors` = `Trusted`; publikacja bez dalszej obróbki pliku.
Oznaczenie w manifeście nie zastępuje widocznej etykiety, jeśli wymaga jej regulamin kanału lub prawo.

## Wydajność

Pomiary 2026-10-10 na danaco-nexus: podpis JPEG 640 px — 0,36 s razem z odczytem kontrolnym,
odczyt i weryfikacja — kilkadziesiąt ms. Przy wideo czas rośnie z rozmiarem pliku (skrót całych danych).

## Pliki paczki

- `scripts/manifest.sh` — wywołuj, gdy potrzebujesz manifestu z jedną akcją (`TYTUŁ TYP_MIME AKCJA
  [DIGITAL_SOURCE_TYPE]`); wypisuje JSON podpisywany plikami `cert.pem` i `klucz.pem`.
- `scripts/certyfikat-testowy.sh` — uruchom w katalogu roboczym, gdy potrzebujesz łańcucha CA
  i certyfikatu podpisującego do prób (tworzy `cert.pem`, `klucz.pem`, `ca-cert.pem`; argument:
  ważność w dniach).
- `references/slownik-c2pa.md` — czytaj, gdy układasz manifest: pola, wartości `digitalSourceType`,
  nazwy akcji i ograniczenia `--update`.

## Powiązane programy

`exiftool`, `exiv2` (metadane bez podpisu — przed `c2patool`), `openssl` (certyfikaty), `magick`,
`vips`, `cwebp`, `avifenc` (obróbka i kompresja — zawsze przed podpisem), `jq` (odczyt wyniku JSON).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `c2patool` · danaco-id-0950 · plik `SKILL.md`
