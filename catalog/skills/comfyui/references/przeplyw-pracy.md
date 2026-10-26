---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/przeplyw-pracy.md
temat: "Przepływ pracy nad obrazem w ComfyUI od briefu do wyniku: etapy, decyzje, budżet czasu i zapis receptury"
---
# Przepływ pracy

## Kiedy czytać ten plik

Sięgnij po ten plik na początku każdego zadania z generowaniem obrazu, żeby ułożyć kolejność prac i budżet czasu. Na CPU jeden obraz to minuty,
więc błędna kolejność kosztuje godziny.

## Etapy

| Etap | Co robisz | Wynik | Czas |
|---|---|---|---|
| 0. Brief | cel obrazu, odbiorca, format, miejsce użycia, tekst do dołożenia, rzeczy zakazane | akapit w 5 zdaniach | minuty |
| 1. Koncepcja | rdzeń, kierunki różniące się ideą, test koncepcji (`references/koncepcja-obrazu.md`) | 3–5 kierunków po jednym zdaniu | minuty |
| 2. Scena i prompt | idea na scenę: podmiot, kadr, światło, wolna przestrzeń (`references/prompty.md`) | plik kierunków `.tsv` | minuty |
| 3. Szkice | `scripts/szkice.py`: każdy kierunek w 2 ziarnach, 576 × 320 lub 384 × 384 | plansza | 3 min na szkic |
| 4. Wybór | oglądasz planszę, wybierasz kierunek i ziarno, notujesz karty koncepcji | decyzja z uzasadnieniem | minuty |
| 5. Dopracowanie | iteracja promptu na tym samym ziarnie (po jednej zmianie), potem finał lub powiększenie | obraz finałowy | 3–10 min na próbę |
| 6. Kontrola | `scripts/kontrola-obrazu.sh`, oglądanie w 100% (`references/kryteria-jakosci.md`) | werdykt | minuty |
| 7. Obróbka | wycięcie tła, kadr, tekst, formaty WWW (`references/integracje.md`) | pliki do wdrożenia | minuty |
| 8. Zapis | `receptury.jsonl`, karta koncepcji, sprzątanie, zatrzymany serwer | kompletny pakiet dla klienta | minuty |

## Budżet czasu (Z-Image Turbo, 8 wątków)

- szkic 576 × 320: 2,5–4 min; plansza 4 kierunków po 2 ziarna to 8 szkiców, ok. 25–30 min;
- finał 512 × 512 lub 864 × 480: 4–8 min;
- cały obraz od briefu do pliku: 1–2 godziny pracy zegarowej przy rozsądnej liczbie prób.

Powiedz klientowi, ile prób zmieści się w terminie, zanim obiecasz „kilka wariantów”.

## Decyzje na każdym etapie

1. **Ile kierunków?** Cztery o różnych ideach; mniej to zgadywanie, więcej to czas bez wartości.
2. **Ile ziaren na kierunek?** Dwa na szkice; trzecie tylko wtedy, gdy oba nie pokazują idei, a prompt wydaje się dobry.
3. **Co zmieniać w iteracji?** Jedną rzecz naraz (kadr, światło, jedno słowo); zmiana kilku rzeczy nie mówi, co zadziałało.
4. **Kiedy finał?** Gdy wybrany szkic ma ideę i kompozycję. Szczegóły dopracuje powiększenie `img2img`, a kompozycji ono nie naprawi.
5. **Kiedy przerwać?** Dwie iteracje bez poprawy to znak, że problem leży w koncepcji lub kadrze, nie w słowach.

## Receptura

Z każdym obrazem zapisz: prompt, ziarno, rozmiar, liczbę kroków, `denoise`, graf i czas (`--receptura receptury.jsonl` dla `comfy.py uruchom`, a
`szkice.py` robi to samo). Ten sam graf, prompt, ziarno i rozmiar odtwarzają obraz; to samo ziarno w innym rozmiarze daje inną scenę.

## Serwer

Jeden serwer, port z puli zadania, jeden proces generowania naraz (`comfy.py start`). Po pracy `comfy.py stop` i usunięcie plików próbnych (`rm`);
wyniki trwałe kopiuj do katalogu projektu, bo katalog zadania znika.

## Lista kontrolna przed oddaniem

- [ ] kierunki różniły się ideą, a wybór jest uzasadniony zdaniem;
- [ ] wynik obejrzany w 100% i na miniaturze (kryteria jakości spełnione);
- [ ] `receptury.jsonl`, karta koncepcji i pliki wynikowe przekazane razem;
- [ ] klient wie, że to koncept wygenerowany, nie zdjęcie ani dowód;
- [ ] serwer zatrzymany, katalog zadania posprzątany.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/przeplyw-pracy.md`
