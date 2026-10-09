---
name: narzedzia-jezykowe-pl
description: "Dwa narzędzia tekstu polskiego z przeciwnych końców spektrum złożoności — klasyczny sprawdzacz pisowni ze słownikiem SJP.PL działający w mikrosekundach (`aspell`) i 12-miliardowy model czatu PLLuM generujący/przeredagowujący tekst w rejestrze formalnym na CPU (`pllum`, wolny — realistycznie kilka tokenów/s, w skrajnym obciążeniu serwera poniżej 1 tok/s). Sięgaj po ten skill przy: „sprawdź literówki w tekście strony\", „dodaj markę/termin branżowy do słownika, żeby nie był zgłaszany jako błąd\", „napisz/przeredaguj formalny akapit oferty lub pisma\", „drugi wariant tekstu do porównania z Bielikiem\"."
license: aspell — GNU GPL (silnik) + słownik polski SJP.PL na licencji GPL/LGPL (zależnie od wydania — sprawdź plik licencji słownika przy wątpliwościach), wolne komercyjnie. PLLuM — licencja modelu (zespół PLLuM, instytucje publiczne PL) zwykle Apache-2.0/CC z warunkami zbliżonymi do otwartych, ale zawsze zweryfikuj dokładną kartę modelu przed komercyjną redystrybucją samych wag (użycie na serwerze do generowania tekstu dla klienta to nie to samo co redystrybucja wag).
---

# aspell i pllum — pisownia polska i redakcja tekstu modelem, z kontrolą wyniku

| Narzędzie | Rola | Koszt |
|---|---|---|
| `aspell` 0.60.8 (`/usr/bin`, słownik `pl` SJP.PL) | czy słowo istnieje (pisownia) | ułamki sekundy |
| `pllum` (PLLuM 12B chat 2512, GGUF Q4_K_M 7,5 GB, llama.cpp na CPU) | przeredagowanie, szkic pisma, wariant tekstu | 45 s na krótki list przy 8 wątkach |

Żadne z nich nie sprawdza gramatyki ani interpunkcji — to robi `languagetool` (usługa 127.0.0.1:8010,
skill `languagetool`). Model językowy **nie jest korektorem**: zmienia sens, dopisuje fakty, zostawia
znaczniki. Ten skill uczy, jak to wychwycić. Sprawdzone 02.10.2026 na danaco-nexus.

## 1. Pisownia: aspell (i hunspell obok)

```bash
aspell -l pl list < tekst.txt | sort -u                 # słowa spoza słownika
aspell -l pl --mode=html list < strona.html | sort -u   # pomija znaczniki HTML (także --mode=tex, markdown)
echo "usugi" | aspell -a -l pl                          # & usugi 100 0: usługi, … (pierwsza sugestia zwykle trafna)
hunspell -d pl_PL -l < tekst.txt | sort -u              # drugi silnik
```
Prefiksy trybu `-a`: `*` poprawne, `+rdzeń` poprawna forma odmieniona, `&` błąd z sugestiami,
`#` błąd bez sugestii.

Sprawdzone na zdaniach z typowymi błędami: oba silniki łapią brak ogonków (`usugi`, `rowniez`,
`calej`, `Zaplac`) i błędy ortograficzne typu `wziąść`, `poszłem`, `włanczać`, `wogóle`. **aspell
nie zgłosił `zespol`** (hunspell tak) — przy tekście do publikacji uruchom oba i zsumuj listy.

Sprawdzone: `żadki` i `firmów` — wykryte (nie ma takich form). Czego słownik nie wykryje:
istniejące słowo w złym znaczeniu (`morze` zamiast `może`, `buk` zamiast `Bóg`), styl („w dniu
dzisiejszym”), interpunkcja, pisownia `nie` z imiesłowami zależna od kontekstu. To — LanguageTool
i człowiek. `--mode=markdown` pomija składnię i kod w backtickach (sprawdzone).

**Słownik projektu (marki, terminy):** polecenia `*słowo` (dodaj) i `#` (zapisz) muszą trafić do
**jednej** sesji `aspell -a`:
```bash
printf '*Danaco\n*Nexus\n#\n' | aspell -a -l pl --home-dir="$PROJEKT" --personal="$PROJEKT/slownik.pl"
aspell -l pl --personal="$PROJEKT/slownik.pl" list < tekst.txt     # Danaco już nie jest błędem
```
Słownik trzymaj w projekcie (katalog domowy jest zamknięty do zapisu). Dopisuj tylko nazwy własne i
terminy poprawne — nie słowa, których nie chce Ci się poprawić.

