---
skill: maszyna-studio-projektowe
danaco-id: danaco-id-1305
program: maszyna-studio-projektowe
plik: references/metoda-pracy.md
temat: "Metoda pracy w studiu projektowym"
---

# Metoda pracy w studiu projektowym

Kiedy czytać ten plik: przed pierwszą pracą wizualną w sesji — kiedy wchodzić do studia, wyjątki hooka, wybór profilu, przebieg pracy, jakość, arkusz, kilka piaskownic i checklista końcowa.

## Kiedy stosować

Wejdź do studia, gdy wynikiem pracy jest coś, co człowiek oceni okiem lub uchem: znak i identyfikacja, ilustracja
i obraz, druk, makieta albo projekt wyglądu strony lub aplikacji, model, scena i render 3D, animacja, film. Studio daje
to, czego agent bez ekranu nie ma: widzi własną pracę po każdym zapisie, ma pod ręką narzędzie główne profilu i cały
katalog programów, a po sesji nic po nim nie zostaje poza wynikiem w projekcie.

Nie wchodź do studia do pracy, którą hook uznaje za wyjątek:

- **wdrożenie zaakceptowanej makiety w kodzie aplikacji** (HTML, CSS, komponenty, ikony SVG w katalogu projektu aplikacji
  ze znacznikiem: `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `.git`); wdrożenie odbywa się poza studiem,
  wykonanie interfejsu w kliencie prowadzi `ui-ux-pro`, a zasady budowy z komponentów `standard-interfejsu`. Wyjątek dotyczy
  kodu: pliki źródłowe projektowania (`.blend`, `.kdenlive`, `.penpot`, `.psd`, `.xcf`, `.kra`) wymagają studia także w
  repozytorium;
- testy i poprawka istniejącego pliku do 3 wierszy różnicy (zamiana wiersza liczy się za 2; pliku nie budujesz kolejnymi
  poprawkami);
- strony HTML i style w katalogach roboczych (`$TMPDIR`, `/tmp`, katalog sesji) — narzędzia, raporty i strony pomocnicze w
  kodzie, nie makiety; makieta strony powstaje w studiu (profil `strony`);
- narzędzia potoków (`ffmpeg`, `magick`, `ffprobe`, `resvg`, konwersje i eksporty istniejących plików) — nie są pracą
  projektową.

Hook obowiązku studia działa tylko na danaco-nexus (sesje kont admin i agent). Na danaco-server go nie ma; usługi stamtąd
używają studia przez rolę `zdalne`, a obowiązek metody (koncepcja, przegląd wzorców, arkusz) obowiązuje je tak samo, z opisu
w skillu maszyny `maszyna-studio-projektowe` i w tym pliku.

Pierwszy projekt wizualny, nawet w kodzie, zaczyna się od koncepcji i przeglądu wzorców (rozdz. 4); studio jest miejscem
wykonania, nie zamiennikiem myślenia.

## Zasada

Praca wizualna poza studiem jest odrzucana przez hook obowiązku studia (zapis pliku projektowego: SVG, `.blend`,
`.kdenlive`, `.penpot`, `.xcf`, `.kra`; zapis strony HTML i CSS poza projektem aplikacji; uruchomienie programu graficznego,
generatora obrazu albo wideo), dopóki ta sesja nie ma otwartej piaskownicy: liczy się piaskownica konta z zadaniem sesji
(rozdz. 1), nie każda piaskownica konta. Komunikat odmowy podaje polecenie wejścia.
Narzędzia studia są obowiązkowe: obejrzenie arkusza przed `pobierz` wymusza ten sam hook (rozdz. 5), a przegląd wzorców
przed pierwszym projektem wizualnym — hook przeglądu wzorców (liczy piaskownice tak samo: po koncie i zadaniu sesji).

## 1. Wejście do studia

```bash
danaco-srodowisko --zadanie 58f7b9a3-znak studio-projektowe start --profil <profil> --projekt <katalog projektu>
```

Przed pierwszym poleceniem na strefie przeczytaj skill maszyny: narzędzie `maszyna` ze strefą `studio-projektowe`
(zawiera polecenia, środowisko piaskownicy, limity i pułapki). Zadanie piaskownicy zaczyna się od 8 znaków identyfikatora
sesji (koniec nazwy katalogu `$DANACO_SESSION`, komunikat hooka podaje go wprost), np. `58f7b9a3-znak-marka`: tylko takie zadanie
odblokowuje pracę wizualną tej sesji, a `start` bez niego albo z obcym zadaniem hook odrzuca (domyślne `<konto>-cli` jest
wspólne dla sesji konta). Każde polecenie dostaje to samo `--zadanie`, a przy dwóch piaskowniciach także `--profil`.
Zadanie wpisuj dosłownie (przedrostek zobaczysz w `echo "${DANACO_SESSION##*-}"` albo w komunikacie hooka): hook nie rozwija
zmiennych powłoki, więc `pobierz` z `--zadanie "$ZMIENNA"` jest odrzucane, bo nie da się sprawdzić arkusza.

Projekt to katalog z `/danaco-nexus/danaco-projects` (konto admin i agent): w piaskownicy jest widoczny w `/projekt` tylko
do odczytu, a pracujesz w `/praca`. Do projektu trafia wyłącznie to, co zabierzesz poleceniem `pobierz`.

## 2. Wybór rodzaju piaskownicy i profilu

| Praca | Profil | Piaskownica | Narzędzie główne na ekranie |
|---|---|---|---|
| znak, identyfikacja, druk, ilustracja, obraz | `grafika` | grafika i strony | Penpot z `penpot-mcp` (Inkscape i inne programy z `shell`) |
| makieta i projekt wyglądu strony lub aplikacji | `strony` | grafika i strony | Penpot z `penpot-mcp`; podgląd strony na żywo w drugiej karcie `chrome` |
| model, scena, wizualizacja produktu, render | `3d` | 3D i animacja | Blender |
| ruch 2D i 3D, motion design, animacja logo, Lottie | `animacja` | 3D i animacja | HyperFrames Studio w `chrome`; Blender dla ruchu 3D |
| montaż, zwiastun, film, napisy, dźwięk | `wideo` | film | Kdenlive |

Profile są równorzędne; wybierasz ten, którego narzędzie główne najlepiej obsługuje rezultat. Zadanie łączące rodzaje
(znak, potem jego animacja, potem zwiastun) to osobne piaskownice obok siebie (rozdz. 6). Programy domyślne każdego profilu
i pozostałe programy katalogu: `profile-i-programy.md`; aktualny wykaz z rejestru katalogu daje operacja
`danaco-srodowisko studio-projektowe programy --profil <profil> [--dzial <dziedzina>] [--wszystkie]` (lista nie jest
zamknięta: domyślne są punktem wyjścia, każdy program katalogu wolno użyć). Przy `start` narzędzie główne wczytuje pliki
projektu: `.penpot` (Penpot), `.blend` (Blender), kompozycję HyperFrames (HyperFrames Studio), `.kdenlive` (Kdenlive).

## 3. Przebieg pracy

1. **Koncepcja przed wykonaniem.** Zrozumienie, kierunki różniące się ideą, test koncepcji, dopiero potem rysunek, scena
   albo montaż (`myslenie-koncepcyjne`; nowa marka i logo: `budowanie-marki`). Szczegóły i powiązania:
   `jakosc-wizualna.md`.
2. **Wejście** (rozdz. 1) i przegląd wzorców: `wzorce-przegladaj arkusz -k <grupa>` i obejrzenie arkuszy miniatur
   narzędziem Read; hook przeglądu wymaga tego przed pierwszym projektem wizualnym w sesji.
3. **Praca w `/praca`**: poleceniem `shell` albo na ekranie przez `vnc`. Nowy plik zapisuj od razu w `/praca`, nie w
   `/tmp` (tmpfs znika z sesją, a pobierać można tylko z `/praca`).
4. **Arkusz po każdym zapisie.** Pobierz go, obejrzyj narzędziem Read, oceń wynik i dane maszynowe, popraw; kolejna zmiana
   dopiero po obejrzeniu (rozdz. 5, `podglad-i-arkusz.md`).
5. **Pokazanie wyniku właścicielowi** tylko po obejrzeniu bieżącego arkusza; podgląd na żywo: `podglad` (noVNC).
6. **`pobierz`** wyniku i edytowalnych plików roboczych (`.penpot`, `.blend`, kompozycja HyperFrames, `.kdenlive`) do
   katalogu projektu, sprawdzenie pobranych plików, `stop`.

Render finalny (Cycles, film, kodowanie) trwa długo na procesorze: nie blokuj nim ekranu. Zleć go operacją `renderuj`
(`.blend`, kompozycja HyperFrames, `.kdenlive`/`.mlt`): idzie w kolejce poza gniazdem, a wynik trafia do
`<projekt>/renders/render-<id>/` (albo czeka w strefie do odbioru: `renderuj --pobierz <id> --do <katalog>`); `renderuj --lista`
pokazuje postęp, `--anuluj <id>` przerywa. W całym studiu liczy się naraz jeden render (kolejne czekają), do 8 wątków i
najwyżej 8 h na render. Opcje i wejścia: `konwencje-budowy.md`.

## 4. Jakość

Studio nie podnosi jakości samo: robi to metoda. Wynik poprawny technicznie, lecz bez idei, jest porażką (poza kontrastem,
siatką i odstępami potrzebny jest pomysł). Obowiązują, zależnie od pracy:

| Zadanie | Skill |
|---|---|
| każdy wynik, o którym decyduje pomysł | `myslenie-koncepcyjne` |
| nowa marka, rebranding, logo, znak, sygnet, ikona produktu | `budowanie-marki` |
| tokeny, system projektowy, księga projektowa, identyfikacja | `design-systemowy` |
| strona i interfejs (wykonanie po akceptacji makiety) | `ui-ux-pro`, `standard-interfejsu` |
| film, animacja, motion (HyperFrames) | `hyperframes` z katalogu programów (`opis hyperframes`, obowiązkowo przed pierwszą kompozycją) |
| program z katalogu | `opis` programu z pełnym skillem przed pierwszym użyciem (Blender: `opis blender`) |

Wzorce przeglądasz programem `wzorce-przegladaj` (kategorie według pracy); kierunki prezentujesz właścicielowi jako różne
idee, nie warianty stylu (`jakosc-wizualna.md`).

## 5. Arkusz podglądu

Usługa podglądu składa po każdym zapisie pliku profilu w `/praca` arkusz właściwy dla profilu (grafika: rozmiary 64, 32
i 16 px, tło jasne i ciemne, jeden kolor, obok wzorce; strony: zrzuty 375, 768 i 1280 px w trybie jasnym i ciemnym oraz
stany; 3D: kadr kamery sceny, cztery widoki produktu i obrót 360° z 24 klatek; animacja: klatki co 0,5 s; wideo: scenorys, fala dźwięku, napisy) wraz z oceną
maszynową. Pobierasz go poleceniem `arkusz --do <katalog>` (plik `studio-arkusz-<arkusz_id>.png`) i oglądasz narzędziem
Read.

Obejrzyj arkusz **przed każdą kolejną zmianą, przed pokazaniem wyniku i przed `pobierz`**. Dwa pierwsze momenty to obowiązek
metody (praktyka); przed `pobierz` sprawdza to hook: porównuje `arkusz_id` z `arkusz --stan` z ostatnio obejrzanym plikiem
i odrzuca `pobierz`, gdy arkusz jest w budowie (`w_budowie: true`), zadanie podano zmienną powłoki albo klient zwrócił błąd
niewynikający z braku arkusza; po kolejnej zmianie arkusz jest już nowy i trzeba go obejrzeć ponownie. Zapis `.png` albo `.svg`
z eksportu Penpota do `/praca` (`$DANACO_PENPOT eksport-ksztaltu …`) też uruchamia arkusz; sam `.penpot` nie. Co oceniać na arkuszu każdego profilu i jak czytać liczby: `podglad-i-arkusz.md`.

## 6. Kilka piaskownic naraz

Jedna praca (`--zadanie`) ma otwarte do trzech piaskownic jednocześnie, najwyżej jedną z każdego rodzaju (grafika i
strony, 3D i animacja, film), i pracuje w nich równolegle. Piaskownice tego samego projektu przekazują sobie wyniki przez katalog
projektu: `pobierz` w jednej, a w drugiej plik jest widoczny w `/projekt` od razu. Piaskownice różnych projektów nie widzą
się nawzajem. Zmiana profilu w obrębie rodzaju: `zmien-profil`, bez zamykania sesji. Zasady, przykład znak, animacja
i film, praca podagentów: `kilka-piaskownic.md`.

## 7. Pułapki w pracy

| Pułapka | Zachowanie |
|---|---|
| pokazanie wyniku bez obejrzenia arkusza | arkusz przed każdym pokazaniem; liczby bez oglądu to zgadywanie |
| praca w `/tmp` i `stop` bez `pobierz` | wszystko, co ma zostać, w `/praca`, `pobierz` po każdym ważnym kroku |
| dopracowywanie wykonania przed ideą | koncepcja i test koncepcji przed pierwszym kształtem, sceną, ujęciem |
| trzy warianty jednego pomysłu zamiast trzech idei | kierunki różnią się ideą (`myslenie-koncepcyjne`) |
| sięganie tylko po programy domyślne | lista jest otwarta: gdy inny program z katalogu da lepszy wynik, użyj go (`szukaj`, `lista`, `opis`) |
| wdrożenie makiety bez tokenów i eksportów | z makietą oddaj eksporty, tokeny i plik roboczy; wdrożenie poza studiem |
| sesja zakończona przez bezczynność | sesja znika po `stop` i po bezczynności; pobieraj, zanim zaczniesz długi render |

Pierwsze okna narzędzi (Blender Quick Setup, kreator Kdenlive, czarny ekran przy starcie) i pułapki poleceń: skill
maszyny `maszyna-studio-projektowe`. Pułapki metody: `jakosc-wizualna.md`.

## 8. Checklista

- [ ] Koncepcja i test koncepcji przed pierwszym wykonaniem; wzorce przejrzane.
- [ ] Profil dobrany do rezultatu; skill maszyny przeczytany; `--zadanie <8 znaków sesji>-<nazwa>` w każdym poleceniu.
- [ ] Praca w `/praca`; arkusz obejrzany po każdej zmianie i przed pokazaniem wyniku.
- [ ] Wynik i pliki robocze pobrane do projektu, sprawdzone, `stop` wykonany.
- [ ] Po akceptacji znaku powstaje księga znaku (`budowanie-marki`), a po niej tokeny i księga projektowa (`design-systemowy`).
- [ ] Wdrożenie w kodzie aplikacji (jeśli zlecone) dopiero po akceptacji i poza studiem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `maszyna-studio-projektowe` · danaco-id-1305 · plik `references/metoda-pracy.md`
