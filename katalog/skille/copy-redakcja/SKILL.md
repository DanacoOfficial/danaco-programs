---
name: copy-redakcja
description: "Redakcja tekstów reklamowych, produktowych i sprzedażowych po polsku (i angielsku) na serwerze Danaco — od surowej wersji do tekstu gotowego do publikacji: `copy-styl` (powtórzenia na lematach, styl urzędowy, pleonazmy, kalki i błędy, frazesy marketingowe, osłabiacze, strona bierna, „my” kontra „Ty”, rejestr, monotonia, wykrzykniki — z podpowiedzią poprawki i oceną 0–100), `czytelnosc` (FOG-PL, Pisarek, klasa Jasnopisu, słowa rzadkie, nominalizacje, akapity; EN: Flesch, FK, SMOG), `copy-ton` (sentyment, emocje, słowa nacechowane plWordNet-emo, profil 10 tonów marki, zgodność z docelowym tonem) i `typografia-pl` (cudzysłowy „”, półpauzy, twarde spacje, liczby, jednostki). Sięgaj po ten skill przy „popraw ten tekst”, „zredaguj opis”, „tekst jest za trudny”, „brzmi urzędowo”, „powtórzenia”, „czy to brzmi przyjaźnie/luksusowo”, „sprawdź ton marki”, „przygotuj tekst do publikacji”, „twarde spacje”, „polskie cudzysłowy”."
---

# copy-redakcja — od wersji roboczej do tekstu, który się czyta

Redakcja to osobny etap, nie poprawianie w trakcie pisania. Pierwsza wersja ma mieć treść (obietnicę,
dowody, CTA); redakcja nadaje jej formę: krótsze zdania, konkretne słowa, „Ty” zamiast „my”, ton marki,
poprawną polszczyznę i typografię. Ten skill prowadzi redakcję w stałej kolejności i każdą warstwę mierzy
narzędziem — dzięki temu wiadomo, co poprawiono i o ile tekst jest lepszy.

## 1. Narzędzia i kolejność redakcji

| Krok | Polecenie | Pytanie | Wynik |
|---|---|---|---|
| 1 | `copy-styl` | czy styl jest żywy, konkretny, bez urzędowości i frazesów? | uwagi w 12 kategoriach + ocena 0–100 |
| 2 | `czytelnosc` | czy odbiorca zrozumie bez wysiłku? | FOG-PL, klasa Jasnopisu, trudne zdania i słowa |
| 3 | `copy-ton` | czy brzmi jak marka i budzi właściwe emocje? | sentyment, emocje, profil tonu, zgodność z celem |
| 4 | `copy-sprawdz` / `languagetool` | czy jest poprawny językowo? | pisownia, gramatyka, interpunkcja |
| 5 | `copy-claimy` | czy jest zgodny z prawem? | ryzykowne claimy (skill `copy-prawo-reklamy`) |
| 6 | `typografia-pl` | czy wygląda profesjonalnie? | cudzysłowy, półpauzy, twarde spacje |

Szybki przegląd całości jednym poleceniem daje dotychczasowe `copy-analiza` (skill `copywriting`) —
ten skill idzie głębiej (lematy, rejestr, ton, typografia).

**Kiedy NIE ten skill:**
- wybór pojedynczego słowa, synonimy, kolokacje, odmiana → `copy-slowo`;
- nagłówki i slogany → `copy-slogany-naglowki`;
- limity znaków kanałów → `copy-kanaly-testy`; title/meta → `copy-seo-badanie`;
- prawo → `copy-prawo-reklamy` (tu tylko w kolejności kroków);
- dokumentacja techniczna Danaco → skill `standard-redakcyjny-jezykowy` (inne zasady).

## 2. Ścieżki i środowisko

- Programy: `/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/{styl.py,czytelnosc.py,ton.py,typografia.py}`,
  nakładki w `/danaco-nexus/danaco-programs/bin`.
- `copy-styl`, `czytelnosc`, `typografia-pl`: środowisko `warsztat-copy/srodowisko` (Python 3.12,
  Morfeusz 2, wordfreq, textstat), < 1 s.
