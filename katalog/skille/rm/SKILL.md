---
name: rm
description: "rm to nakładka Danaco (bash) zamiast GNU rm: nie kasuje trwale, tylko przenosi pliki i katalogi do kosza /danaco-nexus/danaco-trash z oryginalną ścieżką i znacznikiem czasu; naprawdę usuwa m.in. w /tmp, $TMPDIR, katalogach tmp kont i /danaco-nexus/danaco-mail/server, odmawia usunięcia punktu montowania; kosz czyści się codziennie o 00:00 UTC z wpisów starszych niż doba. Sięgaj po ten skill zawsze, gdy trzeba usunąć plik lub katalog na serwerze Nexusa, posprzątać pliki tymczasowe, odzyskać skasowany plik z kosza (mv z powrotem), usunąć plik o nazwie zaczynającej się od myślnika. Nie omijaj nakładki przez /usr/bin/rm, sudo rm ani find -delete: kasują trwale."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program rm (nakładka Danaco): własność Danaco; wywołuje GNU coreutils (GPL-3.0-or-later)"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0336
  program: rm
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "nakładka Danaco (skrypt bash)"
---

# rm

Skill programu `rm`: bezpieczne usuwanie plików przez kosz serwera. Ten plik jest rdzeniem i mapą paczki;
szczegóły tematyczne leżą w plikach `references/` i `scripts/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `rm`

`/danaco-nexus/danaco-programs/bin/rm` to skrypt powłoki podstawiony pod standardowe `rm`. Zamiast bezpowrotnie usuwać dane,
przenosi je do kosza `/danaco-nexus/danaco-trash`, odtwarzając w nim ścieżkę pierwotną i dodając znacznik czasu przed nazwą.
Dzięki temu plik usunięty przez pomyłkę (agenta, błędną komendę, skrypt) da się odzyskać zwykłym `mv`.

Co robi `rm`:

- przenosi usuwane pliki i katalogi do `/danaco-nexus/danaco-trash` (natychmiast, niezależnie od rozmiaru),
- usuwa naprawdę w miejscach wyjątkowych: `/tmp`, `$TMPDIR`, katalogi `tmp` kont, `/danaco-nexus/danaco-mail/server`,
- odmawia usunięcia punktu montowania,
- jest tym samym poleceniem `rm` dla agenta: mechanizm kosza jest przezroczysty.

Czego `rm` nie robi:

- nie jest archiwum: kosz czyści się codziennie i jest siatką bezpieczeństwa na 24 do 48 godzin,
- nie zastępuje kopii zapasowej ani gita,
- nie obsługuje opcji pytających `-i` i `-I` (są ignorowane poza wyjątkami),
- nie chroni przed `sudo rm`, `/usr/bin/rm` ani `find -delete`, które kasują trwale.

O tym, czy plik trafia do kosza, decyduje położenie usuwanego pliku, a nie katalog roboczy ani konto.

## 2. Kiedy użyć `rm`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| usuń plik albo katalog z projektu | `rm` (trafi do kosza) |
| sprzątanie plików tymczasowych w `$TMPDIR` | `rm` (kasuje od razu) |
| odzyskanie skasowanego pliku | `mv` z `/danaco-nexus/danaco-trash` albo `scripts/przywroc-z-kosza.sh` |
| usunięcie według kryteriów | `find ... -exec rm {} +` |
| przeniesienie pliku | `mv` |
| zerowanie pliku bez usuwania | `truncate` |
| usunięcie trwałe na polecenie właściciela | `sudo /usr/bin/rm`, tylko na wyraźne polecenie |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `rm` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/rm` |
| implementacja | skrypt bash, około 100 wierszy |
| kosz | `/danaco-nexus/danaco-trash` |
| dziedzina w rejestrze | devops |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `test -w /danaco-nexus/danaco-trash && bash -n /danaco-nexus/danaco-programs/bin/rm` |
| powiązane programy | `mv`, `truncate`, `find` |

Gdzie działa:

