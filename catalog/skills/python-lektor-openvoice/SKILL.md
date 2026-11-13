---
name: python-lektor-openvoice
description: "OpenVoice V2 (konwerter barwy) na CPU zmienia barwę głosu gotowego nagrania na barwę z próbki wzorca: treść, język i rytm zostają ze źródła, a zapis jest mono 22,05 kHz. Polecenie python-lektor-openvoice uruchamia scripts/openvoice_barwa.py, który wczytuje model raz dla wielu plików, uśrednia kilka wzorców i zapisuje wektor barwy do ponownego użycia. Używaj, gdy trzeba ujednolicić barwę lektora z różnych silników TTS, nadać nagraniu głos z próbki, przetworzyć serię nagrań jednym głosem albo wyrównać barwę po sklejeniu nagrań. To nie jest syntezator tekstu: lektora z tekstu dają piper, python-lektor-f5, python-lektor-chatterbox i python-lektor-voxcpm."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0525
  program: python-lektor-openvoice
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "OpenVoice V2"
---

# python-lektor-openvoice

Konwerter barwy bierze nagranie mowy (na przykład polskiego lektora z `piper` albo `python-lektor-f5`)
i próbkę głosu docelowego, a zwraca to samo nagranie z barwą wzorca. Treść, język i rytm zostają
ze źródła, więc to narzędzie do ujednolicania barwy, nie do czytania tekstu. Zmieniaj barwę tylko za
zgodą osoby, do której głos należy.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-lektor-openvoice` → `/danaco-nexus/danaco-programs/bin/python-lektor-openvoice` (interpreter Python 3.12 z torch 2.14 CPU) |
| model | `/danaco-nexus/danaco-programs/models/lektor/openvoice-v2/converter` |
| kod OpenVoice | `/danaco-nexus/danaco-programs/audio/lektor/openvoice/program` (w `PYTHONPATH` nakładki) |
| skrypt | `scripts/porownaj-barwe.py` | po konwersji: różnica długości źródła i wyniku oraz mediana F0 źródła, wzorca i wyniku (uruchamiany przez `python-dzwiek`) |
| `scripts/openvoice_barwa.py` |
| czas | nagranie 8 s w około 3 s (ładowanie modelu liczone osobno) |
| zapis | WAV 22,05 kHz mono |

Interpreter wołaj przez nakładkę `python-lektor-openvoice`, nie dowiązaniem: środowisko szuka `pyvenv.cfg`
obok wywołanego pliku, więc dowiązanie gubi pakiety.

## Wywołanie i opcje

```bash
python-lektor-openvoice $SKILL_DIR/scripts/openvoice_barwa.py --zrodlo lektor.wav --wzor probka.wav --wyjscie wynik.wav
```

| Opcja | Znaczenie |
|---|---|
| `--zrodlo` | nagranie (nagrania) do zmiany barwy |
| `--wzor` | próbka głosu docelowego, 5–30 s czystej mowy; kilka próbek daje uśrednioną barwę; `-` przy `--wektor-wzoru` |
| `--wyjscie` / `--katalog` | plik wyniku (jedno źródło) albo katalog wyników (wiele źródeł, nazwy jak źródeł) |
| `--tau` | 0,1–1,0 (domyślnie 0,3): wyżej mniej artefaktów, ale mniejsze podobieństwo |
| `--zapisz-wzor`, `--wektor-wzoru` | zapis i ponowne użycie wektora barwy (`.pth`), bez liczenia go za każdym razem |

Skrypt tworzy konwerter bez znaku wodnego wavmark: wersja OpenVoice z tego środowiska kończy się wtedy
błędem `TypeError`, a wavmark pobierałby model z sieci. Używaj skryptu z paczki, nie przykładów z dokumentacji OpenVoice.

## Koncepcja zmiany barwy

Konwerter zmienia barwę, nie wymowę ani rytm: wynik jest tak dobry jak źródło i wzorzec. Wybierz wzorzec czysty, 5–30 s jednej osoby,
sprawdź go skryptem oceny, zrób test na jednym nagraniu 8 s i dopiero potem serię z zapisanym wektorem barwy. Banały do
ominięcia: wzorzec z muzyką w tle, próbka krótsza niż 5 s, `--tau` ustawione bez porównania. Szczegóły: `references/pattern-and-evaluation.md`.

## Przepisy

Dane wejściowe pochodzą z próbek modelu F5 (polska mowa, 24 kHz, około 7 s), które leżą na serwerze.

### Zmiana barwy jednego nagrania

```bash przepis
# limit: 600
P=/danaco-nexus/danaco-programs/models/lektor/f5tts-pl-marek/samples
python-lektor-openvoice $SKILL_DIR/scripts/openvoice_barwa.py --zrodlo $P/sample_deszcz.wav --wzor $P/sample_szymborska.wav --wyjscie wynik.wav 2>/dev/null
soxi -r wynik.wav
soxi -c wynik.wav
# oczekiwane: 22050
# oczekiwane: 1
```

### Zapis wektora barwy i użycie go bez próbki

```bash przepis
# limit: 600
P=/danaco-nexus/danaco-programs/models/lektor/f5tts-pl-marek/samples
python-lektor-openvoice $SKILL_DIR/scripts/openvoice_barwa.py --zrodlo $P/sample_deszcz.wav --wzor $P/sample_szymborska.wav --wyjscie a.wav --zapisz-wzor barwa.pth 2>/dev/null
python-lektor-openvoice $SKILL_DIR/scripts/openvoice_barwa.py --zrodlo $P/sample_mickiewicz2.wav --wzor - --wektor-wzoru barwa.pth --wyjscie b.wav 2>/dev/null
test -s barwa.pth && test -s b.wav && echo wektor-uzyty
# oczekiwane: wektor-uzyty
```

Wektor barwy liczy się raz; kolejne partie nagrań dostają dokładnie tę samą barwę.

### Seria nagrań do katalogu i uśrednianie wzorców

```bash przepis
# limit: 600
P=/danaco-nexus/danaco-programs/models/lektor/f5tts-pl-marek/samples
python-lektor-openvoice $SKILL_DIR/scripts/openvoice_barwa.py --zrodlo $P/sample_deszcz.wav $P/sample_lokomotywa.wav --wzor $P/sample_szymborska.wav $P/sample_pan_tadeusz.wav --katalog wyniki --tau 0.5 2>/dev/null
ls wyniki
# oczekiwane: sample_deszcz.wav
# oczekiwane: sample_lokomotywa.wav
```

### Wiele źródeł bez katalogu kończy się błędem

```bash przepis
# limit: 600
P=/danaco-nexus/danaco-programs/models/lektor/f5tts-pl-marek/samples
python-lektor-openvoice $SKILL_DIR/scripts/openvoice_barwa.py --zrodlo $P/sample_deszcz.wav $P/sample_lokomotywa.wav --wzor $P/sample_szymborska.wav --wyjscie x.wav 2>&1 | grep -o 'wymaga --katalog' || true
# oczekiwane: wymaga --katalog
```

### Kontrola próbki wzorca miarami

```bash przepis
sox -n -r 22050 -c 1 wzorzec.wav synth 8 sine 200 vol 0.01
bash $SKILL_DIR/scripts/ocena-dzwieku.sh wzorzec.wav mowa || echo "kod=$?"
# oczekiwane: rodzaj: mowa
# oczekiwane: RMS ponizej -30 dBFS
# oczekiwane: kod=1
```

Przepis sprawdza skrypt oceny na sztucznej, zbyt cichej próbce; przy prawdziwym wzorcu uwagi oznaczają, że próbkę trzeba poprawić
przed konwersją.

### Pomiar zmiany barwy

```bash przepis
# limit: 600
Z=/danaco-nexus/danaco-programs/models/lektor/kokoro-82m/samples/af_heart_0.wav
W=/danaco-nexus/danaco-programs/models/lektor/f5tts-pl-marek/samples/sample_szymborska.wav
OMP_NUM_THREADS=4 nice -n 19 python-lektor-openvoice $SKILL_DIR/scripts/openvoice_barwa.py --zrodlo $Z --wzor $W --wyjscie wynik.wav 2>/dev/null | tail -n 1 | cut -c1-5
OMP_NUM_THREADS=4 nice -n 19 python-dzwiek $SKILL_DIR/scripts/porownaj-barwe.py $Z $W wynik.wav 2>/dev/null
# oczekiwane: czas
# oczekiwane: roznica dlugosci: 0.004 s
# oczekiwane: odleglosc F0 wyniku od wzorca
```

Kobiecy głos z próbek Kokoro (F0 około 197 Hz) po konwersji na wzorzec męski ma F0 około 132–135 Hz (kolejne konwersje różnią się o kilka herców). Tabela pomiarów:
`references/pattern-and-evaluation.md`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wynik z szumem lub muzyką w tle | wzorzec z zakłóceniami przenosi je do wyniku | tnij próbkę do czystej mowy 5–30 s |
| barwa za mało podobna | `--tau` za wysokie albo za krótka próbka | obniż `--tau` do 0,2–0,3, dodaj drugi wzorzec |
| artefakty, metaliczny dźwięk | `--tau` za niskie | podnieś do 0,5–0,7 |
| `TypeError` przy tworzeniu konwertera | przykład z dokumentacji OpenVoice z włączonym znakiem wodnym | skrypt z paczki (konwerter bez wavmark) |
| `pyvenv.cfg` / brak pakietów | wywołanie przez dowiązanie do interpretera | nakładka `python-lektor-openvoice` |
| wynik 22,05 kHz, a potok chce 48 kHz | stała częstotliwość konwertera | `sox wynik.wav -r 48000 wynik48.wav` |

Konwerter zmienia barwę, nie wymowę ani tempo: błędy czytania źródła zostają w wyniku, więc najpierw popraw
nagranie wejściowe (kontrola ASR `whisperx`), potem zmieniaj barwę.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/pattern-and-evaluation.md` | dobór próbki wzorca, kontrola wyniku miarami i długością, dobór `--tau` |
| `scripts/ocena-dzwieku.sh` | kontrola próbki wzorca, źródła i wyniku: poziom, przesterowanie, cisza (rodzaj `mowa`) |
| `scripts/porownaj-barwe.py` | po konwersji: różnica długości źródła i wyniku oraz mediana F0 źródła, wzorca i wyniku (uruchamiany przez `python-dzwiek`) |
| `scripts/openvoice_barwa.py` | każda zmiana barwy: jedno nagranie, seria, zapisany wektor barwy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-openvoice` · danaco-id-0525 · plik `SKILL.md`