- `copy-ton`: środowisko `tresci/nlp-pl` (torch CPU, transformers 5.17, sentence-transformers, spaCy
  `pl_core_news_lg`), modele w `/danaco-nexus/danaco-programs/modele/tekst/copy-ton/`:
  `herbert-sentyment-pl` (Voicelab, CC BY 4.0), `emocje-pl-bardsai` (bardsai, CC BY 4.0),
  `roberta-sentyment-en` (Cardiff NLP, CC BY 4.0), `roberta-go-emotions-en` (SamLowe, MIT); profil tonu na
  `mmlw-retrieval-roberta-large`. Pierwsze uruchomienie 5–10 s (ładowanie modeli), potem ~1 s na tekst.
- Reguły (rozszerzalne, JSON): `warsztat-copy/dane/reguly/styl-pl.json` (urzędowy 34, pleonazmy 26, błędy
  i kalki 35, frazesy 30, osłabiacze 11), `ton-prototypy.json` (10 tonów × 6–7 wzorcowych zdań).
- Słownik emocji i rejestru: `warsztat-copy/dane/leksykon.sqlite` (Słowosieć 4.2 / plWordNet-emo).
- Wszystkie: wejście plik UTF-8, `-` (stdin) albo `--tekst "…"`, wynik `--json` do porównań wersji.

## 3. `copy-styl` — redakcja stylu na lematach

### Kategorie uwag

| Kategoria | Co wykrywa | Przykład → podpowiedź |
|---|---|---|
| `powtorzenia` | ten sam lemat treściowy w oknie N słów (domyślnie 25) | „ekspres… ekspres” → zaimek, synonim, przebudowa |
| `urzedowy` | styl kancelaryjny | „dokonać zakupu” → kupić; „w związku z powyższym” → dlatego |
| `pleonazmy` | masło maślane | „cofnąć się do tyłu”, „darmowy prezent”, „tylko i wyłącznie” |
| `bledy_i_kalki` | błędy i kalki z angielskiego | „dedykowany”, „na przestrzeni lat”, „tą ofertę”, „bazować” |
| `frazesy` | puste słowa marketingowe | „kompleksowy”, „lider rynku”, „szeroki wachlarz” → konkret |
| `oslabiacze` | asekuracja i wata | „staramy się”, „raczej”, „bardzo”, „naprawdę” |
| `bierna` | strona bierna (być/zostać + imiesłów bierny, wg Morfeusza) | „został zaprojektowany” → „zaprojektowaliśmy” |
| `perspektywa` | przewaga „my” nad „Ty” | „my oferujemy” → „dostajesz” |
| `rejestr` | słowa z kwalifikatorem Słowosieci (pot., książk., urz., posp., daw., wulg.) | „powyższy” [książk.] |
| `rzadkie` | słowa o częstości Zipf < 2,5 | czy odbiorca je zna? |
| `monotonia` | te same początki zdań, zdania > 25 słów, jednakowa długość | zróżnicuj |
| `wykrzykniki` | nadmiar „!”, „!!”, WERSALIKI | jeden wykrzyknik, w CTA |

Opcje: `--okno N` (powtórzenia), `--tylko kat1,kat2`, `--min-zipf N`, `--reguly plik.json` (własne
reguły marki), `--json`. Kod wyjścia: 0 brak uwag, 1 są uwagi.

### Przepis 1. Redakcja tekstu usługi B2B — przed i po (sprawdzone 01.10.2026)

Tekst „przed” (`opis-uslugi.txt`):

> Nasza firma jest dynamicznie rozwijającym się liderem rynku usług księgowych, oferującym kompleksowe
> rozwiązania w zakresie prowadzenia pełnej księgowości oraz optymalizacji podatkowej dla przedsiębiorstw.
> W związku z powyższym uprzejmie informujemy, że dokonanie zgłoszenia jest możliwe za pośrednictwem
> formularza kontaktowego. Dedykowany opiekun zapewnia profesjonalną obsługę na najwyższym poziomie.
> Gwarantujemy 100% satysfakcji i najniższe ceny na rynku!