- na `danaco-nexus` polecenie `rm` uruchamiasz po nazwie; ten sam plik jest na pozostałych serwerach Danaco,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

## 4. Składnia

```bash
rm [opcje] [--] PLIK...
rm -r stare-wyniki/
rm -- -plik
```

### Opcje

| Opcja | Zachowanie |
|---|---|
| `-f`, `--force` | wycisza błąd o nieistniejącym pliku (kod 0) |
| `-r`, `-rf` | katalog przenoszony jako całość |
| `-v` | tryb szczegółowy |
| `-i`, `-I` | przyjmowane, ale ignorowane poza wyjątkami |
| `--` | koniec opcji (nazwy zaczynające się od myślnika) |

Opcje, kody wyjścia, `sudo` i skrypty: `references/skrypty-sudo-i-opcje.md`. Kosz, wyjątki i przywracanie:
`references/kosz-wyjatki-i-przywracanie.md`.

## 5. Zasady działania

1. W `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/<konto>/tmp`), `/tmp`, `~/tmp` i `/danaco-nexus/danaco-mail/server` `rm` kasuje od razu, bez
   kosza: tam nie ma czego przywracać.
2. W projektach i katalogu domowym wszystko trafia do kosza.
3. Kosz czyści się codziennie o 00:00 UTC z wpisów starszych niż doba: odzyskuj w ciągu 24 do 48 godzin.
4. Nie omijaj nakładki: `/usr/bin/rm`, `sudo rm`, `find -delete` kasują trwale. Pliki roota z koszem:
   `sudo /danaco-nexus/danaco-programs/bin/rm`.
5. Nazwy zaczynające się od myślnika: `rm -- -plik` albo `rm ./-plik`.
6. `rm` odmawia usunięcia punktu montowania.
7. Plik z dysku bez własnego kosza jest kopiowany do `/danaco-nexus/danaco-trash`, o ile zostanie co najmniej 10 GB wolnego
   miejsca; w przeciwnym razie `rm` odmawia.
8. Przy masowym usuwaniu sprawdź `du -sh` i `df -h /danaco`.

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Katalog przepisu leży w `$TMPDIR`, gdzie `rm` kasuje od razu,
bez kosza, więc przepisy nie zostawiają śladów w `/danaco-nexus/danaco-trash`. Zachowanie z koszem pokazuje przepis 9.

### Przepis 1: test działania nakładki

```bash przepis
test -w /danaco-nexus/danaco-trash && bash -n /danaco-nexus/danaco-programs/bin/rm && echo nakladka-poprawna
# oczekiwane: nakladka-poprawna
```

### Przepis 2: usunięcie pliku

```bash przepis
echo test1 > plik1.txt
rm plik1.txt
test ! -e plik1.txt && echo usunieto
# oczekiwane: usunieto
```

### Przepis 3: usunięcie katalogu rekurencyjnie

```bash przepis
mkdir -p katalog_testowy/podkatalog
echo y > katalog_testowy/podkatalog/plik.txt
rm -rf katalog_testowy
test ! -e katalog_testowy && echo katalog-usuniety
# oczekiwane: katalog-usuniety
```

### Przepis 4: nieistniejący plik bez -f i z -f

```bash przepis
rm plik_nieistniejacy.txt 2>/dev/null || echo kod-niezerowy
rm -f plik_nieistniejacy.txt && echo cicho-kod-0
# oczekiwane: kod-niezerowy
# oczekiwane: cicho-kod-0
```

### Przepis 5: kilka plików jednym poleceniem

```bash przepis
touch a.txt b.txt c.txt
rm a.txt b.txt c.txt
test ! -e a.txt -a ! -e b.txt -a ! -e c.txt && echo trzy-usuniete
# oczekiwane: trzy-usuniete
```

### Przepis 6: nazwa zaczynająca się od myślnika

```bash przepis
echo a > ./-dziwna.txt
rm -- -dziwna.txt
test ! -e ./-dziwna.txt && echo usunieto-po-dwoch-myslnikach
# oczekiwane: usunieto-po-dwoch-myslnikach
```

