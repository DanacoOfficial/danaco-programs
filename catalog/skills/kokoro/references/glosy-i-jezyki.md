---
skill: kokoro
danaco-id: danaco-id-0502
program: kokoro
plik: references/glosy-i-jezyki.md
temat: "54 głosy Kokoro według języka i płci, kody języków, dobór głosu do zastosowania, jakość języków innych niż angielski"
---

# Głosy i języki Kokoro

Kiedy czytać ten plik: gdy wybierasz głos albo język nagrania i przygotowujesz próbki do wyboru dla
klienta.

## Kody języków

`a` angielski USA, `b` angielski UK, `e` hiszpański, `f` francuski, `h` hindi, `i` włoski,
`p` portugalski (Brazylia), `j` japoński, `z` chiński. Polskiego nie ma. Kod podajesz `-l` w poleceniu
albo `lang_code` w `KPipeline`; musi zgadzać się z pierwszą literą głosu.

## Głosy

| Język | Kobiece | Męskie |
|---|---|---|
| angielski USA | `af_heart`, `af_bella`, `af_nicole`, `af_sarah`, `af_sky`, `af_nova`, `af_alloy`, `af_aoede`, `af_jessica`, `af_kore`, `af_river` | `am_michael`, `am_adam`, `am_echo`, `am_eric`, `am_fenrir`, `am_liam`, `am_onyx`, `am_puck`, `am_santa` |
| angielski UK | `bf_emma`, `bf_isabella`, `bf_alice`, `bf_lily` | `bm_george`, `bm_daniel`, `bm_fable`, `bm_lewis` |
| hiszpański | `ef_dora` | `em_alex`, `em_santa` |
| francuski | `ff_siwis` | — |
| włoski | `if_sara` | `im_nicola` |
| portugalski (BR) | `pf_dora` | `pm_alex`, `pm_santa` |
| hindi | `hf_alpha`, `hf_beta` | `hm_omega`, `hm_psi` |
| japoński | `jf_alpha`, `jf_gongitsune`, `jf_nezumi`, `jf_tebukuro` | `jm_kumo` |
| chiński | `zf_xiaobei`, `zf_xiaoni`, `zf_xiaoxiao`, `zf_xiaoyi` | `zm_yunjian`, `zm_yunxi`, `zm_yunxia`, `zm_yunyang` |

Pliki głosów: `/danaco-nexus/danaco-programs/models/lektor/kokoro-82m/voices/*.pt`.

## Dobór

| Zastosowanie | Głosy na start |
|---|---|
| reklama, produkt, energia | `af_heart`, `af_bella`, `am_michael` |
| narracja spokojna, prezentacja firmowa | `bf_emma`, `bm_george` |
| komunikat techniczny, instrukcja | `am_adam`, `af_sarah` |
| wersje językowe krótkich komunikatów | `ff_siwis`, `if_sara`, `pf_dora`, `ef_dora` |

Zawsze przygotuj 2–3 próbki tego samego zdania (głos × tempo, `references/api-kpipeline.md`) i daj
klientowi do wyboru w MP3. Głosy nieangielskie mają mniej danych treningowych i brzmią mniej
naturalnie — do materiałów premium porównaj z `python-lektor-voxcpm`.

## Czasy (01.10.2026, CPU, obciążony serwer)

| Wywołanie | Dźwięk | Czas |
|---|---|---|
| `kokoro -m ff_siwis -l f` — zdanie francuskie | 3,7 s | 3,3 s |
| `kokoro -m pf_dora -l p` — zdanie portugalskie | 2,0 s | 3,1 s |
| API po wczytaniu modelu (0,7 s) — dwa akapity angielskie | 7,2 s | 1,2 s |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kokoro` · danaco-id-0502 · plik `references/glosy-i-jezyki.md`
