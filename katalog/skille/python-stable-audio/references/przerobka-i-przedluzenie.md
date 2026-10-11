---
skill: python-stable-audio
danaco-id: danaco-id-0528
program: python-stable-audio
plik: references/przerobka-i-przedluzenie.md
temat: "Przeróbka nagrania (--init-audio), wypełnienie i przedłużenie fragmentu (--inpaint-audio), kontrola różnicy, dłuższy podkład"
---

# Przeróbka, wypełnienie i przedłużenie

## Kiedy czytać ten plik

Czytaj, gdy wybrany wariant ma zły styl, zły fragment albo jest za krótki, oraz gdy zlecenie dotyczy gotowego nagrania, które
trzeba zmienić lub wydłużyć.

Trzy tryby, jedno wczytanie modelu (`scripts/generuj.py` z kolumnami `tryb`, `zrodlo`, `a`, `b`; wzór w `assets/zadania-wzor.tsv`):

| Tryb | Co robi | Kiedy |
|---|---|---|
| `init` (`--init-audio`, poziom szumu `a`) | generuje nowy dźwięk, zaczynając od zaszumionego źródła; im wyższy poziom, tym mniej źródła | zmiana stylu lub instrumentarium przy zachowaniu rytmu i przebiegu |
| `inpaint` (`--inpaint-audio`, okno `a`–`b` s) | zamienia fragment źródła w oknie, resztę zostawia | poprawa jednego fragmentu, nowe zakończenie |
| `inpaint` z `b` większym niż długość źródła | przedłuża nagranie o dalszy ciąg | dłuższy podkład z wybranego wariantu |

## Przeróbka: poziom szumu

| Poziom szumu | Efekt | Zastosowanie |
|---|---|---|
| 0,3–0,5 | barwa i detale zmienione, melodia i rytm źródła zostają | lekka zmiana: cieplejsza, ciemniejsza, inna perkusja |
| 0,6–0,7 | nowy styl z tym samym rytmem i przebiegiem | lo-fi na jazzowe trio, ten sam puls |
| 0,8–0,9 | prawie nowy utwór, ślad rytmu źródła | zamiast tego generuj od nowa |

Opis przy przeróbce opisuje **cel**, nie zmianę („solo jazz piano trio, upright bass, brushes”, nie „zamień na jazz”). Długość
wyniku jest zadaną `--duration`; źródło dłuższe od niej jest przycinane. Poziomy 0,5 i 0,7 to wartości z poprzednich pomiarów;
zmierzone dla tej paczki zachowanie tempa i widma jest w `references/pomiary.md`. Sprawdzasz zawsze `miary.py` (tempo wyniku
względem źródła) i `ocena-wariantow.sh`.

## Wypełnienie fragmentu

Okno `a`–`b` w sekundach zamieniasz na nowy materiał, resztę nagrania zostawiasz. Zasady, które decydują o szwie:

1. **Ten sam opis co w źródle**, ta sama tonacja i tempo; inny opis zmienia charakter całego okna.
2. **Granice okna na początku taktu.** Takt = 4 × 60 / tempo (zmierzone `tempo_bpm`); przy 80 BPM okno 3,0–6,0 s zamiast 3,4–6,3 s.
3. **Okno nie krótsze niż jeden takt**; krótsze daje szczelinę, w której model nie ma kontekstu.
4. **Źródło jako WAV** bez kodowania stratnego: MP3 przesuwa fazę i zmienia cały plik przy ponownym zapisie.
5. **Kontrola:** `python-dzwiek "$SKILL_DIR/scripts/roznica.py" zrodlo.wav wynik.wav 0-2 2-4 4-6` — poza oknem różnica
   około −30 dB i niżej (źródło zachowane), w oknie powyżej −15 dB (nowa treść). Gdy różnica poza oknem przekracza
   −20 dB, źródło zostało przetworzone: sprawdź kodowanie i granice.

## Przedłużenie

Przedłużenie to wypełnienie z oknem wychodzącym poza koniec źródła: `a` = długość źródła (najlepiej początek taktu), `b` =
docelowa długość, `--duration` = `b`. Model dopisuje ciąg dalszy w tym samym stylu.

```bash
printf 'dluzszy\topis taki sam jak w zrodle\t\t24\t8\t1\t1\tinpaint\tzrodlo.wav\t12\t24\n' > zadania.tsv
python-stable-audio "$SKILL_DIR/scripts/generuj.py" small-music zadania.tsv
```

Zasady dla długiego podkładu pod lektora:

- Generuj **12 s, wybierz, przedłuż do 24 s, wybierz, przedłuż do 36 s**: każdy krok kosztuje tyle, co generacja 12 s, a błąd
  w kierunku widać po pierwszym kroku. Nie przedłużaj od razu 12 s do 60 s.
- Po każdym przedłużeniu `miary.py`: `tempo_bpm` nie powinno odbiegać od źródła o więcej niż 3 BPM, a `cisza_konca_s` ≤ 0,5 s.
- Gdy zlecenie to „podkład na 60 s w pętli”, tańsza jest pętla (`references/petle.md`) o długości 12–16 s zapętlona w montażu niż
  jeden plik 60 s; tło pod lektorem i tak nie wymaga rozwoju formy.
- Zakończenie: ostatni krok przedłużenia z opisem zawierającym „ending with a soft final chord” albo wygaszenie 2–3 s `ffmpeg`
  (`-af afade=t=out:st=…:d=3`).

## Zakończenie i wejście do istniejącego nagrania

Chcesz dopisać wstęp: wygeneruj wstęp osobno i zszyj z nagraniem przenikaniem na granicy taktu (`references/petle.md`, sekcja
o zszywaniu), tylko gdy tempo i tonacja są równe w obu. W przeciwnym razie przedłuż nagranie wspak: odwróć źródło
(`sox zrodlo.wav odwrocone.wav reverse`), przedłuż, odwróć wynik; muzyka ze wsteczną perkusją wymaga odsłuchu, więc zwykle
tańsze jest wygenerowanie nowego wariantu z wejściem w opisie („soft intro, then steady groove”).

## Czego nie robić

Nie przerabiaj dźwięku z poziomem szumu 0,9 oczekując zachowania melodii. Nie kładź okna wypełnienia w środku taktu. Nie
przedłużaj nagrania, którego tempa nie zmierzyłeś. Nie używaj przeróbki do poprawy wady, którą naprawia inne ziarno:
wygenerowanie 3 ziaren jest tańsze niż przeróbka i zwykle lepsze.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-stable-audio` · danaco-id-0528 · plik `references/przerobka-i-przedluzenie.md`