```bash
copy-styl opis-uslugi.txt
```

Wynik: **ocena 45/100**, perspektywa „my” 3 : „Ty” 0; styl urzędowy (6): „dokonanie zgłoszenia”,
„W związku z powyższym”, „uprzejmie informujemy”, „w zakresie”, „jest możliwe”, „powyższym”;
błędy i kalki (1): „Dedykowany”; frazesy (6): „kompleksowe”, „profesjonalną”, „liderem rynku”, „dynamicznie
rozwijającym”, „rozwiązania”, „na najwyższym poziomie”; rejestr: „kompleksowe” [książk.], „powyższym” [książk.].

Tekst „po” (`opis-uslugi-po.txt`):

> Prowadzimy księgowość 140 firmom z Krakowa. Rozliczamy VAT, ZUS i płace – Ty zajmujesz się klientami.
>
> Masz jednego opiekuna, który odbiera telefon. Odpowiadamy w ciągu 4 godzin roboczych.
>
> Umów bezpłatną rozmowę – sprawdzimy, ile możesz zaoszczędzić na podatkach.

Wynik: **ocena 100/100**, „my” 4 : „Ty” 4, bez uwag. Co zrobiono — i to jest metoda:
1. każdy frazes zastąpiony **faktem** („lider rynku” → „140 firmom z Krakowa”; „profesjonalna obsługa” →
   „jeden opiekun, który odbiera telefon”; „na najwyższym poziomie” → „odpowiadamy w ciągu 4 godzin”);
2. rzeczowniki odczasownikowe → **czasowniki** („prowadzenie księgowości” → „prowadzimy księgowość”;
   „dokonanie zgłoszenia” → „umów rozmowę”);
3. **korzyść klienta** w każdym akapicie („Ty zajmujesz się klientami”, „ile możesz zaoszczędzić”);
4. usunięte claimy bez dowodu („najniższe ceny na rynku”, „100% satysfakcji”) — `copy-claimy` wskazałby je
   jako ryzyko (skill `copy-prawo-reklamy`);
5. CTA z konkretną, małą prośbą („umów bezpłatną rozmowę”) — sprawdź „bezpłatną” w `copy-claimy`.

### Przepis 2. Powtórzenia: kiedy poprawiać, a kiedy zostawić

```bash
copy-styl --tekst "Nasz ekspres został zaprojektowany przez naszych inżynierów. Ekspres parzy kawę w 30 sekund, a ekspres ten jest bardzo cichy. Staramy się, żeby kawa była naprawdę dobra. Kawa smakuje świetnie!!! KUPUJ TERAZ, OFERTA LIMITOWANA"
```

Wynik (sprawdzone): ocena 72/100; powtórzenia: „ekspres” 3× w odstępach 6 słów, „kawa” po 12 i 4 słowach;
osłabiacze: „Staramy się”, „bardzo”, „naprawdę”; strona bierna: „został zaprojektowany”; perspektywa my 3 : Ty 2;
wykrzykniki: 3 × „!” na 32 słowa, „!!”, wersaliki „KUPUJ, TERAZ, OFERTA, LIMITOWANA”.

Poprawa: „Zaprojektowaliśmy Aromę 3000 z myślą o porannym pośpiechu: espresso gotowe w 30 sekund, a pracuje
ciszej niż rozmowa. Smak? Sprawdź sam — zamów do piątku z dostawą jutro.” Techniki unikania powtórzeń
w polszczyźnie: **zaimek** („go”, „ją”), **elipsa** (pominięcie podmiotu: „parzy…, pracuje…”), **nazwa
własna zamiast pospolitej** („Aroma 3000”), **synonim kontekstowy** („urządzenie”, „ten model”) — `synonimy
ekspres`, **przebudowa** (dwa zdania w jedno). Zostaw powtórzenie, gdy jest **celowe**: anafora w haśle
(„Więcej smaku. Więcej czasu.”), fraza SEO w H1 i pierwszym akapicie, nazwa produktu w karcie produktu.

