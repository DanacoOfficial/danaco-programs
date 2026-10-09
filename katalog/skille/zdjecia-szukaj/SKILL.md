---
name: zdjecia-szukaj
description: "Polecenie zdjecia-szukaj wyszukuje zdjęcia stockowe offline w indeksie 25 000 fotografii Unsplash Lite po słowach kluczowych polskich i angielskich, orientacji, szerokości i kolorze, a opcją --pobierz wydaje plik 1920 px z kopii lokalnej bez sieci, zawsze razem z plikiem licencji i autora; inne rozmiary pobiera z Unsplash, a tryb online sięga do szukaj-zdjec i pixabay. Sięgaj po ten skill, gdy pada: zdjęcie hero, tło sekcji, zdjęcie do wpisu blogowego lub strony o nas, szybki dobór zdjęć bez sieci i kluczy API, zdjęcie z licencją i autorem, zdjęcie w formacie avif lub webp na stronę."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Zdjęcia: Unsplash License (użycie komercyjne bez opłat, bez sprzedaży niezmienionych kopii); zbiór Unsplash Lite podlega Unsplash Dataset Terms (użytek wewnętrzny, bez publikacji zbioru, miniatur i katalogu 1920)"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0625
  program: zdjecia-szukaj
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.1"
---

# zdjecia-szukaj

Skill programu `zdjecia-szukaj`: wyszukiwarka i wydawca zdjęć stockowych. Ten plik jest rdzeniem i mapą paczki;
szczegóły tematyczne leżą w plikach `references/` i `scripts/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `zdjecia-szukaj`

`zdjecia-szukaj` przeszukuje offline indeks `/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/indeks.tsv`, czyli 25 000
zdjęć Unsplash Lite, po słowach kluczowych (polskich i angielskich), orientacji, szerokości i kolorze. Opcja
`--pobierz` wydaje plik na stronę: zdjęcie 1920 px pochodzi z kopii lokalnej i nie wymaga sieci, a obok zawsze
powstaje plik `.licencja.txt` z licencją i autorem.

Typowe zlecenia:

- zdjęcie hero lub tła sekcji,
- zdjęcie do wpisu blogowego, karty albo strony „o nas”,
- szybki dobór zdjęć bez sieci i bez kluczy API,
- plik z gotowym opisem licencji i autora.

Wejściem są słowa kluczowe PL lub EN. Wyjściem jest lista zdjęć albo plik JPG, WebP lub AVIF z plikiem licencji.

Czego `zdjecia-szukaj` nie robi:

- nie dostarcza zdjęć produktów klienta ani ludzi do reklam (to własna sesja zdjęciowa),
- nie pozwala publikować miniatur z `podglad/` ani katalogu `1920/` (warunki zbioru),
- nie pobiera innych rozmiarów bez sieci,
- nie sięga bez sieci do Pexels, Pixabay ani Openverse (to `szukaj-zdjec`, `pixabay`, `stock-szukaj`).

## 2. Kiedy `zdjecia-szukaj`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| zdjęcie hero lub tła, krajobraz, miasto, jedzenie | `zdjecia-szukaj` |
| zdjęcia biurowe i ludzie przy pracy | `zdjecia-szukaj --online`, `szukaj-zdjec`, `pixabay` |
| zdjęcia z Pexels, Openverse, Wikimedia Commons | `szukaj-zdjec` |
| zdjęcia z Pixabay | `pixabay` |
| zdjęcia NASA, Openverse audio, Jamendo | `stock-szukaj` |
| konwersja do AVIF lub WebP | `magick`, `avifenc` |
| zdjęcia produktów klienta | własna sesja zdjęciowa |

Zasada wyboru: najpierw lokalnie (`zdjecia-szukaj`), potem online. Lokalny zbiór działa bez kluczy, jest
powtarzalny i ma licencję zapisaną w indeksie.

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `zdjecia-szukaj` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/zdjecia-szukaj` |
| indeks | `/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/indeks.tsv` |
| kopie 1920 px | `/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920` |
| wersja programu | 1.1 |
| dziedzina w rejestrze | grafika |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| powiązane programy | `szukaj-zdjec`, `pixabay`, `stock-szukaj`, `magick`, `avifenc` |

Gdzie działa:

- na `danaco-nexus` polecenie `zdjecia-szukaj` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Biblioteka jest tylko do odczytu dla kont. Pobrane zdjęcia zapisuj w katalogu projektu (na przykład `public/img`),
a pliki tymczasowe w `$TMPDIR`, nigdy w `~`.

## 4. Opcje

| Opcja | Znaczenie |
|---|---|
| słowa kluczowe (argumenty) | polskie lub angielskie; domyślnie wszystkie muszą pasować |
| `--lub` | dopasowanie „którekolwiek słowo” |
| `--orientacja O` | `pozioma`, `pionowa` albo `kwadratowa` |
| `--min-szer N` | minimalna szerokość zdjęcia w pikselach |
| `--kolor K` | nazwa koloru, na przykład `brown` |
| `-n N` | liczba wyników |
| `--podglad` | ścieżki lokalnych miniatur do obejrzenia |
| `--online` | dodaje `szukaj-zdjec` i `pixabay` |
| `--pobierz ID` | wydaje plik zdjęcia z plikiem `.licencja.txt` |
| `--szer N` | szerokość pobieranego pliku (1920 lokalnie, inne z Unsplash) |
| `--format F` | format pliku: `jpg`, `webp` albo `avif` |
| `-o KATALOG` | katalog, do którego trafia pobrane zdjęcie |

Gdy trafień jest mniej niż 5, polecenie samo przechodzi na dopasowanie „którekolwiek słowo”.

## 5. Jak czytać wynik

Lista wyników zawiera identyfikator zdjęcia, orientację, wymiary, opis, kolory i autora. Zasady czytania:

- Identyfikator (kolumna photo_id) podajesz do `--pobierz`.
- Liczba trafień jest w nagłówku listy; przy zbyt wąskim zapytaniu dodaj `--lub` albo zmniejsz liczbę słów.
- Miniatury z `--podglad` obejrzysz narzędziem Read (obraz); to wyłącznie podgląd wewnętrzny.
- Zbiór jest przyrodniczy: zdjęć biurowych i ludzi przy pracy jest mało.

Opis kolumn indeksu i licencji: `references/zbior-zdjec-i-licencje.md`.

## 6. Zasady działania

1. Plik na stronę wydawaj wyłącznie przez `--pobierz`; nigdy nie kopiuj miniatur z `podglad/` ani katalogu `1920/`.
2. Obok zdjęcia zawsze zostaje `.licencja.txt`: kopiuj oba pliki razem do projektu.
3. Rozmiar 1920 px działa bez sieci; inne szerokości wymagają sieci.
4. Słowa polskie są tłumaczone słownikiem około 150 słów; resztę podawaj po angielsku.
5. W reklamie i tematach wrażliwych unikaj rozpoznawalnych osób.
6. Hero ma `fetchpriority="high"` i nie ma `loading="lazy"`.
7. Opisy `alt` pisz po polsku i opisuj treść zdjęcia.
8. Przy błędzie `--pobierz` wybierz inne zdjęcie: mogło zostać usunięte z Unsplash po wydaniu zbioru.

## 7. Skala zbioru

| Pozycja | Wartość |
|---|---|
| zdjęcia w indeksie | 25 000 |
| wersja zbioru | Unsplash Lite Dataset 1.4.0 |
| miniatury | szerokość 640 px |
| kopie lokalne | 1920 px |
| słowa w słowniku polsko-angielskim | około 150 |
| słowa kluczowe na zdjęcie | do 25 |

Przykład: zapytanie `gory jezioro` zwraca 854 trafienia offline.

## 8. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Przepisy działają
offline i zapisują pliki w bieżącym katalogu. Każdy przepis jest samodzielny.

### Przepis 1: wyszukanie zdjęcia

```bash przepis
zdjecia-szukaj gory jezioro -n 1 | tee gory.txt
# oczekiwane: Unsplash
```

### Przepis 2: liczba trafień

```bash przepis
zdjecia-szukaj gory jezioro -n 1 | tee gory.txt | grep -c 854
# oczekiwane: 1
```

### Przepis 3: orientacja i minimalna szerokość

```bash przepis
zdjecia-szukaj góry jezioro --orientacja pozioma --min-szer 4000 -n 10 | tee poziome.txt
wc -l poziome.txt
```

### Przepis 4: kolor

```bash przepis
zdjecia-szukaj kawa --kolor brown -n 5 | tee kawa.txt
# oczekiwane: Unsplash
```

