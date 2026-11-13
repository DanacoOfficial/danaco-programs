---
name: python-lektor-f5
description: "Lektor po polsku modelem F5-TTS „Marek” (męski głos, F5-TTS v1 dostrojony na około 60 minutach polskiej mowy) na CPU, offline: synteza z próbki referencyjnej, jej dokładnej transkrypcji i tekstu, wsad akapitów z jednym wczytaniem modelu (scripts/lektor_f5.py), zapis 24 kHz mono. Używaj, gdy pada lektor F5, głos Marek, męski polski lektor o spokojnej prozodii do narracji, zapowiedzi lub e-learningu albo trzeci silnik TTS do porównania. Wymaga liczb i skrótów zapisanych słownie, zdań dłuższych niż kilka słów i speed 0,85. Szybki szkic to piper, klon cudzej barwy to python-lektor-chatterbox, głos z opisu to python-lektor-voxcpm."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0523
  program: python-lektor-f5
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "f5-tts 1.1.22"
---

# python-lektor-f5

F5-TTS syntezuje mowę metodą dopasowania przepływu: z próbki głosu, jej transkrypcji i tekstu do przeczytania
tworzy spektrogram mel, a wokoder Vocos zamienia go na falę 24 kHz. Model „Marek” to angielski F5-TTS
dostrojony na około 60 minutach polskiej mowy (1845 nagrań). Działa lokalnie na CPU, bez sieci.

## Kiedy F5, a kiedy inny silnik

Sięgaj po F5, gdy potrzebny jest męski polski głos lektorski o spokojnej, czytającej prozodii albo trzeci
silnik do porównania barwy. Jakość dźwięku jest wysoka (Audiobox PQ 8,04–8,06 wobec 7,44 czystego Pipera).

