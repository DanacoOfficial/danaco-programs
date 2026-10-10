---
skill: sd-cpp-serwer
danaco-id: danaco-id-0048
program: sd-cpp-serwer
plik: references/api.md
temat: "Trzy interfejsy serwera: OpenAI, AUTOMATIC1111 (sdapi) i natywne zadania sdcpp; sd_cpp_extra_args i pułapka CFG"
---

# API sd-cpp-serwer

## Kiedy czytać ten plik

Czytaj, gdy podłączasz aplikację do lokalnego generatora obrazów, wybierasz interfejs (OpenAI,
AUTOMATIC1111, natywny z zadaniami), przekazujesz parametry spoza standardu OpenAI albo zapytania
trwają dwa razy dłużej, niż powinny.

## Interfejsy

| Interfejs | Punkty | Kiedy |
|---|---|---|
| OpenAI | `POST /v1/images/generations`, `POST /v1/images/edits`, `GET /v1/models` | klient lub biblioteka mówiąca API obrazów OpenAI |
| AUTOMATIC1111 | `POST /sdapi/v1/txt2img`, `POST /sdapi/v1/img2img`, `GET /sdapi/v1/samplers` i inne punkty zgodności | narzędzia zbudowane pod WebUI; pola `steps`, `cfg_scale`, `seed` wprost |
| sdcpp (natywny) | `POST /sdcpp/v1/img_gen` (202, `poll_url`), `GET /sdcpp/v1/jobs/{id}`, `POST /sdcpp/v1/jobs/{id}/cancel`, `GET /sdcpp/v1/capabilities` | długie zadania bez trzymania połączenia, kolejka, anulowanie, pełna kontrola parametrów |

Stany zadania sdcpp: `queued`, `generating`, `completed`, `failed`, `cancelled`; wynik w
`result.images[].b64_json`. LoRA tylko w polu `lora` (znaczniki `<lora:…>` w opisie są ignorowane).
Pełna specyfikacja pól: `obraz/sd-cpp/program/src/examples/server/api.md`.

## sd_cpp_extra_args i pułapka CFG

Endpoint OpenAI nie ma pól na kroki ani CFG. Parametry natywne przekazuje blok w opisie:

```
a paper origami crane <sd_cpp_extra_args>{"sample_params":{"sample_steps":4,"guidance":{"txt_cfg":1.0}},"seed":11}</sd_cpp_extra_args>
```

Serwer wycina blok przed generowaniem. Bez `txt_cfg` działa domyślne CFG 7: pomiar 29.09.2026 —
41,4 s zamiast 22,2 s na obraz 256 px, bo każdy krok liczy się dwa razy, a model turbo nie jest do
tego przeznaczony.

## Pomiary

| Pomiar | Wynik |
|---|---|
| start z Z-Image-Turbo (10.10.2026, `-t 8`) | gotowy na `/v1/models` po kilku sekundach |
| 256 px, 4 kroki, CFG 1 — sdapi / OpenAI / zadanie sdcpp (10.10.2026, serwer obciążony) | 45,7 s / 38,0 s / 36,0 s |
| sdapi i sdcpp z tym samym ziarnem | obrazy identyczne bajt w bajt |
| OpenAI wobec sdapi z tym samym ziarnem (29.09.2026) | różnica RMSE 0,07 — inne ustawienia domyślne endpointów |
| pamięć procesu z Z-Image | około 10,4 GB przez cały czas działania |

PNG z `/sdapi/` i sdcpp zawiera parametry generowania; JPEG z API — nie.

## Bezpieczeństwo

- API nie ma uwierzytelniania: nasłuch tylko na `127.0.0.1` (domyślny `--listen-ip`); nigdy
  `-l 0.0.0.0`.
- Port z zakresu zadania (np. 18000–18999), nie domyślny 1234 — inny serwer może go zajmować.
- Po pracy zatrzymaj proces po PID; serwer trzyma model w pamięci.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sd-cpp-serwer` · danaco-id-0048 · plik `references/api.md`
