---
name: qr-marka
description: "Tworzy kod QR w stylu marki: kształt punktów i narożników, kolory, gradient dwukolorowy, logo w środku, wynik jako SVG do druku albo PNG. OBOWIĄZKOWO użyj go, gdy kod QR ma trafić na ulotkę, wizytówkę lub opakowanie, gdy ma mieć kolory marki i logo, albo gdy potrzebujesz wektorowego QR do drukarni. Po każdym stylizowanym kodzie sprawdź odczyt poleceniem zbarimg. Zwykły czarno-biały QR bez stylizacji robi szybciej i prościej qrencode."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program qr-marka: licencja biblioteki stylizacji QR nie jest podana w rejestrze, sprawdź plik LICENSE instalacji przed użyciem w materiale dla klienta o rygorystycznych wymaganiach licencyjnych"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0602
  program: qr-marka
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.9.2"
---

# qr-marka

Polecenie `qr-marka` zamienia adres lub dowolny krótki tekst w kod QR w stylu marki. Kod może mieć jednolity kolor albo gradient dwukolorowy, różne kształty punktów (modułów) i narożników, własny kolor narożników, tło w kolorze lub przezroczyste oraz logo umieszczone w środku. Wynik zapisywany jest jako SVG (wektor do druku) albo PNG (obraz do ekranu); format wynika z rozszerzenia podanego po `-o`. Polecenie `qr-marka` to czyste narzędzie bez zależności od przeglądarki: jedno wywołanie trwa od ułamka sekundy do około sekundy.

Stylizacja ma cenę: im bardziej kod odbiega od klasycznego czarnego na białym, tym łatwiej zrobić kod, którego telefon nie odczyta. Dlatego po każdym kodzie ze stylizacją odczyt sprawdzasz poleceniem `zbarimg`; sukces polecenia `qr-marka` nie jest dowodem skanowalności.

## Kiedy użyć qr-marka, a kiedy innego programu

Użyj polecenia `qr-marka`, gdy:

- kod QR trafia na ulotkę, wizytówkę, plakat lub opakowanie w kolorach marki;
- kod ma zawierać logo w środku;
- potrzebny jest wektorowy QR (SVG) do drukarni, bez pikselizacji przy dużym powiększeniu;
- kod ma gradient albo zaokrąglone punkty i narożniki zgodne z identyfikacją wizualną.

Nie używaj go, gdy:

- wystarczy zwykły czarno-biały kod bez stylizacji: szybszy i prostszy jest `qrencode`;
- potrzebujesz kodu kreskowego lub innego rodzaju kodu 2D: służy do tego `zint`;
- chcesz wygenerować kod z poziomu skryptu Pythona: rozważ `segno`;
- musisz tylko odczytać istniejący kod: robi to `zbarimg`.

## Instalacja i ścieżki na serwerze

Polecenie leży w `/danaco-nexus/danaco-programs/bin/qr-marka` i jest w `PATH` na serwerze danaco-nexus; wersja w rejestrze to 1.9.2. Programy Danaco działają wyłącznie na danaco-nexus; z innych serwerów używaj serwera MCP `danaco-programy` i narzędzia `uruchom`. Przed pierwszym użyciem w sesji przeczytaj opis narzędziem `opis` tego serwera; bez tego hook blokuje uruchomienie. Polecenie `qr-marka` nie wymaga kluczy, kont ani dostępu do sieci.

Do sprawdzania odczytu używaj polecenia `zbarimg` (także program serwera). Przy każdym uruchomieniu `zbarimg` może pojawić się komunikat D-Bus „Name Error” na wyjściu diagnostycznym; można go pominąć, a o wyniku świadczy odczytana treść.

## Składnia

```
qr-marka "https://adres" [-o qr.svg|qr.png] [--rozmiar 1024] [--kolor '#1d1b4b']
  [--kolor2 '#8b7cf6'] [--tlo '#ffffff'|transparent]
  [--punkty square|dots|rounded|classy|classy-rounded|extra-rounded]
  [--narozniki square|dot|extra-rounded] [--srodki square|dot] [--kolor-naroznikow '#...']
  [--logo znak.svg|znak.png] [--logo-rozmiar 0.3] [--margines 24] [--korekcja L|M|Q|H]
```

