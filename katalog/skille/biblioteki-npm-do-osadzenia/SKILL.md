---
name: biblioteki-npm-do-osadzenia
description: "Cztery biblioteki JavaScript instalowane do projektu klienta (nie samodzielne polecenia CLI) — syntezator wideo GLSL w przeglądarce (`hydra-synth`), ziarno filmowe/faktura papieru dla szkiców p5.js (`p5.grain`), wzorce muzyczne TidalCycles w przeglądarce (`strudel`/`@strudel/web`) i kreator stron/maili przeciągnij-upuść (`grapesjs`, z wtyczką MJML). Sięgaj po ten skill przy: „animowane tło strony z kodu (nie plik wideo)\", „ziarno/faktura na plakacie generatywnym p5.js\", „interaktywna muzyka generowana kodem na stronie\", „edytor newslettera/landing page do panelu klienta bez programisty\". Pokazuje metodę weryfikacji bibliotek przeglądarkowych bez frameworka testowego: serwer lokalny + headless Chrome (zrzut ekranu dla grafiki, zrzut DOM dla wyniku logiki)."
license: p5.grain — MIT. grapesjs + grapesjs-mjml — BSD-3-Clause. hydra-synth — AGPL-3.0. @strudel/web — AGPL-3.0-or-later. Dwie ostatnie wymagają uwagi przy usłudze sieciowej opartej na nich — patrz sekcja 8.
---

# Biblioteki JS do osadzenia: hydra-synth, p5.grain, strudel, grapesjs

## 1. Co to jest i kiedy sięgać

Cztery biblioteki **do zainstalowania w projekcie klienta** (`pnpm add …`), działające **w
przeglądarce odbiorcy**. Nie mają polecenia CLI, więc ich wynik sprawdza się inaczej niż zwykłego
programu: serwer lokalny + Chrome bez okna (sekcja 2).

| Biblioteka (wersja na serwerze) | Funkcja | Rysuje/działa w |
|---|---|---|
| `hydra-synth` 1.4.0 | syntezator wideo GLSL na żywo (oscylatory, szum, kalejdoskop, sprzężenia) | `<canvas>` WebGL |
| `p5.grain` 0.8.0 (z `p5` 2.3.4) | ziarno filmowe, faktura papieru, nakładki tekstur dla szkiców p5.js | `<canvas>` 2D |
| `@strudel/web` 1.3.0 | wzorce muzyczne w stylu TidalCycles, granie przez Web Audio | Web Audio API |
| `grapesjs` + `grapesjs-mjml` | kreator stron i maili przeciągnij-upuść, eksport HTML/CSS lub MJML→HTML | DOM |

Instalacje referencyjne (z gotowymi przykładami `przyklady/*.html`):
`/danaco-nexus/danaco-programs/web/biblioteki-generatywne/program/` (hydra, p5.grain, strudel) i
`/danaco-nexus/danaco-programs/web/prototypy-ui/program/` (grapesjs, grapesjs-mjml).

**Kiedy NIE używać:**
- Potrzebny **plik** wideo/animacji (reklama, post) → `hyperframes`/`remotion`/`processing-java`.
  `hydra-synth` generuje obraz na żywo u odbiorcy; plik z niego to osobne przechwytywanie.
- Potrzebny **plik audio** → `python-dzwiek`/`csound`/`lmms`. Strudel gra dopiero po geście
  użytkownika i nie eksportuje `.wav`.
- Komponenty aplikacji dla programistów → `ladle`/`histoire` (skill
  `narzedzia-systemu-projektowego-web`). `grapesjs` to edytor **treści** dla marketera.
- Wysyłka i testowanie poczty → skill `poczta-narzedzia` (Mailpit) po wygenerowaniu HTML tutaj.

## 2. Metoda weryfikacji bez frameworka testowego

Trzy kroki: (1) dowiązanie `node_modules` zamiast instalacji, (2) `python3 -m http.server` tylko na
127.0.0.1, (3) Chrome bez okna — **zrzut ekranu** dla bibliotek rysujących, **zrzut DOM** dla
bibliotek liczących (wynik JS wpisz do elementu strony albo `document.title`).

