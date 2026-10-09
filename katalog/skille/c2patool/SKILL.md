---
name: c2patool
description: "c2patool — tworzenie, osadzanie i odczyt manifestów C2PA (Content Credentials / Coalition for Content Provenance and Authenticity) na serwerze Danaco Nexus — oznaczanie obrazu, wideo lub dźwięku jako wygenerowanego lub zmienionego przez AI, budowa łańcucha pochodzenia treści, weryfikacja integralności pliku. Sięgaj po ten skill zawsze, gdy materiał (obraz z sd-cpp/ComfyUI, film z awatarem, dźwięk syntetyczny) trafia do publikacji i trzeba go oznaczyć jako treść syntetyczną/wspomaganą AI zgodnie z dobrą praktyką transparentności, albo gdy trzeba sprawdzić, czy odebrany plik ma nienaruszony manifest pochodzenia. Uczy też weryfikacji z kotwicą zaufania (Valid vs Trusted), łańcucha edycji z rodzicem (-p) i podpisu WebP/AVIF bez miniatury."
---

# c2patool — manifesty C2PA (Content Credentials)

## 1. Do czego służy i kiedy sięgać

`c2patool` to oficjalne narzędzie referencyjne Coalition for Content Provenance and Authenticity (C2PA, standard wspierany m.in. przez Adobe, Microsoft, BBC) do pracy z **manifestami pochodzenia treści** — kryptograficznie podpisanymi metadanymi osadzonymi w pliku (obraz, wideo, dźwięk, PDF), które opisują: kto/co stworzyło plik, jakim narzędziem, czy był edytowany, i — najważniejsze dla pracy z AI — **jaki jest cyfrowy typ źródła treści** (`digitalSourceType`: np. `trainedAlgorithmicMedia` dla treści z modelu generatywnego).

**Do czego to praktycznie służy w pracy Nexusa**:
- **oznaczanie treści syntetycznej przed publikacją** — obraz z `sd-cpp`/`comfyui`, film z awatarem (`facefusion`/`latentsync`/`python-awatar-fasterlp`), głos syntetyczny — dobra praktyka transparentności wobec odbiorcy, a w części jurysdykcji także wymóg prawny,
- **budowa łańcucha edycji** (ingredient chain) — manifest „update” dołączony do pliku już oznaczonego pokazuje kolejne etapy obróbki (np. „wygenerowano AI” → „poprawiono kolor” → „dodano logo”),
- **weryfikacja integralności** odebranego pliku — czy manifest jest wciąż ważny, czy dane obrazu/dźwięku nie zostały zmienione po podpisaniu,
- **odczyt pochodzenia** pliku otrzymanego od klienta/partnera — czy ma manifest C2PA, co mówi o jego historii.

**Mocne strony**: pełna implementacja specyfikacji C2PA w jednym binarnym narzędziu CLI, obsługuje obraz/wideo/audio/PDF, wbudowana walidacja kryptograficzna przy każdym odczycie, tryb sidecar (manifest osobno, gdy nie chcesz modyfikować oryginalnego pliku), raport składników (ingredient).

**Kiedy NIE używać i czym zastąpić**:
- **Zwykłe metadane pliku** (autor, data, prawa autorskie bez podpisu kryptograficznego) → `exiftool` — C2PA to coś więcej niż metadane: to podpisany kryptograficznie manifest z weryfikowalnym łańcuchem zaufania, nie zwykłe pole tekstowe.
- **Widoczny znak wodny na obrazie** (wizualne oznaczenie „AI” na materiale) → to osobna decyzja projektowa (np. dopisek w `resvg`/ImageMagick) — C2PA jest niewidoczny w samym obrazie, działa jako metadana do odczytu maszynowego/w interfejsie platformy, nie zastępuje widocznego oznaczenia, jeśli takie jest wymagane.
- **Dalsza edycja/re-eksport pliku po oznaczeniu** → uważaj: wiele narzędzi (patrz krytyczna pułapka w sekcji 5) **całkowicie usuwa manifest C2PA przy re-zapisie**, zamiast go unieważnić — jeśli plik ma zachować manifest przez cały łańcuch produkcji, oznaczaj C2PA **na samym końcu**, po wszystkich innych edycjach.
- **Sprawdzenie, czy plik jest w ogóle obrazem/ma sensowną strukturę** → `ffprobe9`/`magick identify` — c2patool skupia się na manifeście, nie na ogólnej diagnostyce formatu.

