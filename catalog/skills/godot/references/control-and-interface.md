---
skill: godot
danaco-id: danaco-id-0020
program: godot
plik: references/control-and-interface.md
temat: "Sterowanie (mapa wejścia) i interfejs gry: hierarchia, motyw, stany ekranu"
---

# Sterowanie i interfejs gry

Kiedy czytać ten plik: gdy definiujesz wejście gracza albo budujesz ekran z liczbą punktów, czasem, menu i
komunikatem końca. Dwa najczęstsze błędy agenta: klawisze wpisane na sztywno w kodzie (`Input.is_key_pressed(KEY_W)`),
przez co nic nie da się przepiąć ani przetestować, oraz interfejs z domyślnym motywem Godot: szare przyciski, brak
hierarchii, brak widocznego fokusu.

## Spis treści

1. Mapa wejścia w `project.godot`
2. Odczyt wejścia w kodzie
3. Wejście w testach i zrzutach
4. Hierarchia ekranu gry
5. Motyw: krój, kolory, style
6. Stany ekranu
7. Dostępność

## 1. Mapa wejścia w `project.godot`

Akcje definiuje sekcja `[input]`; każda ma `deadzone` i listę zdarzeń. Używaj `physical_keycode` (położenie klawisza,
działa na każdym układzie klawiatury) zamiast `keycode`. Kody sprawdzone w 4.7.2:

| Klawisz | `physical_keycode` | Klawisz | `physical_keycode` |
|---|---|---|---|
| W / A / S / D | 87 / 65 / 83 / 68 | Spacja | 32 |
| strzałki lewo / góra / prawo / dół | 4194319 / 4194320 / 4194321 / 4194322 | Enter | 4194309 |
| | | Escape | 4194305 |

Zdarzenie klawisza w pliku (jedna linia na zdarzenie, wzorzec w `assets/gra-szablon/project.godot`):

```
ruch_lewo={
"deadzone": 0.2,
"events": [Object(InputEventKey,"resource_local_to_scene":false,"resource_name":"","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":65,"key_label":0,"unicode":97,"location":0,"echo":false,"script":null)
]
}
```

Dla innych klawiszy skopiuj blok i zmień `physical_keycode` oraz `unicode` (może być 0). Padowi dodaj
`InputEventJoypadMotion` (oś lewej gałki: `axis` 0 i 1) w tej samej akcji, a wejście dotykowe i myszy dla Web
obsłuż w `_input(event)`. Nazwy akcji w języku projektu (`ruch_lewo`, `wybierz`), nigdy nazwy klawisza.

## 2. Odczyt wejścia w kodzie

- Ruch w czterech kierunkach: `Input.get_vector("ruch_lewo", "ruch_prawo", "ruch_gora", "ruch_dol")` zwraca wektor
  znormalizowany (ruch po przekątnej nie jest szybszy) z uwzględnieniem martwej strefy.
- Wciśnięcie jednorazowe: `Input.is_action_just_pressed("wybierz")` w `_physics_process`/`_process`, albo `_unhandled_input(event)`
  z `event.is_action_pressed("wybierz")`. Zdarzenia interfejsu przechodzą przez `_gui_input`; `_unhandled_input` dostaje to,
  czego interfejs nie zjadł.
- Ruch z bezwładnością: `velocity = velocity.move_toward(kierunek * predkosc, przyspieszenie * delta)`; przyspieszenie
  6–10 razy większe niż prędkość (na sekundę) daje zwrotny, ale nie sztywny ruch.

## 3. Wejście w testach i zrzutach

`Input.action_press("ruch_prawo")` i `Input.action_release(...)` działają bez okna i bez klawiatury; `get_vector` je
widzi. Test sceny (`test_ruchu_gracza` w szablonie): dodaj `Gracz` do `root`, wciśnij akcję, poczekaj kilka
`await physics_frame`, sprawdź położenie. Do zrzutów `scripts/zrzut-sekwencji.sh` wstrzykuje akcje wg planu
(`"120:ruch_prawo+ruch_gora"`). Zdarzenia myszy: `Input.parse_input_event(zdarzenie)` z `InputEventMouseButton`.

