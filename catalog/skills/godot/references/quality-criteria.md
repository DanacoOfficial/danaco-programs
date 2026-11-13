---
skill: godot
danaco-id: danaco-id-0020
program: godot
plik: references/quality-criteria.md
temat: "Po czym poznać grę dobrą i słabą: progi liczbowe i lista kontrolna przed oddaniem"
---

# Kryteria jakości gry: progi i lista kontrolna

Kiedy czytać ten plik: przed oddaniem projektu i wtedy, gdy nie wiesz, czy wynik jest „wystarczająco dobry”. Przymiotniki
(„ładny”, „płynny”) zastąp progami; tam, gdzie próg nie istnieje, stoi pytanie do zrzutu. Pomiary robi
`scripts/ocena-zrzutu.py`, resztę oglądasz (Read).

## Spis treści

1. Mechanika i pętla
2. Wygląd
3. Interfejs i sterowanie
4. Kod i testy
5. Eksport
6. Lista kontrolna przed oddaniem

## 1. Mechanika i pętla

| Kryterium | Dobre | Słabe |
|---|---|---|
| pętla podstawowa | zamyka się w 30–60 s, zawiera decyzję i ryzyko | kilka minut bez decyzji, samo klikanie |
| pierwsza nagroda | w ciągu 5 s od startu (pierwszy obiekt w zasięgu) | gracz błądzi bez celu |
| czytelność celu | cel widoczny bez objaśnienia w pierwszych 3 s | wymaga instrukcji tekstowej |
| trudność | rośnie albo kara za bezczynność (obiekty wygasają) | stała i bezkarna |
| nagroda za mistrzostwo | seria/mnożnik z oknem 1–2 s | liniowy wynik |
| koniec | jasny warunek, wynik, szybki powrót (jeden przycisk) | brak końca albo wymuszone menu |

## 2. Wygląd

| Kryterium | Próg |
|---|---|
| bohater kadru | jedna plama po przymrużeniu oczu |
| paleta | tło + 2 akcenty; najwyżej 3 odcienie spoza tła w kadrze |
| kontrast tekstu | co najmniej 4,5 : 1 (duży tekst 3 : 1) |
| obiekt do zebrania względem tła | co najmniej 3 : 1 i kształt różny od tła |
| skala tekstu | bohater : podpis co najmniej 3 : 1, trzy rozmiary |
| margines HUD od krawędzi | co najmniej 5% szerokości (60 px przy 1280) |
| światło | źródło ma poświatę, nie sam kolor |
| udział treści w kadrze rozgrywki | od 0,05 (pomiar) |
| kadr bez zbędnych elementów | brak licznika FPS, napisów deweloperskich, domyślnych ikon silnika |

## 3. Interfejs i sterowanie

- Wszystkie wejścia przez akcje w mapie wejścia; przepinanie nie wymaga zmiany kodu.
- Ruch z przyspieszeniem (6–10 × prędkość na sekundę), po przekątnej nie szybszy (`Input.get_vector`).
- Każdy przycisk ma styl `focus`; po pokazaniu menu fokus jest ustawiony (`grab_focus`).
- Stan nigdy tylko kolorem; teksty po polsku z polskimi znakami; brak komunikatów systemowych.
- Rozdzielczość bazowa i `canvas_items` + `keep`: gra wygląda poprawnie w oknie 640x360, 1280x720 i 1920x1080
  (sprawdź zrzutami przez `--resolution`).

## 4. Kod i testy

| Kryterium | Próg |
|---|---|
| logika bez węzłów (`RefCounted`) i testy | wszystkie zasady pokryte, `scripts/testy.sh` kod 0 |
| typowanie | `untyped_declaration=2`, `--check-only` czyste dla każdego `.gd` |
| determinizm | losowanie z ziarnem, czas jawnie (`uplyw(dt)`) |
| zęby testów | celowe zepsucie zasady daje kod 1 |
| liczby strojone | `@export` albo `const`, nie rozsiane w kodzie |
| brak śmieci | brak `print` diagnostycznych, zakomentowanego kodu, plików `.bak`, zrzutów w projekcie (`zrzuty/` poza eksportem) |

## 5. Eksport

| Platforma | Dowód |
|---|---|
| Linux | plik uruchamia się: `--headless --quit-after 3` wypisuje wersję silnika, kod 0 |
| Web | zrzut z przeglądarki obejrzany (`scripts/kontrola-web.sh`), brak napisu `Error`, nagłówki COOP/COEP dla wariantu z wątkami |
| Windows | plik powstał (ok. 109 MB); uruchomienie sprawdzone na strefie `windows` albo zapisane jako niesprawdzone |
| zawartość paczki | testy, zrzuty, filmy i notatki wyłączone przez `exclude_filter` (`.pck` małe: dla Latarnika 89 KB) |

## 6. Lista kontrolna przed oddaniem

1. Karta gry istnieje, a kierunek wybrano spośród trzech różnych ideą.
2. `scripts/testy.sh` kod 0; testy mają zęby.
3. Zrzuty stanów: start, rozgrywka, nagroda, koniec; każdy obejrzany; odpowiedź na osiem pytań (`screenshots-and-evaluation.md`).
4. `ocena-zrzutu.py`: kontrast regionów tekstu z progami, kadr nie pusty.
5. Eksport dla wskazanych platform; Web obejrzany w przeglądarce.
6. Projekt bez śmieci; sekrety i ścieżki bezwzględne nie w kodzie.
7. W raporcie: co sprawdzone (z liczbami), czego nie sprawdzono (np. wydajność na GPU, uruchomienie `.exe`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `godot` · danaco-id-0020 · plik `references/quality-criteria.md`
