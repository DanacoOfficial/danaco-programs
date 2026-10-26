---
skill: inkscape
danaco-id: danaco-id-0572
program: inkscape
plik: references/rzemioslo-logo.md
temat: "Rzemiosło logotypu – jak myśli projektant identyfikacji"
---

# Rzemiosło logotypu – jak myśli projektant identyfikacji

## Kiedy czytać ten plik

Czytaj ten plik, gdy projektujesz albo oceniasz logo, składasz paczkę dla klienta lub budujesz favicony: zasady znaku, siatka, kontrast, warianty, rozmiary.


Czytaj, gdy zadanie to zaprojektowanie, odświeżenie albo przygotowanie logo do przekazania klientowi.
Inkscape jest tu narzędziem wykonawczym – jakość decyduje się w regułach poniżej.

## 1. Anatomia i nazewnictwo

| Termin | Znaczenie | Konsekwencja dla plików |
|---|---|---|
| sygnet (znak) | element graficzny bez tekstu | osobny plik; źródło favicon, awatara, ikony aplikacji |
| logotyp | nazwa złożona krojem/literami | zawsze w krzywych; litery często korygowane ręcznie |
| logo (znak firmowy) | sygnet + logotyp w ustalonym układzie | układy: poziomy, pionowy, sam sygnet |
| deskryptor / tagline | dopisek („PRACOWNIA STOLARSKA”) | osobny wariant bez niego – znika poniżej min. rozmiaru |
| pole ochronne | pusty margines wokół logo | wyrażany w module (np. wysokość litery „B”), nie w px |

## 2. Zasady konstrukcji (co odróżnia logo profesjonalne od „ładnego obrazka”)

1. **Działa w jednym kolorze.** Najpierw projekt mono-czarny; barwy i gradienty dopiero potem. Jeśli
   sygnet bez gradientu traci sens – projekt jest słaby (gradient nie wydrukuje się w tłoczeniu,
   haftcie, grawerze, na pieczątce, w faksie, w sitodruku jednobarwnym).
2. **Działa mały.** Test: sygnet w 16×16 px i logotyp przy wysokości 24 px CSS. W `zestaw-logo.sh` miarą
   jest wypełnienie favicon-16 (≥ 15% pikseli pełnych); poniżej – znak jest za cienki, uprość go
   (pogrub linie do ≥ 1/16 boku, usuń detale < 1/32 boku).
3. **Grubości linii są celowe**: najcieńszy element ≥ 1/3 grubości najgrubszego albo wyraźnie
   zamierzony kontrast. Linie (stroke) zamieniaj na kontury (`object-stroke-to-path`) w wersji
   końcowej – grubość obrysu nie skaluje się przewidywalnie we wszystkich programach.
4. **Korekty optyczne**: koło i trójkąt muszą wystawać 2–4% poza linię bazową i wysokość wersalików,
   by wyglądały na równe kwadratowi; środek optyczny jest nieco wyżej niż geometryczny; poziome kreski
   cieńsze od pionowych o ~5–10% (inaczej wyglądają na grubsze).
5. **Siatka i moduł**: wymiary elementów jako wielokrotności jednego modułu (np. 4 px przy szerokości
   sygnetu 64). Ułatwia to budowę favicon na siatce pikseli i opis pola ochronnego.
6. **Krój**: dla logotypu wybierz krój o wyrazistych, rozpoznawalnych kształtach liter. Na serwerze: `/danaco-nexus/danaco-programs/assets/kroje` (fontsource, Google Fonts) –
   sprawdź `fc-match "Nazwa"`; kerning par w logotypie koryguj ręcznie (`letter-spacing` to tylko
   tracking całości).
7. **Tracking wersalików**: deskryptor wersalikami potrzebuje rozstrzelenia 5–15% stopnia pisma
   (w przykładzie: 4 px przy 20 px = 20% – świadomie szeroko); tekst minuskułowy – 0 lub ujemny w
   dużych stopniach.

## 3. System wariantów (komplet, który klient powinien dostać)

| Wariant | Tło | Kiedy | Kontrola |
|---|---|---|---|
| pozytyw (pełny kolor) | jasne | domyślny | każda barwa ≥ 3:1 do tła (WCAG 1.4.11 – grafika) |
| negatyw | ciemne | ciemne strony, slajdy, folie | barwy ciemne → jasne; detale wewnętrzne zostają |
| mono czarne | jasne | druk 1-kolor, faks, pieczątka, grawer | detale wewnętrzne = tło (wycięte), nie barwa znaku |
| mono białe | ciemne / zdjęcie | nadruk na zdjęciach, tłoczenie | j.w. |
| sam sygnet | dowolne | favicon, awatar, ikona aplikacji | kwadrat z marginesem 8–12% |
| bez deskryptora | dowolne | małe rozmiary | min. szerokość logo z deskryptorem zwykle 120 px / 30 mm |