### Przepis 3. Własne reguły marki (słownik zakazanych i zalecanych słów)

```bash
cp /danaco-nexus/danaco-programs/tresci/warsztat-copy/dane/reguly/styl-pl.json marka-styl.json
# dopisz w "frazesy": {"\\btani\\w*": "marka mówi: „w dobrej cenie”", "\\bklient\\w*": "marka mówi: „gość”"}
copy-styl tekst.txt --reguly marka-styl.json
```

Klucze to wyrażenia regularne na tekście małymi literami (`\w*` = dowolna końcówka odmiany). Dzięki temu
karta tonu marki (słowa zakazane, terminologia) jest egzekwowana automatycznie w każdym tekście.

## 4. `czytelnosc` — czy odbiorca zrozumie

### Miary

| Miara | Wzór / źródło | Progi orientacyjne |
|---|---|---|
| ŚDZ — średnia długość zdania | słowa / zdania | sprzedażowy 10–15, techniczny ≤ 20 |
| % słów trudnych | słowa 4+ sylabowe / wszystkie | ≤ 10–12% dla B2C |
| **FOG-PL** | 0,4 × (ŚDZ + %trudnych) | ≤ 9 łatwy (B2C, strona główna), 9–12 średni (B2B), 12–15 trudny, > 15 bardzo trudny |
| **Pisarek (nowy)** | √(ŚDZ² + %T²) / 2 | do porównań wersji |
| klasa Jasnopisu (przybliżenie) | z FOG-PL: 1 (kl. 1–3) … 7 (specjalistyczny) | B2C ≤ 2–3 |
| % słów rzadkich | Zipf < 3 (wordfreq) dla formy **i** lematu (odmieniona forma częstego słowa nie jest rzadka) | ≤ 5–8% |
| % nominalizacji | -anie, -enie, -cie, -ość, -cja, -stwo | ≤ 6% |
| akapity, śródtytuły, listy | struktura do skanowania | akapit ≤ 60 słów, nagłówek co 150–300 słów |
| EN: Flesch Reading Ease | textstat | ≥ 60 plain English; FK grade 6–8 dla konsumenta |

Opcje: `--cel szeroki|b2c|b2b|ekspercki` (próg FOG-PL 9/9/12/15, dla EN Flesch 60/60/50/30), `--zdania`
(każde zdanie z FOG i trudnymi/rzadkimi słowami), `--en`/`--pl` (wymuszenie języka), `--json`.

### Przepis 4. Pomiar przed i po (sprawdzone 01.10.2026)

```bash
czytelnosc opis-uslugi.txt --cel szeroki
czytelnosc opis-uslugi-po.txt --cel szeroki
```

| | przed | po |
|---|---|---|
| średnio słów/zdanie | 13,2 | 6,8 |
| słowa 4+ sylabowe | 34,0% | 14,7% |
| FOG-PL | **18,9** | **8,6** |
| klasa (Jasnopis, przybl.) | 7 — bardzo trudny | 2 — łatwy (klasy 4–6) |
| nominalizacje | 7,5% | 2,9% |
| cel „szeroki” (≤ 9) | NIE SPEŁNIA | SPEŁNIA |

Rady programu dla wersji „przed”: FOG-PL 18,9 > 9; 34% słów 4+ sylabowych → krótsze synonimy
(`synonimy`); styl rzeczownikowy → czasowniki. Zauważ: średnia długość zdania przed (13,2) wcale nie była
zła — tekst był trudny przez **długie słowa** (optymalizacji, rozwijającym, profesjonalną). Dlatego patrz
na obie składowe FOG-PL, nie tylko na długość zdań.

### Przepis 5. Które zdania poprawić najpierw

```bash
czytelnosc tekst.txt --zdania
```

Każde zdanie: `[FOG] (liczba słów) treść trudne: … rzadkie: …`. Poprawiaj od najwyższego FOG; zdanie
z 3+ trudnymi słowami podziel albo zamień słowa (`synonimy SŁOWO --min-zipf 3.5`).

