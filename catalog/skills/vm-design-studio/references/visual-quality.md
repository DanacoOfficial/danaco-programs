---
skill: vm-design-studio
danaco-id: danaco-id-1305
program: vm-design-studio
plik: references/visual-quality.md
temat: "Jakość wizualna w studiu"
---
<!-- Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official -->

# Jakość wizualna w studiu

Kiedy czytać ten plik: zaczynasz projekt wizualny, układasz kierunki dla właściciela albo oceniasz, czy wynik jest gotowy do
pokazania. Plik wiąże studio ze skillami metody i wymienia błędy, które psują wynik mimo dobrego narzędzia.

## Rytm pracy

| Faza | Co robisz | Skill |
|---|---|---|
| zrozumienie | wywiad, badanie konkurencji i kontekstu, ograniczenia nośnika | `myslenie-koncepcyjne` (`references/wywiad-i-badanie.md`); nowa marka: `budowanie-marki` |
| koncepcja | rdzeń, złoża znaczeń, co najmniej 30 pomysłów, kierunki różniące się ideą, test koncepcji, karta koncepcji | `myslenie-koncepcyjne` (`assets/karta-koncepcji.md`, `assets/matryca-kierunkow.md`) |
| wzorce | przegląd galerii przed pierwszym projektem, trzy cechy wspólne najlepszych wzorców i trzy banały do ominięcia | `wzorce-przegladaj` |
| wykonanie w studiu | praca w `/praca`, arkusz po każdej zmianie | ten skill |
| system | tokeny, księga projektowa, identyfikacja po akceptacji | `design-systemowy`, `budowanie-marki` (księga znaku) |
| wdrożenie | kod aplikacji, komponenty, tryb ciemny, dostępność, poza studiem | `ui-ux-pro`, `standard-interfejsu` |

Wykonanie zaczyna się po koncepcji. Agent, który po usłyszeniu „zrób logo” od razu otwiera Inkscape, produkuje kształty
bez znaczenia; agent, który „zrobi makietę” od razu sięga po układ, produkuje szablon.

## Powiązania ze skillami według profilu

| Profil | Pierwszy skill | Dodatkowe |
|---|---|---|
| `grafika` | `budowanie-marki` (znak, sygnet, identyfikacja) albo `myslenie-koncepcyjne` (ilustracja, druk, obraz) | `design-systemowy` po akceptacji znaku; skille programów (`opis inkscape`, `opis krita`, `opis gimp`) |
| `strony` | `myslenie-koncepcyjne` (kierunek wizualny) | `design-systemowy` (tokeny), `ui-ux-pro` i `standard-interfejsu` przy wdrożeniu |
| `3d` | `myslenie-koncepcyjne` (ujęcie, światło, materiał) | `opis blender` (obowiązkowy), skille `python-bpy`, `blenderproc`, `logo3d` |
| `animacja` | `hyperframes` (wejście obowiązkowe), `myslenie-koncepcyjne` | `opis blender` (ruch 3D), `opis python-lottie` (Lottie) |
| `wideo` | `myslenie-koncepcyjne` (zwiastun, film), `hyperframes` dla kompozycji | `opis kdenlive`, `opis ffmpeg`; muzyka, lektor i napisy: programy dziedziny dzwiek i wideo (`lista`) |

## Prezentacja właścicielowi

- Pokazujesz kilka kierunków, które różnią się ideą, nie wariantów jednego pomysłu w innym kolorze (matryca kierunków z
  `myslenie-koncepcyjne`).
- Pokazujesz to, co widać na obejrzanym arkuszu, a nie opis tego, co zrobiłeś.
- Podgląd na żywo (`podglad`, noVNC) daje właścicielowi ten sam ekran; gdy chce poprawić ręcznie, plik roboczy zostaje w
  `/praca` i wraca do projektu przez `pobierz`.
- Pliki robocze (`.penpot`, `.blend`, kompozycja, `.kdenlive`) wracają do projektu razem z eksportami: bez nich wynik jest
  martwy, bo następna sesja zaczyna z pustej piaskownicy.

## Przekazanie makiety do wdrożenia

Wdrożenie zaakceptowanego projektu w kodzie aplikacji odbywa się poza studiem. Z makietą oddajesz: plik roboczy, eksporty
(SVG, PNG, WebP, AVIF według potrzeb), tokeny (kolory, kroje, odstępy, promienie) w formie gotowej dla `design-systemowy`,
opis stanów i zachowań (pusty, ładowanie, błąd, hover, fokus) oraz wnioski z arkusza (kontrast, przepełnienia, cele dotyku).
Wdrażający agent nie zgaduje wyglądu z opisu — czyta pliki projektu.

## Błędy typowe

| Błąd | Poprawka |
|---|---|
| poprawny technicznie wynik bez idei | wróć do koncepcji; kontrast i siatka nie zastępują pomysłu |
| styl zamiast idei w kierunkach | każdy kierunek ma inną ideę przekazu, nie inny krój i kolor |
| korzystanie wyłącznie z programu domyślnego | sprawdź katalog (`szukaj`, `lista`); lepszy program wolno i należy użyć |
| generator obrazu jako pierwszy ruch | najpierw koncepcja, potem generowanie jako narzędzie; wynik oceń na arkuszu |
| brak odniesienia do marek światowej klasy w pracy o znaku | 3–5 marek jako poprzeczka poziomu, nigdy wzór formy (`myslenie-koncepcyjne`) |
| praca nad całością bez testu małego rozmiaru, jednego koloru i ciemnego tła | arkusz grafiki robi to automatycznie; obejrzyj go |
| film bez dźwięku i napisów w ocenie | ocena obejmuje ścieżkę audio (LUFS, true peak) i napisy w strefach bezpiecznych |
| pokazanie wyniku z domyślnym wyglądem programu (szablon, preset, nieedytowany układ) | decyzja wizualna wynika z koncepcji; usuń to, co pochodzi z ustawień domyślnych |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vm-design-studio` · danaco-id-1305 · plik `references/visual-quality.md`