## 2. Uruchamianie na serwerze Nexusa

Polecenie `c2patool` jest w `PATH` przez `/danaco-nexus/danaco-programs/bin/c2patool`. Katalog programu: `/danaco-nexus/danaco-programs/grafika/c2patool/program`. Wersja: **0.27.22** (silnik `org.contentauth.c2pa_rs` 0.90.22, widoczny w polu `claim_generator_info` każdego wygenerowanego manifestu). Licencja: projekt Content Authenticity Initiative (Adobe i społeczność) publikowany jako otwarte oprogowanie na podwójnej licencji **MIT / Apache-2.0** (standardowe dla ekosystemu Rust, do którego należy `c2pa-rs`) — komercyjnie wolne; brak dołączonego pliku LICENSE w tej konkretnej instalacji binarnej.

Praca bezokienna, tylko CPU, operacje trwają dziesiątki milisekund. **Wymaga certyfikatu i klucza prywatnego do podpisywania** (sekcja 3) — c2patool nie generuje ich sam (poza `trust`, które zarządza listą zaufanych wystawców, nie własnym kluczem). Ustawienia domyślne czytane są z `$XDG_CONFIG_HOME/c2pa/c2pa.toml` — w piaskownicy zadania warto jawnie wskazać `--settings` na plik w katalogu roboczym, żeby nie polegać na współdzielonym stanie w `$HOME`. Komenda `c2patool init trust` próbuje pobrać oficjalne listy zaufania z sieci — **w piaskownicy bez bezpośredniego dostępu do internetu ten krok się nie powiedzie**; do pracy wewnętrznej (własny certyfikat testowy/firmowy) nie jest to konieczne.

## 3. Przegląd opcji istotnych w praktyce

**Podpisywanie (tworzenie/osadzanie manifestu)**:
- `c2patool PLIK -m manifest.json -o wyjście -f` — osadza manifest opisany w JSON, `-f` nadpisuje istniejący plik wyjściowy.
- Manifest JSON wymaga (sprawdzone w próbie): `claim_generator`, `title`, `format` (typ MIME), `assertions` (lista, kluczowa `c2pa.actions` z polem `action` i opcjonalnym `digitalSourceType`), `alg` (algorytm podpisu, np. `es256`), `sign_cert` (ścieżka do pliku z łańcuchem certyfikatów PEM) i `private_key` (ścieżka do klucza prywatnego PEM).
- **Certyfikat podpisujący nie może być samopodpisany** — c2patool odrzuca certyfikat, którego wystawca (issuer) to ten sam podmiot co temat (subject), z błędem `the certificate was self-signed`. Potrzebny jest przynajmniej dwupoziomowy łańcuch: własny urząd certyfikacji (CA) podpisujący certyfikat sygnujący, oba w jednym pliku `sign_cert` (leaf + CA, w tej kolejności) — pełna procedura w `references/certyfikat-testowy.md`.
- `-c, --config` — manifest jako string JSON wprost w wierszu poleceń zamiast pliku `-m`.
- `--create <TYP>` — ustawia intencję „nowa treść” z podanym typem źródła cyfrowego (np. `digitalCapture`, `empty`) zamiast pełnego manifestu assertions.
- `--update` — manifest aktualizujący istniejący plik (dopisuje kolejny wpis w łańcuchu, np. „edycja koloru” po wcześniejszym „wygenerowano AI”), wyklucza się z `--create`. **Nieprzetestowane pomyślnie w tej wersji** — w próbie zwracało `Error: embedding manifest / invalid claim content` z manifestem w kształcie identycznym jak przy tworzeniu; pełny opis próby i obejście w `references/certyfikat-testowy.md`.
- `-p, --parent PLIK` — wskazuje plik rodzicielski (poprzednią wersję) przy budowaniu łańcucha ingredient.
- `-s, --sidecar` — zapisuje manifest jako osobny plik `.c2pa` obok, zamiast osadzać w oryginale (dobre, gdy format docelowy nie wspiera osadzania albo nie chcesz modyfikować bajtów oryginału).
- `-r, --remote URL` — osadza w pliku tylko odnośnik do manifestu hostowanego zdalnie, zamiast pełnych danych (mniejszy narzut w samym pliku).

