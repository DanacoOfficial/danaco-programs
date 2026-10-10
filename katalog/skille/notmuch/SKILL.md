---
name: notmuch
description: "notmuch 0.40: indeksuje katalog Maildir (baza Xapian) i przeszukuje pocztę pełnotekstowo w milisekundach — zapytania po nadawcy, temacie, dacie, treści i tagach, wątki z In-Reply-To, wynik JSON do jq, tagowanie wiadomości zapytaniem, lista nadawców z liczbą wiadomości, ścieżki plików i części MIME. Używaj zawsze, gdy trzeba przeszukać archiwum poczty klienta (kopia z mbsync, Maildir z readpst), znaleźć wątki od klienta z okresu, wyciągnąć adresy korespondentów, policzyć wiadomości albo posegregować pocztę tagami. Pobieranie z IMAP to mbsync, pojedyncze operacje na skrzynce himalaya, wysyłka msmtp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0313
  program: notmuch
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "0.40"
---

# notmuch

notmuch nie pobiera ani nie przenosi poczty: indeksuje pliki w Maildirze i trzyma tagi w swojej
bazie. Dzięki temu możesz bezpiecznie przeszukiwać kopię skrzynki klienta — pliki zostają
nietknięte, chyba że włączysz synchronizację flag Maildir, która zmienia nazwy plików przy
tagach `unread`, `flagged`, `replied`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `notmuch` → nakładka `bin/notmuch` |
| wersja | `notmuch 0.40` |
| konfiguracja | `NOTMUCH_CONFIG=plik` z `[database] path=Maildir`; bez niej `Error: cannot load config file.` |
| baza | `.notmuch/` wewnątrz katalogu z `path` |
| alias | `notmuch-emacs-mua` (klient w Emacsie — nie dla sesji agenta) |

Kiedy co innego: pobranie poczty z IMAP — `mbsync`; plik PST z Outlooka — `readpst` (do Maildir),
potem ten skill; odczyt i wysyłka w jednym kliencie — `himalaya`; wysyłka — `msmtp`; pojedynczy plik
`.eml` — `grep` albo Python `email`.

## Przepisy

Wszystkie przepisy zaczynają od `scripts/przyklad-maildir.sh`: trzy wiadomości (wątek „Faktura za
wrzesień” z odpowiedzią i osobne zapytanie z tematem zakodowanym MIME) oraz plik `nm-config`.

### Indeks i liczby: wiadomości kontra wątki

```bash przepis
# opcja-spoza-pomocy: --output — strona podręcznika notmuch-search, notmuch-show, notmuch-address (pomoc programu nie wypisuje opcji)
bash "$SKILL_DIR/scripts/przyklad-maildir.sh" > /dev/null
export NOTMUCH_CONFIG="$PWD/nm-config"
notmuch new
echo "wiadomosci: $(notmuch count '*'), watki: $(notmuch count --output=threads '*')"
echo "nieprzeczytane wiadomosci: $(notmuch count --output=messages tag:unread)"
# oczekiwane: Added 3 new messages to the database.
# oczekiwane: wiadomosci: 3, watki: 2
# oczekiwane: nieprzeczytane wiadomosci: 2
```

Plik z flagą `S` w nazwie (`:2,S`, przeczytana) nie dostaje tagu `unread` dzięki
`synchronize_flags=true`. Po `notmuch new` porównaj `count '*'` z liczbą plików w `cur/` i `new/` —
różnica to pliki pominięte jako niepoprawne.

### Wyszukiwanie: nadawca, temat, data, polska odmiana

```bash przepis
# opcja-spoza-pomocy: --output — strona podręcznika notmuch-search, notmuch-show, notmuch-address (pomoc programu nie wypisuje opcji)
# opcja-spoza-pomocy: --format — strona podręcznika notmuch-search, notmuch-show, notmuch-address (pomoc programu nie wypisuje opcji)
bash "$SKILL_DIR/scripts/przyklad-maildir.sh" > /dev/null
export NOTMUCH_CONFIG="$PWD/nm-config"
notmuch new > /dev/null
notmuch search --output=summary from:anna.nowak@klient.pl | sed 's/^thread:[0-9a-f]* *//'
echo "oferta: $(notmuch count 'subject:oferta'), ofert*: $(notmuch count 'subject:ofert*')"
notmuch search --format=json date:2026-10-02..2026-10-06 | jq -r '.[].subject' | sort
# oczekiwane: [1/2] Anna Nowak| Jan Kowalski; Faktura za wrzesień
# oczekiwane: oferta: 0, ofert*: 1
# oczekiwane: Faktura za wrzesień
# oczekiwane: Zapytanie o ofertę strony
```

