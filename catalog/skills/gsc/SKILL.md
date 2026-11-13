---
name: gsc
description: "Pobiera z Google Search Console rzeczywiste zapytania, strony, kliknięcia, wyświetlenia, CTR i pozycje witryny (biblioteka searchconsole, OAuth albo konto usługi, eksport CSV) i analizuje je skryptem paczki: pozycja ważona, krzywa CTR witryny, szanse CTR, frazy na pozycjach 8–20, kanibalizacja, marka i bez marki, porównanie okresów. Używaj zawsze, gdy zadanie brzmi: na jakie frazy strona wyświetla się w Google, dane Search Console, dlaczego spadł ruch organiczny, które title poprawić, kanibalizacja fraz, raport SEO dla klienta z danych Google, także gdy użytkownik nie wymienia gsc."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run; pobranie danych wymaga dostępu klienta do Search Console"
metadata:
  danaco-id: danaco-id-1082
  program: gsc
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "searchconsole 0.1.0"
---

# gsc — dane Google Search Console i ich analiza

Search Console to jedyne źródło rzeczywistych zapytań, którymi ludzie trafiają na witrynę z Google:
wyświetlenia, kliknięcia, CTR i średnia pozycja. `gsc` (skrypt Danaco w `web/searchconsole`, biblioteka
`searchconsole` 0.1.0, bez pandas) listuje właściwości konta i pobiera raport do CSV. Analizę robi
`scripts/analiza-gsc.py` w środowisku `web/seo` (pandas).

## Kiedy gsc, a kiedy inny program

- **gsc** — co dzieje się z tą witryną w Google: frazy, strony, spadki, CTR, kanibalizacja.
- **slowa-kluczowe**, **yake** — frazy z treści strony (bez danych o ruchu).
- **copy-podpowiedzi** — popyt i pytania, których witryna jeszcze nie ma; **copy-serp** — nowy title
  i opis dla listy szans CTR.
- **advertools**, **lighthouse** — stan techniczny i wydajność stron, które straciły wyświetlenia.
- GSC nie ma wolumenów całego rynku, trudności fraz ani pozycji konkurencji, a dane mają opóźnienie
  2–3 dni.

## Zasady pracy

1. **Agent pracuje na koncie usługi.** Klient tworzy konto usługi w Google Cloud, włącza
   „Google Search Console API”, pobiera klucz JSON i dodaje e-mail konta usługi jako użytkownika
   właściwości. `gsc --konto-uslugi klucz.json …` działa bez przeglądarki i bez wygasania sesji.
2. **OAuth wykonuje człowiek.** `gsc logowanie klient_oauth.json` wypisuje adres, człowiek się loguje
   i wkleja do terminala cały adres `localhost:8080/?code=…`; kod PKCE jest nowy przy każdym
   uruchomieniu, więc agent nie rozbije tego na dwa wywołania. Poświadczenia trafiają do
   `~/.config/danaco/gsc.json` albo do `--poswiadczenia PLIK`.
3. **Opcje globalne stoją przed podkomendą:** `gsc --konto-uslugi K raport …`, nie odwrotnie.
4. **Klucze i poświadczenia: prawa 600, plik na klienta, nigdy w repozytorium ani na ekranie.**
5. **Adres właściwości kopiuj z `gsc wlasciwosci`** (`https://www.strona.pl/` albo
   `sc-domain:strona.pl`); inny zapis daje pusty wynik albo 403.
6. **Pozycję uśredniaj ważąc wyświetleniami**, CTR oceniaj względem krzywej CTR tej witryny, marki
   nie mieszaj z resztą. Skrypt analizy robi to sam.
7. **Wynik z liczbą wierszy równą `--limit` jest ucięty** — podnieś limit albo zawęź okres.

## Przepisy

Zachowanie bez dostępu: kod 1 i komunikat, którego poświadczenia brakuje (do skryptów i diagnozy):

```bash przepis
gsc --poswiadczenia brak.json wlasciwosci 2> e1.txt || echo "OAuth: kod $?"
gsc --konto-uslugi brak-klucz.json raport sc-domain:strona.pl 2> e2.txt || echo "konto usługi: kod $?"
cat e1.txt e2.txt
# oczekiwane: OAuth: kod 1
# oczekiwane: konto usługi: kod 1
# oczekiwane: brak poswiadczen brak.json
# oczekiwane: brak klucza konta uslugi brak-klucz.json
```

Analiza eksportu (dane próbne w formacie `gsc raport -o`): pozycja ważona, szansa CTR, kanibalizacja,
marka:

```bash przepis
PY=/danaco-nexus/danaco-programs/web/seo/srodowisko/bin/python
python3 "$SKILL_DIR/scripts/dane-proba.py" teraz.csv > /dev/null
"$PY" "$SKILL_DIR/scripts/analiza-gsc.py" teraz.csv --marka 'kawa i spółka' --min-wysw 100 > raport.txt
grep -o 'pozycja ważona 5.9' raport.txt | head -1
grep -A2 '== Szanse CTR' raport.txt | tail -1 | grep -o 'ekspres do kawy /ekspresy'
grep -A3 '== Kanibalizacja' raport.txt | grep -c 'ekspres do kawy'
grep -o 'marka: kliknięcia 520' raport.txt
# oczekiwane: pozycja ważona 5.9
# oczekiwane: ekspres do kawy /ekspresy
# oczekiwane: 2
# oczekiwane: marka: kliknięcia 520
```

Porównanie dwóch okresów: największy spadek i wzrost kliknięć frazy z pozycjami przed i po:

```bash przepis
PY=/danaco-nexus/danaco-programs/web/seo/srodowisko/bin/python
python3 "$SKILL_DIR/scripts/dane-proba.py" teraz.csv > /dev/null
python3 "$SKILL_DIR/scripts/dane-proba.py" przed.csv --poprzedni > /dev/null
"$PY" "$SKILL_DIR/scripts/analiza-gsc.py" teraz.csv --poprzedni przed.csv > raport.txt
grep -A3 'spadki kliknięć' raport.txt | tail -1 | tr -s ' '
grep -A3 'Największe wzrosty' raport.txt | tail -1 | tr -s ' '
# oczekiwane: młynek do kawy 70 18 -52 4.1 9.4
# oczekiwane: kawa mielona 90 220 130 5.8 3.1
```

Pobranie danych klienta (wymaga klucza konta usługi dodanego w Search Console):

```bash przepis-bez-uruchomienia
# powód: wymaga klucza konta usługi klienta z dostępem do właściwości w Search Console
gsc --konto-uslugi "$KLUCZ" wlasciwosci
gsc --konto-uslugi "$KLUCZ" raport sc-domain:strona.pl --dni 90 --wymiary query,page --limit 25000 -o gsc-90.csv
```

## Polecenia

```
gsc logowanie KLIENT_OAUTH.json [--poswiadczenia PLIK]
gsc [--poswiadczenia PLIK | --konto-uslugi KLUCZ.json] wlasciwosci
gsc [...] raport WŁAŚCIWOŚĆ [--dni 90] [--wymiary query,page] [--limit 1000] [-o raport.csv]
```

Kolumny CSV: wymiary w kolejności z `--wymiary`, potem `clicks, impressions, ctr, position`. Bez `-o`
wiersze idą na stdout rozdzielane tabulatorem, bez nagłówka. `--dni N` to „ostatnie N dni do dziś”;
okresy o dowolnych datach, filtry i inne typy wyszukiwania robi biblioteka
(`references/interpretation-and-diagnosis.md`). Skrypt analizy wymaga wymiarów `query,page`.

## Pułapki

- Rzadkie zapytania Google anonimizuje: raport z `query` ma mniej kliknięć niż bez niego — nie
  dodawaj sum z różnych zestawów wymiarów.
- Ostatnie 2–3 dni są niepełne; w porównaniach okresów odetnij je.
- Biblioteka pobiera po 25 000 wierszy i sama stronicuje; tempo ok. 1 żądania na sekundę.
- `invalid_grant` — unieważniony klucz albo cofnięta zgoda OAuth; 403 — konto bez dostępu do właściwości.

## Weryfikacja wyniku

Raport podaje właściwość i dokładne okresy, pozycję ważoną, markę osobno, a każda rekomendacja ma
frazę, stronę, wyświetlenia, pozycję i szacunek kliknięć do odzyskania. Zastrzeżenia (anonimizacja,
niepełne ostatnie dni, sezon) są w raporcie.

## Pliki paczki

- `scripts/analiza-gsc.py RAPORT.csv [--poprzedni CSV] [--marka REGEX] [--min-wysw N]` — analiza
  eksportu; uruchamiaj Pythonem środowiska `web/seo`.
- `scripts/dane-proba.py [plik] [--poprzedni]` — próbny eksport (12 wierszy) do ćwiczeń i testów.
- `references/interpretation-and-diagnosis.md` — czytaj przed wnioskami dla klienta: jak czytać metryki,
  tabela diagnozy spadku ruchu, działania dla każdej listy z analizy, okresy i filtry przez bibliotekę.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gsc` · danaco-id-1082 · plik `SKILL.md`
