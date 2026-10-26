---
skill: sd-cpp
danaco-id: danaco-id-0047
program: sd-cpp
plik: references/przeplyw-pracy.md
temat: "Przepływ pracy nad obrazem w sd-cpp: koncepcja, prompt, warianty, ocena, wybór, finał; budżet czasu, kiedy sd-cpp, a kiedy comfyui"
---

# Przepływ pracy

## Kiedy czytać ten plik

Czytaj na początku każdego zadania, w którym obraz ma trafić do klienta lub na stronę. Układa kolejność kroków, budżet czasu i kryteria przejścia dalej.
Pojedynczy obraz „na próbę” nie potrzebuje całego przepływu: wystarczy przepis 1 z `SKILL.md`.

## sd-cpp czy comfyui

Oba programy czytają te same modele z `modele/obraz`. Różni je sposób pracy, nie jakość obrazu.

| Potrzebujesz | Program | Dlaczego |
|---|---|---|
| seria wariantów z promptów, obraz z jednego polecenia, skrypt, powtarzalna receptura w metadanych PNG | `sd-cpp` | jedno wywołanie = jeden obraz, parametry zapisują się w PNG |
| Qwen-Image, FLUX.2, Chroma, SDXL, edycja `-r`, wideo, `--hires`, LoRA po `<lora:…>` | `sd-cpp` | pełny zestaw architektur i opcji stable-diffusion.cpp |
| ControlNet, IP-Adapter, maska rysowana grafem, łańcuch kilku modeli, wiele kroków w jednym zadaniu | `comfyui` | graf węzłów; sd-cpp nie łączy etapów |
| serwer HTTP z modelem w pamięci dla innych programów | `sd-cpp-serwer` | model ładuje się raz |
| zdjęcie do poprawy gotowym poleceniem | `flux-kontext` | gotowy zestaw i parametry |

Reguła kciuka: jeśli zadanie da się opisać zdaniem „weź ten opis i zrób obraz”, użyj sd-cpp. Jeśli zawiera słowa „według tego szkicu”, „w stylu tego zdjęcia”,
„w tej masce”, sięgnij po comfyui.

## Etapy

| Etap | Co robisz | Wynik | Czas |
|---|---|---|---|
| 0. Brief | cel obrazu, odbiorca, format, miejsce użycia, tekst do dołożenia osobno, rzeczy zakazane | pięć zdań | minuty |
| 1. Koncepcja | rdzeń, złoża znaczeń, cztery kierunki o różnych ideach, test (`references/koncepcja-obrazu.md`) | cztery zdania | minuty |
| 2. Scena i prompt | idea na scenę: podmiot, kadr, światło, wolna przestrzeń (`references/prompty.md`) | plik kierunków `.tsv` | minuty |
| 3. Szkice | `scripts/seria-wariantow.sh`: 4 kierunki × 2 ziarna, 512 × 288, model szybki | plansza, `receptury.tsv` | 6–10 min |
| 4. Wzrok | oglądasz planszę, potem każdy obraz osobno (narzędzie Read na PNG) | wybór z uzasadnieniem | minuty |
| 5. Pomiar | `scripts/ocena-wariantow.sh`: uszkodzenia, spokój tła, estetyka | tabela | minuty |
| 6. Dopracowanie | jedna zmiana na próbę, to samo ziarno; potem model docelowy | obraz finałowy | 1–15 min na próbę |
| 7. Powiększenie | `--hires` albo ESRGAN, nie nowe generowanie w większym rozmiarze | plik docelowy | 2–10 min |
| 8. Obróbka | tekst, wycięcie, formaty WWW w `magick` | pliki do wdrożenia | minuty |
| 9. Zapis | karta koncepcji, receptury, sprzątanie `$TMPDIR` | pakiet dla klienta | minuty |

Etapy 4 i 5 to pętla wzroku: nie przechodzisz do 6, dopóki nie obejrzysz każdego wygenerowanego obrazu własnymi oczami. `status: sukces` procesu mówi tylko,
że plik powstał, a nie że kubek ma jedno ucho (`references/bledy-typowe-agenta.md`).

## Decyzje na każdym etapie

1. **Ile kierunków?** Cztery o różnych ideach. Mniej to zgadywanie, więcej to czas bez wartości.
2. **Ile ziaren?** Dwa na szkice. Trzecie tylko wtedy, gdy oba pokazują ideę źle, a prompt jest dobry (problemem bywa kadr, nie słowa).
3. **Który model na szkice?** Najszybszy z tej samej rodziny wyglądu, co finał (`references/modele.md`, tabela doboru). Szkic w innym modelu niż finał nie zapowiada finału.
4. **Co zmieniać w iteracji?** Jedną rzecz: kadr, światło albo jedno słowo, przy tym samym ziarnie i liczbie kroków.
5. **Kiedy finał?** Gdy szkic ma ideę, kompozycję i miejsce na tekst. Model docelowy dopracuje szczegóły, kompozycji nie naprawi.
6. **Kiedy stop?** Dwie iteracje bez poprawy oznaczają błąd w koncepcji lub kadrze, a nie w słowach. Wracasz do etapu 1 lub 2.

## Budżet czasu (CPU 32 wątki, serwer współdzielony)

Czasy zmierzone są w `references/modele.md` i `references/przyklady-pasieka.md`. Plan zadania: szkice w modelu szybkim (około 1 minuty na obraz), dwie–trzy próby
dopracowania, jeden finał w modelu docelowym. Cały obraz od briefu do pliku mieści się zwykle w 30–90 minutach zegarowych; Qwen-Image jako finał dodaje
kilkanaście minut na obraz. Przed obietnicą „kilku wariantów” policz: liczba obrazów × czas z tabeli.

## Obciążenie serwera

Jeden proces dyfuzyjny naraz (`free -g`, `ps -eo pid,rss,args | grep '[s]d-cli'`). Przy pracy obok innych zadań: `nice -n 10`, `timeout`, `-t 8`. Gdy serwer jest
wolny dla Ciebie: `-t 16` (rdzenie fizyczne); `-t 32` jest wolniejsze (`references/wydajnosc-i-bledy.md`).

## Lista kontrolna przed oddaniem

- [ ] kierunki różniły się ideą, wybór uzasadniony jednym zdaniem w karcie koncepcji;
- [ ] każdy oddany obraz obejrzany w 100% i w miniaturze 20%;
- [ ] `ocena-wariantow.sh`: werdykt OK, spokojna strona tam, gdzie ma być tekst;
- [ ] napisy w obrazie sprawdzone literka po literce albo dołożone w `magick`;
- [ ] receptury (`receptury.tsv`, metadane PNG) przekazane razem z obrazem;
- [ ] klient wie, że to wizualizacja wygenerowana, nie fotografia ani dowód;
- [ ] `$TMPDIR` posprzątany, żaden proces `sd-cli` nie został w tle.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sd-cpp` · danaco-id-0047 · plik `references/przeplyw-pracy.md`