### Przepis 6. Tekst angielski

```bash
echo "Our comprehensive, enterprise-grade solution leverages cutting-edge technology to facilitate seamless integration. Get started today." | czytelnosc -
```

Wynik (sprawdzone): Flesch −23,9, FK grade 18,3, Fog 19,9, SMOG 13,0; rzadkie: „leverages”; rady:
„shorten sentences, prefer one- and two-syllable words”, „consumer copy works best at grade 6–8”.
Wersja „Connect your tools in minutes. No code, no IT ticket.” daje Flesch 91,8 (FK grade 1,7) — sprawdzone. Język wykrywa się sam
(porównanie częstości słów PL/EN), `--en` wymusza.

## 5. `copy-ton` — ton marki, sentyment, emocje

### Warstwy wyniku

1. **sentyment** — bilans pozytywny−negatywny (−1…+1) z modelu HerBERT (PL) / Twitter-RoBERTa (EN);
2. **emocje** — PL: radość, optymizm, złość, smutek (bardsai); EN: 28 emocji GoEmotions;
3. **profil tonu** — z-wynik podobieństwa do wzorcowych zdań 10 tonów (> +1 wyraźnie, ~0 przeciętnie,
   < 0 przeciwnie): pilny-promocyjny, urzędowy-formalny, luksusowy-elegancki, przyjazny-swobodny,
   ekspercki-rzeczowy, zabawny-żartobliwy, empatyczny-troskliwy, inspirujący-motywujący,
   techniczny-specyfikacja, ekologiczny-naturalny;
4. **słowa nacechowane** (PL, plWordNet-emo) — które słowa niosą emocję, polaryzacja, emocje Plutchika
   (radość, zaufanie, cieszenie się na, zaskoczenie, smutek, złość, strach, wstręt) i **wartości** (użyteczność,
   dobro, prawda, wiedza, piękno, szczęście i ich przeciwieństwa).

Opcje: `--cel TON` (czy ton docelowy jest w top 2 i z > 0,5 → TRAFIA), `--zdania`, `--warianty` (wiersz =
wariant), `--prototypy plik.json` (własne wzorce tonu marki), `--bez-tonu` (szybciej, bez profilu), `--en`, `--json`.

### Przepis 7. Czy tekst brzmi w tonie marki (sprawdzone 01.10.2026)

Marka biura rachunkowego ma być „przyjazna i swobodna”.

```bash
copy-ton opis-uslugi.txt --cel przyjazny-swobodny        # przed redakcją
copy-ton opis-uslugi-po.txt --cel przyjazny-swobodny     # po redakcji stylu
copy-ton opis-uslugi-przyjazny.txt --cel przyjazny-swobodny
```

| wersja | ton główny (z) | cel „przyjazny-swobodny” |
|---|---|---|
| przed | urzędowy-formalny +1,6, empatyczny +1,2, przyjazny +0,9 | miejsce 3/10 → NIE TRAFIA |
| po (styl) | empatyczny +1,4, urzędowy +1,1, przyjazny +0,9, ekspercki +0,5 | miejsce 3/10 → NIE TRAFIA |
| przyjazna | empatyczny +1,3, **przyjazny +1,3**, urzędowy +1,1 | miejsce 2/10 → **TRAFIA** |

Wersja przyjazna: „Papiery? Zostaw je nam. Prowadzimy księgowość 140 firmom z Krakowa, a Ty masz czas na
klientów. Masz jednego opiekuna, który odbiera telefon i mówi po ludzku. Odpisujemy w ciągu 4 godzin.
Wpadnij na bezpłatną rozmowę – sprawdzimy razem, ile możesz zaoszczędzić.” (FOG-PL 6,7, copy-styl 100/100).

Wnioski warsztatowe:
- redakcja stylu (konkret, czasowniki) **nie zmienia tonu sama** — ton zmieniają: pytania retoryczne
  („Papiery?”), potoczne zwroty („po ludzku”, „wpadnij”), zwracanie się na „Ty”, krótkie zdania;
