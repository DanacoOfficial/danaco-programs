---
name: copy-limity
description: "Sprawdza teksty reklam, postów, e-maili, SMS-ów, powiadomień, ofert i sklepów z aplikacjami z limitami znaków 47 kanałów (Google Ads RSA i Performance Max, Meta, LinkedIn, X z liczeniem ważonym, Threads, Bluesky, TikTok, YouTube, Pinterest, e-mail, SMS, push, Allegro, OLX, Amazon, Profil Firmy w Google, og:title, App Store, Google Play): liczy grafemy, segmenty SMS GSM-7 i UCS-2, pokazuje część widoczną przed „więcej” i formalne zakazy platform. Używaj zawsze, gdy pada: czy zmieści się w Google Ads, limit znaków posta, ile segmentów ma SMS z polskimi znakami, temat i preheader, tytuł oferty Allegro, sprawdź całą kampanię z pliku."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0381
  program: copy-limity
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0 (warsztat-copy 2026-10-01)"
---

# copy-limity — limity znaków kanałów

Program mierzy każdy tekst tak, jak liczy platforma: **grafemy** (emoji z modyfikatorem skóry
albo flaga = 1 znak), **X** ważone (link = 23, emoji i CJK = 2), **SMS** w segmentach GSM-7
(160, w wiadomości wieloczęściowej 153) albo UCS-2 (70/67). Dla kanałów z częścią widoczną
(Meta, Instagram, LinkedIn, YouTube) wypisuje, co odbiorca zobaczy przed „więcej”. Limity leżą
w `/danaco-nexus/danaco-programs/tresci/warsztat-copy/dane/reguly/limity.json` (stan: październik 2026).

## Kiedy copy-limity, a kiedy inny program

- **copy-limity** — gotowe teksty kontra limit konkretnego kanału, cała kampania z jednego pliku.
- **copy-serp** — title i meta description w pikselach z podglądem wyniku Google; tu `seo-title`
  i `seo-meta` to tylko orientacyjne liczby znaków.
- **copy-szablon --limity** — krótka ściąga limitów przed pisaniem (mniej kanałów, bez pomiaru).
- **copy-naglowki** — jakość wariantów nagłówka; **copy-claimy** — prawo (raty, „gratis”, zgody SMS).

## Zasady pracy

1. **Nazwę kanału bierz z `copy-limity --lista`** (47 pozycji). Nieznany kanał w `-k` kończy się
   kodem 1, ale w `--pakiet` daje tylko wiersz „nieznany kanał” i **nie** zmienia kodu wyjścia —
   po pakiecie przejrzyj wynik, nie tylko kod.
2. **Kod 1 = przekroczony twardy limit** (`max`) albo SMS dłuższy niż jeden segment. Uwagi
   o części widocznej, hasztagach, emoji czy wykrzyknikach w Google Ads kodu nie zmieniają.
3. **SMS: jeden znak spoza GSM-7 przełącza cały SMS na UCS-2** i limit spada ze 160 do 70.
   Takim znakiem jest każda polska litera, cudzysłów „”, półpauza –, twarda spacja i emoji.
   `--bez-ogonkow` zamienia je na ASCII; dlatego nie przepuszczaj SMS-a przez `typografia-pl`.
4. **`--plik` bez `--caly` traktuje każdy niepusty wiersz jako osobny tekst** (15 nagłówków RSA
   w 15 wierszach). Post albo opis wielowierszowy sprawdzaj z `--caly`.
5. Bez `--tekst` i bez `--plik` program czyta standardowe wejście — w terminalu bez potoku czeka.

## Przepisy

Kontrola kampanii z jednego pliku JSON (klucz = kanał, wartość = lista tekstów):

```bash przepis
cat > kampania.json <<'EOF'
{"google-ads-naglowek": ["Ekspres do kawy Aroma 3000", "Dostawa jutro, 2 lata gwarancji"],
 "allegro-tytul": ["Ekspres ciśnieniowy do kawy Aroma 3000 młynek spieniacz 15 bar 1450 W srebrny"],
 "instagram-opis": ["Poranek bez kolejki po kawę \u2615 Aroma 3000 mieli ziarna tuż przed parzeniem i spienia mleko jednym przyciskiem. Sprawdź link w bio! #kawa #espresso"]}
EOF
if copy-limity --pakiet kampania.json; then echo "kod 0"; else echo "kod $?"; fi
# oczekiwane: PRZEKROCZONY 31/30 (-1)
# oczekiwane: PRZEKROCZONY 77/75 (-2)
# oczekiwane: powyżej zalecanych 125
# oczekiwane: kod 1
```

SMS z polskimi znakami kosztuje dwa segmenty; ten sam tekst bez ogonków mieści się w jednym:

```bash przepis
T="Kawa i Spółka: -15% na Aroma 3000 do niedzieli. Kod KAWA15. Zamów: kawa.pl/a3 Rezygnacja: STOP na 8080"
copy-limity -k sms --tekst "$T" || true
copy-limity -k sms --tekst "$T" --bez-ogonkow
# oczekiwane: PRZEKROCZONY 102 zn. UCS-2, 2 segm.
# oczekiwane: UCS-2 przez znaki: ó ł
# oczekiwane: ok           102 zn. GSM-7, 1 segm.
```