### Przepis 5: dopasowanie którekolwiek słowo

```bash przepis
zdjecia-szukaj biuro zespół --lub -n 5 | tee biuro.txt
wc -l biuro.txt
```

### Przepis 6: podgląd miniatur

```bash przepis
zdjecia-szukaj "city night" --podglad -n 3 | tee noc.txt
# oczekiwane: podglad
```

### Przepis 7: pobranie zdjęcia 1920 px z licencją

```bash przepis
zdjecia-szukaj --pobierz ZNkvxIPPVeE --szer 1920 -o zd
ls -l zd
# oczekiwane: licencja
```

Zdjęcie ma w praktyce około 501 KB, a plik `.licencja.txt` powstaje bez sieci.

### Przepis 8: pobranie skryptem

```bash przepis
sh $SKILL_DIR/scripts/pobierz-zdjecie.sh ZNkvxIPPVeE hero 1920
# oczekiwane: licencja
```

Skrypt tworzy katalog, pobiera zdjęcie i wypisuje jego zawartość.

### Przepis 9: nagłówek indeksu

```bash przepis
head -n 1 /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/indeks.tsv | tr '\t' '\n' | head -n 5
# oczekiwane: photo_id
```

### Przepis 10: polskie słowa w zapytaniu

```bash przepis
zdjecia-szukaj las zima -n 3 | tee las.txt
# oczekiwane: Unsplash
```

### Przepis 11: inny rozmiar i format (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: szerokość inna niż 1920 jest pobierana z Unsplash i wymaga sieci, której nie ma w piaskownicy agenta
zdjecia-szukaj --pobierz ZNkvxIPPVeE --szer 1280 --format avif -o public/img
```

### Przepis 12: wyszukiwanie online (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: tryb online korzysta z szukaj-zdjec i pixabay, wymaga sieci i kluczy API
zdjecia-szukaj biuro zespół --online
```

## 9. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zero trafień przy kilku słowach | warunek „i” między słowami | `--lub` albo mniej słów |
| błąd przy `--szer` innym niż 1920 | brak sieci w piaskownicy | 1920 px albo pobranie na koncie z siecią |
| brak zdjęć biurowych | zbiór przyrodniczy | `--online` |
| błąd `--pobierz` | zdjęcie usunięte z Unsplash | wybierz inne |
| brak pliku `.licencja.txt` w projekcie | skopiowano tylko zdjęcie | kopiuj oba pliki razem |
| miniatura na stronie | skopiowano `podglad/` | `--pobierz` |
| polskie słowo bez trafień | słowa nie ma w słowniku | podaj po angielsku |
| hero ładuje się wolno | brak `srcset`, za duży plik | kilka szerokości, `fetchpriority` |

## 10. Mapa: cel i polecenie

| Cel zlecenia | Polecenie |
|---|---|
| znaleźć zdjęcie na temat | `zdjecia-szukaj temat -n 20` |
| tło poziome | `zdjecia-szukaj temat --orientacja pozioma --min-szer 3000` |
| zdjęcie w barwie marki | `zdjecia-szukaj temat --kolor nazwa` |
| obejrzeć kandydatów | `zdjecia-szukaj temat --podglad` |
| poszerzyć wyszukiwanie | `zdjecia-szukaj temat --lub` lub `--online` |
| wydać plik na stronę | `zdjecia-szukaj --pobierz ID --szer 1920 -o public/img` |
| inny rozmiar lub format | `zdjecia-szukaj --pobierz ID --szer 1280 --format avif -o public/img` |
| wiele rozmiarów | `scripts/pobierz-zdjecie.sh` |

## 11. Hero w skrócie

1. Wyszukaj tematy z orientacją poziomą i dużą szerokością.
2. Obejrzyj 3 do 5 miniatur.
3. Wybierz kadr z miejscem na tekst i kolorami marki.
4. Pobierz potrzebne szerokości.
5. Wstaw `<picture>` z `srcset` i `fetchpriority="high"`.
6. Zachowaj `.licencja.txt`.

Pełna procedura, HTML i placeholder: `references/zdjecie-hero-na-stronie.md`.

## 12. Diagnoza: brak oczekiwanego zdjęcia

### Zero lub mało wyników

