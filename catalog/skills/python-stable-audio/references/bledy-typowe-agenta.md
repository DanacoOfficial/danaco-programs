---
skill: python-stable-audio
danaco-id: danaco-id-0528
program: python-stable-audio
plik: references/bledy-typowe-agenta.md
temat: "Błędy typowe agenta przy muzyce i efektach z Stable Audio: czego model zwykle nie robi i jak to naprawić"
---

# Błędy typowe agenta

## Kiedy czytać ten plik

Czytaj przed pierwszym generowaniem i przed oddaniem pliku. Każdy punkt to błąd, który agent robi z głowy, bez tej paczki.

| # | Błąd | Dlaczego szkodzi | Zamiast tego |
|---|---|---|---|
| 1 | Pierwszy opis idzie od razu do generowania („calm piano music”) | wynik jest poprawny i anonimowy; zastosowanie i nastrój nie są wyrażone | karta brzmienia, trzy kierunki, opis ze strukturą (`references/koncepcja-brzmienia.md`) |
| 2 | Uruchomienie CLI bez `--model`, `--duration`, `--device cpu` | domyślny `medium` nie istnieje na dysku, a domyślne 120 s liczy się przez wiele minut | zawsze `--model small-music` albo `small-sfx`, `--device cpu`, `--duration`, `--seed` |
| 3 | Opis po polsku | zgodność CLAP 0,15 wobec 0,32 po angielsku | opis po angielsku, nazwy instrumentów i gatunków wprost |
| 4 | Efekt dźwiękowy modelem `small-music` | CLAP efektów 0,17 wobec 0,45 z `small-sfx` | efekty tylko `small-sfx` |
| 5 | Wokal w opisie („vocals”, „singing”) | mamrotanie bez słów | piosenka: `acestep-ace-synth`; tu opis bez słów o śpiewie |
| 6 | Opis „w stylu <tytuł lub wykonawca>” | model nie rozpoznaje nazw, a opis staje się szumem | cechy brzmienia: instrumenty, tempo, nastrój, produkcja |
| 7 | `--cfg-scale` powyżej 1 i prompt negatywny | model jest destylowany: przy cfg 3 było 542 próbki obcięte; przy cfg 1 prompt negatywny jest ignorowany | cfg 1; niechciane cechy usuwasz przez opisanie pożądanych („dry”, „sparse”) |
| 8 | Więcej kroków „dla jakości” | modele są destylowane do 8 kroków; więcej kroków nie poprawia, a kosztuje czas | `--steps 8` |
| 9 | Wybór wariantu „na słuch” z jednego ziarna | rozrzut między ziarnami jest większy niż wpływ opisu (CLAP 0,505–0,579 dla jednego opisu) | 3–6 ziaren, miary, dwa najlepsze porównaj |
| 10 | Zamówione tempo uznane za dotrzymane | model nie liczy taktów | `tempo_bpm` z `miary.py`; długość pętli i montaż z zmierzonego |
| 11 | Pętla z „seamless loop” w opisie | słowa nie dają pętli; wynik ma początek i koniec | zamówienie o 3 s więcej i `scripts/petla.py`, pomiar `szew_skok` |
| 12 | Podkład pod lektora z melodią i gęstym środkiem | konkuruje z mową | „sparse, quiet, no melody”, `podklad-pod-mowe.py`, odstęp ≥ 12 dB |
| 13 | Dźwięk 120 s „od razu” | wiele minut procesora na obciążonym serwerze; ewentualny zły kierunek kosztuje wszystko | krótkie warianty 6–10 s, potem przedłużenie wybranego |
| 14 | Ocena Audiobox porównywana między muzyką a efektami | średnie są nieporównywalne | porównuj warianty tego samego zastosowania |
| 15 | Mastering przed wyborem wariantu | wyrównana głośność ukrywa różnice | wybór na surowych, mastering po wyborze |
| 16 | Dżingiel lub efekt z ciszą z przodu i ogonem | opóźnia reakcję, klika przy odtwarzaniu | `dostawa.sh … dzingiel` albo `efekt-ui` |
| 17 | WAV float przekazany dalej bez konwersji | narzędzia bez obsługi 32-bit float czytają go błędnie, `soxi` ostrzega o nagłówku | po masteringu WAV 24-bit (`dostawa.sh`) |
| 18 | Kilka wariantów przez kilka wywołań CLI | każde wczytuje model 3,3 GB od nowa | `scripts/generuj.py` albo `seria-wariantow.sh`, jedno wczytanie |
| 19 | Dźwięk marki generowany „na pamięć” przy każdym użyciu | model daje wariacje, nie ten sam dźwięk | wybrany plik archiwizuj; dokładną powtarzalność daje `python-dawdreamer` |
| 20 | Bez zapisu ziarna i opisu | wariantu nie da się odtworzyć ani poprawić tym samym zestawem | karta brzmienia z modelem, opisem, ziarnem, długością |

## Wzór: słaby i dobry opis zlecenia

Zlecenie: „muzyka pod lektora w filmie o pasiece”.

- **Słabo**: `relaxing background music for a honey video` (CLAP niski, brak rdzenia, brak tempa, brak informacji o głosie).
- **Dobrze**: rdzeń „ciepło lata zamknięte w słoiku, głos lektora ma być jedyną melodią”, kierunek „ciepło wnętrza”, opis
  `soft felt piano, warm airy pad, brushed drums very light, sparse, quiet, 72 BPM, C major, intimate close-mic room, leaves room for a voice`,
  zamówienie 6 s ×3 ziarna, miara odstępu w miksie.

## Wzór: pętla

- **Słabo**: generuje 8 s, zapętla `ffmpeg -stream_loop`, na styku słychać klik i „od nowa” wejście.
- **Dobrze**: zamawia 4 takty + 3 s przy zmierzonym tempie, `petla.py`, `szew_skok` ≤ 3, `szew_poziom_db` w ±2.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-stable-audio` · danaco-id-0528 · plik `references/bledy-typowe-agenta.md`