### Przepis 7: usunięcie linku symbolicznego

```bash przepis
echo cel > cel.txt
ln -s cel.txt link.txt
rm link.txt
test ! -e link.txt -a -e cel.txt && echo cel-przetrwal
# oczekiwane: cel-przetrwal
```

### Przepis 8: katalog bez -r

```bash przepis
mkdir katalog_bez_r
rm katalog_bez_r 2>/dev/null || echo katalog-wymaga-r
rm -r katalog_bez_r && echo usunieto-z-r
# oczekiwane: katalog-wymaga-r
# oczekiwane: usunieto-z-r
```

### Przepis 9: usunięcie w projekcie i przywrócenie z kosza

```bash przepis-bez-uruchomienia
# powód: poza $TMPDIR rm zapisuje do /danaco-nexus/danaco-trash, czyli poza katalogiem przepisu
echo wazne > /danaco-nexus/danaco-projects/sklep/notatka.txt
rm /danaco-nexus/danaco-projects/sklep/notatka.txt
ls -d /danaco-nexus/danaco-trash/danaco/projekty/sklep/*_notatka.txt
sh scripts/przywroc-z-kosza.sh /danaco-nexus/danaco-projects/sklep/notatka.txt
```

### Przepis 10: sudo rm kasuje trwale

```bash przepis-bez-uruchomienia
# powód: wymaga sudo i kasuje nieodwracalnie
sudo rm plik-roota
sudo /danaco-nexus/danaco-programs/bin/rm plik-roota
```

Pierwsze wywołanie używa `/usr/bin/rm` (trwale), drugie nakładki (z koszem).

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pliku nie ma w koszu | usunięty w `$TMPDIR`, `/tmp` lub katalogu `tmp` konta | tam kasowanie jest prawdziwe |
| nie ma czego przywrócić po dwóch dobach | czyszczenie kosza o 00:00 UTC | odzyskuj w 24 do 48 godzin |
| `rm -- -plik` zgłasza „brak argumentów” | stara wersja nakładki | od 01.10.2026 poprawione; `rm ./-plik` |
| `-i` nie pyta | opcje pytające ignorowane | sprawdź listę przed `rm` |
| `sudo rm` usunął trwale | `sudo` używa `/usr/bin/rm` | `sudo /danaco-nexus/danaco-programs/bin/rm` |
| `find -delete` nie zostawił śladu w koszu | omija nakładkę | `-exec rm {} +` |
| odmowa „to punkt montowania” | usuwanie całego punktu montowania | usuń zawartość, nie punkt |
| odmowa z komunikatem o miejscu | plik z dysku bez kosza, zapas poniżej 10 GB | zwolnij miejsce w `/danaco-nexus/danaco-trash` |
| `mv` z kosza nadpisał nowy plik | w miejscu docelowym powstał nowy plik | `mv -n` albo inna nazwa |
| dysk `/danaco` zapełniony | duże usunięcia leżą w koszu do czyszczenia | sprawdź `df -h /danaco` przed usunięciem |

## 8. Weryfikacja wyniku

1. Kod wyjścia 0 i brak pliku w pierwotnym miejscu (`ls` zwraca błąd).
2. Dla usunięcia w projekcie: wpis w `/danaco-nexus/danaco-trash<ścieżka>/..._nazwa`.
3. Dla usunięcia w `$TMPDIR`: brak wpisu w koszu jest oczekiwany.
4. Dla przywrócenia: plik wraca z oryginalną zawartością i rozmiarem.
5. Przy masowym usuwaniu: `df -h /danaco` przed i po.

## 9. Scenariusze zleceń

### Scenariusz A: usunięcie plików z projektu

1. Obejrzyj listę: `ls` lub `find ... -print`.
2. `rm -- plik...` albo `rm -r katalog/`.
3. Sprawdź wpis w koszu i zanotuj ścieżkę.

### Scenariusz B: sprzątanie `$TMPDIR`

