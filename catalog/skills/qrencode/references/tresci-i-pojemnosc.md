---
skill: qrencode
danaco-id: danaco-id-0603
program: qrencode
plik: references/tresci-i-pojemnosc.md
temat: "Treść kodu QR: znaki specjalne i opcja -r, Wi-Fi, vCard, prefiksy akcji telefonu, pojemność i rozmiar, symbole strukturalne"
---

# Treść kodu QR, formaty specjalne i pojemność

## Kiedy czytać ten plik

Czytaj go, gdy w kodzie ma być adres ze znakami specjalnymi, dane Wi-Fi, wizytówka vCard albo link otwierający akcję w telefonie, gdy kod jest zbyt gęsty lub treść
przekracza pojemność, albo gdy generujesz kody wsadowo. Opcje i druk opisuje `references/opcje-i-druk.md`.

## Znaki specjalne i opcja -r

Najczęstsze źródło błędnych kodów to adres z `&`, `#`, `?` lub `;` źle zacytowany w powłoce. Opcja `-r` czyta treść z pliku, więc omija cytowanie:

```bash
printf 'https://danaco-group.pl/?a=1&b=2#x' > tresc.txt
qrencode -r tresc.txt -o zpliku.png
zbarimg --raw -q zpliku.png
```

Pomiar: odczyt zwrócił dokładnie zakodowany adres. Alternatywa to treść ze standardowego wejścia: `echo -n "https://danaco-group.pl/z/$ID" | qrencode -o kod.png` (bez myślnika na końcu — `-` zostałby zakodowany jako treść); `echo -n` nie
dopisuje znaku nowej linii. Wieloliniowe treści (vCard) podawaj zawsze przez `-r`.

## Wi-Fi

```bash
qrencode -o wifi.png "WIFI:T:WPA;S:Nazwa-Sieci;P:HasloSieci;;"
```

Telefon rozpoznaje ten format (`T:` typ WPA, WEP lub nopass, `S:` SSID, `P:` hasło, końcowe `;;`) i proponuje połączenie. Znaki specjalne w SSID i haśle (`;`, `,`, `:`, `\`) poprzedź
znakiem `\`. Hasło sieci to sekret: nie zapisuj go w repozytorium ani w raporcie, a plik kodu traktuj jak hasło.

## Wizytówka vCard

```bash
qrencode -r vcard.txt -o wizytowka.png
```

Plik `vcard.txt` zawiera pełny blok `BEGIN:VCARD` ... `END:VCARD`. Telefon proponuje zapis kontaktu. Dane osobowe w wizytówce ujawniasz każdemu, kto zeskanuje kod, więc
umieszczaj tylko te dane, które mają być publiczne.

## Prefiksy akcji telefonu

Telefon reaguje na standardowe prefiksy treści inaczej niż na goły tekst. Prefiks jest częścią zakodowanej treści, a nie flagą programu:

| Treść | Efekt po zeskanowaniu |
|---|---|
| `https://danaco-group.pl/x` | otwiera stronę |
| `tel:+48123456789` | proponuje wybranie numeru |
| `mailto:kontakt@danaco-group.pl?subject=Oferta` | tworzy nową wiadomość |
| `SMSTO:+48123456789:Treść` | tworzy SMS o gotowej treści |
| `geo:50.06,19.94` | otwiera lokalizację w mapach |
| `WIFI:T:WPA;S:SSID;P:hasło;;` | proponuje połączenie z siecią |
| `BEGIN:VCARD...END:VCARD` | proponuje zapis kontaktu |

Zawsze zweryfikuj wynik odczytem (`zbarimg --raw`), czy prefiks nie został obcięty.

## Pojemność i rozmiar kodu

Kod QR rośnie skokowo z ilością danych. Pomiar przy poziomie `L` i `-s 3`: treść 3 znaki dała 87x87, 100 znaków dało 135x135, a 300 znaków 207x207 pikseli. Im dłuższa treść, tym
gęstsza siatka modułów i tym trudniejszy odczyt z odległości lub pod kątem. Twardy limit pojemności to około 3 KB przy najniższej korekcji, dlatego:

- dla długich adresów koduj skrócony link, a nie pełny adres z parametrami śledzenia,
- dla większych danych koduj link do zasobu, a nie same dane,
- zwiększ `-s`, gdy kod jest gęsty, i sprawdź czytelność w docelowym rozmiarze.

## Symbole strukturalne

```bash
qrencode -S -v 1 -o czesc "bardzo długie dane rozbite na kilka połączonych kodów"
```

Opcja `-S` (wymaga `-v`) rozbija dane, które nie mieszczą się w jednym symbolu, na serię połączonych kodów o nazwach `czesc-01.png`, `czesc-02.png` i dalej. Rzadko potrzebna:
zwykle lepiej zakodować link do zasobu niż same dane w wielu kodach.

## Generowanie wsadowe

Przy generowaniu unikalnego kodu na produkt lub zaproszenie użyj skryptu `scripts/generuj-i-sprawdz.sh LISTA.txt KATALOG`, który tworzy kod dla każdego wiersza listy i od razu
sprawdza go odczytem `zbarimg`. Pojedyncze wywołanie `qrencode` trwa około 1–2 ms, więc tysiące kodów to sekundy; kosztem jest dopiero optymalizacja SVG przez `svgo` (kilkadziesiąt ms
na plik) i weryfikacja odczytem (dziesiątki ms). Przy dziesiątkach tysięcy kodów weryfikuj próbkę, a nie każdy kod. Gotowy komplet przenieś do projektu, a próby trzymaj w `$TMPDIR`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qrencode` · danaco-id-0603 · plik `references/tresci-i-pojemnosc.md`
