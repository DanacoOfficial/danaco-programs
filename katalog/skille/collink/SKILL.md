---
name: collink
description: "collink (ArgyllCMS 3.3.0): łączy dwa profile ICC (źródłowy i docelowy) w jeden profil device link, na przykład RGB do CMYK drukarni, z wyborem intencji renderowania (percepcyjna, względna kolorymetryczna, nasycenie, absolutna), jakości tabeli i opcjonalnym mapowaniem gamutu. Pakiet obejmuje cctiff (konwersja TIFF przez profile lub link), xicclu i icclu (przeliczanie kolorów przez profil), iccgamut (analiza gamutu) i colprof. Użyj, gdy pada: przelicz zdjęcia RGB na CMYK profilem drukarni, zbuduj device link do powtarzalnej konwersji, sprawdź czy kolor marki mieści się w gamucie druku, przelicz kolor przez profil ICC. Prosta konwersja JPEG to jpgicc, TIFF to tificc, pojedynczy kolor to transicc, a konwersja bez profilu to magick."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program ArgyllCMS: AGPL wersji 3 (silnik) i GPL (część narzędzi); użycie wewnętrzne, nie jako usługa sieciowa"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-grafika, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0541
  program: collink
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "3.3.0"
---

# collink

Skill opisuje polecenie `collink` z pakietu ArgyllCMS 3.3.0, które łączy dwa profile ICC w jednokierunkowy profil device link, oraz towarzyszące mu narzędzia pakietu: `cctiff`,
`xicclu`, `icclu`, `iccgamut` i `colprof`. Służy do precyzyjnego, powtarzalnego zarządzania barwą przy przygotowaniu materiałów do druku.

## Do czego służy

Profil device link to gotowy przelicznik kolorów między konkretnym urządzeniem źródłowym a konkretną maszyną drukarską, zbudowany raz i stosowany wielokrotnie bez ponownego
liczenia całej transformacji. Zastosowania:

- zdjęcia i grafika w RGB przeliczane do CMYK z profilem drukarni (ISO Coated, PSO Uncoated i inne),
- powtarzalna konwersja wielu plików tą samą ścieżką kolorów,
- porównanie intencji renderowania dla tego samego materiału,
- kontrola, czy kolor marki mieści się w gamucie druku,
- diagnostyka profili: przeliczenie pojedynczych kolorów i analiza gamutu.

Mocne strony: pełna kontrola intencji osobno dla źródła i celu, opcjonalne zaawansowane mapowanie gamutu z warunkami oglądania, błyskawiczne stosowanie gotowego linku (8 ms dla
obrazu testowego) oraz wbudowana weryfikacja linku opcją `-V`.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Dlaczego |
|---|---|---|
| device link RGB do CMYK z profilem drukarni | `collink` | pełna kontrola intencji i gamutu |
| konwersja obrazu TIFF przez profile lub link | `cctiff` | z pakietu ArgyllCMS |
| przeliczenie koloru lub palety przez profil | `xicclu`, `icclu` | diagnostyka |
| analiza gamutu profilu | `iccgamut` | szerokość gamutu, punkty bieli i czerni |
| prosta konwersja jednego JPEG | `jpgicc` | bez budowy linku |
| prosta konwersja jednego TIFF | `tificc` | bez budowy linku |
| przeliczenie pojedynczego koloru marki | `transicc` (LittleCMS) | lżejszy silnik |
| orientacyjna konwersja bez profilu drukarni | `magick -colorspace CMYK` | bez zarządzania barwą |
| tworzenie profilu z pomiarów kolorymetru | `colprof`, `chartread` | `collink` łączy istniejące profile |

Zasada rozstrzygania: gdy masz profil konkretnej maszyny drukarskiej i zależy na wiernym odwzorowaniu, buduj device link. Gdy konwertujesz jeden plik bez wymagań, wystarczy
`jpgicc` lub `tificc`.

### Czego program nie robi