| Zamiast F5, gdy… | Narzędzie | Dlaczego |
|---|---|---|
| szybki szkic, komunikaty, długie teksty pod presją czasu | `piper` | RTF 0,07 wobec 5–6 |
| głos konkretnej osoby (za jej zgodą) | `python-lektor-chatterbox`, `python-lektor-voxcpm` | „Marek” nie przenosi obcej barwy |
| głos kobiecy | `piper`, `python-lektor-chatterbox`, `python-lektor-voxcpm` | jw. |
| emocja, ekspresja | `python-lektor-chatterbox` (`exaggeration`) | F5 przenosi tylko styl próbki |
| ujednolicenie barwy gotowych nagrań | `python-lektor-openvoice` | konwerter barwy |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-lektor-f5` → `/danaco-nexus/danaco-programs/bin/python-lektor-f5` (interpreter Python 3.12) |
| pakiety | `f5-tts` 1.1.22, `vocos`, torch CPU |
| model | `/danaco-nexus/danaco-programs/models/lektor/f5tts-pl-marek/model_205500.pt` i `vocab.txt` (alfabet polski) |
| próbki modelu | `…/f5tts-pl-marek/samples/sample_{lokomotywa,pan_tadeusz,szymborska,deszcz,mickiewicz2}.wav` (24 kHz, około 7 s) |
| wokoder | `charactr/vocos-mel-24khz` w pamięci HF (`HF_HOME`), działa offline |
| szybkość | zdanie 5 s audio: około 33 s przy `--nfe 16`, około 41 s razem z ładowaniem przy `--nfe 8` |

Uruchamiaj z `OMP_NUM_THREADS=8 nice -n 19 timeout …`: proces zajmuje około 8 rdzeni. Wołaj nakładkę
`python-lektor-f5`, nie dowiązanie do interpretera (dowiązanie gubi pakiety).

## Pięć warunków poprawnego wyniku

Skrypt `scripts/lektor_f5.py` spełnia warunki 1–3; warunki 4–5 dotyczą tekstu.

1. `torchaudio.load` podmienione na `soundfile` — w tym środowisku wczytywanie przez `torchcodec` nie działa.
2. Konfiguracja `F5TTS_v1_Base`. Stara `F5TTS_Base` wczytuje się bez błędu, ale daje bełkot (ASR: „Dzięki za oglądanie!”):
   brak błędu przy wczytaniu nie dowodzi zgodności architektury, zawsze kontroluj wynik ASR.
3. `--speed 0.85`. F5 szacuje długość wyniku z proporcji liter do długości próbki; przy 1,0 zdanie „Dzień dobry,
   zapraszamy do sklepu Danaco…” zgubiło „Dzień dobry”. Gdy ASR nie słyszy początku lub końca, obniż do 0,8.
4. Liczby, skróty i symbole słownie — słownik modelu to litery. „Ul. Kwiatowa 12, tel. 600 100 200, cena 49,99 zł”
   wychodzi jako bełkot, zapisane słownie dobrze. Do rozwinięcia liczb służy `num2words`, do podglądu wymowy
   `espeak-ng -v pl -q --ipa`.
5. Akapit dłuższy niż kilka słów. „Witamy w Danaco.” dało 0,83 s nieczytelnego dźwięku; zdania 10–20 słów wychodzą
   poprawnie, krótkie hasła łącz z sąsiednim zdaniem.

Do tego dokładna transkrypcja próbki (`--ref-text`): model wyrównuje ją z dźwiękiem, a próbki modelu same
zawierają niedokładności, więc podawaj tekst, który faktycznie brzmi w nagraniu.

## Koncepcja nagrania

Rodzaj nagrania wyznacza ustawienia: narracja (`--pauza` 0,6–0,8 s), zapowiedź (0,3–0,4 s), e-learning (`--speed` 0,8). Próbka stylu
przenosi nastrój. Test na jednym zdaniu z `--nfe 8` poprzedza całość. Banały do ominięcia: te same tempo i pauza dla zapowiedzi
i narracji, liczby cyframi, wysyłka całości bez próby. Szczegóły: `references/text-preparation-and-evaluation.md`.

## Przepisy

Przepisy używają `--nfe 8`, żeby skrócić czas; do pracy właściwej zostaw domyślne 16.

### Jedno zdanie

```bash przepis
# limit: 400
OMP_NUM_THREADS=4 nice -n 10 python-lektor-f5 $SKILL_DIR/scripts/lektor_f5.py --nfe 8 -o zamowienie.wav --tekst "Zamówienie numer sto dwadzieścia trzy zostało wysłane dwudziestego września. Dziękujemy za zakupy!" 2>&1 | grep -E '^(zapisano|\[0\])'
soxi -r zamowienie.wav
soxi -c zamowienie.wav
# oczekiwane: zapisano zamowienie.wav
# oczekiwane: 24000
# oczekiwane: 1
```

Plik 24 kHz mono 16 bit, głośność około -18,5 LUFS, tło około -93 dBFS.

### Wiele akapitów, model wczytany raz

```bash przepis
# limit: 600
printf '%s\n' "Pierwszy akapit narracji, kilkanaście słów, liczby zapisane słownie dla pewności wymowy." "Drugi akapit jest osobnym wierszem pliku i ma podobną długość jak pierwszy akapit." > akapity.txt
OMP_NUM_THREADS=4 nice -n 10 python-lektor-f5 $SKILL_DIR/scripts/lektor_f5.py --nfe 8 --plik akapity.txt -o narracja.wav --pauza 0.5 2>&1 | grep -E '^zapisano'
ls narracja*.wav
# oczekiwane: zapisano narracja.wav
# oczekiwane: narracja_001.wav
```

Akapity zapisują się też osobno (`narracja_000.wav`, …). Gdy jeden wyjdzie źle, popraw tekst, wygeneruj tylko ten wiersz
(`--tekst`) i sklej `sox narracja_00*.wav calosc.wav`. Minuta mowy to 6–7 minut pracy przy `--nfe 16` na spokojnym serwerze.

### Własna próbka wymaga transkrypcji

```bash przepis
python-lektor-f5 $SKILL_DIR/scripts/lektor_f5.py --ref obca.wav --tekst "Dzień dobry." -o x.wav 2>&1 | grep -o 'własna próbka wymaga --ref-text' || true
# oczekiwane: własna próbka wymaga --ref-text
```

Poprawne wywołanie: `--ref gosia.wav --ref-text "Dokładna transkrypcja próbki." --tekst "…"`. Model przenosi tempo, intonację
i nastrój próbki, więc patetyczna próbka (`sample_pan_tadeusz.wav` z transkrypcją „Litwo! Ojczyzno moja! ty jesteś jak zdrowie…”)
daje patetyczną narrację. Klon cudzego głosu wyłącznie za zgodą jego właściciela; barwa obcych głosów przesuwa się
w stronę „Marka”, o czym decyduje pomiar F0 z `references/verification-and-comparison.md`.

### Rozwinięcie liczb, kwot, dat i skrótów przed syntezą

```bash przepis
printf 'Ul. Kwiatowa 12, tel. 600 100 200, cena 49,99 zł. Zamówienie wysłano 20 września, otwarte do godz. osiemnaście.\n' > tekst.txt
python3 $SKILL_DIR/scripts/przygotuj-tekst.py tekst.txt akapity.txt 2>&1
cat akapity.txt
# oczekiwane: nierozwiniete: godz.
# oczekiwane: czterdzieści dziewięć złotych dziewięćdziesiąt dziewięć groszy
# oczekiwane: dwudziestego września
```

Skrypt nie wymaga bibliotek (zwykły `python3`), więc działa przed ładowaniem modelu. Skrót `godz.` zostawia i zgłasza, bo jego odmiana
zależy od zdania.

### Ocena nagrania miarami (próba na tonie testowym)

```bash przepis
sox -n -r 24000 -c 1 ton.wav synth 2 sine 220 vol 0.9
bash $SKILL_DIR/scripts/ocena-dzwieku.sh ton.wav mowa || echo "kod=$?"
# oczekiwane: rodzaj: mowa
# oczekiwane: RMS powyzej -16 dBFS
# oczekiwane: kod=1
```

Przepis sprawdza sam skrypt oceny na sztucznym, zbyt głośnym nagraniu; przy lektorze użyj go na pliku z syntezy.

### Kontrola nagrania wobec tekstu

```bash przepis
printf 'Dzień dobry, zamówienie numer sto dwadzieścia trzy zostało wysłane dwudziestego września.\n' > tekst.txt
printf 'Dzień dobry. Zamówienie numer 123 zostało wysłane 20 września.\n' > asr.txt
python3 $SKILL_DIR/scripts/przygotuj-tekst.py asr.txt asr-slownie.txt 2>&1
python3 -I $SKILL_DIR/scripts/kontrola-asr.py tekst.txt asr-slownie.txt
printf 'Zamówienie numer sto zostało wysłane.\n' > zle.txt
python3 -I $SKILL_DIR/scripts/kontrola-asr.py tekst.txt zle.txt || echo "kod=$?"
# oczekiwane: WER: 0.000
# oczekiwane: brak w ASR: ['dzień', 'dobry'
# oczekiwane: kod=1
```

`asr.txt` pochodzi z `whisperx` (polecenie w `references/verification-and-comparison.md`); skrypt nie ładuje modeli,
więc kontrola trwa ułamek sekundy.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ImportError: TorchCodec is required…` | `torchaudio.load` w F5 | skrypt z paczki (podmiana na `soundfile`) |
| bełkot, ASR zmyśla zdania | `model='F5TTS_Base'` | `F5TTS_v1_Base` |
| `TypeError` przy `model_type=` | nieaktualna karta modelu | parametr nazywa się `model=` |
| brak pierwszych słów | długość szacowana za krótko | `--speed 0.85`, w razie potrzeby 0.8 |
| fragmenty z cyframi i skrótami niezrozumiałe | słownik bez cyfr i symboli | zapis słowny |
| krótkie hasło jako szum | za krótki akapit | co najmniej około 10 słów |
| `LocalEntryNotFoundError` dla `charactr/vocos-mel-24khz` | inne `HF_HOME` w sesji | `. /etc/profile.d/51-danaco-cache.sh` |
| dowiązanie do interpretera działa bez pakietów | szukanie `pyvenv.cfg` obok pliku | nakładka `python-lektor-f5` |