1. `rm -rf $TMPDIR/stare-wyniki` kasuje od razu.
2. Upewnij się, że nic ważnego nie leży w `$TMPDIR`.

### Scenariusz C: odzyskanie skasowanego pliku

1. `ls -d /danaco-nexus/danaco-trash<katalog>/*_<nazwa>`.
2. `sh scripts/przywroc-z-kosza.sh <ścieżka pierwotna>` albo `mv -n` ręcznie.
3. Zrób to w ciągu 24 do 48 godzin.

### Scenariusz D: usunięcie dużego katalogu

1. `du -sh katalog` i `df -h /danaco`.
2. `rm -r katalog`: czas nie zależy od rozmiaru.
3. Pamiętaj, że miejsce zwolni się po czyszczeniu kosza.

### Scenariusz E: usunięcie pliku roota

1. `sudo /danaco-nexus/danaco-programs/bin/rm plik` (z koszem).
2. `sudo rm` tylko na wyraźne polecenie właściciela.

## 10. Lista kontrolna

Przed usunięciem:

- [ ] ścieżka sprawdzona pod kątem wyjątków (czy trafi do kosza),
- [ ] dla dużych danych `du -sh` i `df -h /danaco`,
- [ ] nazwy z myślnikiem z `--`,
- [ ] lista plików obejrzana przed `rm`.

Po usunięciu:

- [ ] kod wyjścia 0,
- [ ] wpis w koszu zanotowany, jeśli plik może być potrzebny,
- [ ] w razie pomyłki przywrócenie w ciągu 24 do 48 godzin.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| kosz | `/danaco-nexus/danaco-trash`, katalog z usuniętymi plikami |
| nakładka | skrypt podstawiony pod standardowe `rm` |
| wyjątek | miejsce, gdzie kasowanie jest prawdziwe |
| punkt montowania | katalog, w którym zamontowany jest dysk |
| `$TMPDIR` | katalog tymczasowy konta, `/danaco-nexus/danaco-cache/konta/<konto>/tmp` |
| sticky bit | bit `T`, chroni przed usuwaniem cudzych wpisów |
| `ZAPAS_MB` | zapas 10 240 MB wolnego miejsca wymagany przy kopii międzydyskowej |

## 12. Mapa: cel i polecenie

| Cel | Polecenie |
|---|---|
| usuń plik | `rm plik` |
| usuń katalog | `rm -r katalog/` |
| usuń bez komunikatu o braku | `rm -f plik` |
| nazwa z myślnikiem | `rm -- -plik` |
| usuń listę z `find` | `find ... -print0 \| xargs -0 rm --` |
| zobacz wpisy w koszu | `ls -d /danaco-nexus/danaco-trash<katalog>/*_<nazwa>` |
| przywróć | `sh scripts/przywroc-z-kosza.sh <ścieżka>` |
| usuń plik roota z koszem | `sudo /danaco-nexus/danaco-programs/bin/rm plik` |
| sprawdź nakładkę | `bash -n /danaco-nexus/danaco-programs/bin/rm` |

## 13. Wzorce wywołań

Usunięcie katalogu z wynikami:

```bash
rm -r stare-wyniki/
```

Usunięcie listy plików z `find`:

```bash
find /danaco-nexus/danaco-projects/sklep -name '*.tmp' -print0 | xargs -0 rm --
```

Przywrócenie ostatniej wersji pliku:

```bash
sh scripts/przywroc-z-kosza.sh /danaco-nexus/danaco-projects/sklep/notatka.txt
```

Sprawdzenie miejsca przed dużym usunięciem:

```bash
du -sh /danaco-nexus/danaco-projects/sklep/duze-dane
df -h /danaco
```

Ścieżki zastąp wartościami ze zlecenia.

## 14. Diagnoza problemów w kolejności kontroli