**Odczyt i diagnostyka**:
- `c2patool PLIK` (bez `-m`) — wypisuje pełny manifest jako JSON na stdout, z sekcją `validation_status` (lista problemów, pusta = brak zastrzeżeń) i `validation_state` (`Valid`/`Invalid`).
- `-d, --detailed` — pełniejszy format C2PA (więcej pól technicznych).
- `--info` — skrócone podsumowanie: rozmiar manifestu, procent rozmiaru pliku, liczba manifestów, lista problemów walidacji — **najszybsza bramka jakości w skrypcie**.
- `--tree` — diagram drzewa manifestu/asercji, czytelny podgląd struktury bez parsowania JSON.
- `--certs` — wypisuje łańcuch certyfikatów PEM użytych do podpisu (do kontroli, kto faktycznie podpisał plik).
- `-i, --ingredient` (z `-o KATALOG`) — zapisuje pełny raport składników (JSON + miniatura) do katalogu, przydatne przy audycie łańcucha pochodzenia bardziej złożonego materiału.
- `--no_signing_verify` — pomija automatyczną weryfikację podpisu zaraz po podpisaniu (szybsze, ale bez natychmiastowej kontroli — nie zalecane w automatyzacji bez osobnego kroku weryfikacji).

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Testy w `c2patool/proby/`: własny testowy łańcuch certyfikatów (CA + certyfikat sygnujący, ES256/P-256, wyłącznie do testów — **nigdy nie używaj kluczy testowych do podpisywania materiału produkcyjnego**), mały PNG 300×200 wygenerowany przez `magick`.

**1. Próba podpisania certyfikatem samopodpisanym (oczekiwane odrzucenie)**
```
c2patool test.png -m manifest.json -o wynik.png -f
```
Z `sign_cert` wskazującym na certyfikat samopodpisany: `Error: embedding manifest / Caused by: the certificate was self-signed`. To **oczekiwane i prawidłowe zachowanie zabezpieczające** — C2PA wymaga realnego łańcucha zaufania, nie akceptuje najprostszego możliwego certyfikatu testowego.

**2. Podpisanie manifestem z dwupoziomowym łańcuchem certyfikatów (własny CA testowy)**
```
c2patool test.png -m manifest.json -o wynik.png -f
```
(`sign_cert` = konkatenacja `leaf-cert.pem` + `ca-cert.pem`). Wynik: 27 ms, plik wyjściowy z osadzonym manifestem, JSON zwrotny z `signature_info` (`alg: Es256`, `common_name: Danaco Nexus Signer`) i `validation_status` zawierającym `signingCredential.untrusted` — **to nie błąd, to oczekiwana informacja**: nasz testowy CA nie jest na żadnej ogólnodostępnej liście zaufania, więc podpis jest kryptograficznie poprawny, ale „nieznany” walidatorowi. Do materiałów produkcyjnych potrzebny jest certyfikat od zaufanego wystawcy (patrz sekcja 5).

**3. Manifest z jawnym oznaczeniem treści generowanej przez AI**
```json
"assertions": [{ "label": "c2pa.actions", "data": { "actions": [
  { "action": "c2pa.created", "digitalSourceType": "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia" }
]}}]
```
To pole `digitalSourceType` z kontrolowanym słownikiem IPTC jest kluczowe do zgodnego ze standardem oznaczenia treści syntetycznej — `trainedAlgorithmicMedia` dla obrazu/wideo/audio z modelu generatywnego (sd-cpp, ComfyUI, awatary). Pełna lista wartości w `references/certyfikat-testowy.md` (sekcja „Słownik digitalSourceType”).

**4. Odczyt manifestu z podpisanego pliku**
```
c2patool wynik.png
```
Wynik: 11 ms, pełny JSON z tytułem, listą asercji, informacją o podpisie. Bramka jakości w skrypcie: `python3 -c "import json,sys; d=json.load(sys.stdin); assert d['validation_state']=='Valid'"`.

**5. Szybkie podsumowanie do logów/automatyzacji**
```
c2patool wynik.png --info
```
Wynik: `Manifest store size = 38607 (88.15% of file size 43797)` — na bardzo małym pliku testowym narzut manifestu (certyfikaty + miniatura + struktura JUMBF) jest ogromny procentowo; **na plikach produkcyjnej wielkości (setki KB–kilka MB) ten sam narzut to ułamek procenta** — nie ekstrapoluj z małych plików testowych przy planowaniu rozmiaru.

