---
name: generatory-grafiki-web-marketingowej
description: "Cztery narzędzia produkujące gotowe grafiki marketingowe przez lekki render webowy lub Chrome bez okna — walidacja modeli glTF/GLB wg specyfikacji Khronosa (`gltf-waliduj`), kadr produktu 3D z efektami przez model-viewer w Chrome (`model-viewer-kadr`), kod QR w stylu marki z logo (`qr-marka`) i edytor web zrzutów do App Store/Google Play serwowany na żądanie dla człowieka (`open-screenshot-generator`). Sięgaj po ten skill przy: „sprawdź model 3D od klienta przed publikacją\", „zrób kadr produktu 3D do sklepu\", „kod QR w kolorach marki z logo na opakowanie\", „przygotuj zrzuty ekranu aplikacji do App Store\"."
license: gltf-waliduj, model-viewer-kadr, qr-marka, open-screenshot-generator — wszystkie MIT/Apache-2.0, wolne komercyjnie (open-screenshot-generator potwierdzone MIT, plik LICENSE w katalogu programu).
---

# Generatory grafiki web i marketingowej: gltf-waliduj, model-viewer-kadr, qr-marka, open-screenshot-generator

## 1. Do czego służy ta paczka i kiedy sięgać

Cztery narzędzia łączy wspólny mechanizm: **lekki render przez przeglądarkę (Chrome bez okna) albo
biblioteki web** zamiast ciężkiego silnika 3D/DTP, produkujący od razu gotowy plik marketingowy albo
kontrolę jakości modelu przed publikacją:

| Narzędzie | Funkcja | Mechanizm |
|---|---|---|
| `gltf-waliduj` | Kontrola poprawności modelu glTF/GLB wg specyfikacji Khronosa | Walidator JS (Khronos glTF-Validator), bez renderu |
| `model-viewer-kadr` | Kadr/miniatura produktu 3D z efektami (bloom, SSAO, cień, tło) | Komponent web `<model-viewer>` renderowany w Chrome bez okna |
| `qr-marka` | Kod QR w stylu marki (kolory, gradient, kształty, logo) | Biblioteka JS generowania QR z rozbudowaną stylizacją |
| `open-screenshot-generator` | Edytor zrzutów do App Store/Google Play (ramki, napisy, tłumaczenia) | Aplikacja webowa serwowana lokalnie, obsługiwana przez człowieka w przeglądarce |

**Kiedy NIE używać i czym zastąpić:**
- Render fotorealistyczny produktu z oświetleniem studyjnym, refrakcją szkła, materiałami PBR pełnej
  jakości → `blender` (Cycles) — `model-viewer-kadr` daje szybki, „wystarczająco dobry" podgląd/
  miniaturę sklepową, nie zastępuje pełnej sesji renderu produktowego.
- Zwykły, czarno-biały kod QR bez stylizacji → `qrencode` (szybszy, prostszy, bez zależności od
  Chrome/przeglądarki).
- Automatyczne kadry ekranów aplikacji bez udziału człowieka (np. z rzeczywistej sesji użytkownika) →
  `playwright`/`hyperframes` sterowane skryptem — `open-screenshot-generator` to **edytor
  interaktywny** do ręcznej kompozycji (ramka urządzenia + tekst + tłumaczenie), nie generator
  automatyczny.
- Naprawa/optymalizacja modelu glTF (nie tylko kontrola) → `gltf-transform`/`gltfpack` (osobne
  skille) — `gltf-waliduj` tylko **diagnozuje**, nie modyfikuje pliku.
- Podgląd modelu 3D bez efektów kompozycyjnych, tylko szybki rzut z dowolnego kąta → `f3d` (lżejszy,
  natywny render bez zależności od Chrome).

