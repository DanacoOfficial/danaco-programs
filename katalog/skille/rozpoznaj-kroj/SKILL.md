---
name: rozpoznaj-kroj
description: "Wskazuje kroje z biblioteki serwera (5928 plików: Google Fonts, Fontshare, GUST, systemowe) najbardziej podobne do napisu na obrazie: prostuje napis, renderuje ten sam tekst kandydatami w kilku grubościach (hb-view) i porównuje kształt; kandydatów daje agent, filtr kategorii albo lokalny model wizyjny Qwen3-VL, który odczytuje też tekst. Wynik ze ścieżką pliku, plansza porównawcza do obejrzenia. Używaj zawsze, gdy pada: jaki to krój, z jakiego fontu jest logo lub szyld, odtwórz logo klienta ze skanu, znajdź podobny krój, zamiennik kroju z obrazu — także gdy użytkownik nie wymienia rozpoznaj-kroj. Szukanie po nazwie: kroje-szukaj; plansza wybranych krojów: hb-view."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0605
  program: rozpoznaj-kroj
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "2.0"
---

# rozpoznaj-kroj — krój z obrazu napisu

Klasyfikatory „który to font” znają kilkadziesiąt krojów i zawsze któryś wskażą — z pewnością, ale
często błędnie. To polecenie działa odwrotnie: bierze tekst z obrazu, składa go **każdym kandydatem
z biblioteki serwera** dokładnie tym samym silnikiem co przeglądarka, i porównuje kształty liter. Wynik
to plik kroju, który da się od razu użyć (ścieżka pliku), a nie nazwa z pamięci modelu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `rozpoznaj-kroj` → `grafika/rozpoznaj-kroj/program/rozpoznaj-kroj.py` (wersja 2.0 z 10.10.2026) |
| biblioteka | `zasoby/kroje/indeks.tsv` — 5928 plików, kategorie `sans`, `serif`, `display`, `handwriting`, `mono` |
| czas | lista kandydatów: 1–3 s; cała kategoria (np. 516 plików szeryfowych): ok. 16 s; `--model`: 5–8 min (Qwen3-VL 8B na CPU) |
| kody wyjścia | 0 wynik; 1 brak tekstu, kandydatów albo napisu na obrazie |

Wynik poniżej 0,85 program opatruje uwagą: kroju z obrazu najpewniej nie ma w bibliotece, a lista
to najbliższe zamienniki. Wynik powyżej 0,9 przy wyraźnej przewadze nad drugim miejscem to praktycznie
pewna identyfikacja.

## Kiedy rozpoznaj-kroj, a kiedy sąsiad

| Zadanie | Program |
|---|---|
| jaki krój jest na obrazie (logo, szyld, skan) | **rozpoznaj-kroj** |
| kroje po nazwie, kategorii, polskich znakach | `kroje-szukaj` |
| plansza wybranych krojów obok wzoru do decyzji | `hb-view` (skrypt `porownaj-kroje.sh`) |
| krój ma być dokładnie jak w logo, a nie ma go w bibliotece | wolny zamiennik (`kroj-zastepczy`) albo zakup kroju — zgłoś to klientowi |
| logotyp z wybranego kroju w krzywych | `fonttools` (`napis-na-krzywe.py`) |

## Opcje

| Opcja | Działanie |
|---|---|
| `OBRAZ` | PNG lub JPG z jedną linią napisu, przycięty do napisu (perspektywę usuń wcześniej) |
| `-t "tekst"` | tekst widoczny na obrazie, z polskimi znakami — wymagany bez `--model` |
| `-k "Lora,Fraunces"` | rodziny kandydatów (nazwy jak w `kroje-szukaj`) |
| `--kategoria serif` | cała kategoria z indeksu; z `-k` — suma obu zbiorów |
| `--pl` | tylko rodziny z polskimi znakami |
| `--kursywa` | uwzględnia style pochyłe (domyślnie pomijane) |
| `--model` | Qwen3-VL odczyta tekst i zaproponuje kategorię oraz kandydatów |
| `-n N`, `--json`, `--montaz plansza.png` | liczba wyników, JSON ze ścieżką pliku, plansza do obejrzenia |

## Procedura

1. Wytnij napis (`magick wej.jpg -crop … +repage napis.png`); usuń perspektywę, zostaw jedną linię.
2. Obejrzyj obraz i zapisz cechy: szeryfy, kontrast kresek, „a” i „g” jedno- czy dwupiętrowe,
   proporcje. Z nich wybierz kategorię i 3–8 kandydatów.