**6. Diagram struktury manifestu**
```
c2patool wynik.png --tree
```
Czytelny widok: `Asset:wynik.png, Manifest:urn:c2pa:...` → `Assertion:c2pa.actions.v2` — szybki podgląd bez parsowania JSON, dobry do logów diagnostycznych czytanych przez człowieka.

**7. Manifest jako plik osobny (sidecar), bez modyfikacji oryginału**
```
c2patool test.png -m manifest.json -s -o wynik-sidecar.png -f
```
Wynik: dwa pliki — `wynik-sidecar.png` (kopia z odnośnikiem) i `wynik-sidecar.c2pa` (pełny manifest osobno). Przydatne, gdy docelowy format/proces nie może zaakceptować zmiany bajtów oryginalnego pliku.

**8. Ekstrakcja łańcucha certyfikatów z podpisanego pliku**
```
c2patool wynik.png --certs
```
Wypisuje pełny PEM certyfikatu sygnującego i CA — do audytu „kto faktycznie podpisał ten plik”, niezależnie od pól tekstowych w manifeście (które teoretycznie można by sfałszować bez ważnego podpisu — certyfikat jest twardym dowodem).

**9. Raport składników (ingredient report) do audytu**
```
c2patool wynik.png -i -o ingredient-report -f
```
Wynik: katalog z `ingredient.json` (pełne dane składnika), `manifest_data.c2pa` (surowy manifest binarny) i miniaturą JPEG wyekstrahowaną z pliku — **flaga `-i` to przełącznik trybu, katalog docelowy podaje się przez `-o`, nie jako argument do `-i`** (błędna składnia `-i katalog` kończy się myleniem nazwy katalogu z nieznaną podkomendą).

**10. KRYTYCZNY TEST: re-zapis przez ImageMagick usuwa manifest całkowicie**
```
magick wynik.png -fill red -draw "point 5,5" wynik.png
c2patool wynik.png
```
Wynik: `Error: No claim found` — **manifest C2PA zniknął całkowicie**, nie został unieważniony, tylko usunięty. ImageMagick przy zapisie PNG nie zna/nie zachowuje niestandardowej struktury chunków C2PA (JUMBF). To najważniejsza praktyczna pułapka tego narzędzia — patrz sekcja 5.

**11. Kontrolny test: exiftool ZACHOWUJE manifest przy edycji zwykłych metadanych**
```
exiftool -overwrite_original -Comment="test" wynik.png
c2patool wynik.png
```
Wynik: manifest **nadal obecny i ważny** — `exiftool` jest świadomy nieznanych chunków/segmentów i ich nie usuwa przy edycji pól, które rozumie. Wniosek praktyczny: gdy plik z manifestem C2PA musi przejść dalszą obróbkę metadanych, rób to przez `exiftool`, nie przez ponowny zapis w ImageMagick/GIMP/innym enkoderze obrazu.

**12. Kontrolny test: wykrycie realnej manipulacji danymi obrazu**
```python
# zmiana jednego bajtu wewnątrz danych IDAT, z zachowaniem innych chunków (w tym C2PA)
```
```
c2patool zmanipulowany.png
```
Wynik: `assertion.dataHash.mismatch — asset hash error... Hashes do not match`, `validation_state: Invalid` — gdy sama struktura pliku (i manifest) przetrwa, ale bajty obrazu zostały zmienione, c2patool **poprawnie wykrywa manipulację** i jasno raportuje `Invalid`. To potwierdza, że mechanizm działa zgodnie z przeznaczeniem — problemem praktycznym jest wyłącznie to, że wiele zwykłych narzędzi graficznych usuwa manifest zamiast go unieważnić (przepis 10).

**13. Weryfikacja z własną kotwicą zaufania (sprawdzone 02.10.2026, c2patool 0.27.22)**
```
c2patool v1.jpg | jq -r .validation_state                                  # Valid  (+ signingCredential.untrusted)
c2patool v1.jpg trust --trust_anchors ca-cert.pem | jq -r .validation_state # Trusted
```
Trzy stany: `Invalid` (podpis lub skrót danych się nie zgadza), `Valid` (kryptograficznie poprawny,
wystawca nieznany), `Trusted` (łańcuch do zaufanej kotwicy). W obiegu wewnętrznym firmy kotwicą jest
własne CA (zmienna `C2PATOOL_TRUST_ANCHORS`), publicznie — lista zaufania C2PA (`c2patool init`).
Bramka publikacji: wymagaj `Trusted`, nie samego `Valid`.

