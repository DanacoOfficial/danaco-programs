---
name: copy-styl
description: "Redaguje styl polskiego tekstu reklamowego, produktowego i sprzedażowego na lematach (Morfeusz 2, Słowosieć): powtórzenia w oknie słów, styl urzędowy, pleonazmy, kalki i błędy, frazesy marketingowe, osłabiacze, strona bierna, perspektywa my kontra Ty, rejestr słów, słowa rzadkie, monotonia zdań, nadmiar wykrzykników i wersalików — każda uwaga z podpowiedzią poprawki i oceną 0–100. Używaj zawsze, gdy pada: popraw ten tekst, zredaguj opis, brzmi urzędowo, za dużo powtórzeń, usuń frazesy, porównaj styl wersji A i B, egzekwuj słownik marki — także przy tekście klienta przed oddaniem."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0384
  program: copy-styl
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0 (warsztat-copy 2026-10-01)"
---

# copy-styl — redakcja stylu na lematach

Program sprowadza słowa do lematów (Morfeusz 2), więc „ekspres… ekspresu… ekspresem” to dla niego
to samo słowo, a strona bierna jest rozpoznawana z analizy morfologicznej, nie z końcówek. Reguły
słownikowe (urzędowy 34, pleonazmy 26, błędy i kalki 35, frazesy 30, osłabiacze 11) leżą
w `/danaco-nexus/danaco-programs/tresci/warsztat-copy/dane/reguly/styl-pl.json`, kwalifikatory
rejestru pochodzą ze Słowosieci 4.2. Wynik w ułamku sekundy.

## Kiedy copy-styl, a kiedy inny program

- **copy-styl** — jak tekst brzmi: urzędowość, frazesy, powtórzenia, „my” zamiast „Ty”.
- **czytelnosc** — czy odbiorca zrozumie: FOG-PL, długie słowa, klasa trudności.
- **copy-analiza** — szybki przegląd całości z SEO (frazy, title, meta) i CTA, bez lematów.
- **copy-ton** — ton marki i emocje; redakcja stylu sama tonu nie zmienia.
- **copy-sprawdz** — pisownia, gramatyka, interpunkcja (LanguageTool).
- **copy-claimy** — „lider rynku”, „najniższe ceny” jako ryzyko prawne, nie tylko frazes.
- **synonimy**, **kolokacje** — zamienniki dla powtórzeń i słów rzadkich.
- Dokumentacja techniczna Danaco ma inne zasady — skill `standard-redakcyjny-jezykowy`.

## Zasady pracy

1. **Kod 1 znaczy „są uwagi”, nie awarię**; 0 — brak uwag. W skryptach z `set -e` łap kod jawnie.
2. **Ocena 0–100 = 100 minus kary** ważone długością tekstu (≥ 85 tekst czysty, < 60 do
   przepisania). `--tylko` liczy karę tylko z wybranych kategorii — ocen z `--tylko` i bez niego
   nie porównuj.
3. **Porównuj wersje w `--json`** (`ocena`, `liczba_uwag`, `perspektywa`) przy tych samych opcjach.
4. **Powtórzenie bywa celowe**: anafora w haśle, fraza SEO w H1 i pierwszym akapicie, nazwa produktu
   w karcie produktu. Zostaw je i zmniejsz czułość `--okno 15` zamiast przepisywać na siłę.
5. **`--reguly` zastępuje plik domyślny w całości.** Plik zawierający tylko słownik marki wyłącza
   reguły urzędowości, pleonazmów i kalk; słownik marki dopisz do kopii `styl-pl.json`.
6. **Ścieżka do nieistniejącego pliku jest analizowana jako tekst** (literówka w nazwie daje
   „bez uwag”, 100/100). Gdy wynik jest podejrzanie czysty, sprawdź liczbę słów w nagłówku raportu.

## Przepisy

Tekst usługi B2B przed redakcją — urzędowość, kalka, frazesy, przewaga „my”:

```bash przepis
cat > przed.txt <<'EOF'
Nasza firma jest dynamicznie rozwijającym się liderem rynku usług księgowych, oferującym kompleksowe rozwiązania w zakresie prowadzenia pełnej księgowości oraz optymalizacji podatkowej dla przedsiębiorstw. W związku z powyższym uprzejmie informujemy, że dokonanie zgłoszenia jest możliwe za pośrednictwem formularza kontaktowego.

Dedykowany opiekun zapewnia profesjonalną obsługę na najwyższym poziomie. Gwarantujemy 100% satysfakcji i najniższe ceny na rynku!
EOF
copy-styl przed.txt || echo "kod $?"
# oczekiwane: Ocena stylu: 45/100  |  słów: 53  |  perspektywa: „my” 3 : „Ty” 0
# oczekiwane: Styl urzędowy (6):
# oczekiwane: „dokonanie zgłoszenia”
# oczekiwane: Frazesy marketingowe (6):
# oczekiwane: kod 1
```

Ten sam przekaz po redakcji — fakty zamiast frazesów, czasowniki, „Ty”:

```bash przepis
cat > po.txt <<'EOF'
Prowadzimy księgowość 140 firmom z Krakowa. Rozliczamy VAT, ZUS i płace – Ty zajmujesz się klientami.

Masz jednego opiekuna, który odbiera telefon. Odpowiadamy w ciągu 4 godzin roboczych.

Umów bezpłatną rozmowę – sprawdzimy, ile możesz zaoszczędzić na podatkach.
EOF
copy-styl po.txt
# oczekiwane: Ocena stylu: 100/100  |  słów: 34  |  perspektywa: „my” 4 : „Ty” 4
# oczekiwane: bez uwag stylistycznych
```

Powtórzenia na lematach, osłabiacze, strona bierna, wykrzykniki i wersaliki:

```bash przepis
copy-styl --tekst "Nasz ekspres został zaprojektowany przez naszych inżynierów. Ekspres parzy kawę w 30 sekund, a ekspres ten jest bardzo cichy. Staramy się, żeby kawa była naprawdę dobra. Kawa smakuje świetnie!!! KUPUJ TERAZ" || true
# oczekiwane: „ekspres” powtórzone po 6 słowach
# oczekiwane: Strona bierna (1):
# oczekiwane: „Staramy się” → obietnica
# oczekiwane: !! / ?!
```

Porównanie wersji liczbami (`--json`, ten sam zestaw opcji):

```bash przepis
printf 'W związku z powyższym uprzejmie informujemy o możliwości dokonania zakupu.\n' > v1.txt
printf 'Możesz już kupić. Zamów dziś, wyślemy jutro.\n' > v2.txt
for v in v1 v2; do copy-styl $v.txt --json > $v.json || true; done
python3 -c "import json; print(*(f'{v}: ocena {json.load(open(v + \".json\"))[\"ocena\"]}' for v in ('v1', 'v2')), sep=chr(10))"
# oczekiwane: v2: ocena 100
```

Słownik marki — uwaga: plik z samym słownikiem wyłącza pozostałe reguły („W związku z” znika):

```bash przepis
printf '{"frazesy": {"\\\\btani\\\\w*": "marka mówi: w dobrej cenie"}}\n' > marka.json
copy-styl --tekst "Tani ekspres. W związku z tym zamów." --reguly marka.json --tylko frazesy,urzedowy || true
# oczekiwane: „Tani” → marka mówi: w dobrej cenie
# oczekiwane: Frazesy marketingowe (1):
```

## Kategorie i opcje

| Kategoria (`--tylko`) | Co wykrywa |
|---|---|
| `powtorzenia` | ten sam lemat treściowy w oknie `--okno` słów (domyślnie 25) |
| `urzedowy` | „dokonać zakupu”, „w związku z powyższym”, „uprzejmie informujemy” |
| `pleonazmy` | „cofnąć się do tyłu”, „darmowy prezent”, „tylko i wyłącznie” |
| `bledy_i_kalki` | „dedykowany”, „na przestrzeni lat”, „tą ofertę”, „bazować” |
| `frazesy` | „kompleksowy”, „lider rynku”, „na najwyższym poziomie” |
| `oslabiacze` | „staramy się”, „bardzo”, „naprawdę”, „raczej” |
| `bierna` | być/zostać + imiesłów bierny (z Morfeusza) |
| `perspektywa` | „my” ≥ 3 i więcej niż „Ty” |
| `rejestr` | kwalifikatory Słowosieci: pot., książk., urz., posp., daw., wulg. |
| `rzadkie` | słowa o częstości Zipf poniżej `--min-zipf` (domyślnie 2,5) |
| `monotonia` | te same początki zdań, zdania ponad 25 słów, jednakowa długość |
| `wykrzykniki` | więcej niż jeden „!”, „!!”, wersaliki |

Pozostałe opcje: `plik` albo `-` (stdin, domyślnie), `--tekst "…"`, `--reguly PLIK.json`
(klucze kategorii → `{"wyrażenie regularne": "rada"}`, dopasowanie na tekście małymi literami),
`--json` (`slow`, `ocena`, `perspektywa`, `liczba_uwag`, `uwagi[]` z `kategoria`, `fragment`,
`kontekst`, `rada`). Raport tekstowy pokazuje do 15 uwag na kategorię, reszta w `--json`.

## Pułapki

- Reguły słownikowe nie znają kontekstu: „w przypadku” bywa poprawne. Oceniaj, nie zamieniaj hurtem.
- Rejestr „pot.” przy zwykłym słowie oznacza, że ma ono potoczne znaczenie w Słowosieci; sprawdź
  `synonimy SŁOWO`, zanim je usuniesz.
- Bez argumentów program czyta stdin i w terminalu czeka na tekst.

## Weryfikacja wyniku

Tekst gotowy do publikacji: ocena ≥ 85, brak uwag urzędowych i frazesów, „Ty” ≥ „my”. Potem
`czytelnosc`, `copy-ton --cel …`, `copy-sprawdz`, `copy-claimy` i na końcu `typografia-pl`.
Metoda przepisywania i techniki unikania powtórzeń: `references/metoda-redakcji.md`.

## Pliki paczki

- `references/metoda-redakcji.md` — czytaj, gdy zamieniasz uwagi programu na nowy tekst: fakty
  zamiast frazesów, czasowniki zamiast rzeczowników, techniki unikania powtórzeń, kolejność
  redakcji i raport przed/po dla klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-styl` · danaco-id-0384 · plik `SKILL.md`