```bash
P=$TMPDIR/moj-projekt; mkdir -p $P
ln -sfn /danaco-nexus/danaco-programs/web/biblioteki-generatywne/program/node_modules $P/node_modules
python3 -m http.server 8981 --bind 127.0.0.1 --directory $P >/dev/null 2>&1 & SRV=$!
env -u DISPLAY chrome --headless=new --no-sandbox --disable-gpu --window-size=800,500 \
  --virtual-time-budget=2000 --screenshot=$P/zrzut.png http://127.0.0.1:8981/strona.html
env -u DISPLAY chrome --headless=new --no-sandbox --disable-gpu --virtual-time-budget=4000 \
  --dump-dom http://127.0.0.1:8981/logika.html > $P/dom.html
kill $SRV
```

- `env -u DISPLAY` zawsze (wspólny ekran wirtualny bywa zawieszony), `--no-sandbox` zawsze.
- `--window-size` ustaw równe płótnu, inaczej zrzut ma marginesy okna (domyślnie 800×600).
- `--virtual-time-budget` (ms) przyspiesza zegar strony: 2000 wystarcza dla grafiki, 4000 dla
  inicjalizacji Strudela i GrapesJS.
- Na stderr zawsze pojawiają się ostrzeżenia D-Bus (`UPower`, `NetworkManager`,
  `ServiceUnknown`) — to szum środowiska bez pulpitu. Sukces ocenia się **po pliku wynikowym**.
- Sprawdzone 01.10.2026: jeden zrzut trwa 0,7–1,0 s (dominuje start Chrome).
- WebGL działa także bez `--use-gl=angle --use-angle=swiftshader`: zrzut przykładu hydry 640×360
  miał średnią jasność 0,3693 z flagami i 0,3693 bez nich. Flagi można dodać jako jawną deklarację
  renderera programowego, ale nie są warunkiem działania w tej wersji Chrome.

**Pomiar, że obraz „coś zawiera”** (zamiast oglądania każdego zrzutu):
```bash
magick zrzut.png -format "jasnosc=%[fx:mean] kontrast=%[fx:standard_deviation]\n" info:
```
Pusty/czarny canvas daje `jasnosc≈0`, `kontrast≈0`. Pusty biały — `jasnosc≈1`. Prawidłowa scena
hydry: jasność 0,3–0,4, kontrast ~0,27.

## 3. hydra-synth — tło generatywne

### Kryteria dobrego tła
- **Tło nie konkuruje z treścią.** Tekst na tle hydry musi mieć kontrast ≥ 4,5:1 — w praktyce
  przyciemnij efekt (`.color(…)` z niskimi wartościami albo `.brightness(-0.3)`) lub połóż półprzezroczystą
  warstwę CSS pod tekstem. Sprawdź kontrast na zrzucie w najjaśniejszym miejscu pod tekstem.
- **Ruch spokojny.** Prędkość oscylatora `osc(freq, sync, offset)`: `sync` 0,02–0,1 daje
  powolny dryf; > 0,3 męczy przy dłuższym czytaniu.
- **Koszt.** Hydra renderuje każdą klatkę `requestAnimationFrame`, w pełnej rozdzielczości płótna.
  Na tło wystarcza połowa rozdzielczości (`h.setResolution(w/2, h/2)` + CSS rozciągający canvas) —
  rozmycie i tak jest częścią estetyki.
- **Dostępność.** Szanuj `prefers-reduced-motion`: wtedy renderuj jedną klatkę i zatrzymaj pętlę
  (przepis 2). Wstrzymuj, gdy karta jest ukryta (`visibilitychange`).