Model bazowy wielojęzyczny leży w `/danaco-nexus/danaco-programs/models/lektor/f5-tts/F5TTS_v1_Base`
(`model_1250000.safetensors` i `vocab.txt`); wczytaj go przez `F5TTS(model="F5TTS_v1_Base", ckpt_file=…, vocab_file=…)`
zamiast wag „Marek”, gdy potrzebny jest klon głosu w innym języku (RTF około 2,6 na CPU).

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/przygotuj-tekst.py` | przed każdą syntezą: liczby, kwoty, daty, telefony i skróty słownie, podział na akapity do `--plik` |
| `references/text-preparation-and-evaluation.md` | rodzaje nagrań (tempo, pauza), zakres skryptu przygotowania tekstu, ocena nagrania miarami |
| `scripts/ocena-dzwieku.sh` | po syntezie: poziom, przesterowanie, cisza na początku i końcu (rodzaj `mowa`) |
| `scripts/lektor_f5.py` | każda synteza: zdanie, wsad akapitów, własna próbka; opcje `--tekst`, `--plik`, `-o`, `--ref`, `--ref-text`, `--speed`, `--nfe`, `--seed`, `--pauza` |
| `scripts/kontrola-asr.py` | po kontroli ASR: słowa brakujące i nadmiarowe oraz WER tekstu wobec transkrypcji (kod 1 po przekroczeniu progu) |
| `references/verification-and-comparison.md` | kontrola ASR i pomiar F0 wyniku, wybór liczby kroków, porównanie silników na jednym tekście |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-f5` · danaco-id-0523 · plik `SKILL.md`