Bramka w skrypcie: `[ "$(aspell -l pl --personal=… list < plik | wc -l)" -eq 0 ]`.

## 2. Redakcja modelem: pllum

```bash
PLLUM_WATKI=8 PLLUM_TOKENY=300 PLLUM_SYSTEM="…" \
  nice -n 19 ionice -c3 timeout 600 pllum "polecenie" > wynik.txt
```
Zmienne: `PLLUM_SYSTEM` (prompt systemowy; domyślny: „asystent redakcyjny… rzeczowo”),
`PLLUM_TOKENY` (domyślnie 400), `PLLUM_WATKI` (domyślnie **16** — na współdzielonym serwerze ustawiaj
8), `PLLUM_LOG=1` (dziennik llama.cpp). Temperatura 0,5, kontekst 4096 tokenów (wejście + wyjście —
długie dokumenty dziel na akapity). Dodatkowe opcje llama.cpp po poleceniu, np. `--temp 0.2`.

Wydajność (sprawdzona 02.10.2026, obciążenie serwera ok. 11): krótki list (ok. 100 tokenów
wyjścia) — **45 s** łącznie z wczytaniem modelu przy 8 wątkach; wcześniejsze pomiary 3,5–5,2 tok/s.
Pod dużym obciążeniem poniżej 1 tok/s — planuj `timeout` z zapasem. Model 7,5 GB — sprawdź
`free -h` i nie uruchamiaj dwóch naraz.

### Jak pisać polecenie, żeby wynik był użyteczny

Dobre polecenie przeredagowania ma cztery elementy:
1. **Rola i rejestr**: „Jesteś redaktorem pism urzędowych. Przeredaguj na uprzejmy, formalny list.”
2. **Zakaz dopisywania**: „Nie dodawaj faktów, kwot, dat ani podstaw prawnych, których nie ma w tekście.”
3. **Format wyjścia**: „Zwróć tylko gotowy list, bez komentarzy.” — bez tego model dopisuje
   „Jeśli chcesz, możesz dopasować…” i przy małym `PLLUM_TOKENY` urywa w pół zdania.
4. **Tekst źródłowy wyraźnie oddzielony**: „Tekst: …”.

`PLLUM_TOKENY` ustaw na ok. 2× oczekiwanej długości — limit tnie bez ostrzeżenia. Zwięzłość
wymuszaj w `PLLUM_SYSTEM` („jednym zdaniem”), nie małym limitem.

### Co model robi źle — sprawdzone

Ten sam e-mail („hej, wysyłamy fakturę nr 12/09/2026 na 1230 zł, zapłać do 15 października, bo
inaczej nie dostaniecie kolejnej dostawy. Pozdro, Marek z Danaco”):
- z zakazem dopisywania (powyżej): poprawny rejestr, liczby i daty zachowane, ale **sens zmieniony**
  („faktura **zostanie wysłana w najbliższym czasie**” zamiast „przesyłamy”), w podpisie wstawiony
  szablon `[nazwisko]`, na końcu znacznik `[end of text]`;
- bez zakazu (wcześniejszy test tego skilla) model dopisał „naliczone zostaną **odsetki ustawowe**
  za opóźnienie zgodnie z…” — konsekwencja prawna, której nadawca nie zapowiadał.

Typowe błędy wyniku modelu i jak je znaleźć:

| Błąd | Wykrycie |
|---|---|
| dopisane fakty (kwoty, artykuły, terminy, nazwy) | `references/kontrola_faktow.py` → „DODANO” |
| zgubione liczby, daty, nazwy | `kontrola_faktow.py` → „ZGUBIONO” |
| znaczniki `[end of text]`, szablony `[nazwisko]` | `kontrola_faktow.py` → „SLADY MODELU”; usuń przed użyciem |
| tekst urwany w pół zdania | `kontrola_faktow.py` → „UCIETE?”; zwiększ `PLLUM_TOKENY` |
| zmieniony sens (czas, kto co robi, warunek → groźba) | **tylko lektura** zdanie po zdaniu ze źródłem |
| kalki z angielskiego, „w dniu dzisiejszym”, nadmiar strony biernej | lektura; LanguageTool część wychwyci |
| błędy pisowni i gramatyki (rzadkie, ale są) | `aspell` + LanguageTool |

### Kontrola faktów (`references/kontrola_faktow.py`)

