---
name: python-lektor-openvoice
description: "OpenVoice V2 (MyShell) na CPU — zmiana barwy głosu gotowego nagrania na barwę z próbki (konwerter barwy): treść, język i rytm zostają z nagrania źródłowego, barwa pochodzi z wzorca; zapis 22,05 kHz mono. Polecenie python-lektor-openvoice ze skryptem references/openvoice_barwa.py. Sięgaj, gdy pada „ujednolić barwę lektora”, „nadać nagraniu głos z próbki”, „ten sam głos dla nagrań z różnych silników TTS”. To nie syntezator tekstu: lektor z tekstu — lektor-audio8, lektor-moss-nano, lektor-omnivoice (skill lektor-audiocpp), piper, python-lektor-f5."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# OpenVoice V2 — barwa głosu z próbki na gotowe nagranie

## 1. Do czego

Konwerter barwy: bierze nagranie mowy (np. polski lektor z `piper`, `lektor-audio8`, `python-lektor-f5`) i próbkę głosu
docelowego, a zwraca to samo nagranie z barwą wzorca. Treść, język i rytm zostają ze źródła. Kilka próbek wzorca daje
uśrednioną barwę. Model wczytuje się raz dla wszystkich plików. Zmiana barwy tylko za zgodą osoby, do której głos należy.

## 2. Wywołanie

```bash
S=/danaco-nexus/danaco-programs/katalog/skille/python-lektor-openvoice/references/openvoice_barwa.py
python-lektor-openvoice "$S" --zrodlo lektor.wav --wzor probka.wav --wyjscie wynik.wav
python-lektor-openvoice "$S" --zrodlo a.wav b.wav --wzor p1.wav p2.wav --katalog wyniki/ --tau 0.3
python-lektor-openvoice "$S" --zrodlo lektor.wav --wzor probka.wav --wyjscie wynik.wav --zapisz-wzor barwa.pth
python-lektor-openvoice "$S" --zrodlo inne.wav --wzor - --wektor-wzoru barwa.pth --wyjscie inne-barwa.wav
```

| Opcja | Znaczenie |
|---|---|
| `--zrodlo` | nagranie (nagrania) do zmiany barwy |
| `--wzor` | próbka głosu docelowego, 5–30 s czystej mowy (kilka = średnia); `-` przy `--wektor-wzoru` |
| `--wyjscie` / `--katalog` | plik wyniku (jedno źródło) albo katalog wyników (wiele źródeł, nazwy jak źródła) |
| `--tau` | 0,1–1,0 (domyślnie 0,3): wyżej mniej artefaktów, ale mniejsze podobieństwo |
| `--zapisz-wzor`, `--wektor-wzoru` | zapis i ponowne użycie wektora barwy (`.pth`) |

Próba środowiska: `python-lektor-openvoice -c "import openvoice"`. Sprawdzone 2026-10-02: nagranie 3,5 s w ok. 1 s,
na kontach agent i danaco-nexus.

## 3. Środowisko i pułapki

- Interpreter: Python 3.12 środowiska konwersji głosu (`/danaco-nexus/danaco-programs/dzwiek/konwersja-glosu/srodowisko`, torch 2.14+cpu,
  librosa 0.10.2) z kodem OpenVoice (`/danaco-nexus/danaco-programs/dzwiek/lektor/openvoice/program`) w `PYTHONPATH`; model
  `/danaco-nexus/danaco-programs/modele/lektor/openvoice-v2/converter`.
- Skrypt tworzy konwerter bez znaku wodnego wavmark (wersja OpenVoice 74a1d14 kończy się wtedy `TypeError`, a wavmark
  pobiera model z sieci) — używaj skryptu ze skilla, nie przykładów z dokumentacji OpenVoice.
- Wzorzec z szumem albo muzyką przenosi zakłócenia do wyniku; tnij próbkę do czystej mowy.

## 4. Powiązane

Skill `lektor-audiocpp` (synteza z tekstu z klonem głosu), `piper`, `python-lektor-f5`, skill `awatary-portretowe`.