1. **Plik zniknął, a w koszu go nie ma.** Sprawdź, czy ścieżka była w wyjątku (`$TMPDIR`, `/tmp`, `tmp` konta).
2. **Plik był w koszu, ale zniknął.** Minęła doba po czyszczeniu o 00:00 UTC; odzyskaj z kopii zapasowej lub gita.
3. **`rm` odmawia.** Punkt montowania albo brak miejsca w koszu przy kopii międzydyskowej.
4. **`mv` z kosza nadpisało plik.** Użyj `mv -n`.
5. **Nazwa z myślnikiem nie działa.** `rm -- -plik` albo `rm ./-plik`.
6. **Dysk pełny po usunięciu.** Dane leżą w koszu do czyszczenia.

## 15. Szablon notatki z usunięcia

Dla każdego usunięcia zapisz w tej samej kolejności:

1. Ścieżka usuwanego pliku lub katalogu.
2. Polecenie `rm` dosłownie.
3. Czy ścieżka była w wyjątku (kasowanie prawdziwe).
4. Ścieżka wpisu w koszu (jeśli dotyczy).
5. Rozmiar usuniętych danych.
6. Termin, do którego można przywrócić (24 do 48 godzin).

Zasady notatki: jedno usunięcie to jeden wpis, ścieżki podawaj w pełnej formie.

## 16. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| pliki w `$TMPDIR` | usuń od razu, kosz niepotrzebny |
| pliki w projekcie | `rm`; trafią do kosza |
| ważne dane i wątpliwość | najpierw kopia lub commit, dopiero potem usuwanie |
| duże wideo lub modele | sprawdź `df -h /danaco` |
| plik roota | `sudo /danaco-nexus/danaco-programs/bin/rm` |
| usunięcie trwałe | tylko na wyraźne polecenie właściciela |

## 17. Czego nie robić

- Nie używaj `sudo rm`, `/usr/bin/rm` ani `find -delete` w projektach.
- Nie licz na kosz w `$TMPDIR`, `/tmp` i katalogach `tmp` kont.
- Nie traktuj kosza jako archiwum ani kopii zapasowej.
- Nie przechowuj w `tmp` konta rzeczy trudnych do odtworzenia.
- Nie przywracaj bez `mv -n`, jeśli w miejscu docelowym mógł powstać nowy plik.
- Nie usuwaj punktów montowania.

## 18. Pomiary

Sprawdzone 01.10.2026:

| Element | Wynik |
|---|---|
| rozmiar kosza | 885 MB |
| `/danaco` | 1,7 TB, użyte około 81 procent, wolne 314 GB |
| `rm -r` katalogu z 2000 plikami i 500 MB | 0,026 s |
| wpis w koszu po takim usunięciu | 508 MB, 2001 wpisów |
| `rm -v doskasowania.txt` w `$TMPDIR` | usunięty od razu |

## 19. Łączenie z innymi programami

- `mv`: przywracanie z kosza.
- `find`, `xargs`: usuwanie według kryteriów (`-exec rm {} +`).
- `du`, `df`: kontrola miejsca przed dużym usunięciem.
- `git`: `git rm` i `git clean` kasują bez kosza.
- `truncate`: zerowanie pliku zamiast usuwania.

## 20. Przykładowe zlecenia i sposób wykonania

| Zlecenie | Wykonanie |
|---|---|
| „Usuń stare wyniki” | `rm -r katalog/`, notatka ze ścieżką wpisu w koszu |
| „Posprzątaj $TMPDIR” | `rm -rf $TMPDIR/...`, kasowanie od razu |
| „Odzyskaj skasowany plik” | `scripts/przywroc-z-kosza.sh` w ciągu 24 do 48 godzin |
| „Usuń plik o dziwnej nazwie” | `rm -- -plik` |
| „Usuń pliki według kryterium” | `find ... -print`, potem `-exec rm {} +` |

Po każdym zleceniu zapisz w raporcie: co usunięto, czy trafiło do kosza i do kiedy można to odzyskać.

## 21. Kolejność pracy od początku

1. Ustal, co dokładnie ma być usunięte (lista).
2. Sprawdź, czy ścieżka trafia do kosza.
3. Dla dużych danych sprawdź miejsce.
4. Usuń i zanotuj ścieżkę wpisu.
5. W razie pomyłki przywróć od razu.