### Przepis 1 — scena podstawowa
```html
<canvas id="c" width="1280" height="720"></canvas>
<script src="node_modules/hydra-synth/dist/hydra-synth.js"></script>
<script>
const h = new Hydra({ canvas: document.getElementById('c'), detectAudio: false,
  makeGlobal: true, preserveDrawingBuffer: true, precision: 'highp' });
osc(10, 0.1, 1.2).color(0.55, 0.45, 0.95).modulate(noise(2.5, 0.1), 0.3).kaleid(4).out();
</script>
```
- `detectAudio: false` — inaczej biblioteka prosi o mikrofon.
- `preserveDrawingBuffer: true` — bez tego zrzut ekranu/`toDataURL` może zwrócić pustą klatkę.
- `precision: 'highp'` — notatka instalacyjna twierdzi, że bez tego `noise()` daje czerń na Mesa
  llvmpipe. Na tym serwerze nie odtworzono problemu (jasność 0,3007 bez vs 0,3006 z), ale to
  tani środek zapobiegawczy na słabszych GPU telefonów — zostaw.

### Przepis 2 — klatka deterministyczna (zrzut powtarzalny, tryb „ograniczonego ruchu”)
```js
const h = new Hydra({ canvas, detectAudio:false, makeGlobal:true,
  preserveDrawingBuffer:true, precision:'highp', autoLoop:false });
osc(10,0.1,1.2).color(0.55,0.45,0.95).modulate(noise(2.5,0.1),0.3).kaleid(4).out();
for (let i = 0; i < 60; i++) h.tick(16.7);   // 60 klatek ≈ 1 s czasu sceny
```
Sprawdzone 01.10.2026: dwa zrzuty z `autoLoop:false` + `tick()` różniły się w **0 pikselach**
(`magick compare -metric AE`), a dwa zrzuty sceny z pętlą automatyczną — w 61 959 pikselach (27 %).
Stosuj ten tryb do: zrzutów do porównań i akceptacji klienta, statycznego plakatu z efektu hydry,
fallbacku `prefers-reduced-motion`.

### Typowe błędy
| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| zrzut czarny, `jasnosc=0` | brak `preserveDrawingBuffer`, błąd składni w łańcuchu, brak `.out()` | dodaj opcję; sprawdź `--enable-logging=stderr --v=0` |
| prośba o mikrofon | `detectAudio` domyślnie `true` | `detectAudio:false` |
| wentylator laptopa klienta | pełna rozdzielczość 4K, wiele `modulate` | `setResolution` w dół, mniej warstw |
| dwa zrzuty „tej samej” sceny różne | pętla czasu rzeczywistego | przepis 2 |

## 4. p5.grain — ziarno i faktura

### Co faktycznie jest w 0.8.0
Funkcje (sprawdzone w `node_modules/p5.grain/p5.grain.js`): `p5grain.setup()`,
`applyMonochromaticGrain(amount, shouldUpdateAlpha?, pg?)`, `applyChromaticGrain(amount, …)`,
`tinkerPixels(cb)`, `loopPixels(cb)`, `textureOverlay(img, {mode, reflect, animate})`,
`textureAnimate(element, {atFrame, amount})`. **Nie ma `applyDuotoneGrain`** — wywołanie kończy się
`ReferenceError: applyDuotoneGrain is not defined` (sprawdzone 01.10.2026; wcześniejsza wersja
skilla błędnie opisywała ją jako „niejednoznaczną”). Efekt duotonu rób paletą sceny +
`applyMonochromaticGrain`.

