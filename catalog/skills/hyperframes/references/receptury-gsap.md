---
skill: hyperframes
danaco-id: danaco-id-1139
program: hyperframes
plik: references/receptury-gsap.md
temat: "Receptury ruchu w GSAP bezpieczne dla renderu klatka po klatce: wejścia, kamera, światło, ziarno, liczby, rysowanie linii"
---

# Receptury ruchu w GSAP

## Kiedy czytać ten plik

Czytaj, gdy piszesz oś czasu i szukasz ruchu, który wygląda profesjonalnie i przejdzie render klatka po klatce.
Każda receptura jest użyta w `assets/zwiastun-30s.html` albo `assets/ruch-tytulu.js` i obejrzana na klatkach.

## Zasady, które decydują o poprawności w renderze

1. **Czas z osi, nie z zegara.** Render przewija oś do klatki, więc żadnego `Date.now()`, `Math.random()`,
   `setTimeout`, `requestAnimationFrame`. Losowość zastąp tablicą wartości zapisaną w kodzie.
2. **`fromTo` z `immediateRender`.** Domyślnie `fromTo` ustawia stan początkowy od razu, w czasie 0. Dwa `fromTo` na
   tym samym elemencie (np. błysk na każdym uderzeniu) ustawiają wtedy stan początkowy ostatniego od pierwszej
   klatki. Dla tweenów powtarzanych na jednym elemencie podaj `immediateRender: false` albo użyj `tl.set` w
   chwili startu i `tl.to` po nim.
3. **Widoczność sceny przez `tl.set`.** Scena (kontener bez `data-start`) ma w CSS `opacity: 0`, a oś włącza ją
   `tl.set(id, { opacity: 1 }, od)` i wyłącza `tl.set(id, { opacity: 0 }, do)`. Twarde cięcie to właśnie
   `set`, nie krótki `to`.
4. **Elementy poza kadrem startują zamaskowane.** Element, który ma wejść w kadr później, ma stan początkowy w
   tweenie, nie w CSS (`gsap_css_transform_conflict`).
5. **Jedna oś, wszystko w niej.** Funkcje pomocnicze przyjmują `tl` i czas startu (jak `budujTytul(tl, t0, wariant)`):
   kierunki ruchu da się wtedy zamieniać zmienną i porównywać na próbkach.

## Wejścia tekstu

| Efekt | Kod | Kiedy |
|---|---|---|
| słowo wyostrza się | `fromTo(e, {opacity:0, y:18, filter:"blur(12px)"}, {opacity:1, y:0, filter:"blur(0px)", duration:0.5, ease:"power2.out"}, t)` | zdania w tle napięcia; rozmycie większe niż 16 px na dużym kroju jest brzydkie |
| uderzenie | `set(e,{opacity:1, scale:1.28}, t)` potem `to(e,{scale:1, duration:0.2, ease:"expo.out"}, t)` | pojedyncze słowo w ogromnym kroju |
| kolaps i rozjazd | `fromTo(h1,{letterSpacing:"-0.42em", filter:"blur(22px)", opacity:0},{letterSpacing:"0.06em", filter:"blur(0px)", opacity:1, duration:2.2, ease:"power3.out"}, t)` | tytuł jako „zbieranie się” liter |
| przesuw światła | gradient `linear-gradient(100deg, szary 38%, biały 50%, szary 62%)`, `background-size:300% 100%`, `background-clip:text`, tween `backgroundPosition` z `100% 0` na `0% 0` | tytuł metaliczny; wymaga jednego elementu tekstowego, bez `span` w środku |
| stagger | `to(".w", {opacity:1, stagger:0.3, ...}, t)` | tylko gdy odstęp jest stały; zmienne odstępy zapisz pętlą |

Zasada easingu: wejście ostre (`expo.out`, `power3.out`), ruch ciągły łagodny (`sine.inOut`, `none`), wyjście
szybkie (`power2.in`). Wszystko na `power3.out` to znak „slajdów”.

## Kamera

- Najazd: `fromTo(scena, {scale:1}, {scale:1.07, duration:czasSceny, ease:"none"}, odSceny)`. Skalujesz scenę, nie
  korzeń (korzeń ma `overflow: hidden`).
- Wstrząs: `[[14,-9],[-11,7],[8,-5],[-5,3],[2,-1],[0,0]].forEach(([x,y],k) => tl.to("#kamera",{x,y,duration:0.05,ease:"none"}, t+k*0.05))`.
- Przejazd między scenami „na oko ciągły”: obie sceny mają ten sam kierunek najazdu; zmiana kierunku w cięciu daje
  wrażenie nowego ujęcia.

## Światło, błysk i ziarno

- Linia światła: element 3 px z `box-shadow: 0 0 40px 6px rgba(akcent,0.55)`, `fromTo(el,{scaleX:0},{scaleX:1,duration:1.5,ease:"expo.inOut"})`.
- Błysk: pełnoekranowy biały element `opacity:0`; na trafieniu `fromTo({opacity:0.55},{opacity:0,duration:0.3,ease:"power2.out",immediateRender:false})`.
- Ziarno: tło SVG z `feTurbulence` (`baseFrequency 0.9`, `stitchTiles='stitch'`) w elemencie większym od kadru o 300 px z
  każdej strony; `fromTo(el,{x:0,y:0},{x:-240,y:-170,duration:czasFilmu,ease:"steps(900)"})`, gdzie 900 to 30 kl./s razy
  30 s. Liczbę kroków policz jako `fps * czas`.
- Winieta: element z `radial-gradient(ellipse at center, transparent 45%, rgba(0,0,0,0.65) 100%)`; nie animuj jej
  (statyczna winieta jest tańsza w renderze od animowanej).

## Liczba, linia, maska

- Liczba rosnąca do wartości: `const o={v:0}; tl.to(o,{v:20,duration:1.2,ease:"power2.out",onUpdate:()=>el.textContent=Math.round(o.v)},t)`.
  `onUpdate` jest bezpieczne w renderze, bo wykonuje się przy przewinięciu osi.
- Linia rysowana: `path` SVG z `stroke-dasharray` równym długości (`getTotalLength()`), tween `strokeDashoffset` od długości do 0.
- Odsłanianie maską: kontener `overflow:hidden`, tekst w środku `y:"100%"` do `y:0` (`power3.out`, 0,7 s). Czystsze od zaniku, bo
  nic nie jest półprzezroczyste.
- Przekreślenie: element 4 px z `transform-origin:left`, `scaleX` od 0 do 1 w 0,5 s `expo.inOut`.

## Wydajność renderu

Rozmycie (`filter: blur`) i `mix-blend-mode` na pełnym kadrze są drogie w Chrome bez GPU: ziarno i winieta
na stałe, rozmycie tylko na elementach tekstu, nigdy na kontenerze sceny. Jeśli 30-sekundowy render trwa
dłużej niż 10 minut, usuń `filter` ze słów zdań i zostaw przejście samym `opacity` i `y`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hyperframes` · danaco-id-1139 · plik `references/receptury-gsap.md`
