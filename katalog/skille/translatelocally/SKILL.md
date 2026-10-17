---
name: translatelocally
description: "translateLocally (silnik Bergamot z tłumacza Firefoksa, v0.0.2+1d0d382) tłumaczy offline między angielskim a polskim w ułamku sekundy modelami en-pl-tiny i pl-en-tiny: tekst ze stdin albo pliku, wiersz po wierszu z zachowaniem liczby wierszy, tryb --html tłumaczy tylko treść i zostawia znaczniki, zła nazwa modelu daje czytelny błąd i kod 1. Używaj, gdy pada: przetłumacz szybko na polski albo angielski, tłumaczenie robocze dużej ilości tekstu bez wysyłania danych, przetłumacz fragment HTML, opisy produktów lub komentarze klientów EN-PL. Tekst do publikacji i inne języki to madlad albo eurollm, pliki PO i XLIFF translate-toolkit."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie translateLocally (bez sieci, bez ekranu); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0461
  program: translateLocally
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "v0.0.2+1d0d382"
---

# translateLocally

Modele Bergamot to małe sieci typu „student” (kilkadziesiąt MB), więc tłumaczą sto zdań w ułamku
sekundy na CPU. Ceną jest jakość: zdania proste i średnie wychodzą dobrze, ale zdarzają się błędy
gramatyczne i dosłowności. Na tym serwerze jest wyłącznie para angielski ↔ polski.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `translateLocally` → nakładka (`XDG_DATA_HOME` = katalog modeli, `QT_QPA_PLATFORM=offscreen`) |
| wersja | `v0.0.2+1d0d382` |
| modele | `en-pl-tiny`, `pl-en-tiny` (`translateLocally -l`); innych par brak |
| czas | zdanie: ok. 0,3 s łącznie ze startem; 100 wierszy: ok. 0,2 s tłumaczenia |
| sieć | niepotrzebna; `-a` i `-d` (lista i pobieranie modeli z internetu) nie używaj na serwerze |

Kiedy co innego: tekst do publikacji, umowy, styl — `eurollm` (najwyższa jakość, wolno) albo
`madlad` (dobra jakość, każdy z 400 języków, sekundy na zdanie); pliki tłumaczeń aplikacji PO,
XLIFF, TS — `translate-toolkit` (tłumaczenie maszynowe wstaw dopiero do wyodrębnionych tekstów).

## Opcje

| Opcja | Działanie |
|---|---|
| `-m MODEL` | `en-pl-tiny` albo `pl-en-tiny` (dokładna nazwa) |
| `-i PLIK`, `-o PLIK` | wejście i wyjście; domyślnie stdin i stdout |
| `--html` | wejście to HTML: tłumaczy węzły tekstowe, znaczniki zostają |
| `-l` | modele zainstalowane lokalnie |
| `--debug` | komunikaty diagnostyczne |

## Przepisy

### Modele i tłumaczenie w obu kierunkach

```bash przepis
translateLocally -l
echo "Our new application helps small businesses track expenses." | translateLocally -m en-pl-tiny
echo "Termin płatności: 14 dni. Kwota: 1 234,56 zł." | translateLocally -m pl-en-tiny
# oczekiwane: To invoke do -m en-pl-tiny
# oczekiwane: Nasza nowa aplikacja pomaga małym firmom śledzić wydatki.
# oczekiwane: Payment term: 14 days. Amount: PLN 1,234.56.
```

Kwoty są lokalizowane (`1 234,56 zł` → `PLN 1,234.56`) — przy dokumentach finansowych porównaj
liczby wejścia i wyjścia.

### Plik wiersz po wierszu i pułapka „-o -”

```bash przepis
printf 'The invoice was sent yesterday. Please confirm receipt.\n\nThe meeting is on Monday.\n' > en.txt
translateLocally -m en-pl-tiny -i en.txt -o pl.txt
wc -l < pl.txt
sed -n 3p pl.txt
translateLocally -m en-pl-tiny -i en.txt -o - && ls -- -
# oczekiwane: 3
# oczekiwane: Spotkanie odbędzie się w poniedziałek.
# oczekiwane: -
```

Liczba i układ wierszy zostają, więc wynik da się zestawić z oryginałem wiersz w wiersz. `-o -`
nie oznacza stdout — tworzy plik o nazwie `-`; dla stdout pomiń `-o`.

### HTML ze znacznikami, Markdown bez ochrony

```bash przepis
printf '<p>Welcome to our <b>platform</b>.</p><p>Track your invoices.</p>\n' | translateLocally -m en-pl-tiny --html
printf '# Nagłówek\n\n**Pogrubione** słowo.\n' | translateLocally -m pl-en-tiny > md.txt
echo "nagłówki Markdown po tłumaczeniu: $(grep -c '^# ' md.txt || true)"
# oczekiwane: <p>Witamy na naszej <b>platformie</b>.</p><p>Śledź swoje faktury.</p>
# oczekiwane: nagłówki Markdown po tłumaczeniu: 0
```

Znaczniki Markdown model traktuje jak tekst i psuje (`# Nagłówek` dał w próbach raz `The header`,
raz `The headlageor` — bez znaku `#`). Markdown
zamień najpierw na HTML (`pandoc -t html`), przetłumacz z `--html` i wróć (`pandoc -f html -t gfm`).

### Zła nazwa modelu: kod 1

```bash przepis
echo test | translateLocally -m de-pl-tiny 2>&1 || echo "kod=$?"
# oczekiwane: We could not find a model identified as: "de-pl-tiny"
# oczekiwane: kod=1
```

W kontrolach automatycznych kod wyjścia jest wiarygodny (w przeciwieństwie do `madlad`, który przy
złym kodzie języka kończy się sukcesem).

## Jakość — co sprawdzić przed oddaniem

- Błędy gramatyczne modelu tiny: `Prosimy o pilny kontakt…` → `Please contact us in urgently…`
  (sprawdzone); dosłowności typu „confirm receipt” → „potwierdzić pokwitowanie”.
- Pomiar z 01.10.2026 (10 zdań biznesowo-prawnych, chrF2): EN→PL 83,2 (lepiej niż `madlad` 72,2),
  PL→EN 80,1 (`madlad` 81,2). Na polski wybieraj ten program, do publikacji przejrzyj albo przepuść
  przez `eurollm`.
- Zawsze porównaj liczby, daty, nazwy własne i jednostki z oryginałem.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik `-` w katalogu | `-o -` | pomiń `-o` |
| zniekształcone nagłówki i pogrubienia | Markdown tłumaczony jak tekst | przez HTML i `--html` |
| `We could not find a model…`, kod 1 | nazwa spoza `-l` | `en-pl-tiny`, `pl-en-tiny` |
| brak pary DE, UK, FR | na serwerze tylko EN↔PL | `madlad --na de` albo `eurollm` |
| kwoty w formacie angielskim | lokalizacja liczb przez model | kontrola liczb, poprawka ręczna |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `translatelocally` · danaco-id-0461 · plik `SKILL.md`