## 21a. Gdzie `rm` kasuje od razu, a gdzie przenosi do kosza

| Ścieżka | Zachowanie |
|---|---|
| `/danaco-nexus/danaco-projects/...` | kosz |
| `/danaco-nexus/danaco-programs/...` | kosz (tylko w czasie instalacji programu przez administratora) |
| katalog domowy konta | kosz |
| `/danaco-nexus/danaco-cache/konta/<konto>/tmp` (`$TMPDIR`) | kasowanie od razu |
| `/tmp`, `/var/tmp` | kasowanie od razu |
| `/danaco-nexus/danaco-user/<konto>/tmp` | kasowanie od razu |
| `/danaco-nexus/danaco-mail/server` | kasowanie od razu |
| `/danaco-nexus/danaco-trash` | kasowanie od razu (opróżnianie kosza) |
| punkt montowania | odmowa |

W razie wątpliwości zakładaj, że ścieżka poza listą wyjątków trafia do kosza, ale nie licz na to przy danych,
które muszą zniknąć (dane wrażliwe): tam użyj ścieżek, w których kasowanie jest prawdziwe, albo poproś
właściciela o trwałe usunięcie.

## 21b. Pytania do zleceniodawcy

1. Czy usunięcie ma być odwracalne, czy trwałe?
2. Czy pliki zawierają dane wrażliwe, które nie mogą leżeć w koszu?
3. Jak duże są dane i ile jest wolnego miejsca na `/danaco`?
4. Czy istnieje kopia zapasowa albo commit z tymi plikami?
5. Czy nazwy plików zawierają spacje lub zaczynają się od myślnika?

Odpowiedzi przesądzają o sposobie usunięcia (zwykłe `rm`, `--`, lista z `find`) i o tym, czy poprosić
właściciela o trwałe usunięcie.

## 21c. Typowe skutki pomyłek

| Pomyłka | Skutek |
|---|---|
| `sudo rm` zamiast nakładki | usunięcie bez możliwości odzyskania |
| `find -delete` w projekcie | usunięcie bez śladu w koszu |
| oczekiwanie kosza w `$TMPDIR` | brak pliku do przywrócenia |
| odkładanie przywrócenia na później | wpis usunięty przez czyszczenie kosza |
| `mv` z kosza bez `-n` | nadpisanie nowszego pliku |
| masowe usunięcie przy zapełnionym dysku | brak miejsca do czasu czyszczenia kosza |

## 21d. Dane wrażliwe a kosz

Kosz przechowuje usunięte dane do doby po wrzuceniu. Jeśli zlecenie dotyczy danych, które nie mogą pozostać na
serwerze (dane osobowe, klucze), samo `rm` w projekcie nie wystarczy: dane leżą w koszu. Wskaż to w raporcie i
poproś właściciela o trwałe usunięcie wpisu (`sudo /usr/bin/rm -rf /danaco-nexus/danaco-trash/<wpis>` na jego wyraźne
polecenie). Dane wrażliwe Nexusa w katalogach roboczych aplikacji są kasowane od razu, bez kosza.

## 22. Licencja programu

Nakładka `rm` jest własnością Danaco (skrypt wewnętrzny). Wywołuje programy GNU coreutils (`mv`, `rm`, `stat`,
`du`, `df`, `realpath`) i `mountpoint` z util-linux; nakładka ich nie rozpowszechnia, tylko wywołuje.

## 23. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/kosz-wyjatki-i-przywracanie.md` | gdy trzeba odzyskać plik, ocenić czy ścieżka trafia do kosza albo usunąć duży katalog |
| `references/skrypty-sudo-i-opcje.md` | gdy `rm` jest w skrypcie, nazwa zaczyna się od myślnika, ktoś chce `sudo rm` albo `find -delete` |
| `scripts/przywroc-z-kosza.sh` | gdy trzeba przywrócić najnowszy wpis z kosza bez nadpisania istniejącego pliku |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rm` · danaco-id-0336 · plik `SKILL.md`