`scripts/warianty-logo.py` generuje 4–5 wariantów i liczy kontrast; wynik „SŁABO” dla pozytywu
z jasnym gradientem (np. 2,8:1 jasnej zieleni na kremowym tle) to realny problem projektu: przyciemnij
jasny koniec gradientu albo dodaj kontur – nie ignoruj go.

## 4. Barwy marki – jak je zapisać

- **HEX/sRGB** – źródło prawdy na ekran. W SVG zawsze 6-cyfrowy HEX, bez `rgba()` z alfą
  (przezroczystość barwy marki daje inny kolor na każdym tle).
- **CMYK** – podawaj jako wynik konwersji (profil FOGRA39 / „ISO Coated v2” dla offsetu powlekanego
  w Europie); Ghostscript bez profilu daje wartości przybliżone – dla krytycznej barwy marki poproś
  drukarnię o proof. Ciemne tła: kontroluj TAC (`druk-cmyk.sh`; #1E2A23 → 273%).
- **Pantone** – nie da się wyliczyć wiernie z RGB; to decyzja na wzorniku, zapisz w księdze znaku jako
  „do potwierdzenia na wzorniku”.
- Kontrast barwy tekstu deskryptora do tła ≥ 4,5:1 (to tekst – WCAG 1.4.3).

## 5. Minimalne rozmiary i pole ochronne

- Pole ochronne: zwykle wysokość sygnetu × 0,25–0,5 albo wysokość wersalika logotypu. Zapisz jako
  regułę modułową („x = wysokość litery B; pole = 1x z każdej strony”).
- Minimalny rozmiar: ekran – szerokość, przy której deskryptor ma ≥ 9 px wysokości wersalika
  (w przykładzie: deskryptor 20 jednostek przy logo 480 → logo ≥ ~300 px z deskryptorem; mniejsze –
  wariant bez deskryptora). Druk – wersalik deskryptora ≥ 1,5 mm.

## 6. Favicon i ikony aplikacji

- Źródło: sam sygnet, kwadrat, margines 6–12%. Nie skaluj całego poziomego logo do 16 px.
- Rozmiary: 16, 32, 48 (→ `favicon.ico`), 180 (apple-touch-icon, bez przezroczystości – tło
  pełne!), 192 i 512 (manifest PWA; 512 także jako `maskable` z marginesem 20%).
- Przy 16 px szczegóły < 1 px znikają lub szarzeją – rozważ osobny, uproszczony rysunek dla 16/32
  (tzw. pixel hinting: krawędzie na całych pikselach przy siatce 16).
- Kod HTML:
  ```html
  <link rel="icon" href="/favicon.ico" sizes="48x48">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/favicon-180.png">
  <link rel="manifest" href="/manifest.webmanifest">
  ```
  `favicon.svg` może zawierać `@media (prefers-color-scheme: dark)` w `<style>` – wariant na ciemny
  pasek kart.

## 7. Paczka dla klienta (nazewnictwo i zawartość)

```
marka-logo/
  wektor/   logo-poziome-pozytyw.svg  .pdf   (krzywe, plain SVG)  + negatyw, mono-czarne, mono-biale, sygnet
  druk/     logo-poziome-cmyk.pdf (CMYK, krzywe)  + opis barw (HEX / CMYK / Pantone do potwierdzenia)
  ekran/    logo-poziome-{1x,2x,3x}.png (przezroczyste), logo-web.svg (svgo)
  ikony/    favicon.ico, favicon.svg, favicon-{16,32,48,180,192,512}.png, manifest.webmanifest
  zasady.pdf  pole ochronne, min. rozmiary, barwy, zakazy (nie rozciągać, nie zmieniać barw, nie dodawać cieni)
```
Nazwy plików: małe litery, bez spacji i polskich znaków, układ-wariant-format.

## 8. Najczęstsze błędy projektowe (rozpoznawanie w wyniku)

| Objaw w wyniku | Przyczyna | Naprawa |
|---|---|---|
| favicon-16 to „szara plama” (wypełnienie < 15% albo > 70%) | sygnet za cienki / za gęsty | uproszczona wersja dla 16–32 px |
| logo „pływa” w ramce, różne marginesy w PNG | viewBox z marginesem artboardu | `--export-area-drawing` (wzorzec w krzywych) |
| mono-czarne bez detalu wewnętrznego | biała żyłka zamieniona na czarny | `--detal "#FFFFFF"` albo wycięcie (path-difference) |
| tekst deskryptora nieczytelny w stopce strony | deskryptor przy logo < 300 px | wariant bez deskryptora |
| barwa marki inna w druku | konwersja RGB → CMYK bez profilu / jasny gradient | proof, korekta CMYK, ograniczenie gradientu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `inkscape` · danaco-id-0572 · plik `references/rzemioslo-logo.md`