- temat ciągnie ton: księgowość (VAT, ZUS) zawsze ma składnik „urzędowy” — oceniaj **przesunięcie**
  względem wersji wyjściowej, nie liczbę bezwzględną;
- `--zdania` wskaże zdania, które ciągną ton w złą stronę.

### Przepis 8. Porównanie tonu wariantów nagłówka

```bash
printf 'Tylko dziś -50%% na wszystko! Kup teraz, zanim znikną.\nOdkryj ponadczasową elegancję ręcznie szytych butów.\nUprzejmie informujemy o zmianie regulaminu sklepu.\n' | copy-ton - --warianty
```

Wynik (sprawdzone): [1] pilny-promocyjny +2,4; [2] luksusowy-elegancki +2,6; [3] urzędowy-formalny +1,9.
Sentyment: +0,70 / +0,91 / +0,09. Użyj, by sprawdzić, czy nagłówek marki premium nie „krzyczy” promocją.

### Przepis 9. Własny ton marki

Utwórz `ton-marki.json` z kluczem marki i 6–10 zdaniami z jej najlepszych tekstów (różne tematy):

```json
{"aroma-marka": ["Kawa, która zna Twój poranek.", "Mielimy ziarna tuż przed parzeniem — czujesz różnicę od pierwszego łyku.", "…"],
 "pilny-promocyjny": ["Tylko do północy! Ostatnia szansa…", "…"]}
```

```bash
copy-ton nowy-tekst.txt --prototypy ton-marki.json --cel aroma-marka
```

Zostaw w pliku co najmniej 3–4 tony kontrastowe (z oryginalnego `ton-prototypy.json`), bo z-wynik jest względny.

### Przepis 10. Emocje i wartości w opisie (plWordNet-emo)

W wyniku „Słowa nacechowane” zobaczysz np. dla tekstu „przed”: radość (6), zaufanie (5), wartości:
użyteczność (6), dobro (3), wiedza (3). Copywriterskie zastosowanie: **jakie wartości przywołuje tekst?**
Opis kosmetyku powinien przywoływać piękno i szczęście, opis usługi B2B — użyteczność i wiedzę, kampania
społeczna — dobro. Brak słów nacechowanych = tekst emocjonalnie płaski (dobry dla specyfikacji, zły dla
landing page). Słownik działa na lematach i bywa zaskakujący (np. „klient” −0,25) — to wskazówki.

## 6. `typografia-pl` — wykończenie

### Reguły (wyłączanie: `--bez nazwa1,nazwa2`)

`cudzyslowy` („…”, zagnieżdżone »…« albo ‚…’ z `--zagniezdzone-pojedyncze`), `apostrof` (’),
`myslnik` (" - " → twarda spacja + „– ”), `zakresy` (10–20, 9:00–17:00 bez spacji), `wielokropek` (…),
`razy` (5 × 3), `sierotki` (twarda spacja po a, i, o, u, w, z), `skroty` (ul., al., nr, tel., np., ok.,
godz., św., tzw., dr, prof., mgr, inż., s., str., r., ust., art., pkt), `jednostki` (10 zł, 5 kg, 20 min,
4 GB…), `tysiace` (12 345 od 5 cyfr), `spolka` (sp. z o.o.), `spacje` (podwójne, przed interpunkcją, po
przecinku), `porzadkowe` (2-go maja → 2 maja).

### Przepis 11. Tekst na stronę (sprawdzone 01.10.2026)

```bash
typografia-pl tekst.txt --pokaz          # podgląd: ° = twarda spacja
typografia-pl tekst.txt > gotowy.txt     # U+00A0
typografia-pl strona.html --html         # &nbsp; i bez ruszania znaczników
typografia-pl tekst.txt --sprawdz        # lista uwag (kod 1, gdy są)
```

Wejście: `Kup "Aroma 3000" - 10-20% taniej... Dostawa w 2 dni, ok. 5 kg, cena 12999 zł, 5x3 cm. Zapraszamy
w godz. 9:00-17:00, ul. Długa 5 w Krakowie. Firma "Kawa i spółka" sp. z o.o. - 2-go maja`