- Nie tworzy profili z pomiarów; łączy istniejące.
- Nie konwertuje formatów obrazów bez zarządzania kolorem (`magick`, `vips`).
- Nie przetwarza JPEG (`cctiff` dotyczy TIFF).
- Nie ocenia wizualnie wyniku; ocenę wykonuje człowiek na soft-proofie i wydruku próbnym.
- Nie dostarcza profili drukarni; korzysta z profili systemowych lub dostarczonych przez drukarnię.

## Instalacja i ścieżki na serwerze

| Co | Gdzie |
|---|---|
| Polecenia | `/usr/bin/collink`, `cctiff`, `xicclu`, `icclu`, `iccgamut`, `colprof` (pakiet systemowy) |
| Wywołanie przez katalog Danaco | `/danaco-nexus/danaco-programs/bin/collink` |
| Profile ICC | `/usr/share/color/icc/` (sRGB, `PSO_Uncoated_ISO12647_bas.ICC`, `PSO_LWC_Improved_bas.ICC`, `ISOcoated_v2_300_bas.ICC`) |
| Profil sRGB Argylla | `/usr/share/color/argyll/ref/sRGB.icm` |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |

Katalog `/usr` jest tylko do odczytu: profile czytaj stamtąd, a wyniki zapisuj w katalogu projektu lub w `$TMPDIR`. Program nie łączy się z siecią i pracuje bez okna.

## Zasady uruchamiania

