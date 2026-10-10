---
name: pllum
description: "Generuje i przeredagowuje tekst po polsku lokalnym modelem PLLuM 12B chat 2512 (GGUF Q4_K_M, llama.cpp na CPU, bez wysyłania danych poza serwer): formalny akapit oferty lub pisma, przeredagowanie na styl urzędowy, drugi wariant tekstu obok Bielika. Wolny: na współdzielonym serwerze od poniżej 1 do kilku tokenów na sekundę, minuty na akapit. Używaj, gdy tekst zawiera dane poufne lub osobowe, które nie mogą opuścić serwera, albo gdy praca ma działać offline — wtedy z kontrolą faktów skryptem paczki, bo model dopisuje lata, szablony [Nazwisko] i znaczniki [end of text]. Gdy dane mogą trafić do usługi zewnętrznej, pierwszym wyborem jest Claude. Pisownię sprawdza aspell lub hunspell, gramatykę LanguageTool, drugi model lokalny to bielik."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, CPU, model 7,5 GB w /danaco-nexus/danaco-programs/modele/tekst/pllum-12b-chat-2512-gguf; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0044
  program: pllum
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "PLLuM-12B-chat-2512 i1-Q4_K_M"
---

# pllum

`pllum` to nakładka uruchamiająca `llama-completion` (llama.cpp) z modelem PLLuM 12B chat 2512 w kwantyzacji
i1-Q4_K_M: jedno polecenie na wejściu, odpowiedź na wyjściu, bez trybu rozmowy. Model jest lokalny, więc
tekst nie opuszcza serwera — to jego jedyna przewaga nad Claude, który pisze lepiej i szybciej.

## Kiedy pllum, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| tekst do przeredagowania może trafić do usługi zewnętrznej | Claude (pierwszy wybór) |
| dane poufne lub osobowe, praca offline: pismo, oferta, przeredagowanie | `pllum` albo `bielik` |
| drugi wariant tekstu poufnego do porównania | `pllum` obok `bielik` |
| pisownia | `aspell`, `hunspell` |
| gramatyka i interpunkcja | LanguageTool |
| podmiana stałego tekstu, szablon | szablon albo `sed`, nie model 12B |

## Składnia

```bash
PLLUM_SYSTEM="…" PLLUM_TOKENY=300 PLLUM_WATKI=8 nice -n 10 timeout 900 pllum "POLECENIE" [OPCJE_LLAMA] > wynik.txt
```

| Zmienna / opcja | Znaczenie |
|---|---|
| `PLLUM_SYSTEM` | polecenie systemowe (domyślnie: asystent redakcyjny, rzeczowo) |
| `PLLUM_TOKENY` | limit długości odpowiedzi (domyślnie 400); limit tnie bez ostrzeżenia |
| `PLLUM_WATKI` | wątki CPU (domyślnie 16 — na współdzielonym serwerze ustawiaj 4–8) |
| `PLLUM_LOG=1` | dziennik llama.cpp na stderr (szybkość, wątki, kontekst) |
| `--temp 0` | powtarzalny wynik (domyślnie 0,5) |

Kontekst 4096 tokenów obejmuje polecenie i odpowiedź — długie dokumenty dziel na akapity. Model ma 7,5 GB:
przed uruchomieniem sprawdź wolną pamięć i nie uruchamiaj dwóch modeli naraz.

## Zasady i pułapki

- Wydajność zależy od obciążenia: przy obciążeniu serwera ok. 70 i 4 wątkach — 0,75 tokenu na sekundę
  (3 minuty na krótki e-mail); przy małym obciążeniu i 8 wątkach — 3–5 tokenów na sekundę. Zawsze `timeout`.
- Odpowiedź kończy się znacznikiem `[end of text]` — usuń go (`sed 's/ *\[end of text\]//'`).
- Model dopisuje fakty (rok przy dacie, temat, odsetki), wstawia szablony `[Nazwisko]` i zmienia sens.
  Każdy wynik sprawdź `scripts/kontrola-faktow.py` i przeczytaj ze źródłem.