Wynik (`--pokaz`): `Kup „Aroma 3000”°– 10–20% taniej… Dostawa w°2°dni, ok.°5°kg, cena 12°999°zł, 5°×°3°cm.
Zapraszamy w°godz.°9:00–17:00, ul.°Długa 5 w°Krakowie. Firma „Kawa i°spółka” sp.°z°o.o.°– 2 maja`.
Numery telefonów („500-600-700”), daty ISO, adresy WWW i e-maile zostają bez zmian.

**Zasady polskiej typografii w reklamie** (narzędzie stosuje większość automatycznie):
- cudzysłów „polski” — dolny otwierający, górny zamykający; w cudzysłowie zagnieżdżonym »…«;
- myślnik = półpauza „–” ze spacjami; zakres = półpauza bez spacji (10–20 zł, pon.–pt.);
- dywiz „-” tylko w wyrazach złożonych (biało-czerwony) i przy -50% (minus w cenie bywa dywizem
  lub znakiem minus „−”);
- jednoliterowe spójniki i przyimki nie zostają na końcu wiersza (twarda spacja);
- liczba i jednostka/waluta w jednym wierszu; tysiące grupowane spacją (od 5 cyfr; 4 cyfry bez spacji —
  „5000 zł”, ale konsekwentnie w całym tekście);
- procent: „10%” (zapis przymiotnikowy „10-procentowy”); RJP dopuszcza „10 %” — wybierz jeden zapis;
- liczebniki porządkowe z kropką („3. miejsce”), daty bez końcówek („2 maja”, nie „2-go maja”);
- wielokropek jako jeden znak; po wielokropku kończącym zdanie nie dawaj kropki.

## 7. Przepis główny: redakcja tekstu klienta krok po kroku

```bash
# 0. kopia robocza
cp tekst-klienta.txt v1.txt
# 1. styl
copy-styl v1.txt > uwagi-styl.txt; copy-styl v1.txt --json > styl-v1.json
# 2. czytelność (cel z briefu)
czytelnosc v1.txt --cel b2c --zdania
# 3. przepisz → v2.txt (konkret, czasowniki, „Ty”, krótsze zdania, bez frazesów)
copy-styl v2.txt; czytelnosc v2.txt --cel b2c
# 4. ton marki
copy-ton v2.txt --cel przyjazny-swobodny --zdania
# 5. poprawność językowa (LanguageTool, usługa na porcie 8010)
copy-sprawdz v2.txt
# 6. prawo
copy-claimy v2.txt --kanal www
# 7. typografia i publikacja
typografia-pl v2.txt > gotowy.txt
```

Raport dla klienta: tabela „przed/po” (ocena stylu, FOG-PL, klasa, ton, liczba uwag językowych i prawnych)
z plików `--json` — pokazuje wartość redakcji liczbami.

## 8. Zasady redakcji tekstu sprzedażowego (ściąga)

1. **Jedna myśl w zdaniu**, średnio 10–15 słów, przeplataj krótkie (3–6) z dłuższymi.
2. **Czasownik zamiast rzeczownika** (realizujemy → robimy; dokonać zakupu → kupić).
3. **Konkret zamiast przymiotnika** (wysoka jakość → stal nierdzewna 304; szybko → w 24 h).
4. **„Ty” zamiast „my”**: korzyść klienta w każdym akapicie; „my” tylko jako dowód („140 firm”).
5. **Strona czynna** (kto to robi?).
6. **Bez asekuracji** („staramy się” → „robimy”; „w miarę możliwości” → termin).
7. **Bez frazesów** — każdy zastąp faktem, liczbą, przykładem albo usuń.
8. **Słowa znane odbiorcy** (Zipf ≥ 3,5 w B2C; terminy branżowe tylko z wyjaśnieniem).
9. **Akapity ≤ 60 słów**, śródtytuły co 150–300 słów, listy dla 3+ elementów.
10. **Ton zgodny z marką**, emocje adekwatne do kategorii.
11. **Jeden wykrzyknik** (w CTA) albo żaden; bez wersalików.
12. **Typografia polska** na końcu (po wszystkich zmianach treści).