3. `rozpoznaj-kroj napis.png -t "…" -k "…" --kategoria … --montaz plansza.png` — kandydaci plus cała
   kategoria, żeby nie przeoczyć kroju spoza Twojej listy.
4. Obejrzyj planszę (Read na PNG). Liczba porządkuje, decyzję podejmujesz na oko: „a”, „g”, „R”,
   zakończenia kresek.
5. Nie umiesz nazwać tekstu ani kategorii — `--model` (kilka minut) albo opisz obraz sam.

## Przepisy

Obrazy wzorcowe przepisy renderują same `hb-view` znanym krojem, z obrotem i rozmyciem jak na skanie.

### 1. Kandydaci z listy agenta

```bash przepis
G=/danaco-nexus/danaco-programs/zasoby/kroje/systemowe/truetype/lato
hb-view --font-size=80 -o napis.png "$G/Lato-Regular.ttf" "Pracownia Szkła"
rozpoznaj-kroj napis.png -t "Pracownia Szkła" -k "Lato,Inter,Roboto,Open Sans,Source Sans 3" -n 3
# oczekiwane: 1. 0.9
# oczekiwane: Lato Regular
```

### 2. Cała kategoria, napis przekrzywiony i rozmyty

```bash przepis
# limit: 300
F=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/fraunces/'Fraunces[SOFT,WONK,opsz,wght].ttf'
hb-view --font-size=90 --variations=wght=600 -o w.png "$F" "Żuraw Ceramika"
magick w.png -rotate 1 -blur 0x0.6 -resize 70% skan.png
rozpoznaj-kroj skan.png -t "Żuraw Ceramika" --kategoria serif --pl -n 3 --montaz plansza.png
test -s plansza.png && echo "plansza gotowa"
# oczekiwane: 1. 0.946  Fraunces normal wght=600
# oczekiwane: plansza gotowa
```

Z 516 plików szeryfowych z polskimi znakami właściwy krój wygrywa z przewagą 0,07; program sam
prostuje napis (do ±8°) i sprawdza grubości 300–800 krojów zmiennych.

### 3. Kroju nie ma wśród kandydatów

```bash przepis
G=/danaco-nexus/danaco-programs/zasoby/kroje/systemowe/truetype/lato
hb-view --font-size=80 -o napis.png "$G/Lato-Regular.ttf" "Pracownia Szkła"
rozpoznaj-kroj napis.png -t "Pracownia Szkła" -k "Inter,Roboto" -n 2 2>&1
# oczekiwane: uwaga: najlepszy wynik poniżej 0.85
```

Bez Lato na liście najlepszy jest Roboto z wynikiem ok. 0,69 — program to sygnalizuje. Wtedy poszerz
kandydatów o kategorię albo podaj klientowi wynik jako zamiennik, nie identyfikację.

### 4. Odczyt tekstu i kandydatów modelem wizyjnym

```bash przepis-bez-uruchomienia
# powód: Qwen3-VL 8B na CPU liczy 5–8 minut i zajmuje kilkanaście GB RAM — za długo na test paczki
rozpoznaj-kroj skan.png --model --pl -n 5 --montaz plansza.png
```

Próba 10.10.2026: model odczytał „Żuraw Ceramika” z polskimi znakami i kategorię `serif`, ale jako
kandydatów podał rodzinę Cormorant (błędnie); ponieważ program łączy kandydatów modelu z całą kategorią,
Fraunces i tak wygrał. Nie ufaj nazwom krojów od modelu — ufaj porównaniu.

## Pułapki

- Napis wielowierszowy, łuk, perspektywa albo litery na zdjęciu z fakturą dają niski wynik — najpierw
  wytnij jedną prostą linię i podbij kontrast (`magick … -colorspace gray -level 20%,80%`).
- Tekst `-t` musi zgadzać się z obrazem co do znaku (wielkość liter, polskie znaki), inaczej porównanie
  traci sens.
- Logo z ręcznie przerobionymi literami da wynik 0,7–0,85 nawet dla właściwego kroju bazowego —
  to sygnał, że projektant modyfikował litery.
- Ścieżkę pliku bierz z wyniku (`--json`); krój „systemowa” sprawdź w `/usr/share/doc/fonts-*`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rozpoznaj-kroj` · danaco-id-0605 · plik `SKILL.md`