### Dobór siły ziarna (zmierzone)
Scena 800×500 (gradient #12112a→#3b2f8f, koło, napis). Amplituda szumu = średnia różnica między
obrazem a jego rozmyciem na gładkim fragmencie gradientu; rozmiar PNG zrzutu:

| `amount` | amplituda szumu (0–255) | PNG | odbiór |
|---|---|---|---|
| 0 | 0,1 | 13,7 kB | gładko, na gradiencie widoczne pasmowanie |
| 12 | 4,4 | 485 kB | subtelna „analogowość”, pasmowanie znika |
| 28 | 9,9 | 644 kB | wyraźne ziarno filmowe, plakat |
| 60 | 17,8 | 885 kB | ciężka faktura, tekst drobny traci czytelność |
| chromatic 28 | 7,2 | 882 kB | kolorowe ziarno, „cyfrowy szum” |

Reguła: amplituda ≈ 0,35 × `amount`. **Do UI i tła strony 8–15, do plakatu 20–35, powyżej 40
tylko jako świadomy efekt.** Ziarno to świetny lek na pasmowanie gradientów (banding) — nawet
`amount` 8–12 je usuwa.

Pomiar amplitudy na własnym zrzucie (fragment bez krawędzi):
```bash
magick zrzut.png -crop 200x100+20+20 +repage -colorspace gray \( +clone -blur 0x3 \) \
  -compose difference -composite -format "%[fx:mean*255]\n" info:
```

### Przepis 3 — plakat z ziarnem
```html
<script src="node_modules/p5/lib/p5.min.js"></script>
<script src="node_modules/p5.grain/dist/p5.grain.min.js"></script>
<script>
function setup(){ createCanvas(800,500); pixelDensity(1); p5grain.setup(); noLoop(); }
function draw(){
  const c1=color('#12112a'), c2=color('#3b2f8f');
  for(let y=0;y<height;y++){ stroke(lerpColor(c1,c2,y/height)); line(0,y,width,y); }
  noStroke(); fill('#8b7cf6'); circle(560,230,260);
  fill('#f4f1ea'); textSize(64); text('Nexus',70,300);
  applyMonochromaticGrain(28);
}
</script>
```
Decyzje: `pixelDensity(1)` — inaczej na ekranie retina ziarno jest 2× drobniejsze niż na zrzucie i
klient widzi co innego niż akceptował. `noLoop()` — ziarno jest losowe w każdej klatce; animowane
ziarno (bez `noLoop`) kosztuje pełne przeliczenie pikseli w każdej klatce (dla 1920×1080 to ~8 mln
operacji/klatkę) — na tło strony użyj raczej statycznej tekstury PNG + `textureAnimate` (przesuwa
element CSS, nie liczy pikseli).

### Konsekwencje dla eksportu
Ziarno zwiększa PNG 30–60× (13,7 kB → 644 kB). Do sieci eksportuj plakat z ziarnem jako **JPEG/WebP
q≈85** (ziarno maskuje artefakty kompresji), nie PNG. Dla druku — PNG/TIFF w docelowej
rozdzielczości, z ziarnem nałożonym w tej rozdzielczości (skalowanie gotowego ziarna rozmywa je).

## 5. Strudel — wzorce muzyczne

### Kryteria
Logikę wzorca (jakie nuty, kiedy) testuje się bez dźwięku — `queryArc(od, do)` zwraca zdarzenia
(`haps`) z polami `whole`, `part`, `value`, `context`. Odtwarzanie dźwięku wymaga gestu
użytkownika (polityka autoplay przeglądarek) — strona **musi** mieć przycisk „Graj”, który
wywołuje `initStrudel()`/`.play()`; bez niego na produkcji panuje cisza.

### Przepis 4 — zapytanie o wzorzec, wynik posortowany
```html
<div id="w"></div>
<script src="node_modules/@strudel/web/dist/index.js"></script>
<script>(async()=>{
  await initStrudel();                       // przed note()/s() — inaczej „not defined”
  const haps = note("<c3 e3 g3 b3>").queryArc(0, 8)
    .sort((a,b)=>a.whole.begin.valueOf()-b.whole.begin.valueOf());
  document.getElementById('w').textContent =
    haps.map(x=>x.value.note+'@'+x.whole.begin.valueOf()).join(' ');
})()</script>
```
Sprawdzone 01.10.2026 (`--dump-dom`, budżet 4000 ms):
- bez sortowania `queryArc(0,8)` zwraca `c3 c3 e3 e3 g3 g3 b3 b3` — **kolejność tablicy nie jest
  chronologiczna**;
- po sortowaniu po `whole.begin`: `c3@0 e3@1 g3@2 b3@3 c3@4 e3@5 g3@6 b3@7` — poprawnie;
- mini-notacja `note("c3 [e3 g3] ~ b3*2")` w cyklu 0–1: `c3@0 e3@1/4 g3@3/8 b3@3/4 b3@7/8`
  (`[…]` dzieli krok, `~` pauza, `*2` powtórzenie w kroku); `whole.begin.toFraction()` daje ułamki;
- `s("bd*4, hh*8")` w jednym cyklu: 12 zdarzeń (przecinek = warstwy równoległe).

Te asercje (liczba zdarzeń, czasy jako ułamki) to właściwy test regresji wzorca po zmianach.

### Typowe błędy
- `note is not defined` — brak `await initStrudel()`.
- Cisza na stronie produkcyjnej — brak gestu; AudioContext w stanie `suspended`.
- Tempo: Strudel mierzy w cyklach na minutę (`setcpm(30)` ≈ 120 BPM przy 4 krokach na cykl).
- Próbki (`s("bd")`) ładują się z sieci — strona offline/z CSP blokującym obce hosty zagra tylko
  syntezatory (`sawtooth`, `square`, `triangle`, `sine`).

## 6. GrapesJS — edytor stron i maili

### Kryteria dobrego maila HTML (to, co oceniasz w eksporcie)
- szerokość treści ≤ 600 px, układ na tabelach (Outlook używa silnika Worda);
- komentarze warunkowe `<!--[if mso]>` obecne (MJML je generuje);
- `lang="pl"`, niepusty `<title>`, **preheader** (tekst podglądu w skrzynce);
- rozmiar HTML < 102 kB — Gmail obcina dłuższe wiadomości („Wyświetl całą wiadomość”);
- obrazy z `alt`, przycisk jako tabela z tłem (nie obraz), linki bezwzględne `https://`.

### Przepis 5 — MJML→HTML programowo
```html
<link rel="stylesheet" href="node_modules/grapesjs/dist/css/grapes.min.css">
<div id="gjs"></div><pre id="w"></pre>
<script src="node_modules/grapesjs/dist/grapes.min.js"></script>
<script src="node_modules/grapesjs-mjml/dist/index.js"></script>
<script>
const editor = grapesjs.init({ container:'#gjs', height:'700px', fromElement:false,
  storageManager:false, plugins:[window['grapesjs-mjml'].default || window['grapesjs-mjml']],
  components:`<mjml lang="pl"><mj-head><mj-title>Nexus - nowości</mj-title>
    <mj-preview>Agent przygotuje ofertę w 3 minuty</mj-preview></mj-head>
    <mj-body background-color="#f4f1ea">…</mj-body></mjml>` });
editor.on('load', () => setTimeout(() => {
  const r = editor.runCommand('mjml-code-to-html');
  document.getElementById('w').textContent = r.html;
  document.title = 'bledy:' + (r.errors||[]).length;
}, 1000));
</script>
```
`setTimeout` ≥ 1000 ms po `load` jest konieczny — wtyczka inicjuje się asynchronicznie; wcześniej
wynik bywa pusty.

Wyciągnięcie pliku z DOM — **z dekodowaniem encji** (zawartość `<pre>` jest serializowana jako
`&lt;table…`; zapis wprost dałby widoczne encje zamiast znaczników):
```bash
python3 - <<'EOF'
import re, html
t = open('dom.html').read()
print(re.search(r'<title>([^<]*)', t).group(1))          # bledy:0
h = html.unescape(re.search(r'<pre id="w">(.*?)</pre>', t, re.S).group(1))
open('mail.html','w').write(h)
print(len(h.encode()), 'tabel', h.count('<table'), 'mso', h.count('[if mso'))
EOF
```
Sprawdzone 01.10.2026 na przykładzie z `prototypy-ui/przyklady/grapesjs-mjml.html`: `bledy:0`,
5580 B, 5 tabel, 5 bloków `[if mso`, 1 × `max-width:600px`, ale **`<title></title>` pusty i
`lang="und"`**. Po dodaniu `lang="pl"`, `<mj-title>` i `<mj-preview>` (jak wyżej): 5794 B,
`lang="pl"`, tytuł wypełniony, ukryty preheader na początku treści.

### Walidacja `vnu` — czytaj z filtrem
`vnu --errors-only mail.html` na poprawnym mailu z MJML zgłasza 7 błędów, które są **zamierzone**:
`xmlns:v`/`xmlns:o` (przestrzenie nazw Outlooka), `mso-table-lspace`/`mso-*` (CSS Outlooka) i —
bez `mj-title` — pusty tytuł. Filtruj je i reaguj tylko na resztę:
```bash
vnu --errors-only mail.html 2>&1 | /usr/bin/grep -v -E 'mso-|xmlns:'
```
Po poprawkach z przepisu 5 wynik filtrowany jest pusty (sprawdzone 01.10.2026). Dalej: wysyłka
testowa przez Mailpit (`poczta-narzedzia`) i ocena na prawdziwych klientach.

### Przepis 6 — zwykła strona (bez MJML)
```js
const editor = grapesjs.init({ container:'#gjs', height:'400px', fromElement:false,
  storageManager:false, components:'<h1>Oferta Danaco</h1><p>Treść landing page.</p>' });
editor.on('load', () => setTimeout(() => {
  document.title = 'HTML:' + editor.getHtml().length + ' CSS:' + editor.getCss().length;
}, 500));
```
Wynik próby: `HTML:61 CSS:47`. Wtyczka MJML potrzebna tylko dla maili. Do panelu klienta
włącz `storageManager` (localStorage albo własny endpoint `remote`) — w przykładach jest
wyłączony, więc praca w edytorze ginie po odświeżeniu.

## 7. Łańcuchy i kontrola końcowa

- **Tło strony wydarzenia**: hydra (przepis 1) na żywo + statyczna klatka z przepisu 2 jako
  `poster`/fallback `prefers-reduced-motion`; plik wideo z tego samego efektu — przechwytywanie
  klatek osobnym narzędziem.
- **Plakat generatywny**: p5 + p5.grain (przepis 3) → zrzut → `magick` do JPEG/WebP (sieć) lub
  PNG w rozdzielczości druku.
- **Newsletter**: treść → GrapesJS+MJML (przepis 5) → `html.unescape` → `vnu` z filtrem → Mailpit
  → wysyłka systemem klienta.

Lista kontrolna przed oddaniem:
1. Zrzut ma oczekiwany rozmiar (`magick identify`) i niezerowy kontrast.
2. Dla ziarna: zmierzona amplituda mieści się w przedziale dla zastosowania (sekcja 4).
3. Dla wzorca muzycznego: asercje liczby i czasów zdarzeń po sortowaniu.
4. Dla maila: `bledy:0`, filtrowany `vnu` pusty, rozmiar < 102 kB, `lang`, tytuł, preheader.
5. Licencja AGPL zgłoszona klientowi, jeśli użyto hydry lub Strudela.
6. Serwer `http.server` zatrzymany (`kill $SRV`), pliki próbne usunięte `rm`.

## 8. Licencje

`p5.grain` — MIT; `grapesjs` + `grapesjs-mjml` — BSD-3-Clause: wolne komercyjnie.
`hydra-synth` — AGPL-3.0; `@strudel/web` — AGPL-3.0-or-later. AGPL wymaga udostępnienia źródeł
także przy udostępnianiu programu **jako usługi sieciowej**. Na statycznej stronie kod biblioteki i
tak trafia do przeglądarki odbiorcy, więc ryzyko jest niskie; uwagi prawnej wymaga (a) zmieniona
wersja biblioteki wystawiona bez publikacji zmian, (b) zamknięty produkt SaaS zbudowany wokół tych
bibliotek. Zawsze zgłoś AGPL klientowi przy przekazaniu projektu — decyzja o ryzyku należy do niego.