1. **Pełne ścieżki profili.** Podawaj ścieżki bezwzględne do plików ICC.
2. **Zacznij od trybu Simple.** `-qm` buduje link w ułamku sekundy.
3. **Tryb `-G` jako ciężki proces.** `flock ... nice -n 19 ionice -c3 timeout 900`; trwał 91 s na małych profilach.
4. **Postęp na wyjściu.** Przekieruj wyjście do `/dev/null` i sprawdzaj plik wynikowy.
5. **Zweryfikuj link.** `collink -V` przed użyciem na dużej partii.
6. **Intencja świadomie.** Percepcyjna dla zdjęć, względna kolorymetryczna dla kolorów marki.
7. **Tyle wartości, ile kanałów.** `xicclu` po cichu dopełnia brakujące kanały zerem.
8. **`-fk` tylko dla CMYK do CMYK.**
9. **Link raz, stosowanie w pętli.** `cctiff` z gotowym linkiem.
10. **Wyniki poza `/usr`.** Katalog projektu lub `$TMPDIR`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-q {l,m,h,u}` | jakość tabeli LUT |
| `-i {p,r,s,a}` | intencja źródłowa |
| `-o {p,r,s,a}` | intencja docelowa |
| `-s` | tryb Simple (domyślny) |
| `-G` | mapowanie gamutu (wolne) |
| `-V` | weryfikacja istniejącego linku |
| `-fk`, `-fK`, `-F` | zachowanie kanału czarnego (CMYK do CMYK) |
| `-v`, `-v0` | poziom komunikatów |

Opcje, intencje i wydajność: `references/opcje-i-intencje.md`. Narzędzia pakietu i potok do druku: `references/narzedzia-pakietu.md`.

## Przepisy

Przepisy uruchamiane używają profili systemowych oraz małego obrazu TIFF wygenerowanego `magick`; wyniki trafiają do katalogu roboczego testu.

### Przepis 1: nagłówek programu

```bash przepis
collink 2>&1 | grep -o 'Link ICC profiles' | head -n 1
# oczekiwane: Link ICC profiles
```

### Przepis 2: budowa device linku w trybie Simple

```bash przepis
S=/usr/share/color/icc/sRGB-v2-magic.icc
P=/usr/share/color/icc/PSO_Uncoated_ISO12647_bas.ICC
collink -v0 -qm -ip -op "$S" "$P" link.icc > /dev/null 2>&1
[ -s link.icc ] && echo link-powstal
# oczekiwane: link-powstal
```

### Przepis 3: link z intencją względną kolorymetryczną

```bash przepis
S=/usr/share/color/icc/sRGB-v2-magic.icc
P=/usr/share/color/icc/PSO_Uncoated_ISO12647_bas.ICC
collink -v0 -qm -ir -or "$S" "$P" link-rel.icc > /dev/null 2>&1
[ -s link-rel.icc ] && echo link-powstal
# oczekiwane: link-powstal
```

### Przepis 4: weryfikacja linku

```bash przepis
S=/usr/share/color/icc/sRGB-v2-magic.icc
P=/usr/share/color/icc/PSO_Uncoated_ISO12647_bas.ICC
collink -v0 -qm -ip -op "$S" "$P" link.icc > /dev/null 2>&1
collink -V "$S" "$P" link.icc 2>&1 | grep -o 'Average error' | head -n 1
# oczekiwane: Average error
```

### Przepis 5: konwersja TIFF przez dwa profile

```bash przepis
S=/usr/share/color/icc/sRGB-v2-magic.icc
P=/usr/share/color/icc/PSO_Uncoated_ISO12647_bas.ICC
magick -size 200x150 gradient:red-blue we.tif
cctiff "$S" "$P" we.tif wy.tif
identify -format '%[colorspace]\n' wy.tif
# oczekiwane: CMYK
```

### Przepis 6: konwersja TIFF przez gotowy device link

```bash przepis
S=/usr/share/color/icc/sRGB-v2-magic.icc
P=/usr/share/color/icc/PSO_Uncoated_ISO12647_bas.ICC
collink -v0 -qm -ip -op "$S" "$P" link.icc > /dev/null 2>&1
magick -size 200x150 gradient:red-blue we.tif
cctiff link.icc we.tif wy-link.tif
identify -format '%[colorspace]\n' wy-link.tif
# oczekiwane: CMYK
```

### Przepis 7: ten sam link skryptem z paczki

```bash przepis
S=/usr/share/color/icc/sRGB-v2-magic.icc
P=/usr/share/color/icc/PSO_Uncoated_ISO12647_bas.ICC
sh "$SKILL_DIR/scripts/zbuduj-link-i-sprawdz.sh" "$S" "$P" link.icc p | head -n 1
# oczekiwane: link=OK
```

### Przepis 8: czerwień RGB w XYZ

```bash przepis
S=/usr/share/color/icc/sRGB-v2-magic.icc
echo "255 0 0" | xicclu -ff -ir "$S" | grep -o '0.436035 0.222443 0.013901'
# oczekiwane: 0.436035 0.222443 0.013901
```

### Przepis 9: brakujący kanał dopełniony zerem

```bash przepis
P=/usr/share/color/icc/PSO_Uncoated_ISO12647_bas.ICC
echo "26 43 109" | xicclu -ff -ip "$P" | grep -o '26.000000 43.000000 109.000000 0.000000'
# oczekiwane: 26.000000 43.000000 109.000000 0.000000
```

### Przepis 10: flaga -fk przy RGB do CMYK

```bash przepis
S=/usr/share/color/icc/sRGB-v2-magic.icc
P=/usr/share/color/icc/PSO_Uncoated_ISO12647_bas.ICC
collink -v0 -qm -ip -op -fk "$S" "$P" fk.icc 2>&1 | grep -o "Can't transfer black ink in & out unless the same colorspaces" | head -n 1
# oczekiwane: Can't transfer black ink in & out unless the same colorspaces
```

### Przepis 11: analiza gamutu profilu drukarskiego

```bash przepis
P=/usr/share/color/icc/PSO_Uncoated_ISO12647_bas.ICC
iccgamut -v "$P" > /dev/null 2>&1
echo "kod=$?"
# oczekiwane: kod=0
```

### Przepis 12: mapowanie gamutu jako ciężki proces

```bash przepis-bez-uruchomienia
# powód: trwa około 91 s na małych profilach i może zbliżyć się do limitów czasu na większych; uruchamiaj tylko świadomie
S=/usr/share/color/icc/sRGB-v2-magic.icc
P=/usr/share/color/icc/PSO_Uncoated_ISO12647_bas.ICC
flock /danaco-nexus/danaco-cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3 timeout 900 collink -v0 -qm -ip -G "$S" "$P" link-gamut.icc
```

### Przepis 13: wiele obrazów jednym linkiem

```bash przepis-bez-uruchomienia
# powód: wymaga zestawu plików TIFF zamawiającego; ilustruje wzorzec budowy linku raz i stosowania w pętli
for plik in zdjecia/*.tif; do
  cctiff link.icc "$plik" "$TMPDIR/cmyk-$(basename "$plik")"
done
```

## Scenariusze zleceń

### A. Przygotowanie zdjęć do druku w CMYK

1. Ustal profil maszyny drukarskiej (z drukarni lub z `/usr/share/color/icc/`) i profil źródłowy (sRGB).
2. Zbuduj link w trybie Simple (`scripts/zbuduj-link-i-sprawdz.sh`) i sprawdź błąd średni.
3. Dobierz intencję: percepcyjna dla zdjęć.
4. Zastosuj link do obrazów TIFF przez `cctiff`.
5. Potwierdź przestrzeń CMYK wyniku (`identify`) i przekaż do soft-proofu.

### B. Kolory marki do druku

1. Przelicz kolor marki przez profil drukarski (`xicclu`, `transicc`) i porównaj wynik.
2. Wybierz intencję względną kolorymetryczną dla grafiki z krytycznymi kolorami.
3. Sprawdź, czy kolor mieści się w gamucie (`iccgamut`, kontrola gamutu).
4. Przy rozbieżności ponad tolerancję zgłoś potrzebę korekty koloru lub profilu.

### C. Powtarzalna konwersja serii

1. Zbuduj link raz i zweryfikuj `collink -V`.
2. Zastosuj `cctiff` w pętli, zapisując wyniki w `$TMPDIR` lub katalogu projektu.
3. Zlicz pliki wynikowe i sprawdź przestrzeń kolorów na próbce.

### D. Najwyższa precyzja mapowania

1. Zacznij od trybu Simple i oceń wynik.
2. Jeżeli to za mało, uruchom tryb `-G` jako ciężki proces z limitem czasu.
3. Porównaj oba linki na krytycznych kolorach.
4. Zapisz w raporcie czas budowy i wybór trybu.

### E. Diagnostyka profilu

1. Uruchom `iccgamut -v` na profilu źródłowym i docelowym.
2. Przelicz kilka kolorów kontrolnych `xicclu`.
3. Zapisz wnioski o szerokości gamutu i wybór intencji.

## Najczęstsze pułapki

1. **Tryb `-G` bez ostrożności.** 91 s zamiast 0,05 s; ciężki proces.
2. **`-fk` przy RGB do CMYK.** Błąd o niezgodnych przestrzeniach.
3. **Za mało wartości w `xicclu`.** Cichy zero w brakującym kanale.
4. **Postęp na wyjściu przy `-v0`.** Sprawdzaj plik wynikowy.
5. **Zapis do `/usr`.** Katalog tylko do odczytu.
6. **Intencja bez uzasadnienia.** Percepcyjna i względna dają różne wyniki.
7. **Brak weryfikacji linku.** Użyj `-V` przed serią.
8. **JPEG w `cctiff`.** Program dotyczy TIFF; dla JPEG `jpgicc`.
9. **Zakładanie, że kolor w gamucie wystarczy.** Soft-proof i wydruk próbny rozstrzygają.
10. **Wysoka jakość `-q` bez potrzeby.** Wydłuża budowę linku, nie stosowanie.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Can't transfer black ink in & out unless the same colorspaces` | `-fk` przy RGB do CMYK | usuń flagę lub użyj CMYK do CMYK |
| budowa linku trwa minutę i dłużej | tryb `-G` | tryb Simple albo ciężki proces z limitem |
| `Must use -fb or -fif for grey axis plot` | sama opcja `-g` | sprawdź składnię kontroli gamutu w pomocy |
| wynik `xicclu` inny niż oczekiwany | za mało kanałów | podaj tyle wartości, ile ma przestrzeń profilu |
| brak pliku wynikowego | błąd profilu lub zapis w `/usr` | sprawdź ścieżki, zapisz w `$TMPDIR` |
| kolory zbyt płaskie po konwersji | intencja percepcyjna ściska gamut | rozważ względną kolorymetryczną |
| kolory obcięte | intencja względna obcina spoza gamutu | rozważ percepcyjną |
| wynik nie jest CMYK | użyto profilu RGB jako celu | wskaż profil drukarski |

## Weryfikacja wyniku

1. Plik linku istnieje i ma niezerowy rozmiar.
2. `collink -V` zwraca `Average error` poniżej 1% i sensowny szczyt.
3. Obraz wynikowy ma przestrzeń CMYK (`identify -format '%[colorspace]'`).
4. Kolory krytyczne przeliczone `xicclu` zgodne z oczekiwaniem.
5. Soft-proof z profilem docelowym przejrzany przez człowieka.
6. W raporcie: profile, intencja, tryb, jakość, błąd średni i szczytowy, czasy.

## Łączenie z innymi programami

1. `magick` i `vips` przygotowują i sprawdzają obrazy.
2. `jpgicc`, `tificc`, `transicc`, `psicc` oferują konwersje silnikiem LittleCMS.
3. `identify` potwierdza przestrzeń kolorów wyniku.
4. `pdfcpu` i `gs` składają PDF z osadzonym profilem.
5. `verapdf` kontroluje zgodność PDF przed wysyłką.
6. `darktable` i `gimp` służą do soft-proofu.

## Listy kontrolne

### Przed budową linku

- [ ] Profil źródłowy i docelowy wskazane pełnymi ścieżkami.
- [ ] Intencja wybrana świadomie.
- [ ] Tryb Simple wybrany na start.
- [ ] Miejsce zapisu poza `/usr`.

### Po budowie linku

- [ ] Plik linku niezerowy.
- [ ] Weryfikacja `-V` wykonana.
- [ ] Próbka obrazu przeliczona i sprawdzona.
- [ ] Parametry zapisane w raporcie.

## Wzór raportu

| Pole | Treść |
|---|---|
| Profile | źródłowy i docelowy |
| Intencja | źródłowa i docelowa |
| Tryb i jakość | Simple lub `-G`, poziom `-q` |
| Link | ścieżka i rozmiar |
| Weryfikacja | błąd średni i szczytowy |
| Wynik | liczba przeliczonych plików, przestrzeń kolorów |
| Uwagi | ograniczenia, kolory poza gamutem |

## Rozstrzyganie niejasności w zleceniu

- „Przelicz na CMYK”: ustal profil maszyny drukarskiej; bez niego wyjaśnij, że `magick -colorspace CMYK` nie zarządza barwą.
- „Zrób to jak najlepiej”: tryb Simple na start, `-G` po decyzji zamawiającego i z uwzględnieniem czasu.
- „Kolor się zmienia po konwersji”: sprawdź intencję i położenie koloru względem gamutu.
- „Potrzebuję profilu z pomiarów”: wskaż `colprof` i `chartread` jako osobne zadanie.
- „Mam JPEG”: wskaż `jpgicc`.

## Najczęstsze pytania

**Dlaczego tryb `-G` jest tak wolny?**
Buduje odwrotne tablice przeszukiwania i liczy mapowanie z warunkami oglądania.

**Którą intencję wybrać dla zdjęć?**
Percepcyjną; dla kolorów marki względną kolorymetryczną.

**Czy link działa dla JPEG?**
`cctiff` dotyczy TIFF; dla JPEG użyj `jpgicc`.

**Jak sprawdzić jakość linku?**
`collink -V` podaje błąd średni i szczytowy.

**Czy mogę zapisać wynik obok profili?**
Nie; `/usr` jest tylko do odczytu, zapisuj w katalogu projektu lub `$TMPDIR`.

## Słownik pojęć

- **Profil ICC:** opis barw urządzenia.
- **Device link:** gotowy przelicznik z jednej przestrzeni urządzenia na drugą.
- **Intencja renderowania:** reguła postępowania z kolorami spoza gamutu.
- **Gamut:** zakres kolorów odwzorowywanych przez urządzenie.
- **LUT:** tabela przeliczeń o skończonej rozdzielczości.
- **Soft-proof:** podgląd ekranowy symulujący wydruk.

## Kolejność działań przy zleceniu

1. Ustal profile i cel (druk, proof, diagnostyka).
2. Sprawdź dostępność profili w `/usr/share/color/icc/` lub u zamawiającego.
3. Zbuduj link w trybie Simple i zweryfikuj.
4. Przelicz próbkę obrazu i zaprezentuj do oceny.
5. Po akceptacji zastosuj link do serii.
6. Rozważ `-G` tylko po uzasadnionej decyzji.
7. Zapisz wyniki i opisz je w raporcie.

## Dane i prywatność

- Program działa lokalnie i niczego nie wysyła na zewnątrz.
- Obrazy klientów trzymaj w katalogu projektu lub w `$TMPDIR` i usuń kopie pośrednie po pracy.
- Profile drukarni mogą podlegać licencjom dostawców; nie rozpowszechniaj ich poza zlecenie.

## Granice zastosowania

`collink` zapewnia kolorymetrycznie poprawną konwersję, ale nie gwarantuje zgodności wydruku z oczekiwaniem: ostateczny dowód to wydruk próbny lub certyfikowany proof. Ocena
wyglądu należy do człowieka, a program mierzy tylko błędy numeryczne.

## Dobór intencji renderowania do materiału

| Materiał | Intencja | Uzasadnienie |
|---|---|---|
| zdjęcia z szerokim zakresem barw | percepcyjna (`p`) | cały gamut źródła ściśnięty proporcjonalnie, relacje między kolorami zachowane |
| grafika z kolorami marki | względna kolorymetryczna (`r`) | kolory w gamucie wiernie, spoza gamutu obcięte |
| wykresy i grafika prezentacyjna | nasycenie (`s`) | żywość ważniejsza od dokładności |
| symulacja podłoża (proof) | absolutna kolorymetryczna (`a`) | zachowuje punkt bieli źródła |

Wybór między percepcyjną a względną to decyzja jakościowa, a nie wydajnościowa: oba linki w trybie Simple powstają w podobnym, bardzo krótkim czasie. Dla zleceń z mieszanym
materiałem zbuduj dwa linki i pokaż zamawiającemu porównanie próbek.

## Typowe zlecenia i sposób ich wykonania

| Zlecenie | Sposób | Uwaga |
|---|---|---|
| "przerób zdjęcia na CMYK pod druk na papierze niepowlekanym" | link sRGB do PSO Uncoated, intencja `p`, `cctiff` | zweryfikuj `-V` |
| "czy ten kolor marki da się wydrukować" | `xicclu`, `iccgamut` | gamut nie zastępuje próbnego wydruku |
| "zrób konwersję 300 plików tak samo" | link raz, pętla `cctiff` | zlicz wyniki |
| "porównaj dwa profile drukarni" | dwa linki, te same próbki | zapisz różnice liczbowo |
| "zrób to w najlepszej jakości" | tryb `-G` jako ciężki proces | zaplanuj czas |
| "mam JPEG" | wskaż `jpgicc` | `cctiff` dotyczy TIFF |

## Interpretacja błędów weryfikacji

| Wskaźnik | Znaczenie | Działanie |
|---|---|---|
| `Average error` poniżej 1% | link dobrze odwzorowuje transformację | można stosować na serii |
| `Average error` powyżej 1% | zbyt gruba tabela lub trudna transformacja | podnieś jakość `-q`, rozważ `-G` |
| `peak error` kilka procent | pojedyncze kolory z większym błędem | zweryfikuj krytyczne kolory `xicclu` i wizualnie |

Pomiar dla linku sRGB do PSO Uncoated w trybie Simple: błąd średni 0,29%, szczytowy 5,88%. Szczyt bywa wysoki na granicy gamutu i nie dyskwalifikuje linku, o ile krytyczne
kolory mieszczą się w tolerancji projektu.

## Pytania do zamawiającego

1. Jaki profil maszyny drukarskiej obowiązuje i skąd go wziąć?
2. Jaki jest profil źródłowy obrazów (sRGB, Adobe RGB, inny)?
3. Czy w materiale są kolory marki o krytycznej dokładności?
4. Jaka intencja jest preferowana, a jeśli brak preferencji, czy pokazać porównanie?
5. Ile plików i w jakim formacie (TIFF, JPEG)?
6. Czy wynik ma trafić do PDF z osadzonym profilem?

Odpowiedzi decydują o intencji, trybie i potoku końcowym. Bez profilu maszyny drukarskiej nie obiecuj wiernego odwzorowania barw w druku.

## Wydajność i zasoby

- Tryb Simple na małych profilach trwa około 0,05 s, weryfikacja około 0,01 s, przeliczenie obrazu testowego przez dwa profile około 0,03 s, przez gotowy link około 0,01 s.
- Tryb `-G` trwał 91 s na tym samym zestawie profili i alokuje duży limit pamięci na odwrotne tablice; uruchamiaj go pojedynczo, w tle, z `timeout`.
- Dla dużych obrazów dominuje odczyt i zapis pliku, a nie obliczenia kolorymetryczne.
- Serie przetwarzaj sekwencyjnie i sprzątaj pliki pośrednie, bo dysk systemowy jest prawie pełny.

## Dobre praktyki

1. Zapisuj w raporcie pełne polecenie `collink` z profilami i intencjami, aby link dało się odtworzyć.
2. Nie nadpisuj obrazów źródłowych: wyniki zapisuj do osobnego katalogu.
3. Przed serią przeliczaj próbkę i zatwierdź ją z zamawiającym.
4. Dla krytycznych kolorów skrzyżuj wynik z drugim silnikiem (`transicc`).
5. Dołączaj do wyników informację o profilu i intencji, aby następne zlecenie dało ten sam rezultat.
6. Nie zakładaj, że profil z innej drukarni jest zamiennikiem profilu zlecenia.

## Granice odpowiedzialności wykonawcy

- Wykonawca buduje linki, konwertuje obrazy i mierzy błędy numeryczne.
- Wykonawca nie gwarantuje zgodności wydruku z oczekiwaniem; rozstrzyga ją proof lub wydruk próbny.
- Wykonawca zgłasza kolory spoza gamutu i wskazuje konsekwencje wyboru intencji.
- Wykonawca nie rozpowszechnia profili drukarni poza zlecenie.

## Pliki paczki

- `references/opcje-i-intencje.md`: sięgnij po nią, gdy dobierasz opcje `collink`, intencje renderowania, jakość tabeli, tryb mapowania gamutu albo analizujesz błąd flagi `-fk`.
- `references/narzedzia-pakietu.md`: sięgnij po nią, gdy konwertujesz TIFF przez `cctiff`, przeliczasz kolory `xicclu` i `icclu`, analizujesz gamut `iccgamut` albo budujesz potok do druku.
- `scripts/zbuduj-link-i-sprawdz.sh`: uruchom go z profilem źródłowym i docelowym, żeby zbudować link w trybie Simple i od razu odczytać jego błąd średni.

## Licencja programu

ArgyllCMS jest wydawany na licencji AGPL w wersji 3 (silnik zarządzania barwą), a część narzędzi pomocniczych na GPL, co potwierdza nagłówek pomocy programu. Użycie wewnętrzne, bez
oferowania programu jako usługi sieciowej stronom trzecim, nie napotyka praktycznych ograniczeń. Profile ICC mają własne licencje; sprawdź je przy redystrybucji samych profili.
Device linki i przekonwertowane obrazy nie mają dodatkowej licencji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `collink` · danaco-id-0541 · plik `SKILL.md`