Znaczenie każdej opcji, kształtów i ich wpływu na czytelność jest w `references/opcje-i-style.md`. Zasady kontrastu, korekcji błędów, logo, marginesu i druku są w `references/czytelnosc-i-druk.md`.

Najważniejsze zasady:

- format wyniku wynika z rozszerzenia po `-o` (`.svg` albo `.png`); domyślny rozmiar PNG to 1024 px, a mimo to podawaj `--rozmiar` jawnie, gdy wymiar ma znaczenie;
- przy dodawaniu logo ustaw `--korekcja H` i sprawdź odczyt;
- moduły kodu zawsze wyraźnie ciemniejsze od tła: jasny kolor na jasnym tle obniża kontrast i czytelność;
- do druku wybieraj SVG, do ekranu PNG.

## Przepisy sprawdzalne

Przepisy zapisują wyniki w bieżącym katalogu i nie potrzebują plików wejściowych poza logo z `assets/`. Skrypty uruchamiaj przez `bash`.

Przepis 1: kod w jednolitym kolorze marki, PNG 512 px, kontrola wymiarów i odczytu.

```bash przepis
qr-marka "https://danaco.pl" -o qr1.png --kolor "#1a2b6d" --rozmiar 512
magick identify -format '%wx%h\n' qr1.png
bash "$SKILL_DIR/scripts/sprawdz-odczyt.sh" qr1.png "https://danaco.pl"
# oczekiwane: 512x512
# oczekiwane: odczyt-zgodny
```

Przepis 2: gradient dwukolorowy, zaokrąglone punkty i narożniki.

```bash przepis
qr-marka "https://danaco.pl" -o qr2.png --kolor "#1a2b6d" --kolor2 "#e0662a" --punkty rounded --narozniki extra-rounded
test -s qr2.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

Przepis 3: wersja wektorowa SVG do druku z najwyższą korekcją błędów.

```bash przepis
qr-marka "https://danaco.pl" -o qr3.svg --kolor "#1a2b6d" --korekcja H
grep -q '<svg' qr3.svg && echo svg-poprawny
# oczekiwane: svg-poprawny
```

Przepis 4: kod z logo w środku. Przy logo obowiązuje `--korekcja H`, a odczyt trzeba sprawdzić.

```bash przepis
qr-marka "https://example.pl" -o qr4.png --kolor "#1d1b4b" --logo "$SKILL_DIR/assets/znak-przyklad.svg" --korekcja H
bash "$SKILL_DIR/scripts/sprawdz-odczyt.sh" qr4.png "https://example.pl"
# oczekiwane: odczyt-zgodny
```

Przepis 5: rozmiar domyślny PNG.

```bash przepis
qr-marka "https://danaco.pl" -o qr5.png --kolor "#1a2b6d"
magick identify -format '%wx%h\n' qr5.png
# oczekiwane: 1024x1024
```

Przepis 6: błąd kontrastu. Jasny kod na ciemnym tle nie daje się odczytać, więc skrypt sprawdzający zgłasza niezgodność; blok kończy się kodem 0 dzięki osłonie.

```bash przepis
qr-marka "https://danaco.pl" -o negatyw.png --kolor "#E8E6F0" --tlo "#0B0D14" --rozmiar 512
bash "$SKILL_DIR/scripts/sprawdz-odczyt.sh" negatyw.png "https://danaco.pl" || true
# oczekiwane: odczyt-niezgodny
```

Przepis 7: partia kodów dla listy adresów klienta. Wymaga pliku klienta, więc nie jest uruchamiany przy teście paczki.

```bash przepis-bez-uruchomienia
# powód: wymaga pliku adresy.txt z adresami klienta, po jednym w wierszu
numer=0
while read -r adres; do
  numer=$((numer + 1))
  qr-marka "$adres" -o "kod-$numer.svg" --kolor "#1a2b6d" --korekcja H
