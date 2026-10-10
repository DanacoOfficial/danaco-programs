---
name: copy-claimy
description: "Wstępna kontrola prawna treści reklamowych, promocyjnych i produktowych w Polsce i UE: 25 reguł (superlatywy i nr 1, obniżki i najniższa cena z 30 dni według Omnibus, gratis, presja czasu, gwarancje i prawa ustawowe, leczenie, oświadczenia zdrowotne, lekarze, kosmetyki, greenwashing według dyrektywy 2024/825, reklama porównawcza, alkohol, kredyt i raty, loterie, dzieci, opinie, influencerzy, zgody marketingowe), każde trafienie z wagą, podstawą prawną i poprawką oraz listy kontrolne kanałów i branż. Używaj zawsze przed publikacją reklamy, posta, opisu produktu, newslettera lub SMS-a i gdy pada: czy to legalne, czy mogę napisać najlepszy, Black Friday, przekreślona cena, opis suplementu, eko, post influencera, raty 0%."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0380
  program: copy-claimy
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0 (warsztat-copy 2026-10-01)"
---

# copy-claimy — ryzykowne sformułowania reklamowe PL/UE

Program szuka w tekście wzorców z pliku reguł
`/danaco-nexus/danaco-programs/tresci/warsztat-copy/dane/reguly/claimy-pl.json` (25 reguł, stan
prawny: październik 2026) i dla każdego trafienia podaje wagę, kontekst, podstawę prawną i co zrobić.
To redakcyjne sito, nie porada prawna: wskazuje miejsca, które wymagają dowodu, warunku albo
przeformułowania. Kampanie leków, suplementów, finansów, alkoholu i hazardu zawsze z prawnikiem.

## Kiedy copy-claimy, a kiedy inny program

- **copy-claimy** — czy tekst zawiera obietnice wymagające dowodu albo zakazane (UOKiK, Omnibus, ECGT).
- **copy-styl** — frazesy i styl („lider rynku” jako pusty frazes; tu jako claim wymagający dowodu).
- **copy-naglowki** — ranking nagłówków; sygnalizuje claim w nagłówku i odsyła tutaj.
- **copy-limity** — czy obowiązkowe informacje (RRSO, cena z 30 dni) mieszczą się w kanale.
- Regulaminy, umowy, polityki prywatności i RODO w systemach — prawnik, nie ten program.

## Zasady pracy

1. **Kody wyjścia: 2 — jest waga wysoka, 1 — tylko średnia lub niska, 0 — brak trafień.** Uwaga:
   argparse przy złej opcji (`--kanal tiktok`) też kończy się kodem 2 — w potoku CI sprawdzaj
   stderr albo używaj `--json`, zanim uznasz kod 2 za blokadę treści.
2. **Trafienie to miejsce do oceny, nie wyrok.** Dopasowanie jest słownikowe: „gratis” bez żadnych
   warunków też zostanie wskazane. Oceń kontekst i zapisz decyzję z dowodem.
3. **Brak trafień nie oznacza zgodności.** Sformułowania spoza wzorców („cudowny eliksir”) przejdą;
   przeczytaj tekst ze ściągą z `references/poprawki-sformulowan.md`.
4. **Dodaj `--kanal` i `--branza`**, gdy je znasz — dochodzą listy kontrolne obowiązków, których
   nie da się wykryć wzorcem (oznaczenie reklamy, zgody, przykład reprezentatywny RRSO).
5. **Waga wysoka = blokada publikacji do decyzji człowieka**; poprawiony tekst sprawdź ponownie.

## Przepisy

Reklama promocji żywności — cztery trafienia wysokie, trzy średnie i lista kontrolna branży:

```bash przepis
if copy-claimy --tekst "Najlepsza kawa w Polsce! -50% tylko dziś, dostawa gratis przy zamówieniu od 99 zł. Ekologiczne opakowanie, neutralne klimatycznie. Wzmacnia odporność. Tylko u nas 14 dni na zwrot!" --branza zywnosc > raport.txt; then echo "kod 0"; else echo "kod $?"; fi
grep -o '^\[[A-Z]*\] [^:]*' raport.txt
grep -c 'Lista kontrolna branży zywnosc' raport.txt
# oczekiwane: kod 2
# oczekiwane: [WYSOKA] obniżki cen (Omnibus)
# oczekiwane: [WYSOKA] presja czasu i ograniczona dostępność
# oczekiwane: [SREDNIA] prawa ustawowe jako wyróżnik
# oczekiwane: 1
```

Twierdzenie środowiskowe ma wagę średnią (kod 1) — polska ustawa wdrażająca ECGT wchodzi w życie
27.09.2027, ale art. 5 UPNPR działa już dziś:

```bash przepis
if copy-claimy --tekst "Nasze opakowania są ekologiczne." --json > eko.json; then echo "kod 0"; else echo "kod $?"; fi
python3 -c "import json; d = json.load(open('eko.json')); print([(k['id'], k['waga']) for k in d['kategorie']])"
# oczekiwane: kod 1
# oczekiwane: [('eko', 'srednia')]
```

Tekst z konkretem zamiast obietnic przechodzi bez trafień:

```bash przepis
copy-claimy --tekst "Aroma 3000: espresso w 30 sekund, 39 dB. Zamów do piątku."
# oczekiwane: Brak wykrytych ryzykownych sformułowań
```

Suplement — leczenie, oświadczenie zdrowotne i autorytet lekarzy, wszystkie z wagą wysoką:

```bash przepis
copy-claimy --tekst "Suplement ImmunoMax wzmacnia odporność i chroni przed przeziębieniem. Polecany przez lekarzy." --branza suplementy --json > supl.json || true
python3 -c "import json; d = json.load(open('supl.json')); print(d['wysoka'], sorted(k['id'] for k in d['kategorie']))"
# oczekiwane: 3 ['leczenie', 'lekarze', 'zdrowotne']
```

Słownik marki we własnym pliku reguł — `--reguly` **zastępuje** reguły domyślne, więc
„Najlepszy” nie jest już wykrywany:

```bash przepis
cat > marka.json <<'EOF'
{"reguly": [{"id": "marka-tani", "wzor": "\\btani\\w*", "kategoria": "słownik marki", "waga": "niska",
  "podstawa": "księga marki", "co_zrobic": "pisz: w dobrej cenie"}]}
EOF
copy-claimy --tekst "Najlepszy i tani ekspres" --reguly marka.json || echo "kod $?"
# oczekiwane: [NISKA] słownik marki: tani
# oczekiwane: kod 1
```

## Opcje

| Opcja | Działanie |
|---|---|
| `plik` albo `-` | tekst UTF-8 (domyślnie stdin) |
| `--tekst "…"` | tekst wprost |
| `--kanal social\|email\|sms\|www\|druk` | dołącza listę kontrolną kanału |
| `--branza zywnosc\|suplementy\|kosmetyki\|alkohol\|finanse\|leki\|dzieci\|eko` | dołącza listę kontrolną branży |
| `--reguly PLIK.json` | własny zestaw `{"reguly": [{id, wzor, kategoria, waga, podstawa, co_zrobic}]}` zamiast domyślnego |
| `--json` | `trafien`, `wysoka`, `kategorie[]` (z `trafienia[]`: fragment, kontekst), `lista_kanalu`, `lista_branzy` |

Wzorce są wyrażeniami regularnymi Pythona dopasowywanymi bez rozróżniania wielkości liter.
Słownik marki dopisz do kopii pliku domyślnego (w katalogu projektu), żeby zachować 25 reguł prawnych.

## Pułapki

- Nazwa pliku, który nie istnieje, jest traktowana jako tekst do sprawdzenia (`copy-claimy opsi.txt`
  sprawdza słowo „opsi.txt” i kończy się „Brak wykrytych…”). Sprawdź ścieżkę przed wnioskiem.
- Reguła kredytu łapie „w ratach”, „bez BIK”, ale samo „0%” bez słowa „raty” nie jest wykrywane
  jako koszt kredytu — przeczytaj reklamę finansową w całości.
- Kod rabatowy influencera („-20%”) trafia w regułę obniżki; ustal ze sklepem, czy komunikat
  wymaga najniższej ceny z 30 dni.
- Raport tekstowy pokazuje najwyżej 3 konteksty na kategorię; pełna lista jest w `--json`.

## Weryfikacja wyniku

Ponowny przebieg na poprawionym tekście bez wag wysokich (albo z dowodem i warunkiem przy każdym
claimie), przejrzana lista kontrolna kanału i branży, teczka dowodów: claim → dowód (dokument,
data, źródło) → kto zatwierdził. Ciężar wykazania prawdziwości reklamy spoczywa na reklamodawcy.

## Pliki paczki

- `references/mapa-przepisow.md` — czytaj, gdy trzeba podać podstawę prawną, ustalić, czy reklama
  danej kategorii jest w ogóle dozwolona (alkohol, leki, tytoń, hazard) albo sprawdzić terminy
  (ECGT, CCD2, AI Act).
- `references/poprawki-sformulowan.md` — czytaj, gdy przepisujesz trafienia na bezpieczne
  sformułowania (obniżki, Black Friday, suplementy, kosmetyki, eko, influencer, raty, opinie,
  konkursy, zgody).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-claimy` · danaco-id-0380 · plik `SKILL.md`