## 4. Hierarchia ekranu gry

Układ HUD dla gry z jednym wynikiem i czasem (zweryfikowany zrzutem, `assets/gra-szablon/sceny/hud.tscn`):

```
CanvasLayer (Hud)
└── Control (pełny ekran, mouse_filter = ignoruj)
    ├── MarginContainer (górny pasek, marginesy 60 / 28)
    │   └── HBoxContainer
    │       ├── VBox lewa:  podpis 15 pt (przygaszony)  + WYNIK 52 pt (akcent)
    │       ├── VBox środek: mnożnik 40 pt (drugi akcent, przygaszony, gdy x1)
    │       └── VBox prawa: podpis 15 pt (przygaszony)  + CZAS 52 pt (biały)
    └── CenterContainer
        └── PanelContainer (koniec rundy: tytuł 36 pt, wynik 28 pt w akcencie, przycisk)
```

Reguły: **trzy rozmiary tekstu i nie więcej** (podpis, treść, bohater) w stosunku co najmniej 3 : 1 między bohaterem a
podpisem; wynik i czas po przeciwnych stronach, nic nie wchodzi na środek akcji; podpis pisany wersalikami, mały,
przygaszony; liczby bez jednostki „pkt” (kontekst mówi sam); bez ramek wokół każdego elementu. Interfejs jest
`CanvasLayer`, więc nie przesuwa się z kamerą i nie obejmuje go światło świata.

## 5. Motyw: krój, kolory, style

Kroje leżą w `/danaco-nexus/danaco-programs/assets/kroje/` (Sora, Inter, Outfit i inne; plik zmiennej wagi `.ttf` Godot
wczytuje wprost). Wybierz **jeden** krój do gry i sprawdź polskie znaki zrzutem (`Zażółć gęślą jaźń`). Szablon używa
Sora: geometryczny, czytelny w dużym rozmiarze liczb. Skopiuj plik do `czcionki/` projektu (eksport zabiera tylko pliki
projektu). Motyw `motyw.tres` ustawia krój, rozmiar 22, kolor tekstu, panel i cztery style przycisku; opis klucz po kluczu
w sekcji „Motyw `.tres`” pliku `tscn-scenes-as-text.md`. Barwa akcentu na przycisku z ciemnym tekstem daje kontrast powyżej 10 : 1.

## 6. Stany ekranu

Zaprojektuj i obejrzyj zrzutem każdy: **start** (zawsze widoczny cel i sterowanie: dopisz podpowiedź w pierwszych
sekundach), **rozgrywka**, **nagroda** (mnożnik, seria: tekst plus zmiana jasności), **ostrzeżenie** (czas poniżej
10 s: kolor i puls, nie sam kolor), **koniec** (tytuł z fabuły, wynik, jeden przycisk z fokusem), **pusty/błąd**
(brak zapisu, brak pada: komunikat po polsku, co zrobić dalej). Teksty w interfejsie są naturalną polszczyzną z
polskimi znakami; żadnych identyfikatorów ani komunikatów debugowych.

## 7. Dostępność

- Fokus: po pokazaniu menu `przycisk.grab_focus()`; styl `focus` widoczny (obrys 3 px w jasnej barwie).
- Kontrast tekstu 4,5 : 1 (duży 3 : 1), obiekty do zebrania względem tła 3 : 1: `scripts/ocena-zrzutu.py`.
- Informacja nie tylko kolorem: mnożnik ma tekst „x3”, wygasanie iskry ma pierścień i miganie.
- Sterowanie przepinalne (akcje), brak wymogu szybkich wciśnięć w menu, czas rundy jako parametr (`CZAS_RUNDY`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `godot` · danaco-id-0020 · plik `references/control-and-interface.md`
