---
name: yake
description: "Wybiera frazy kluczowe z pojedynczego tekstu metodą statystyczną YAKE 0.7 (częstość, pozycja, wielkość liter, kontekst), bez modelu i bez sieci, także po polsku (-l pl): frazy jedno- do trzywyrazowych z wynikiem, deduplikacja podobnych fraz, wynik JSON skryptem paczki z uzupełnioną listą słów stopu. Używaj zawsze, gdy zadanie brzmi: wyciągnij słowa kluczowe z tekstu, szkic fraz do meta opisu albo tagów, o czym jest ta strona, tematy podstron konkurencji, szybkie frazy z opisu produktu, także gdy użytkownik nie wymienia YAKE."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1120
  program: yake
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "0.7.3"
---

# yake — frazy kluczowe z tekstu metodą statystyczną

YAKE ocenia kandydatów (n-gramy bez słów stopu na brzegach) cechami statystycznymi: częstością,
pozycją w tekście, wielkością liter, rozproszeniem po zdaniach i różnorodnością sąsiadów. Niższy
wynik oznacza ważniejszą frazę. Nie ma modelu językowego ani lematyzacji polskiej, dlatego działa
w milisekundach na jednym tekście, ale nie rozumie znaczenia i liczy odmiany osobno („kubki”,
„Kubek”, „Kubków”). Program stoi w środowisku `tresci/yake/srodowisko` (pakiet 0.7.3).

## Kiedy yake, a kiedy inny program

- **yake** — szybki szkic fraz z jednego tekstu (opis usługi, artykuł, treść podstrony) do
  przeglądu przez redaktora; materiał do meta opisu, tagów, nagłówków.
- **slowa-kluczowe** — frazy dobrane semantycznie (KeyBERT z modelem MMLW), gdy liczy się
  znaczenie, a nie częstość; wolniejsze, ładuje model.
- **advertools** — analiza wielu stron: crawl, mapy witryn, n-gramy w tytułach i nagłówkach całego
  serwisu.
- **copy-serp**, **copy-konkurencja** — tytuł i opis pod wynik wyszukiwania, porównanie z treścią
  konkurencji.
- **gsc** — frazy, na które strona naprawdę się wyświetla (dane Search Console).

## Zasady pracy

1. **Zawsze `-l pl` dla polskiego tekstu.** Język wybiera listę słów stopu; z `-l en` polskie
   przyimki („dla”) trafiają do środka i na brzegi fraz.
2. **Lista polska ma 138 słów i brak w niej m.in. „oraz”, „i”, „w”, „z”.** Stąd kandydaci typu
   „oraz Warszawie” albo „Krakowie oraz”. Słowo stopu odrzuca tylko frazy, które nim się zaczynają
   lub kończą; w środku frazy zostaje („Krakowie oraz Warszawie”). Do pracy na serio użyj
   `scripts/frazy-json.sh`, który dokłada `assets/stop-pl-uzupelnienie.txt` (dopisz słowa branżowe
   i nazwy, których nie chcesz na brzegach fraz).
3. **Tekst podawaj `-i plik` albo `-ti 'tekst'`.** Standardowe wejście nie działa:
   `Specify either an input file or direct text input` i kod 1.
4. **Wynik CLI to tabela tekstowa** (`keyword`, linia kresek, fraza na wiersz; z `-v` także
   kolumna `score`). Do dalszej obróbki pomiń dwa pierwsze wiersze (`tail -n +3`) albo użyj skryptu
   z wynikiem JSON.
5. **`--lemmatize` nic nie zmienia dla polskiego** — spaCy i NLTK w tym środowisku nie mają polskiej
   lematyzacji. Odmiany scalaj ręcznie albo przez `odmiana` przy przeglądzie listy.
6. **Wynik to kandydaci, nie gotowe słowa kluczowe.** Czasowniki z początku tekstu („Oferujemy”)
   dostają wysoką ocenę przez pozycję; listę przegląda człowiek przed publikacją.

## Przepisy

