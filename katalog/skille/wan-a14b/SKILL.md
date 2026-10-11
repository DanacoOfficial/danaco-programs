---
name: wan-a14b
description: "Generuje wideo z opisu po angielsku modelem Wan 2.2 T2V A14B na CPU, bez GPU i bez sieci: dwaj eksperci GGUF Q4_K_M (wysoki i niski szum), 4-krokowa destylacja lightx2v, CFG 1, sd-cpp w trybie vid_gen. Polecenie jest zainstalowane i opisane na podstawie dokumentacji modelu i nakładki, ale generowania nie mierzono: czas klipu to prognoza z audytu (1–1,5 h przy 4 krokach, 30–40 GB RAM). Używaj, gdy liczy się jakość ruchu ponad czas i jest godzina na klip; szybkie ujęcia robi fastwan, klipy poziome w minutach ltx-video."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie wan-a14b, CPU, prognoza 30–40 GB RAM; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1304
  program: wan-a14b
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "Wan 2.2 T2V A14B Q4_K_M, lightx2v 4 kroki"
---

# wan-a14b

`wan-a14b` to nakładka na `sd-cli -M vid_gen` (stable-diffusion.cpp) z kompletem Wan 2.2 T2V A14B: dwa modele GGUF Q4_K_M po 9,6 GB (ekspert wysokiego szumu liczy początek próbkowania,
ekspert niskiego szumu — koniec), VAE Wan 2.1, enkoder tekstu umt5-xxl Q8_0 i dwie LoRA lightx2v rank 64, które skracają próbkowanie do 4 kroków na eksperta bez prowadzenia CFG.
Model ma wyższą jakość ruchu i szczegółu niż 5B (`fastwan`), ale każdy krok kosztuje wielokrotnie więcej.

**Stan wiedzy:** polecenie, pliki modelu i parametry są sprawdzone statycznie (pomoc, komplet plików, odrzucenie błędnego wywołania). Generowania na tym serwerze nie uruchamiano, więc żadnego czasu ani pamięci nie
zmierzono; liczby w tej paczce to prognoza z audytu z 10.10.2026. Przy pierwszym klipie zanotuj czas i pamięć (`references/prognoza-i-porownanie.md`).

## Na tym serwerze

| Element | Wartość |
|---|---|
| polecenie | `wan-a14b -p "opis" -o film.webm [-W 512 -H 320] [--video-frames 33] [--fps 16] [--seed 1]`; każda opcja `sd-cli` po poleceniu zastępuje domyślną |
| domyślnie | 512 × 320, 33 klatki, 16 kl./s, 4 kroki na eksperta, euler, CFG 1, flow shift 3, flash attention, `-t 16` (zmienna `WAN_WATKI`) |
| reguły wymiarów | boki wielokrotność 16, klatki `4n+1` (5, 9, 17, 25, 33) |
| modele | `modele/wideo/wan2.2-t2v-a14b/` (oba GGUF, `wan_2.1_vae.safetensors`, `loras/`), enkoder `modele/wideo/enkodery/umt5-xxl-encoder-Q8_0.gguf` |
| pamięć | prognoza 30–40 GB RAM; jeden klip naraz |
| czas | prognoza z audytu: 1–1,5 h przy 4 krokach i klipie 33 klatek (bez destylacji 4–7 h) — niezmierzone |
| wynik | WebM VP8, tyle klatek, ile `--video-frames` |

## Kiedy wan-a14b, a kiedy inny program

| Zadanie | Program |
|---|---|
| najwyższa jakość ruchu z opisu, czas nie gra roli | **wan-a14b** |
| szybka próba, ujęcie ze zdjęcia startowego, pion | `fastwan` (17 klatek 352 × 640 w 185 s, zmierzone) |
| klip poziomy 2–4 s w minutach | `ltx-video` (49 klatek 512 × 320 w 142 s przy małym obciążeniu, zmierzone) |
| mówiąca głowa | `python-awatar-musetalk` i pokrewne |

## Pułapki

- Opis tylko po angielsku; polski daje przypadkowy obraz.
- Model ładuje się z dysku przy każdym wywołaniu; jeden klip naraz i `free -g` przed startem: dwa procesy dyfuzyjne kończą się brakiem pamięci.
- Z CFG 1 ujemny opis nic nie zmienia; ruch i kamerę opisz w prompcie.
- Klip trwa godzinę: uruchamiaj go w tle (`nohup`, `nice -n 10`, `timeout`) i z jednym zdarzeniem w ujęciu; próbę kierunku zrób najpierw w `fastwan`.
- Tylko tryb tekst na wideo; ze zdjęcia startowego robi `fastwan`.

## Przepisy

### Przepis 1: ściągawka

```bash przepis
wan-a14b --help > pomoc.txt
grep -c 'WAN_WATKI' pomoc.txt
# oczekiwane: 1
```

### Przepis 2: brak opisu ujęcia

```bash przepis
wan-a14b -o film.webm 2> blad.txt || echo "kod=$?"
cat blad.txt
# oczekiwane: kod=2
# oczekiwane: podaj opis ujecia opcja -p
```

### Przepis 3: komplet plików modelu

```bash przepis
M=/danaco-nexus/danaco-programs/modele/wideo
for p in wan2.2-t2v-a14b/Wan2.2-T2V-A14B-HighNoise-Q4_K_M.gguf wan2.2-t2v-a14b/Wan2.2-T2V-A14B-LowNoise-Q4_K_M.gguf wan2.2-t2v-a14b/wan_2.1_vae.safetensors enkodery/umt5-xxl-encoder-Q8_0.gguf; do
  test -s "$M/$p" && echo "ok $(basename "$p")"
done
# oczekiwane: ok Wan2.2-T2V-A14B-HighNoise-Q4_K_M.gguf
# oczekiwane: ok umt5-xxl-encoder-Q8_0.gguf
```

### Przepis 4: klip 2 s w tle

```bash przepis-bez-uruchomienia
# powód: godzinny klip i 30–40 GB pamięci; generowania nie mierzono, uruchom go ręcznie w tle i zanotuj czas
WAN_WATKI=16 nohup nice -n 10 timeout 28800 wan-a14b -p "A red fox walks slowly through a snowy birch forest at dawn, soft golden light, camera tracks sideways" -o lis.webm --seed 1 -v > dziennik.txt 2>&1 &
"$SKILL_DIR/scripts/kontrola-klipu.sh" lis.webm
```

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/kontrola-klipu.sh` | po klipie: liczba klatek, ruch, skoki jasności i werdykt |
| `scripts/plansza-klatek.sh` | gdy chcesz obejrzeć klip jako planszę klatek narzędziem Read |
| `references/prognoza-i-porownanie.md` | gdy planujesz czas i pamięć klipu, wybierasz między wan-a14b, fastwan i ltx-video albo mierzysz pierwszy klip |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wan-a14b` · danaco-id-1304 · plik `SKILL.md`
