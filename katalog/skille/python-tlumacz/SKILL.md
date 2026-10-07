---
name: python-tlumacz
description: "Tłumaczenie maszynowe offline polski↔angielski Argos Translate (CTranslate2): CLI `argos-translate`, pakiety `argospm`, API w środowisku `python-tlumacz` – oraz wybór silnika na podstawie pomiaru chrF wobec translateLocally i MADLAD-400 (skill tlumaczenie-maszynowe), kontrola liczb, kwot i terminów, zestaw testowy i skrypt chrF w references/. Sięgaj po ten skill przy „przetłumacz na angielski/polski”, „masowe tłumaczenie opisów produktów”, „który silnik tłumaczenia wybrać”, „sprawdź jakość tłumaczenia maszynowego”, „tłumaczenie w skrypcie Pythona”. Tekst prawny lub publikowany zawsze wymaga przeglądu człowieka."
license: Argos Translate i pakiety modeli – MIT (silnik), modele na licencjach otwartych (sprawdź metadane pakietu). CTranslate2 – MIT. Brak ograniczeń komercyjnych.
---

# python-tlumacz — Argos Translate i wybór silnika tłumaczenia

## 1. Silniki tłumaczenia na serwerze – pomiar 01.10.2026

Trzy silniki offline PL↔EN. Porównanie na zestawie 10 zdań biznesowo-prawnych (oferta, umowa,
reklamacja, harmonogram) z tłumaczeniem wzorcowym – `references/zestaw-pl.txt`,
`references/zestaw-en.txt`; miara **chrF2** (podobieństwo n-gramów znakowych do wzorca, 0–100;
`references/chrf.py`):

| Silnik | PL→EN chrF | EN→PL chrF | Czas 10 zdań | Uwagi z przeglądu |
|---|---|---|---|---|
| `argos-translate` (ten skill) | 77,0 | 76,2 | CLI: 18–24 s (model ładowany przy każdym wywołaniu), **API: 0,9 s** | „Zamawiający” → „Contracting Authority” (żargon zamówień publicznych), „odstąpić” → „wycofać się”, pomylił podmiot („will implement the ZX1 team”), kwota `PLN 1 234,56` bez zmiany zapisu |
| `translateLocally` (Bergamot, tiny) | 80,1 | **83,2** | **0,18 s** | najlepszy EN→PL; kwota `1 234.56` (zapis mieszany) |
| `madlad` (MADLAD-400 3B) | **81,2** | 72,2 | 8 s (8 wątków) | najlepszy PL→EN, poprawny zapis `PLN 1,234.56`; EN→PL: **powtórzony fragment zdania**, „czternastu dni” → „14 dni”, „Zamawiający” → „Klient”, `Poznań` → `Poznan` |

Zestaw jest mały (10 zdań), wynik pokazuje kierunek, nie ranking ostateczny. Wnioski:
- **EN→PL:** `translateLocally`; PL→EN: `madlad` (jakość) lub `translateLocally` (szybkość).
- `argos` ma sens, gdy potrzebne jest API w Pythonie w tym samym procesie (integracja) – zawsze przez
  API, nie CLI w pętli.
- Każdy silnik myli **terminy prawne i role stron** – tekst umowy po tłumaczeniu maszynowym przegląda
  człowiek; maszynowe tłumaczenie to wersja robocza.

## 2. Uruchamianie (Argos)

- `argos-translate` w `/danaco/programy/bin`; środowisko `python-tlumacz` (Python 3.13, `argostranslate`,
  `ctranslate2`, `sentencepiece`, `stanza`).
- Pary: `argospm list` → `translate-en_pl`, `translate-pl_en` (wersja 1.9). Inne języki nie są
  zainstalowane; `--to-lang de` → `'de' is not an installed language.`, kod 2. Instalację nowych par
  zatwierdza właściciel serwera. Do innych języków: `madlad` (400 języków).
- Kody języków ISO 639-1 (`pl`, `en`). `--version` nie istnieje.

### Przepis 1. Tłumaczenie wsadowe przez API (zalecane)
```python
import argostranslate.translate as t
tr = t.get_translation_from_codes("pl", "en")      # model ładowany raz
wyniki = [tr.translate(zdanie) for zdanie in zdania]
```
Sprawdzone: 10 zdań w 0,9 s (CLI w pętli: 18 s). Uruchamiaj `python-tlumacz skrypt.py`.