Polski tekst, frazy dwuwyrazowe z wynikiem (`-v`), tabela bez nagłówka do potoku:

```bash przepis
yake -ti 'Pełna księgowość dla spółek. Prowadzimy pełną księgowość, kadry i płace dla małych i średnich firm w całej Polsce.' -l pl -n 2 -t 3 -v
printf 'Oferujemy kubki ceramiczne z nadrukiem. Kubek ceramiczny z logo firmy to dobry prezent.\n' > opis.txt
yake -i opis.txt -l pl -n 2 -t 6 | tail -n +3
# oczekiwane: Pełna księgowość
# oczekiwane: score
# oczekiwane: kubki ceramiczne
# oczekiwane: dobry prezent
```

Słabe miejsca: brak standardowego wejścia, krótka lista słów stopu („oraz” w frazie), `-l en`
zostawia „dla” w frazie:

```bash przepis
printf 'Pełna księgowość dla spółek i pełna księgowość online w Krakowie oraz Warszawie.\n' > t.txt
yake -l pl < t.txt > /dev/null 2> blad.txt || echo "stdin: kod $?"
yake -i t.txt -l pl -n 3 -t 3 | tail -n +3 | head -1
yake -i t.txt -l en -n 3 -t 3 | tail -n +3 | grep -c ' dla '
# oczekiwane: stdin: kod 1
# oczekiwane: Krakowie oraz Warszawie
# oczekiwane: 1
```

Skrypt paczki: JSON z wynikiem i uzupełnioną listą słów stopu — znikają kandydaci zaczynający się
lub kończący na „oraz”, „w”:

```bash przepis
printf 'Pełna księgowość dla spółek i pełna księgowość online w Krakowie oraz Warszawie.\n' > t.txt
bash "$SKILL_DIR/scripts/frazy-json.sh" t.txt 3 8 > frazy.json
python3 -c "import json; f=[x['fraza'] for x in json.load(open('frazy.json'))]; print(f[1]); print('brzeg ze słowem stopu:', any(x.split()[0] in ('oraz', 'w') or x.split()[-1] in ('oraz', 'w') for x in f))"
# oczekiwane: pełna księgowość online
# oczekiwane: brzeg ze słowem stopu: False
```

## Opcje

| Opcja | Działanie |
|---|---|
| `-ti 'tekst'`, `-i plik` | tekst wprost albo z pliku (UTF-8) |
| `-l pl` | język listy słów stopu |
| `-n N` | najdłuższa fraza w słowach (2–3 do meta opisów) |
| `-t N` | liczba fraz |
| `-dl 0.0–1.0`, `-df seqm\|leve\|jaro` | próg i miara deduplikacji podobnych fraz (domyślnie 0.9, `seqm`) |
| `-ws N` | okno kontekstu przy liczeniu sąsiadów |
| `-v` | kolumna `score` w tabeli |

`-dl` zmienia wynik dopiero na tekście z wieloma nakładającymi się frazami; na krótkim akapicie
wartości 0.9 i 0.3 dały tę samą listę. Strojenie zaczynaj od wyniku domyślnego.

## Weryfikacja wyniku

Lista przejrzana przez człowieka: odrzucone czasowniki i nazwy własne spoza tematu, odmiany scalone,
frazy zgodne z tym, czego szukają klienci (porównanie z `gsc` albo `copy-serp`). Do raportu dołącz
wynik JSON ze skryptu.

## Pliki paczki

- `scripts/frazy-json.sh <plik> [n-gram] [liczba] [słowa-stopu]` — frazy z wynikiem jako JSON,
  z listą polską YAKE uzupełnioną o `assets/stop-pl-uzupelnienie.txt`; użyj do raportów i dalszej
  obróbki.
- `assets/stop-pl-uzupelnienie.txt` — brakujące polskie słowa stopu i słowa reklamowe („oferujemy”,
  „zapraszamy”); dopisz słowa branżowe przed analizą tekstów klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `yake` · danaco-id-1120 · plik `SKILL.md`