done < adresy.txt
```

## Najczęstsze pułapki

- Brak sprawdzenia odczytu po stylizacji. Agresywne ustawienia (`--punkty dots` przy niskiej korekcji, zbyt duże `--logo-rozmiar`) dają kod poprawny strukturalnie, ale niemożliwy do zeskanowania telefonem. Zawsze uruchom `zbarimg -q --raw qr.png`.
- Jasny kod na ciemnym tle. Kod w kolorze `#E8E6F0` na tle `#0B0D14` nie odczytuje się (`zbarimg` kończy się kodem 4, sprawdzone 1 października 2026). Na ciemnych materiałach użyj ciemnego kodu na jasnej plakietce.
- Logo bez korekcji H. Logo zasłania część modułów; korekcja `H` pozwala odczytać kod nawet przy zasłonięciu około 30 procent powierzchni.
- Niejawny rozmiar. Domyślny rozmiar PNG to 1024 px, ale podawaj `--rozmiar` jawnie w skryptach produkcyjnych, żeby układ strony lub druku nie zależał od wartości domyślnej.
- PNG do druku. Obraz rastrowy pikselizuje się przy powiększeniu; do drukarni zawsze SVG.
- Zbyt bliskie odcienie koloru i tła. Nawet przy korekcji H niski kontrast utrudnia odczyt w słabym świetle aparatu telefonu, choć w kontrolowanych warunkach `zbarimg` odczyta kod.
- Komunikat D-Bus „Name Error” z `zbarimg` jest nieszkodliwy; jeśli odczyt się udał, nie szukaj w nim przyczyny problemów.

## Weryfikacja wyniku

Po każdym kodzie zrób trzy kontrole. Po pierwsze, istnienie i wymiary: `test -s qr.png` i `magick identify -format '%wx%h\n' qr.png`. Po drugie, odczyt: `bash "$SKILL_DIR/scripts/sprawdz-odczyt.sh" qr.png "adres"` wypisuje `odczyt-zgodny`, gdy `zbarimg` odczytał dokładnie zamierzony tekst. Po trzecie, dla SVG: `grep -q '<svg' qr.svg`; odczytu SVG nie sprawdzisz bezpośrednio, więc wyrenderuj ten sam kod do PNG z identycznymi opcjami i sprawdź PNG. Przed drukiem sprawdź jeszcze kod na prawdziwym telefonie, w warunkach zbliżonych do docelowych (rozmiar wydruku, światło, odległość); odczyt programowy w kontrolowanych warunkach nie gwarantuje odczytu w słabym oświetleniu.

## Pliki paczki

- `references/opcje-i-style.md` — sięgnij po niego, gdy dobierasz wartość konkretnej opcji (kolory, gradient, kształty punktów i narożników, logo, margines, rozmiar) albo szukasz pomiarów czasu i wagi plików.
- `references/czytelnosc-i-druk.md` — sięgnij po niego, gdy kod ma trafić do druku albo na ciemny materiał, gdy dodajesz logo, gdy kod się nie odczytuje i trzeba ustalić dlaczego, oraz gdy planujesz łańcuch z innymi programami.
- `scripts/sprawdz-odczyt.sh` — sprawdza, czy `zbarimg` odczytuje z pliku dokładnie oczekiwaną treść; wypisuje `odczyt-zgodny` albo `odczyt-niezgodny`.
- `assets/znak-przyklad.svg` — przykładowe logo do przepisu z logo i do prób stylizacji.

## Licencja programu

Polecenie `qr-marka` korzysta z biblioteki stylizacji kodów QR. Rejestr nie podaje jej licencji; sprawdź plik `LICENSE` konkretnej instalacji, zanim użyjesz kodu w materiale dla klienta o rygorystycznych wymaganiach licencyjnych. Polecenie nie zawiera modeli AI i nie wymaga kluczy API. Treść tego skilla jest własnością Danaco Holding Group Sp. z o.o.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qr-marka` · danaco-id-0602 · plik `SKILL.md`