## 9. Integracja z innymi programami serwera

- `copy-analiza` (skill `copywriting`) — szybki przegląd: FOG-PL, wypełniacze, anglicyzmy, CTA, frazy SEO,
  title/meta; `copy-sprawdz` — LanguageTool pl-PL; `copy-szablon` — formuły.
- `synonimy`, `kolokacje`, `odmiana` (skill `copy-slowo`) — zamienniki dla uwag `copy-styl` i `czytelnosc`.
- `vale` (skill `vale`) — gdy marka ma przewodnik stylu w YAML i potrzebna jest kontrola w CI repozytorium.
- `languagetool` (skill `languagetool`) — tryb wiersza poleceń i reguły; `harper-cli` — gramatyka EN.
- `fog-pl` (skill `narzedzia-tekstu-pl`) — sama miara FOG-PL ze spaCy.
- `typograf` — typograf-cli (sierotki, cudzysłowy) w potokach Node; `typografia-pl` robi więcej dla polszczyzny.
- `bielik` — lokalne przepisanie tekstu w innym tonie (potem sprawdź tym skillem).

## 10. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `copy-styl` wskazuje poprawne „w przypadku” | reguła słownikowa | oceń kontekst; reguły marki w `--reguly` |
| powtórzenie nazwy produktu wskazane | celowe (SEO, karta produktu) | zostaw; `--okno 15` zmniejsza czułość |
| rejestr „pot.” przy zwykłym słowie | słowo ma potoczne znaczenie w ≥ 60% znaczeń | sprawdź `synonimy SŁOWO` — znaczenia |
| `czytelnosc` liczy nagłówki jako zdania | wiersze bez kropek to osobne jednostki | oceniaj akapity; nagłówki osobno (`copy-naglowki`) |
| klasa Jasnopisu różni się od jasnopis.pl | przybliżenie z FOG-PL | używaj do porównań wersji |
| `copy-ton`: „złość” w neutralnym tekście | model emocji trenowany na tweetach | patrz na sentyment i profil tonu, emocje jako tło |
| `copy-ton` długo (5–10 s) | ładowanie modeli | `--bez-tonu`; łącz warianty w jeden plik (`--warianty`) |
| `typografia-pl` psuje JSON/CSV | twarde spacje w danych | `--bez sierotki,jednostki,tysiace` albo nie stosuj do danych |
| `copy-sprawdz` kod 3 | usługa LanguageTool nie odpowiada | `systemctl status danaco-nexus-languagetool` (nie restartuj bez zgody) |

## 11. Checklista „gotowe do publikacji”

- [ ] `copy-styl` ≥ 85/100, bez urzędowości i frazesów, perspektywa „Ty” ≥ „my”.
- [ ] `czytelnosc` spełnia cel odbiorcy (FOG-PL ≤ 9 B2C / ≤ 12 B2B), akapity ≤ 60 słów.
- [ ] `copy-ton --cel …` → TRAFIA; emocje i wartości adekwatne do kategorii.
- [ ] `copy-sprawdz` bez błędów (nazwy własne pomijasz świadomie).
- [ ] `copy-claimy` bez wag wysokich (albo z dowodami i informacjami wymaganymi prawem).
- [ ] `typografia-pl` zastosowana na końcu.

## 12. Licencje

Modele: HerBERT sentiment (Voicelab, CC BY 4.0), bardsai twitter-emotion-pl-base (CC BY 4.0),
cardiffnlp twitter-roberta-base-sentiment-latest (CC BY 4.0), SamLowe roberta-base-go_emotions (MIT),
MMLW (sdadas, Apache-2.0); Słowosieć/plWordNet-emo — licencja plWordNet (komercyjnie dozwolone);
textstat (MIT), wordfreq (Apache-2.0, dane CC BY-SA 4.0), Morfeusz 2 (BSD), spaCy (MIT) + pl_core_news_lg (GPL-3.0 —
używany lokalnie jako narzędzie, bez rozpowszechniania).