```bash
python3 /danaco-nexus/danaco-programs/katalog/skille/narzedzia-jezykowe-pl/references/kontrola_faktow.py zrodlo.txt wynik.txt
```
Porównuje liczby, daty, miesiące (bez względu na ogonki) i nazwy własne (pomija zwroty „Szanowni
Państwo”, „Pan/Pani”). Kod 0 — zgodne; 1 — tylko dodane elementy do przejrzenia; 2 — zgubione fakty,
ślady modelu albo ucięcie. Sprawdzone na wyniku powyżej: wykrył `[end of text]` i `[nazwisko]`;
na wersji z dopisanym „art. 481 Kodeksu cywilnego” — `DODANO: 481, Kodeksu`; po ręcznym usunięciu
znaczników — `OK`. Zmiany sensu („zostanie wysłana”) skrypt nie widzi.

## 3. Przepis — pismo formalne z notatki klienta

1. Zbierz fakty w punktach (kto, co, kwoty, daty, numery) — to źródło do kontroli.
2. `pllum` z poleceniem z czterema elementami (sekcja 2), `PLLUM_WATKI=8`, `timeout`.
3. `kontrola_faktow.py źródło wynik` — kod 0 albo każde „DODANO” świadomie zaakceptowane.
4. Usuń ślady modelu, uzupełnij szablony (`[nazwisko]`) prawdziwymi danymi.
5. `aspell -l pl --personal=… list` + `hunspell -l` + LanguageTool `pl-PL` — zero zgłoszeń poza
   nazwami ze słownika projektu (sprawdzone: na wyniku z punktu 2 jedyne zgłoszenie obu to `Danaco`).
6. Lektura zdanie po zdaniu ze źródłem: sens, czas, ton (prośba nie może stać się groźbą i odwrotnie).
7. Formy grzecznościowe w piśmie: „Szanowni Państwo,” (przecinek, dalej małą literą), „Państwa”,
   „Pan/Pani” wielką literą w zwrotach do adresata; „Z poważaniem” bez przecinka; daty „15 października
   2026 r.”, kwoty „1230,00 zł” albo „1 230 zł” (spacja tysięcy twarda).

**Wynik dobry:** fakty 1:1 ze źródłem, zero śladów modelu, zero błędów aspell/LT, sens i ton bez
zmian, forma pisma zgodna z punktem 7. Przeciętny: „brzmi profesjonalnie” — a ma dopisaną klauzulę
o odsetkach.

## 4. Kiedy nie używać

- Gramatyka, interpunkcja → `languagetool`; typografia (cudzysłowy, półpauzy, twarde spacje) →
  `narzedzia-tekstu-pl`.
- Krótka podmiana stałego tekstu → szablon/`sd`, nie model 12B.
- Szybka odpowiedź pod pełnym obciążeniem → nie `pllum`; ewentualnie `bielik` (inny styl, podobny koszt)
  albo model w chmurze, jeśli dane klienta na to pozwalają.
- Tekst angielski → `harper-cli` + LanguageTool `en`.
- Tekst z danymi osobowymi do modelu zewnętrznego — nie; `pllum` działa lokalnie, więc tu wolno.

## 5. pllum a Bielik

Na serwerze są dwa lokalne polskie modele czatu: `pllum` i `bielik`. Przy ważnym tekście (oferta,
pismo do urzędu) wygeneruj oba warianty tym samym poleceniem, przepuść oba przez
`kontrola_faktow.py` i wybierz albo połącz najlepsze zdania. Koszt podobny (CPU, minuty), różnica —
w stylu.

## 6. Typowe błędy użycia

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| odpowiedź urwana | `PLLUM_TOKENY` za mały | 2× oczekiwana długość; zwięzłość w `PLLUM_SYSTEM` |
| komentarz modelu zamiast samego tekstu | brak polecenia formatu | „Zwróć tylko…, bez komentarzy” |
| `[end of text]` w tekście | znacznik końca llama.cpp trafia na stdout | usuń `sed 's/ *\[end of text\]//'` |
| słownik osobisty nie działa | `*słowo` i `#` w osobnych wywołaniach | jedna sesja `aspell -a` |
| zapis słownika: Permission denied | `--home-dir` domyślnie `~` | `--home-dir` i `--personal` w projekcie |
| znaczniki HTML jako błędy | brak `--mode=html` | `--mode=html` |
| serwer zwalnia innym | 16 wątków domyślnie | `PLLUM_WATKI=8`, `nice`, `ionice` |

## 7. Licencja

aspell — GPL, słownik SJP.PL — GPL/LGPL/MPL (wielolicencyjny), wolne komercyjnie. PLLuM — sprawdź
kartę modelu w `/danaco-nexus/danaco-programs/modele/tekst/pllum-12b-chat-2512-gguf` przed redystrybucją wag;
generowanie tekstu na serwerze dla klienta to zwykłe użycie.