**14. Edycja po podpisie bez utraty historii — nowy manifest z rodzicem (`-p`)**
```
vips crop v1.jpg v2-surowy.jpg 50 50 400 300          # każda edycja enkoderem usuwa manifest
c2patool v2-surowy.jpg -m m2.json -p v1.jpg -o v2.jpg -f
c2patool v2.jpg trust --trust_anchors ca-cert.pem | jq -r '.validation_state, (.manifests|length)'
# Trusted / 2
```
`m2.json` opisuje działania (`c2pa.cropped`, `c2pa.edited`; dla obrazu łączącego zdjęcie z elementami
z modelu `digitalSourceType` = `compositeWithTrainedAlgorithmicMedia`). Wynik zawiera dwa manifesty,
a podpisany oryginał jest składnikiem `relationship: parentOf` — odbiorca widzi całą historię. To jest
właściwa odpowiedź na pułapkę z przepisu 10: **edytuj, potem podpisz z `-p` poprzednią wersją**.

**15. Formaty publikacyjne i rozmiar manifestu**
```
c2patool z.webp -m m1.json -o s-z.webp -f      # Trusted
c2patool z.avif -m m1.json -o s-z.avif -f      # Trusted
printf '[builder.thumbnail]\nenabled = false\n' > c2pa.toml
c2patool zdj.jpg -m m1.json -o v1b.jpg -f --settings c2pa.toml
```
JPEG 600 px (49,6 KB): z domyślną miniaturą manifest **107,8 KB** (plik 157 KB, ponad 3× większy), bez
miniatury **13,1 KB** (plik 62,7 KB). Na stronach WWW wyłączaj miniaturę; podpisuj **ostatni** plik
łańcucha (po `cwebp`/`avifenc`/`jpegoptim`) — każda późniejsza optymalizacja usunie manifest.

**16. Typowy przepływ dla grafiki z modelu (sd-cpp, ComfyUI) do publikacji**
1. generacja → 2. retusz i kadr → 3. eksport do formatu docelowego i kompresja → 4. `c2patool … -m`
(`c2pa.created` + `trainedAlgorithmicMedia`, przy kolejnych wersjach `-p` z poprzednią) → 5. kontrola
`trust --trust_anchors` = `Trusted` → 6. publikacja bez dalszej obróbki. Oznaczenie treści syntetycznej
w manifeście nie zastępuje widocznej etykiety, jeśli wymaga jej regulamin kanału lub prawo.

## 5. Jakość studyjna, wydajność, limity, pułapki