- Bez polecenia „zwróć tylko gotowy tekst” model dopisuje komentarze; zwięzłość wymuszaj w `PLLUM_SYSTEM`,
  nie małym limitem.
- Faktów nie sprawdza i nie zna bieżących danych — nie używaj go jako źródła informacji.

## Przepisy

Krótka odpowiedź z powtarzalnym wynikiem (`--temp 0`) i usunięciem znacznika końca:

```bash przepis
PLLUM_WATKI=4 PLLUM_TOKENY=12 PLLUM_SYSTEM="Odpowiadasz jednym słowem." \
  nice -n 10 timeout 600 pllum "Podaj stolicę Polski." --temp 0 > odpowiedz.txt
sed 's/ *\[end of text\]//' odpowiedz.txt | grep -o 'Warszawa'
# limit: 600
# oczekiwane: Warszawa
```

Przeredagowanie e-maila na formalny z kontrolą faktów — numer i kwota zachowane, ślady modelu wykryte:

```bash przepis
printf 'hej, wysyłamy fakturę nr 12/09/2026 na 1230 zł, zapłać do 15 października. Pozdro, Marek z Danaco\n' > zrodlo.txt
PLLUM_WATKI=4 PLLUM_TOKENY=120 PLLUM_SYSTEM="Jesteś redaktorem pism urzędowych. Nie dodawaj faktów, kwot, dat ani podstaw prawnych, których nie ma w tekście. Zwróć tylko gotowy tekst, bez komentarzy." \
  nice -n 10 timeout 900 pllum "Przeredaguj na uprzejmy, formalny e-mail. Tekst: $(cat zrodlo.txt)" --temp 0 > wynik.txt
grep -o '12/09/2026' wynik.txt | head -1
grep -o '1230' wynik.txt | head -1
python3 "$SKILL_DIR/scripts/kontrola-faktow.py" zrodlo.txt wynik.txt || echo "kontrola: kod $?"
# limit: 900
# oczekiwane: 12/09/2026
# oczekiwane: 1230
# oczekiwane: ŚLADY MODELU:
# oczekiwane: kontrola: kod 2
```

Pomoc nakładki i dziennik llama.cpp z liczbą wątków, kontekstem i szybkością:

```bash przepis
pllum --help | grep -o 'PLLUM_WATKI'
PLLUM_LOG=1 PLLUM_WATKI=4 PLLUM_TOKENY=4 nice -n 10 timeout 600 pllum "Powiedz: tak." --temp 0 > tak.txt 2> dziennik.txt
grep -o 'n_threads = 4' dziennik.txt | head -1
grep -o 'n_ctx = 4096' dziennik.txt
grep -c 'tokens per second' dziennik.txt
# opcja-spoza-pomocy: --help — nakładka bin/pllum obsługuje -h i --help (wypisuje pomoc z nagłówka)
# limit: 600
# oczekiwane: PLLUM_WATKI
# oczekiwane: n_threads = 4
# oczekiwane: n_ctx = 4096
# oczekiwane: 2
```

Pismo z poufnej notatki klienta (ilustracja, wartości ze zlecenia):

```bash
PLLUM_WATKI=8 PLLUM_TOKENY=400 PLLUM_SYSTEM="$(cat /danaco-nexus/danaco-projects/kancelaria/polecenie-systemowe.txt)" \
  nice -n 10 timeout 1800 pllum "Przeredaguj na pismo do klienta. Tekst: $(cat notatka.txt)" > pismo.txt
python3 /danaco-nexus/danaco-programs/katalog/skille/pllum/scripts/kontrola-faktow.py notatka.txt pismo.txt
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/kontrola-faktow.py` | po każdym przeredagowaniu: `kontrola-faktow.py ŹRÓDŁO WYNIK` — zgubione i dodane liczby, daty, nazwy, ślady modelu, ucięcie; kody 0, 1, 2 |
| `references/redakcja-i-kontrola.md` | przed redakcją pisma lub oferty: budowa polecenia, sprawdzone błędy modelu, przepis na pismo, forma grzecznościowa, porównanie z Bielikiem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pllum` · danaco-id-0044 · plik `SKILL.md`