### Przepis 2. Pojedynczy tekst z wiersza poleceń
```bash
argos-translate --from-lang pl --to-lang en "Dziękujemy za złożenie zamówienia."
echo "Prosimy o potwierdzenie odbioru przesyłki." | argos-translate --from-lang pl --to-lang en
```
Pusty tekst → puste wyjście, kod 0.

## 3. Jak tłumaczyć, żeby wynik nadawał się do użycia

1. **Dziel na zdania lub akapity** – długie bloki zwiększają ryzyko pominięć i powtórzeń (MADLAD).
   Tłumacz akapit po akapicie, zachowując strukturę dokumentu (Markdown/HTML przez `pandoc` → tekst →
   tłumaczenie → z powrotem).
2. **Chroń to, czego nie wolno tłumaczyć**: nazwy własne marek i produktów, numery dokumentów, IBAN,
   kody. W próbach wszystkie silniki zachowały `FV/12/10/2026`, numer rachunku i `Danaco Nexus`, ale
   argos zmienił sens zdania wokół nazwy zespołu. Po tłumaczeniu porównaj automatycznie zbiory liczb i
   nazw (przepis 4).
3. **Lokalizuj liczby i daty świadomie**: PL `1 234,56 zł`, EN `PLN 1,234.56`; daty `15.10.2026` w
   tekście angielskim zwykle `15 October 2026`. Tylko MADLAD zmienił zapis kwoty poprawnie.
4. **Słownik terminów** (glosariusz) klienta: „Zamawiający/Wykonawca” → „the Ordering Party/the
   Contractor” itd. Po tłumaczeniu wymuś terminy podmianą i sprawdź spójność w całym dokumencie.
5. **Przegląd człowieka** dla: umów, regulaminów, materiałów publikowanych, tekstów marketingowych
   (ton – skill `copy-redakcja`). Do wewnętrznego zrozumienia treści – wystarczy wynik maszynowy.

### Przepis 3. Pomiar jakości na własnym zestawie
```bash
python3 references/chrf.py tlumaczenie-en.txt wzorzec-en.txt      # wynik 0–100, wiersz do wiersza
```
Zestaw 20–50 zdań z dziedziny klienta z wzorcowym tłumaczeniem (np. z wcześniejszych dokumentów)
pozwala wybrać silnik dla danego zlecenia. Orientacyjnie: chrF > 80 – tekst zwykle zrozumiały i
bliski wzorcowi; 70–80 – sens zachowany, ale słownictwo odbiega; < 70 – wymaga istotnej redakcji.
Liczba nie zastępuje przeglądu: zmiana „czternastu dni” na „14 dni” obniża chrF, choć jest poprawna,
a zmiana podmiotu zdania obniża go niewiele, choć zmienia sens.

### Przepis 4. Kontrola liczb i nazw po tłumaczeniu
```python
import re
def liczby(s): return sorted(re.sub(r"[\s,.]", "", x) for x in re.findall(r"\d[\d\s.,/]*\d|\d", s))
for zr, tl in zip(open("zrodlo.txt"), open("tlumaczenie.txt")):
    if liczby(zr) != liczby(tl):
        print("SPRAWDŹ:", zr.strip(), "→", tl.strip())
```
Porównuje cyfry niezależnie od separatorów – wychwytuje zgubione kwoty, numery i daty. Sprawdzone:
zdanie z fakturą, kwotą, datą i IBAN-em → `OK` mimo innego zapisu kwoty; „14 dni” przetłumaczone jako
„7 days” → `SPRAWDŹ: …`.

## 4. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tłumaczenie trwa sekundy na zdanie | CLI w pętli – model ładowany za każdym razem | API (przepis 1) albo `translateLocally` z plikiem |
| `'de' is not an installed language` | brak pary | `madlad`, prośba do właściciela o pakiet |
| terminy prawne zmienione („Contracting Authority”, „Klient”) | ogólny model bez glosariusza | glosariusz + przegląd |
| powtórzony fragment zdania | MADLAD na EN→PL | inny silnik lub krótsze segmenty |
| kwota z przecinkiem w tekście angielskim | brak lokalizacji liczb | przepis 4 + poprawa zapisu |
| zgubione polskie znaki w nazwie (`Poznan`) | model | lista nazw własnych do kontroli |

## 5. Łączenie z innymi programami

- `pandoc` (DOCX/Markdown → segmenty) → tłumaczenie → `pandoc` (dokument wynikowy z tą samą strukturą).
- `translateLocally`, `madlad` – skill `tlumaczenie-maszynowe` (szczegóły uruchamiania).
- `languagetool`, `hunspell` – korekta tekstu polskiego po EN→PL; `copy-redakcja` – ton marki.