`[1/2]` znaczy: w wątku dopasowała się jedna z dwóch wiadomości. Wyszukiwarka nie zna polskiej
odmiany — „oferta” nie znajdzie „ofertę”; używaj rdzenia z gwiazdką (`ofert*`, `faktur*`). Tematy
zakodowane MIME są indeksowane po zdekodowaniu. Zakres dat: `date:2026-10-01..2026-10-31`,
`date:7d..`, `date:yesterday..`.

### JSON, adresy korespondentów i pliki

```bash przepis
# opcja-spoza-pomocy: --output — strona podręcznika notmuch-search, notmuch-show, notmuch-address (pomoc programu nie wypisuje opcji)
# opcja-spoza-pomocy: --format — strona podręcznika notmuch-search, notmuch-show, notmuch-address (pomoc programu nie wypisuje opcji)
# opcja-spoza-pomocy: --part — strona podręcznika notmuch-search, notmuch-show, notmuch-address (pomoc programu nie wypisuje opcji)
bash "$SKILL_DIR/scripts/przyklad-maildir.sh" > /dev/null
export NOTMUCH_CONFIG="$PWD/nm-config"
notmuch new > /dev/null
notmuch show --format=json id:odp-1@klient.pl | jq -r '.. | objects | select(.id? == "odp-1@klient.pl") | .headers.From'
notmuch address --output=sender --output=count '*' | sort -k2 | head -1
basename "$(notmuch search --output=files id:oferta-7@sklep-laka.pl)"
notmuch show --part=1 id:oferta-7@sklep-laka.pl
# oczekiwane: Anna Nowak <anna.nowak@klient.pl>
# oczekiwane: 1	Anna Nowak <anna.nowak@klient.pl>
# oczekiwane: 1003.proba
# oczekiwane: Prosimy o wycenę sklepu internetowego z płatnościami.
```

`show --format=json` zwraca zagnieżdżone tablice wątku (wiadomość, odpowiedzi) — wybieraj
wiadomość po `id` przez `jq '.. | objects | select(.id? == …)'`, nie po stałym indeksie.
`--part=N` wypisuje jedną część MIME (treść, załącznik) do dalszego przetwarzania.

### Tagi należą do wiadomości, nie do wątku

```bash przepis
# opcja-spoza-pomocy: --output — strona podręcznika notmuch-search, notmuch-show, notmuch-address (pomoc programu nie wypisuje opcji)
bash "$SKILL_DIR/scripts/przyklad-maildir.sh" > /dev/null
export NOTMUCH_CONFIG="$PWD/nm-config"
notmuch new > /dev/null
notmuch tag +faktury -- 'subject:faktur*'
notmuch tag -unread -- from:anna.nowak@klient.pl
echo "faktury: $(notmuch count tag:faktury), watki nieprzeczytane: $(notmuch count --output=threads tag:unread)"
notmuch search --output=tags '*' | tr '\n' ' '; echo
# oczekiwane: faktury: 2, watki nieprzeczytane: 1
# oczekiwane: faktury inbox unread
```

`tag` działa na każdą dopasowaną wiadomość; `search` pokazuje wątek, jeśli choć jedna jego
wiadomość pasuje. Dokładne liczby zawsze z `count --output=messages` albo `--output=threads`.
Zmiana tagów `unread`, `flagged`, `replied` przy `synchronize_flags=true` zmienia nazwy plików w
Maildirze — na kopii klienta, której nie wolno zmieniać, ustaw `synchronize_flags=false`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Error: cannot load config file.` | brak `NOTMUCH_CONFIG` | plik z `[database] path=` i `export NOTMUCH_CONFIG=…` |
| brak trafień dla odmienionego słowa | brak polskiej odmiany | rdzeń z `*` |
| liczba różna od oczekiwanej | `count` liczy wiadomości, `search` wątki | `--output=messages` / `--output=threads` |
| `count '*'` mniejsze niż liczba plików | pliki niezgodne z RFC 822 | sprawdź pominięte w wyniku `notmuch new` |
| zmienione nazwy plików w Maildirze | `synchronize_flags=true` i zmiana tagów | `false` na kopii tylko do odczytu |
| nowe wiadomości niewidoczne | brak `notmuch new` po pobraniu | `mbsync … && notmuch new` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/przyklad-maildir.sh` | próbny Maildir z wątkiem i tematem MIME oraz wzór pliku `nm-config` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `notmuch` · danaco-id-0313 · plik `SKILL.md`