- **KRYTYCZNA PUŁAPKA — narzędzia graficzne cicho usuwają manifest**: potwierdzone w próbie — zapis pliku PNG przez `magick` **całkowicie usuwa** wcześniej osadzony manifest C2PA (nie unieważnia go — usuwa, `c2patool` po takiej operacji zwraca „No claim found”, jakby manifestu nigdy nie było). To samo ryzyko dotyczy prawdopodobnie większości enkoderów obrazu/wideo nieświadomych C2PA (GIMP przy zapisie, ffmpeg przy transkodowaniu, biblioteki kompresji). **Zasada projektowa**: oznaczaj plik manifestem C2PA jako **absolutnie ostatni krok** łańcucha produkcji, po wszystkich innych edycjach (kolor, przycięcie, kompresja, konwersja formatu) — nigdy nie zakładaj, że manifest przetrwa kolejny etap obróbki, chyba że ten etap jawnie deklaruje wsparcie C2PA (jak sprawdzone `exiftool` dla edycji zwykłych metadanych).
- **Certyfikat samopodpisany nie wystarcza do podpisywania** — potrzebny przynajmniej dwupoziomowy łańcuch (własny CA + certyfikat sygnujący). Do pracy produkcyjnej (materiały trafiające do klientów/publikacji) **potrzebny jest certyfikat od uznanego wystawcy** uczestniczącego w programie zaufania C2PA — certyfikat testowy wygenerowany lokalnie (jak w tych przepisach) daje w pełni działający, kryptograficznie poprawny manifest, ale zawsze z ostrzeżeniem `signingCredential.untrusted` u odbiorcy, bo lokalny CA nie jest na żadnej publicznej liście zaufania.
- **Narzut rozmiaru pliku**: manifest (certyfikaty + struktura JUMBF + opcjonalna miniatura) ma w dużej mierze **stały narzut** niezależny od rozmiaru obrazu — na malutkich plikach testowych to kilkadziesiąt procent rozmiaru pliku, na materiałach produkcyjnych (setki KB+) to ułamek procenta. Nie planuj budżetu rozmiaru na podstawie testów na małych plikach.
- **Wydajność**: wszystkie testowane operacje (podpis, odczyt, ekstrakcja certyfikatów, raport składników) trwały 10–30 ms na małym pliku — narzut kryptograficzny jest znikomy, dominuje odczyt/zapis pliku; przy dużych plikach wideo czas rośnie proporcjonalnie do rozmiaru (trzeba przeliczyć hash całych danych).
- **Limit — brak generatora certyfikatów**: `c2patool` nie tworzy własnego CA/klucza produkcyjnego — to zadanie osobnego procesu (zakup/uzyskanie certyfikatu od wystawcy uczestniczącego w programie zaufania C2PA, albo `openssl` do celów czysto testowych/wewnętrznych, jak w tych przepisach).
- **`c2patool init trust`** wymaga sieci do pobrania oficjalnych list zaufania — w piaskownicy bez bezpośredniego dostępu może się nie powieść; do pracy wewnętrznej z własnym certyfikatem nie jest to blokujące.

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch „obraz z AI → publikacja z oznaczeniem pochodzenia”**: `sd-cpp`/`comfyui` (generowanie obrazu) → wszelka dalsza obróbka wizualna (`magick`/`gmic`/kadrowanie) **wykonana w całości przed oznaczeniem** → `c2patool -m manifest.json --create trainedAlgorithmicMedia -o finalny.png` (manifest jako ostatni krok) → `c2patool finalny.png --info` (bramka jakości: `validation_state: Valid`, brak nieoczekiwanych `validation_status`) → publikacja.

**Łańcuch „awatar/wideo z syntetycznym głosem”**: `python-awatar-facefusion`/`latentsync` (obróbka wideo) → `ffmpeg9` (finalne kodowanie/kontener) → `c2patool` na gotowym pliku wideo jako absolutnie ostatni krok (wideo też podlega tej samej pułapce re-kodowania usuwającego manifest).

**Weryfikacja wyniku bez GUI**:
- `c2patool plik --info` — najszybsza bramka: rozmiar manifestu, liczba manifestów, lista problemów walidacji.
- `c2patool plik | python3 -c "import json,sys; d=json.load(sys.stdin); assert d['validation_state']=='Valid'"` — twarda bramka w skrypcie (rzuca wyjątkiem przy `Invalid` albo braku pola).
- `c2patool plik --certs | openssl x509 -noout -subject -issuer -dates` — kontrola tożsamości i ważności certyfikatu podpisującego niezależnym narzędziem.
- Po każdym etapie łańcucha produkcji, w którym plik przechodzi przez narzędzie inne niż `c2patool`/`exiftool`, **zawsze zweryfikuj ponownie obecność manifestu** (`c2patool plik` — jeśli „No claim found”, manifest padł ofiarą tego etapu i trzeba przełożyć oznaczanie na później w łańcuchu).

## 7. Licencja

c2patool (projekt Content Authenticity Initiative / c2pa-rs): publikowany jako otwarte oprogramowanie na podwójnej licencji **MIT / Apache-2.0** (standardowa konwencja ekosystemu Rust, do którego należy silnik `c2pa-rs` widoczny w `claim_generator_info` każdego manifestu) — wolne użycie komercyjne. W tej instalacji brak dołączonego pliku LICENSE (goły plik binarny). **Certyfikaty użyte do podpisywania produkcyjnego mają własne, osobne warunki** — certyfikat testowy z tych przepisów (wygenerowany lokalnie `openssl`) nadaje się wyłącznie do prób technicznych, nigdy do podpisywania materiału trafiającego do klientów lub publikacji.
