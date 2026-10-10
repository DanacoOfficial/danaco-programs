---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/diagnoza.md
temat: "Diagnoza ComfyUI: objaw, przyczyna i naprawa przy starcie serwera, grafach, pamięci i wynikach"
---
# Diagnoza

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy serwer nie startuje, `POST /prompt` zwraca błąd, zadanie wisi albo wynik jest zły.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `PermissionError … program/temp` przy starcie | brak flag katalogów, uruchomienie bez nakładki | `comfyui` z `/danaco-nexus/danaco-programs/bin` albo `comfy.py start` |
| `Failed to initialize database` | brak `--database-url` | nakładka ustawia bazę; serwer działa dalej bez trwałej bazy |
| `node_errors` po `POST /prompt` (serwer odpowiada kodem 400, klient wypisuje `BŁĄD node_errors: …` i kończy z kodem 1) | literówka w nazwie modelu, brak wejścia, zły typ | `modele TYP` i `wezel KLASA`, poprawa grafu; błąd widać w sekundach |
| zadanie kończy się `error`, pętla czeka wiecznie | czekanie na `completed` zamiast `status_str` | `status.status_str` (`success` lub `error`) |
| `size mismatch … x_pad_token` | niezgodność wersji ComfyUI i węzła GGUF | w tej instalacji węzeł jest poprawiony; po aktualizacji ComfyUI-GGUF sprawdź poprawkę |
| `No module named 'triton'` w logu | węzeł SAM3 z ComfyUI-RMBG wymaga GPU | nieszkodliwe; reszta węzłów działa |
| `unable to create file … .cnr-id` | ComfyUI-Manager chce pisać w `.git` węzłów (tylko do odczytu) | nieszkodliwe |
| RMBG: brak modeli (`/models/rmbg` puste) | modele nie są dołączone | `rembg` poza ComfyUI |
| serwer zajmuje dziesiątki GB | model w pamięci w całości | jeden serwer naraz; po pracy `comfy.py stop` |
| `pkill -f main.py` zabija też powłokę | wzorzec pasuje do wiersza poleceń powłoki | `kill` po numerze z `server.pid` |
| obraz inny po zmianie rozmiaru | to samo ziarno w innym rozmiarze daje inną scenę | wybrany szkic powiększaj `img2img`, nie generuj ponownie |
| obraz „plastikowy”, bez tekstury | zbyt wysoki `denoise` w img2img lub zbyt agresywny prompt | `denoise` 0,3–0,45 przy powiększeniu |
| bardzo wolno | serwer obciążony, 32 wątki torch | `OMP_NUM_THREADS=8`, szkice 384–576 px |
| `Prompt executed in …` mimo błędu | komunikat oznacza koniec zadania | status z `/history` |

## Kolejność diagnozy

1. `curl -s 127.0.0.1:PORT/system_stats` — czy serwer żyje.
2. `tail -20 KATALOG/server.log` — ostatnie komunikaty i błędy.
3. `curl -s 127.0.0.1:PORT/queue` — czy zadanie czeka lub trwa.
4. `curl -s 127.0.0.1:PORT/history/ID | jq '.[].status'` — status i komunikaty wykonania.
5. Graf przez `comfy.py uruchom --sucho` — czy podmiany trafiły w właściwe węzły.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/diagnoza.md`
