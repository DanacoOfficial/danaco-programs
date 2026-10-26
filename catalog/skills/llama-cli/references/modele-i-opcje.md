---
skill: llama-cli
danaco-id: danaco-id-0038
program: llama-cli
plik: references/modele-i-opcje.md
temat: "Modele GGUF na dysku, czasy i pamięć na CPU, opcje generowania llama-cli 0.5"
---

# Modele i opcje llama-cli

## Kiedy czytać ten plik

Gdy wybierasz model do zadania, szacujesz czas i pamięć albo dobierasz opcje generowania
(temperatura, prompt systemowy, prompt z pliku, rozumowanie).

## Modele tekstu na dysku (stan 10.10.2026)

| Plik | Model | Rozmiar | Uwagi |
|---|---|---|---|
| `modele/tekst/bielik-11b-v3-instruct-gguf/Bielik-11B-v3.0-Instruct.Q4_K_M.gguf` | Bielik 11B v3.0 Instruct | 6,7 GB | najlepsza polszczyzna; gotowa nakładka `bielik` |
| `modele/tekst/pllum-12b-chat-2512-gguf/PLLuM-12B-chat-2512.i1-Q4_K_M.gguf` | PLLuM 12B chat | ok. 7 GB | polski model administracji; nakładka `pllum` |
| `modele/tekst/eurollm-22b-instruct-gguf/EuroLLM-22B-Instruct-2512-Q4_K_M.gguf` | EuroLLM 22B Instruct | 13,7 GB | tłumaczenia UE, ok. 24 GB RAM przy 8k kontekstu |

Ścieżki są względem `/danaco-nexus/danaco-programs/`. Modelu Bielik-Minitron 7B już nie ma na dysku —
starsze przykłady z nim kończą się błędem wczytania.

## Czas i pamięć

Pomiar 10.10.2026, Bielik 11B Q4_K_M, `-t 4 -c 512`, serwer obciążony (średnie obciążenie 56):
wczytanie i odpowiedź 8 tokenów — 27 s, przetwarzanie promptu 15,8 tokenu/s, generowanie
2,2 tokenu/s, szczytowa pamięć procesu 11,8 GB. Przy wolnym serwerze i 16 wątkach generowanie
osiąga 5–7 tokenów/s.

Szacunek: czas ≈ wczytanie (10–20 s) + tokeny promptu / tempo promptu + `-n` / tempo generowania.
Odpowiedź 200 tokenów modelem 11B to od pół minuty do półtorej minuty.

## Opcje generowania

| Opcja | Znaczenie |
|---|---|
| `-sys TEKST`, `-sysf PLIK` | prompt systemowy (rola, styl, język odpowiedzi) |
| `-p TEKST`, `-f PLIK` | prompt użytkownika; z pliku bez kłopotów z cudzysłowami |
| `-n N` | limit tokenów odpowiedzi (domyślnie bez limitu) |
| `-c N` | kontekst; `0` (domyślnie) bierze maksimum z modelu i zajmuje dużo pamięci |
| `--temp X` | temperatura (domyślnie 0,8); 0,2–0,4 dla faktów, 0,7–0,9 dla tekstów kreatywnych |
| `--seed N` | powtarzalność przy tej samej temperaturze |
| `-rea on\|off\|auto` | rozumowanie w modelach, które je mają |
| `--jinja` | szablon rozmowy z modelu (domyślnie włączony) |
| `-t N` | wątki; na współdzielonym serwerze 4–8 i `nice -n 10` |

Opcji `-no-cnv` w tej wersji `llama-cli` nie ma (`invalid argument`). Czyste wyjście bez banera
i statystyk daje nakładka `bielik` albo `llama-server` (JSON).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llama-cli` · danaco-id-0038 · plik `references/modele-i-opcje.md`
