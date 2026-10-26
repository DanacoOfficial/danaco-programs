---
skill: hyperframes
danaco-id: danaco-id-1139
program: hyperframes
plik: references/bledy-typowe-agenta.md
temat: "Czego agent zwykle nie robi albo robi źle przy ruchu w HyperFrames: dziewięć błędów ze sposobem naprawy"
---

# Błędy typowe agenta

## Kiedy czytać ten plik

Czytaj po zbudowaniu pierwszej wersji i przed oddaniem; dla każdego błędu podano objaw w klatkach i naprawę.

| # | Błąd | Objaw | Naprawa |
|---|---|---|---|
| 1 | Kod przed koncepcją: od razu tytuł, podtytuł i pasek postępu | film bez idei, wymienny pod każdą firmę | karta koncepcji (`koncepcja-ruchu.md`) i test: czy podtytuł da się podstawić pod inną firmę |
| 2 | Jeden kierunek, brak porównania | pierwszy pomysł trafia do oddania | trzy próbki 2–3 s, `warianty.sh`, wybór przez przekaz |
| 3 | Ocena „na liczbach”: render skończony i `check` zielony, klatek nie oglądano | ucięty polski znak, tytuł pod pasem, nakładające się warstwy | Read na `arkusz-N.png` i na jednej klatce pełnej; `check` nie widzi estetyki |
| 4 | Wszystko wjeżdża tak samo: `y:30` i `power3.out` | efekt prezentacji | jeden ruch główny, różne easingi dla ról, uderzenia i pauzy |
| 5 | Równe tempo: każda scena 3 s | brak napięcia, `zmiennosc_rytmu` poniżej 0,6 | scena krótsza od poprzedniej o 20–25%, pauza przed tytułem |
| 6 | Przenikania zamiast cięć | rozmyty, „firmowy” montaż | twarde `tl.set` i 0,15–0,3 s czerni |
| 7 | Tekst jako podpis (28 px, w rogu) w filmie, który ma być plakatem | napis nieczytelny na telefonie | dwa poziomy skali: 240–330 px i 22–30 px, nic pośrodku |
| 8 | Neon i gradient bez powodu: fiolet, cyjan, kula światła w rogu | „generator AI” | czerń, ciepła biel, jeden akcent użyty do jednej rzeczy |
| 9 | Losowość lub zegar w skrypcie (`Math.random`, `Date.now`) | inne klatki przy każdym renderze, błąd przy `-w` większym od 1 | tablice wartości i `steps()` |
| 10 | Dwa `fromTo` na tym samym elemencie bez `immediateRender:false` | błysk albo element widoczny od klatki 0 | `immediateRender:false` albo `set` i `to` (`receptury-gsap.md`) |
| 11 | Sceny w jednym pliku HTML, ale `data-start` na każdym elemencie | `timeline_track_too_dense` i trudna zmiana | kontenery sceny bez `data-start`, widoczność przez `tl.set` |
| 12 | Wideo bez dźwięku oddane jako zwiastun | uderzenia obrazu bez akcentu | planuj od dźwięku (`integracje.md`); w pliku bez muzyki zapisz to w raporcie |

## Przykład złe → dobre: otwarcie

Złe: tytuł wjeżdża z dołu w 0,6 s, pod nim pasek postępu, w tle fioletowa kula (to jest plansza z `assets/plansza-tytulowa.html`,
dobra do serii z danych, ale nie do zwiastuna). Dobre: czerń, linia światła rozwija się od środka przez 1,5 s,
pod nią drobna zapowiedź, cięcie do czerni; widz nie wie jeszcze, o czym film, ale wie, że będzie
spokojnie i z kontrolą. Różnica w kodzie to jedna linia `scaleX` i dwa `set` zamiast pięciu wjazdów.

## Przykład złe → dobre: ocena

Złe: „render 30 s, kod 0, check bez błędów, gotowe”. Dobre: trzy arkusze klatek obejrzane, `ocena-ruchu.py` z
krzywą aktywności (rytm: narastanie w uderzeniach, spadek w pauzie), klatka tytułu oglądnięta w pełnej
rozdzielczości, `ebur128` dla dźwięku, zdanie uzasadnienia wyboru kierunku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hyperframes` · danaco-id-1139 · plik `references/bledy-typowe-agenta.md`