1. Zmniejsz liczbę słów albo dodaj `--lub`.
2. Podaj słowo po angielsku.
3. Usuń `--kolor` i `--min-szer`.
4. Dodaj `--online`.

### Wynik niezgodny z tematem

1. Słowa kluczowe pochodzą z automatycznego opisu, więc przetestuj synonimy.
2. Obejrzyj miniatury `--podglad`.
3. Sprawdź kolumnę `opis` w wyniku.

### Pobranie się nie udaje

1. Sprawdź, czy szerokość to 1920; inne wymagają sieci.
2. Sprawdź, czy katalog docelowy jest zapisywalny.
3. Sprawdź, czy identyfikator jest dokładny (11 znaków z indeksu).
4. Wybierz inne zdjęcie, jeśli to zostało usunięte z Unsplash.

## 13. Wzorce wywołań

Wzorzec wyszukania:

```
zdjecia-szukaj temat --orientacja pozioma --min-szer 3000 -n 20 --podglad
```

Wzorzec wydania pliku:

```
zdjecia-szukaj --pobierz ID --szer 1920 -o public/img
```

Wzorzec ma część wyboru i część wyniku:

- część wyboru: słowa kluczowe, `--lub`, `--orientacja`, `--min-szer`, `--kolor`, `-n`, `--podglad`,
- część wyniku: `--pobierz`, `--szer`, `--format`, `-o`,
- poszerzenie: `--online` dla źródeł sieciowych.

## 14. Szablon notatki do zlecenia

Przy zleceniu na zdjęcia zapisz w notatce zadania (nie w repozytorium):

| Pole | Wartość |
|---|---|
| zastosowanie | hero, tło sekcji, wpis, karta |
| zapytanie | pełne polecenie `zdjecia-szukaj` |
| identyfikator | photo_id wybranego zdjęcia |
| autor | z pliku `.licencja.txt` |
| rozmiary i formaty | pobrane szerokości i formaty |
| pliki | ścieżki zdjęć i plików licencji |
| tekst alternatywny | użyty `alt` |
| uwagi | osoby na zdjęciu, znaki towarowe |

## 15. Decyzje, które podejmujesz sam

| Sytuacja | Decyzja |
|---|---|
| hero | orientacja pozioma, szerokość co najmniej 3000 px w źródle |
| brak sieci | 1920 px, JPG |
| ludzie na zdjęciu w reklamie | wybierz inne zdjęcie albo zdjęcia klienta |
| brak zdjęć biurowych | `--online` lub sesja klienta |
| kilka równorzędnych zdjęć | pokaż 3 do 5 miniatur z autorami |
| podpis autora | „Fot. autor / Unsplash” w stopce |

## 16. Czego nie robić

- Nie kopiuj miniatur z `podglad/` na stronę.
- Nie publikuj katalogu `1920/` ani zbioru w całości.
- Nie sprzedawaj niezmienionych kopii zdjęć.
- Nie zostawiaj zdjęć bez pliku `.licencja.txt`.
- Nie używaj zdjęć rozpoznawalnych osób w reklamie bez zgody.
- Nie wpisuj kluczy API do plików projektu ani do poleceń zapisywanych w dzienniku.
- Nie zapisuj wyników w `~` ani w `/danaco-nexus/danaco-programs/zasoby`.

## 17. Pytania do zleceniodawcy

Pytaj tylko wtedy, gdy odpowiedzi nie da się ustalić ze zlecenia:

1. Do czego zdjęcie: hero, tło, wpis, karta?
2. Jaki ma być nastrój i paleta kolorów marki?
3. Czy dopuszczalne są zdjęcia z ludźmi?
4. Czy projekt jest komercyjny i czy potrzebny jest podpis autora?
5. Czy klient ma własne zdjęcia z sesji?

## 18. Pomiary

| Zapytanie lub operacja | Wynik |
|---|---|
| `gory jezioro -n 1` | 854 trafienia offline |
| `--pobierz ZNkvxIPPVeE --szer 1920 -o zd` | JPG około 501 KB i plik `.licencja.txt`, bez sieci |

Wyszukiwanie czyta jeden plik TSV, więc odpowiedź jest natychmiastowa; inne rozmiary zależą od sieci.

## 19. Lista kontrolna przed oddaniem wyniku

