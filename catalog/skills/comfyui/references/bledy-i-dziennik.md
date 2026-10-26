---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/bledy-i-dziennik.md
temat: "Typowe błędy ComfyUI (brak modelu w ścieżce, niezgodny węzeł, pamięć, cichy błąd enkodera) i diagnoza z odpowiedzi API oraz z dziennika serwera"
---
# Błędy przepływów i diagnoza z dziennika

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `POST /prompt` zwraca `node_errors`, zadanie kończy się `error`, wisi albo kończy się `success`, a obraz jest zły. Objawy startu serwera są w `references/diagnoza.md`.

## Trzy miejsca, w których widać błąd (od najszybszego)

| Gdzie | Kiedy | Co zawiera |
|---|---|---|
| odpowiedź na `POST /prompt` (HTTP 400, `node_errors`) | po sekundach, bez liczenia | zła nazwa modelu, brak wejścia, zły typ wartości, nieistniejąca klasa |
| `/history/ID`, `status.status_str = error`, `status.messages` (`execution_error`) | w trakcie liczenia | wyjątek w węźle: `node_id`, `exception_message`, ślad |
| `server.log` w katalogu zadania | zawsze | ostrzeżenia, które nie przerywają zadania (np. brak pliku mmproj) i pełny ślad |

Kolejność diagnozy: `przeplyw.py sprawdz GRAF` (bez wysyłania), potem odpowiedź API, potem `przeplyw.py dziennik server.log` (rozpoznaje znane wzorce i podaje przyczynę i naprawę).

```bash
python3 "$SKILL_DIR/scripts/przeplyw.py" dziennik "$COMFYUI_KATALOG/server.log"
# - linia 212: Can't find mmproj file for 'Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf' …
#   przyczyna i naprawa: enkoder Qwen2.5-VL bez pliku mmproj o pasującej nazwie obok: …
```

## Tablica: objaw, przyczyna, naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `value_not_in_list` dla `unet_name`, `clip_name`, `model_name` | nazwa spoza listy serwera; literówka, albo model leży poza katalogami, które serwer przeszukuje | `GET /models/TYP`; dla powiększania, LoRA i enkodera Qwen dodaj ścieżki (`assets/extra-model-paths-wzor.yaml`) |
| lista `upscale_models` albo `loras` pusta, choć pliki leżą w `modele/` | katalog instalacji ma puste foldery; `modele/obraz/powiekszanie` nie jest w konfiguracji ścieżek | `--extra-model-paths-config` (`comfy.py start --modele-dodatkowe`) |
| `invalid_input_type`, `Failed to convert an input value to a INT` | wartość złego typu w `ustaw` (tekst zamiast liczby) | popraw pole; `przeplyw.py parametry` pokazuje typ obecnej wartości |
| `required_input_missing` | węzeł bez wymaganego wejścia po ręcznej edycji grafu | `comfy.py wezel KLASA` pokazuje wymagane wejścia |
| `missing_node_type` lub klasa nieistniejąca | graf z innej wersji ComfyUI albo z własnymi węzłami, których tu nie ma | znajdź odpowiednik w rdzeniu: `curl /object_info` i szukaj nazwy; nie instaluj węzłów w katalogu programu (tylko do odczytu) |
| węzeł `LoadImage` z nazwą spoza listy | plik nie został wgrany do `input/` | `obrazy` w planie kolejki wgrywa plik przez `/upload/image`; sama ścieżka bezwzględna nie działa |
| `size mismatch`, `mat1 and mat2 shapes cannot be multiplied` | enkoder lub VAE od innego modelu (np. VAE FLUX z Qwen), rozmiar obrazu niepodzielny przez 16 | zestawy: Z-Image: `Qwen3-4B` typ `lumina2` + `ae.safetensors`; Qwen: `Qwen2.5-VL` typ `qwen_image` + `qwen_image_vae.safetensors`; rozmiary 512, 576, 320, 384 |
| zadanie `success`, a edycja Qwen ignoruje obraz | brak pliku mmproj pasującego do enkodera | `references/edycja-qwen.md`: dowiązania pod pasującymi nazwami; w `server.log` ma być `Using mmproj` |
| `DefaultCPUAllocator: not enough memory`, proces `Killed` | za mało pamięci: drugi serwer, model Qwen (kilkadziesiąt GB) obok Z-Image, zbyt duży obraz | jeden serwer; `POST /free` z `unload_models` między różnymi modelami; zmniejsz `megapixels`; sprawdź wolną pamięć w `/system_stats` przed startem |
| zadanie w kolejce od kwadransa, nic się nie dzieje | przed nim liczy się ciężkie zadanie albo serwer czeka na wczytanie modelu | `GET /queue`: czy `queue_running` ma inne zadanie; zadanie czekające usuniesz `POST /queue` |
| `Address already in use` | port zajęty przez inny serwer | port z puli zadania, powyżej 20000 |
| `status: success`, ale obraz czarny albo jednolity | VAE niezgodny z modelem albo zły typ enkodera | `scripts/kontrola-obrazu.sh` wskaże `USZKODZONY`; porównaj zestaw modeli z tabelą wyżej |
| ten sam obraz po zmianie ziarna | graf bez `KSampler.seed` w podmianie, albo zadanie wzięte z pamięci podręcznej | ziarno w polu `seed` próbnika (`ziarno` w planie); zmień też `filename_prefix` |
| prefiks pliku bez przyrostka ziarna, nadpisane wyniki | ten sam `filename_prefix` | `nazwa` w planie lub przyrostek `_sZIARNO` z `comfy.py` |

## Błędy, które nie przerywają zadania

Ostrzeżenia w `server.log` są jedyną wskazówką, że wynik będzie zły, a status zostanie `success`. Po każdej nowej konfiguracji (nowy model, nowy enkoder, nowa ścieżka) przeczytaj dziennik od startu:
`grep -n -i "error\|warn\|can't find\|missing" server.log`. Ostrzeżenie o `torch.jit` i `FutureWarning` jest szumem; linie z `Error:` i `Can't find` nie są.

## Pamięć i czas w liczbach (ten serwer, 125 GB RAM)

| Zestaw | RAM | Uwaga |
|---|---|---|
| Z-Image Turbo Q8 + enkoder Qwen3-4B + VAE | ok. 11 GB | model domyślny |
| Qwen-Image-Edit Q4_K_M + enkoder Qwen2.5-VL + LoRA | kilkadziesiąt GB | nie łącz z równoległym serwerem Z-Image |
| sieć powiększająca (HAT, kafelki) | kilka GB | pamięć nie rośnie z rozmiarem obrazu |
| start serwera | ok. 2 GB do pierwszego zadania | czas 12–111 s zależnie od obciążenia procesora |

Serwer zatrzymuj po własnym PID (`comfy.py stop`, `kill` z `server.pid`, `trap` w skrypcie); nigdy `pkill` po nazwie, bo trafia w cudze procesy i usługi.

## Powiązane

`references/rest-i-websocket.md` (kształt błędów w API), `references/diagnoza.md` (start serwera, uprawnienia), `references/bledy-typowe-agenta.md` (błędy pracy, nie techniki).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/bledy-i-dziennik.md`