**Zamienniki na serwerze:** `gltf-transform`, `gltfpack`, `f3d` (ekosystem glTF), `qrencode` (prosty
QR), `blender` (pełny render 3D), `playwright`/`hyperframes` (automatyzacja przeglądarki bez udziału
człowieka).

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
model-viewer-kadr --help   # wersja 4.3.1, zależność: chrome
gltf-waliduj --help        # wersja 2.0.0-dev.3.10 (Khronos glTF-Validator)
qr-marka --help            # wersja 1.9.2
```

Wszystkie cztery w `PATH` przez `/danaco-nexus/danaco-programs/bin/<nazwa>`. `model-viewer-kadr` i
`open-screenshot-generator` **wymagają Chrome** (zależność jawnie odnotowana w rejestrze dla
pierwszego; drugi serwuje stronę, którą **człowiek albo agent przez Chrome headless** dopiero
otwiera) — zawsze uruchamiaj Chrome z `env -u DISPLAY` (na tym serwerze współdzielony ekran wirtualny
`:99` bywa zawieszony przez inne zadania; jawne wyczyszczenie `DISPLAY` wymusza tryb bez okna
niezależny od stanu tego ekranu) i z `--no-sandbox` (standard w piaskownicy bez uprawnień roota).
`gltf-waliduj` i `qr-marka` to czyste narzędzia Node.js bez zależności od przeglądarki — szybkie,
lekkie, bez specjalnych warunków.

**`open-screenshot-generator` — uczciwie o naturze narzędzia**: to jest **aplikacja webowa dla
człowieka**, nie CLI zwracające plik wynikowy. `open-screenshot-generator PORT` uruchamia serwer
lokalny (`http://127.0.0.1:PORT/`) z edytorem — grafik otwiera go w przeglądarce, przeciąga
zrzuty ekranu aplikacji, dodaje ramki urządzeń/teksty/tłumaczenia, i eksportuje wynik **z poziomu
interfejsu**. W piaskownicy agenta bez żywego użytkownika realny wkład agenta ogranicza się do: (a)
uruchomienia serwera i potwierdzenia, że działa (sekcja 5), (b) ewentualnego zrzutu ekranu samego
interfejsu przez Chrome headless jako podgląd stanu narzędzia, (c) zatrzymania serwera po zadaniu.
**Pełna automatyzacja eksportu finalnej grafiki** (wypełnienie formularza, kliknięcie „eksportuj")
wymagałaby sterowania przeglądarką przez `playwright`/Chrome DevTools Protocol krok po kroku — poza
zakresem prostego przepisu, ale technicznie możliwe, gdyby zadanie tego jawnie wymagało (patrz sekcja
6, ostatni akapit).

## 3. gltf-waliduj — kontrola poprawności modeli glTF/GLB

### Opcje istotne w praktyce

```
gltf-waliduj model.glb|model.gltf [--json raport.json] [--max-bledy 100]
```
Kod wyjścia: **0** brak błędów, **1** błędy, **2** złe wywołanie (plik nie istnieje, zła flaga).

### Przepisy przetestowane

Model testowy: **Duck.glb** — klasyczny, oficjalny model przykładowy Khronos Group (dostępny na
serwerze jako zasób biblioteki `gradio` używanej przez kilka środowisk AI — mały, znany, dobrze
przetestowany plik referencyjny).

**1. Walidacja modelu poprawnego — wyjście tekstowe.**
```bash
gltf-waliduj kaczka.glb
```
Wynik próby: **39 ms**, `kaczka.glb: bledy 0, ostrzezenia 0, informacje 0, podpowiedzi 0` +
`generator: COLLADA2GLTF; wersja 2.0; siatki 1; wierzcholki 2399; trojkaty 4212; materialy 1;
rozszerzenia -`, kod wyjścia **0**. Jedna linia z kompletem statystyk — gotowa bramka „czy model od
klienta nadaje się do publikacji" bez otwierania w żadnym edytorze.

**2. Raport JSON — pełna struktura do przetwarzania programowego.**
```bash
gltf-waliduj kaczka.glb --json raport.json
```
Wynik: plik JSON z kluczami `uri`, `mimeType`, `validatorVersion`, `validatedAt`, `issues`, `info`.
Pole `info` niesie **znacznie więcej** niż linia tekstowa: `animationCount`, `materialCount`,
`hasMorphTargets`, `hasSkins`, `hasTextures`, `hasDefaultScene`, `drawCallCount`,
`totalVertexCount`/`totalTriangleCount`, `maxUVs`, `maxInfluences`, `maxAttributes`, a nawet
szczegóły zasobów (`resources`: wymiary i format każdej tekstury osadzonej w pliku). Do
automatycznej bramki jakości w skrypcie agenta (np. „odrzuć model z `hasSkins: true`, jeśli strona
nie obsługuje animacji szkieletowych") parsuj **ten** plik, nie tekstowe podsumowanie.

**3. Walidacja pliku uszkodzonego — kontrola wykrywania błędów.**
```bash
head -c 200 kaczka.glb > uszkodzony.glb
gltf-waliduj uszkodzony.glb
```
Wynik: `bledy 1`, `[BLAD] GLB_UNEXPECTED_END_OF_CHUNK_DATA Unexpected end of chunk data.`, kod
wyjścia **1**. Kod błędu (`GLB_UNEXPECTED_END_OF_CHUNK_DATA`) to identyfikator ze specyfikacji
Khronosa — do automatycznego rozróżniania kategorii problemu (plik ucięty/uszkodzony podczas
transferu vs realny błąd struktury sceny) w skrypcie przetwarzającym wsad modeli od klienta.

## 4. model-viewer-kadr — kadr produktu 3D z efektami

### Opcje istotne w praktyce

```
model-viewer-kadr model.glb [-o kadr.png] [--szer 1200 --wys 900] [--tlo transparent|#12112a]
  [--orbita "30deg 75deg auto"] [--otoczenie neutral|legacy|plik.hdr] [--ekspozycja 1] [--cien 1]
  [--cien-miekkosc 0.8] [--ton neutral|aces|agx|commerce] [--efekty bloom,ssao,smaa,kolor]
```

| Opcja | Działanie |
|---|---|
| `--tlo` | Kolor stały albo `transparent` (kanał alfa zachowany w PNG — do kompozycji dalszej). |
| `--orbita "AZYMUT ELEWACJA auto"` | Kąt kamery wokół modelu (`auto` = automatyczny dystans dopasowany do wymiarów modelu). |
| `--otoczenie` | Mapa oświetlenia HDR (`neutral`/`legacy` wbudowane, albo ścieżka do własnego pliku `.hdr`, np. z `/danaco-nexus/danaco-programs/zasoby/3d`/Poly Haven). |
| `--cien` / `--cien-miekkosc` | Włącza cień kontaktowy pod modelem i steruje jego rozmyciem. |
| `--ton` | Mapowanie tonalne (`commerce` zoptymalizowane pod jasne, „katalogowe" zdjęcia produktowe). |
| `--efekty bloom,ssao,smaa` | Poświata świateł (bloom), zacienienie otoczenia (SSAO, głębia w zagłębieniach), antyaliasing (SMAA) — kosztem czasu renderu. |

### Przepisy przetestowane

**1. Kadr podstawowy z tłem w kolorze marki.**
```bash
env -u DISPLAY model-viewer-kadr kaczka.glb -o kadr1.png --tlo "#12112a" --szer 800 --wys 600
```
Wynik próby: **3,22 s**, PNG 800×600, 64 377 B. Czas zdominowany przez start Chrome (silnik renderu
sam w sobie jest szybki) — dla wsadu wielu modeli rozważ, czy narzędzie utrzymuje Chrome między
wywołaniami, czy startuje go za każdym razem (w tej wersji CLI każde wywołanie to osobny proces, więc
koszt startu Chrome ~3 s powtarza się za każdym razem — dla dziesiątek produktów w katalogu licz się
z tym przy planowaniu czasu zadania).

**2. Tło przezroczyste, cień kontaktowy, pełny zestaw efektów.**
```bash
env -u DISPLAY model-viewer-kadr kaczka.glb -o kadr2.png --tlo transparent --cien 1 \
  --efekty bloom,ssao,smaa --szer 800 --wys 600
```
Wynik próby: **3,85 s**, PNG **105 260 B** (zauważalnie większy niż kadr bez efektów/z tłem stałym —
kanał alfa + dodatkowe detale z SSAO/bloom zwiększają entropię obrazu, więc i wagę pliku PNG).
Gotowe do kompozycji na dowolnym tle strony bez wycinania tła osobnym krokiem (`rembg`).

**3. Zmiana kąta kamery (orbita) — kontrola realnego wpływu parametru.**
```bash
env -u DISPLAY model-viewer-kadr kaczka.glb -o kadr3.png --tlo "#12112a" \
  --orbita "90deg 60deg auto" --szer 800 --wys 600
magick compare -metric AE kadr1.png kadr3.png diff.png
```
Wynik próby: **3,59 s**, PNG 57 002 B; porównanie `AE` (Absolute Error — liczba różniących się
pikseli) między domyślną orbitą (kadr1) a obróconą (kadr3) dało **172 650 pikseli różnych (35,97%
kadru)** — potwierdzone, że `--orbita` realnie zmienia punkt widzenia, nie tylko kosmetyczny
parametr bez efektu. Przydatne do wygenerowania **kilku** kątów tego samego produktu jednym skryptem
(pętla po wartościach azymutu) do galerii produktowej sklepu.

**4. Porównanie map oświetlenia wbudowanych (`neutral` vs `legacy`) przy tej samej ekspozycji.**
```bash
env -u DISPLAY model-viewer-kadr kaczka.glb -o kadr-neutral.png --tlo "#12112a" --otoczenie neutral --ekspozycja 1.4 --szer 800 --wys 600
env -u DISPLAY model-viewer-kadr kaczka.glb -o kadr-legacy.png --tlo "#12112a" --otoczenie legacy --ekspozycja 1.4 --szer 800 --wys 600
```
Wynik próby: **5,6 s** każdy (środowisko HDR liczone jest kosztowniej niż domyślne — wolniej niż
przepisy 1–3), rozmiary **57 300 B** (`neutral`) vs **65 950 B** (`legacy`), różnica `AE` między
nimi **142 882 pikseli (29,8%)** — dwie wbudowane mapy oświetlenia dają wyraźnie różny nastrój
(`neutral` płaskie, „katalogowe" światło; `legacy` cieplejsze, bardziej kontrastowe odbicia) przy
identycznej geometrii i ekspozycji. Do materiałów marki testuj oba warianty (i własny plik `.hdr` z
zasobów Poly Haven, jeśli dostępny) i wybierz ten, który najlepiej pasuje do tonacji reszty
materiałów kampanii, zamiast zostawiać domyślny bez świadomej decyzji.

**5. Modele skompresowane (Draco, Meshopt, WebP/AVIF) i kontrola jakości kompresji.**
Od 01.10.2026 narzędzie ładuje dekodery lokalnie (Draco z `three/examples/jsm/libs/draco/gltf/`, Meshopt
z `meshopt_decoder.module.js` przez podkładkę, ścieżka KTX2 ustawiona na `libs/basis/` — KTX2 nie
testowany, na serwerze brak `toktx` do tworzenia takich plików). Wcześniej modele z Meshopt kończyły się
`blad: model-viewer: loadfailure`. Kopia przed zmianą:
`/danaco-nexus/danaco-programs/katalog/weryfikacja-2026-10-01/kopie-programow/model-viewer-kadr.mjs.przed`.
```bash
env -u DISPLAY model-viewer-kadr helmet.glb    -o przed.png --szer 512 --wys 512
env -u DISPLAY model-viewer-kadr helmet-mo.glb -o po.png    --szer 512 --wys 512   # po gltf-transform/gltfpack
magick compare -metric PSNR przed.png po.png null:
```
Sprawdzone na `DamagedHelmet.glb` (3,8 MB): każdy kadr 3,7–4,1 s; PSNR względem oryginału — Draco+WebP
39,4 dB, Meshopt+WebP 39,0 dB, Meshopt+AVIF 42,1 dB, Meshopt+WebP z teksturami 1K 36,5 dB; także na koncie
`agent` kod 0. Progi i dobór wariantów kompresji — skill `gltf-transform` (sekcja 4b).

**Kryteria dobrego kadru produktowego** (praktyka fotografii produktowej przeniesiona na render):
- kąt 3/4 z lekkiego nadwidoku (`--orbita "30deg 75deg auto"` — wartość domyślna nie bez powodu), produkt
  wypełnia 60–80% kadru; seria do galerii — ta sama elewacja, azymut co 45°;
- tło: `transparent` + cień kontaktowy (`--cien 1`) do kompozycji, albo jednolity kolor marki;
  bez cienia produkt „lewituje”;
- jasne, neutralne światło (`--otoczenie neutral`, `--ton commerce`) do sklepu; `legacy`/własny HDR
  i `bloom` — do materiałów wizerunkowych, nie do karty produktu (zafałszowuje kolor);
- rozdzielczość 2× miejsca na stronie (kafelek 600 px → `--szer 1200`), potem kompresja WebP/AVIF.

## 5. qr-marka — kod QR w stylu marki

### Opcje istotne w praktyce

```
qr-marka "https://adres" [-o qr.svg|qr.png] [--rozmiar 1024] [--kolor '#1d1b4b']
  [--kolor2 '#8b7cf6' (gradient)] [--tlo '#ffffff'|transparent]
  [--punkty square|dots|rounded|classy|classy-rounded|extra-rounded]
  [--narozniki square|dot|extra-rounded] [--srodki square|dot] [--kolor-naroznikow '#...']
  [--logo znak.svg|png] [--logo-rozmiar 0.3] [--margines 24] [--korekcja L|M|Q|H]
```

Zalecenie wbudowane w `--help`: **przy dodawaniu logo zawsze ustaw `--korekcja H`** (najwyższy poziom
korekcji błędów Reed-Solomon — kod QR pozostaje czytelny nawet z ~30% powierzchni zasłoniętej przez
logo) **i zawsze zweryfikuj odczyt** po fakcie (`zbarimg`, przepis 4).

**Kolor kodu**: moduły zawsze ciemniejsze od tła. `qr-marka "https://danaco.pl" --kolor '#E8E6F0' --tlo '#0B0D14'`
(jasny kod na ciemnym tle) nie odczytuje się w `zbarimg` (kod 4, sprawdzone 01.10.2026) — na ciemnych
materiałach użyj ciemnego kodu na jasnej plakietce. Każdy wynik sprawdzaj `zbarimg -q --raw qr.png`.

### Przepisy przetestowane

**1. QR podstawowy w jednolitym kolorze marki, PNG.**
```bash
qr-marka "https://danaco.pl" -o qr1.png --kolor "#1a2b6d" --rozmiar 512
```
Wynik próby: **0,66 s**, PNG 512×512, 15 753 B.

**2. QR z gradientem dwukolorowym i niestandardowymi kształtami punktów/narożników.**
```bash
qr-marka "https://danaco.pl" -o qr2.png --kolor "#1a2b6d" --kolor2 "#e0662a" \
  --punkty rounded --narozniki extra-rounded
```
Wynik próby: **0,42 s**, PNG **1024×1024** (bez jawnego `--rozmiar` narzędzie użyło innego
domyślnego rozmiaru niż w przepisie 1 — **zawsze podawaj `--rozmiar` jawnie**, jeśli finalny wymiar
ma znaczenie dla układu strony/materiału drukowanego, nie polegaj na domyślnej wartości), 97 090 B —
zauważalnie cięższy plik niż jednolity kolor (gradient = więcej unikalnych wartości pikseli w
obszarach przejścia).

**3. Wersja wektorowa SVG do druku (skalowalna bez utraty jakości).**
```bash
qr-marka "https://danaco.pl" -o qr3.svg --kolor "#1a2b6d" --korekcja H
```
Wynik: **0,35 s**, plik **31 295 B**, poprawna struktura `<svg>` z `<clipPath>` per element (technika
zapewniająca ostre krawędzie modułów QR niezależnie od skali druku) — do materiałów drukowanych
(wizytówki, opakowania) zawsze wybieraj SVG zamiast PNG, żeby uniknąć pikselizacji przy dużym
powiększeniu.

**4. Weryfikacja odczytu wygenerowanego kodu — bramka jakości obowiązkowa przy stylizacji.**
```bash
zbarimg qr1.png
```
Wynik próby: `QR-Code:https://danaco.pl` — **potwierdzone, że kod faktycznie się skanuje** i zawiera
dokładnie zamierzony adres. **Ten krok jest obowiązkowy** dla każdego stylizowanego kodu QR z logo/
gradientem/niestandardowymi kształtami — agresywna stylizacja (zwłaszcza `--punkty dots` przy niskiej
korekcji błędów albo zbyt duże `--logo-rozmiar`) **może** wyprodukować kod technicznie poprawny
strukturalnie, ale niemożliwy do zeskanowania przez realne aparaty telefonów — nie polegaj na samym
braku błędu z `qr-marka`, zawsze douruchom `zbarimg` na wyniku przed przekazaniem do druku/publikacji.

## 6. open-screenshot-generator — edytor zrzutów do sklepów aplikacji

### Przepisy przetestowane

**1. Uruchomienie serwera i kontrola realnie serwowanej treści.**
```bash
open-screenshot-generator 9231 &
sleep 2
curl -sS -o strona.html http://127.0.0.1:9231/ -w "%{http_code}\n"
```
Wynik próby: **kod HTTP 200**, **14 347 B** HTML, tytuł strony potwierdzony:
`<title>Open Screenshot Generator - Design & Translate App Store Graphics</title>` — narzędzie
faktycznie serwuje pełny interfejs edytora pod wskazanym portem, natychmiast po starcie (nie
wymaga czasu na „rozgrzanie"/kompilację przy pierwszym żądaniu).

**2. Zrzut ekranu interfejsu przez Chrome headless (podgląd stanu narzędzia bez interakcji).**
```bash
env -u DISPLAY chrome --headless=new --no-sandbox --disable-gpu \
  --screenshot=zrzut.png --window-size=1280,800 http://127.0.0.1:9231/
```
Wynik próby: **135 818 B** PNG 1280×800, wygenerowany poprawnie. Na stderr dwa ostrzeżenia DBus
(`UPower`/`NetworkManager ServiceUnknown`) — **nieszkodliwe**, standardowy szum Chrome headless w
kontenerze bez pełnego środowiska desktopowego (ten sam rodzaj bezpiecznego do zignorowania
ostrzeżenia jak `liblangtag` w LibreOffice czy komunikaty DBus w innych narzędziach opartych na
Chrome na tym serwerze) — o sukcesie świadczy komunikat `N bytes written to file` i realny, niepusty
plik PNG.

**3. Zatrzymanie serwera i potwierdzenie czystego zamknięcia.**
```bash
kill $PID_SERWERA
wait $PID_SERWERA 2>/dev/null
curl -sS -m 3 -o /dev/null -w "%{http_code}\n" http://127.0.0.1:9231/
```
Wynik próby: po `kill`+`wait` kolejne żądanie do tego samego portu kończy się `curl: (7) Failed to
connect` — potwierdzone czyste zatrzymanie procesu serwera, port zwolniony, żaden proces-widmo nie
został. Zawsze stosuj ten wzorzec (`kill` + `wait`, potwierdzenie przez próbę połączenia) dla
**każdego** serwera tymczasowego uruchamianego w zadaniu agenta, nie tylko tego narzędzia — pozostawiony
proces nasłuchujący port to zasobożerny efekt uboczny, którego piaskownica może nie posprzątać sama
między wywołaniami w ramach jednego zadania.

**Realistyczny zakres automatyzacji dalej niż podgląd**: gdyby zadanie **wymagało** faktycznego
wyeksportowania konkretnej kompozycji (ramka urządzenia + tekst + tłumaczenie) bez człowieka przy
klawiaturze, ścieżka techniczna istnieje — sterowanie przeglądarką przez `playwright`
(`mcp__claude-in-chrome`-podobne, albo bezpośrednio biblioteka `playwright` w Node/Python): otworzyć
stronę, `page.click()`/`page.fill()` na kolejnych polach formularza edytora, `page.click()` na
przycisku eksportu, przechwycić pobrany plik. To wykracza poza prosty przepis tego skilla (wymaga
znajomości dokładnej struktury DOM interfejsu tej konkretnej wersji narzędzia, którą trzeba by
zbadać `page.content()`/inspekcją przed napisaniem selektorów) — zasygnalizowane tu jako **możliwe**,
nie jako gotowy, przetestowany przepis.

## 7. Jakość studyjna, wydajność, limity, pułapki — zbiorczo

- **Wydajność**: `gltf-waliduj`/`qr-marka` to operacje **poniżej sekundy** (walidacja 39 ms, QR
  0,3–0,7 s) — zero specjalnych środków ostrożności. `model-viewer-kadr` to **3–4 s na kadr**,
  zdominowane startem Chrome — dla wsadu wielu produktów/kątów licz czas liniowo (brak trybu
  „wsadowego" w jednym uruchomionym procesie Chrome w tej wersji CLI).
- **Zawsze `env -u DISPLAY` dla Chrome na tym serwerze** — współdzielony ekran wirtualny bywa
  zawieszony przez inne zadania równoległych autorów; jawne wyczyszczenie zmiennej wymusza
  niezależny tryb bezokienny zamiast prób połączenia z potencjalnie martwym ekranem.
- **`qr-marka` bez jawnego `--rozmiar` daje niespójne wymiary** między różnymi kombinacjami
  pozostałych opcji (sekcja 5, przepis 2) — zawsze podawaj `--rozmiar` jawnie w skryptach
  produkcyjnych.
- **Zawsze `zbarimg` po `qr-marka` ze stylizacją** — sukces generatora nie gwarantuje skanowalności
  końcowej (sekcja 5, przepis 4).
- **`open-screenshot-generator` to narzędzie dla człowieka** — bądź uczciwy w komunikacji z
  użytkownikiem/klientem o realnym zakresie automatyzacji (sekcja 2 i 6); nie obiecuj „gotowej
  grafiki na wyjściu" bez interakcji, chyba że dodatkowo zaimplementujesz sterowanie przeglądarką.
- **Zawsze `kill`+`wait`+kontrola połączenia dla serwerów tymczasowych** (sekcja 6, przepis 3) — ten
  wzorzec dotyczy każdego lokalnego serwera uruchamianego w zadaniu, nie tylko tego narzędzia.
- **Poziom studyjny**: dla `model-viewer-kadr` w materiałach marki Nexus zestaw `--ton commerce
  --efekty bloom,ssao,smaa --cien 1` daje wygląd zbliżony do profesjonalnego zdjęcia katalogowego;
  dla `qr-marka` trzymaj kontrast kolor/tło wysoki (nie dwa bliskie odcienie tego samego koloru) —
  nawet przy `--korekcja H` zbyt niski kontrast utrudnia odczyt w słabym oświetleniu przez aparat
  telefonu, mimo poprawnego wyniku `zbarimg` w kontrolowanych warunkach testu.

## 8. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch kontroli modelu 3D od klienta przed publikacją**: model dostarczony (`.glb`/`.gltf`) →
`gltf-waliduj --json raport.json` (bramka: `issues` puste, `hasSkins`/`hasMorphTargets` zgodne z
wymogami strony) → `gltf-transform`/`gltfpack` (optymalizacja, jeśli trzeba, osobny skill) →
ponowna walidacja → `model-viewer-kadr` (miniatura do karty produktu w sklepie).

**Łańcuch materiału drukowanego z kodem QR**: `qr-marka -o qr.svg --korekcja H` → `zbarimg` (bramka
skanowalności) → złożenie w układ druku (`scribus`/`weasyprint`, osobne skille) → `pdfcpu`/`gs`
(przygotowanie do drukarni, osobne skille).

**Weryfikacja wyniku**:
- `gltf-waliduj plik --json r.json; python3 -c "import json,sys; d=json.load(open('r.json')); sys.exit(1 if d['issues']['numErrors']>0 else 0)"` — bramka programowa bez parsowania tekstu.
- `model-viewer-kadr`: `magick identify plik.png` (wymiary, głębia koloru), `magick compare -metric AE` między wariantami (kontrola, że parametr faktycznie coś zmienił — sekcja 4, przepis 3).
- `qr-marka`: `zbarimg plik.png` **zawsze**, nie opcjonalnie — jedyna wiarygodna kontrola końcowa.
- `open-screenshot-generator`: `curl -o /dev/null -w "%{http_code}"` (serwer żyje), zrzut Chrome
  headless (interfejs renderuje się poprawnie), `curl` po `kill` (port zwolniony).

## 9. Licencja

`gltf-waliduj` (Khronos glTF-Validator) — **Apache License 2.0**. `model-viewer-kadr` (oparty na
komponencie `<model-viewer>` Google) — **Apache License 2.0**. `qr-marka` — zależnie od biblioteki
bazowej stylizacji QR, zwykle **MIT** (zweryfikuj plik `LICENSE` konkretnej instalacji przed użyciem
w materiale dla zewnętrznego klienta o restrykcyjnych wymogach licencyjnych). `open-screenshot-generator`
— potwierdzone testem: **MIT License** (plik `/danaco-nexus/danaco-programs/web/open-screenshot-generator/program/LICENSE`,
© 2026 Idrees Khan) — wolne komercyjnie, bez ograniczeń. Brak modeli AI w żadnym z czterech, brak
wymaganych kluczy API.