- [ ] Plik pochodzi z `--pobierz`, a nie z katalogu `podglad/` ani `1920/`.
- [ ] Obok zdjęcia leży `.licencja.txt`.
- [ ] Zdjęcie nie zawiera rozpoznawalnych osób w reklamie.
- [ ] `alt` opisuje treść po polsku.
- [ ] Hero ma `fetchpriority="high"`, bez `loading="lazy"`.
- [ ] `width` i `height` zgodne z plikiem.
- [ ] Wyniki w katalogu projektu; nic w `~`.

## 20. Scenariusze zleceń

### Hero strony firmowej

1. `zdjecia-szukaj temat --orientacja pozioma --min-szer 3000 -n 30 --podglad`.
2. Wybierz kadr z miejscem na tekst.
3. `scripts/pobierz-zdjecie.sh ID public/img 1920`.
4. Dodaj `<picture>` i `fetchpriority="high"`.

### Tło sekcji

1. Wybierz zdjęcie z jednolitym tłem.
2. Pobierz 1920 px.
3. Dodaj nakładkę ciemniejszą dla kontrastu tekstu.

### Zdjęcie do wpisu

1. Wyszukaj temat wpisu.
2. Wybierz kadr o prostej kompozycji.
3. Pobierz rozmiar odpowiedni do szerokości kolumny.
4. Dodaj podpis autora.

### Zdjęcia biurowe

1. `zdjecia-szukaj biuro zespół --online`.
2. Sprawdź licencję w wyniku.
3. Gdy zdjęcia ludzi do reklamy, użyj zdjęć klienta.

## 21. Pojęcia

| Pojęcie | Znaczenie |
|---|---|
| photo_id | identyfikator zdjęcia w indeksie |
| hero | duże zdjęcie na początku strony |
| LCP | największy element treści na pierwszym ekranie |
| `srcset` | lista wariantów obrazu o różnych szerokościach |
| blur_hash | skrót obrazu służący do rozmytego placeholdera |
| `.licencja.txt` | plik z licencją i autorem zdjęcia |
| Unsplash Lite | zbiór 25 000 zdjęć udostępniony przez Unsplash |
| Dataset Terms | warunki użycia zbioru: użytek wewnętrzny, bez publikacji zbioru |
| miniatura | podgląd 640 px, tylko do użytku wewnętrznego |

## 21a. Co zapisać po zakończeniu pracy

- polecenie `zdjecia-szukaj` z użytymi opcjami, żeby wynik dało się powtórzyć,
- identyfikator, autora i adres zdjęcia,
- szerokości i formaty pobranych plików,
- ścieżki zdjęć i plików `.licencja.txt`,
- użyty tekst alternatywny,
- powód odrzucenia wcześniejszych kandydatów.

## 21b. Opisy alternatywne zdjęć

Tekst `alt` opisuje to, co widać, i pełni rolę zdjęcia dla osoby, która go nie widzi. Zasady:

- pisz po polsku, jednym zdaniem, bez słów „zdjęcie” i „obraz”,
- opisz treść ważną dla strony (miejsce, czynność, nastrój), a nie wszystkie szczegóły,
- zdjęcie czysto dekoracyjne ma `alt=""`,
- opis z kolumny `opis` indeksu jest angielski i tylko punktem wyjścia,
- nazwę autora podaj w podpisie, nie w `alt`.

## 21c. Porządek plików w projekcie

| Element | Miejsce |
|---|---|
| zdjęcia na stronę | `public/img` w katalogu projektu |
| pliki licencji | obok zdjęć albo w osobnym katalogu licencji projektu |
| notatka zadania | katalog sesji `$DANACO_SESJA` |
| pliki tymczasowe | `$TMPDIR` |

Nazwy plików zawierają identyfikator zdjęcia i szerokość, żeby dało się je powiązać z indeksem.

## 22. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/zbior-zdjec-i-licencje.md` | gdy trzeba znać zbiór, kolumny indeksu, źródła online, licencje i zasady dotyczące osób |
| `references/zdjecie-hero-na-stronie.md` | gdy zdjęcie ma trafić na stronę: kadr, rozmiary, formaty, HTML, placeholder i błędy |
| `scripts/pobierz-zdjecie.sh` | gdy trzeba pobrać zdjęcie w jednej lub wielu szerokościach i formatach (przepis 8) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zdjecia-szukaj` · danaco-id-0625 · plik `SKILL.md`