Post na X: link liczony jako 23, każde emoji jako 2 (emoji wstawia `printf`, bo w paczce ich nie ma):

```bash przepis
EMOJI=$(printf '\342\230\225\360\237\224\245')
copy-limity -k x-post --tekst "Nowa Aroma 3000 już jest $EMOJI Espresso w 30 s. Sprawdź: https://kawa.pl/aroma-3000-nowosc-2026"
# oczekiwane: 79/280 (ważone X)
```

Nagłówki RSA z pliku (wiersz = nagłówek, puste wiersze pomijane) i zakazy formalne Google Ads:

```bash przepis
printf 'Ekspres do kawy\n\nEspresso w 30 sekund i bez kolejki\nKup teraz!\n' > rsa.txt
copy-limity -k google-ads-naglowek --plik rsa.txt || echo "kod $?"
# oczekiwane: PRZEKROCZONY 34/30 (-4)
# oczekiwane: nie dopuszcza wykrzyknika w nagłówku
# oczekiwane: kod 1
```

Wynik maszynowy SMS-a: kodowanie, segmenty i znaki, które wymusiły UCS-2:

```bash przepis
copy-limity -k sms --tekst "Zniżka 20% na kawę – kod KAWA20" --json > sms.json
python3 -c "import json; s = json.load(open('sms.json'))[0]['sms']; print(s['kodowanie'], s['segmenty'], ' '.join(s['znaki_spoza_gsm']))"
# oczekiwane: UCS-2 1 ę ż –
```

## Opcje

| Opcja | Działanie |
|---|---|
| `--lista` | 47 kanałów z limitem `max` i zalecanym; z `--json` cały słownik limitów |
| `-k KANAŁ --tekst "…"` | jeden tekst |
| `-k KANAŁ --plik PLIK` | każdy niepusty wiersz to osobny tekst; `--plik -` czyta stdin |
| `-k KANAŁ --plik PLIK --caly` | cały plik to jeden tekst (post, opis) |
| `--pakiet PLIK.json` | `{"kanał": ["tekst", …]}` — cała kampania naraz |
| `--bez-ogonkow` | ą→a, „”→", –→- itd. (SMS w GSM-7) |
| `--json` | lista wyników: `grafemow`, `dlugosc`, `max`, `zapas`, `przekroczony`, `uwagi`, dla SMS `sms` |

## Najważniejsze limity (z `--lista`)

| Kanał | Max | Zalecane / widoczne |
|---|---|---|
| `google-ads-naglowek` / `google-ads-opis` / `google-ads-sciezka` | 30 / 90 / 15 | — |
| `meta-ads-tekst` / `meta-ads-naglowek` | 2200 / 255 | 125 / 40 |
| `instagram-opis` | 2200 | 125; maks. 5 hasztagów |
| `linkedin-post` | 3000 | 210 (telefon ok. 140) |
| `x-post` | 280 ważone | — |
| `youtube-tytul` | 100 | 70 |
| `email-temat` / `email-preheader` | 150 / 150 | 45 / 90 |
| `sms` | 160 GSM-7 / 70 UCS-2 | 153 / 67 na segment |
| `push-tytul` / `push-tresc` | 50 / 150 | 40 / 100 |
| `allegro-tytul` / `olx-tytul` | 75 / 70 | — |
| `google-wizytowka-opis` | 750 | 250 |
| `app-store-podtytul` / `google-play-krotki` | 30 / 80 | — |

## Pułapki

- Różnica 1–2 znaków względem panelu platformy wynika z innego liczenia (bajty, ważenie linków);
  przy sporze rozstrzyga panel, a przy X — wynik `x-post`.
- Wykrywanie zakazów formalnych jest heurystyczne: „SUPER OKAZJA!” z emoji na końcu dostaje uwagi o wersalikach
  i emoji, ale wykrzyknik przed emoji nie jest zgłaszany. Przeczytaj nagłówki sam.
- Limity platform się zmieniają; aktualizacja `limity.json` to zmiana w katalogu programów (sudo),
  więc nową wartość zgłoś administratorowi zamiast poprawiać plik w trakcie pracy.
- Raport tekstowy ucina długi tekst w kolumnie; pełny tekst jest w `--json`.

## Weryfikacja wyniku

Każdy tekst kampanii ma `ok`, najważniejsza treść mieści się w części widocznej, SMS ma jeden
segment (albo świadomie dwa), a nagłówki Google Ads nie mają uwag o wykrzyknikach, emoji
i wersalikach. Zasady pisania pod każdy kanał: `references/pisanie-pod-kanal.md`.

## Pliki paczki

- `references/pisanie-pod-kanal.md` — czytaj, gdy piszesz lub poprawiasz tekst pod konkretny kanał
  (role nagłówków RSA, hak Meta, LinkedIn, e-mail, SMS i push, marketplace, sklepy z aplikacjami)
  albo układasz jeden brief na kilka kanałów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-limity` · danaco-id-0381 · plik `SKILL.md`
