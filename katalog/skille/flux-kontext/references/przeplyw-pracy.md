---
skill: flux-kontext
danaco-id: danaco-id-0035
program: flux-kontext
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do pliku finalnego: koncepcja zmiany, 2–3 warianty w małej rozdzielczości, ocena, wybór, finał; budżet czasu na CPU"
---

# Przepływ pracy

## Kiedy czytać ten plik

Czytaj na początku każdej edycji, której wynik trafi do klienta. Przepływ jest taki sam dla koloru koła i dla portretu; różni się tym, ile trzeba oglądać.

## Kolejność

| # | Krok | Wynik | Czas (serwer obciążony) |
|---|---|---|---|
| 0 | Wybór programu: `references/wybor-programu.md` | decyzja flux-kontext / sd-cpp / comfyui / magick | minuta |
| 1 | Koncepcja zmiany: listy „zostaje” i „zmienia się”, 3 kierunki, test: `references/koncepcja-zmiany.md` | `karta-zmiany.yaml` | 5 min myślenia |
| 2 | Oryginał do rozmiaru roboczego: `magick zdjecie.png -resize 256x144! zrodlo.png` (wielokrotność 16 po obu bokach, proporcje oryginału) | `zrodlo.png` | sekundy |
| 3 | 2–3 warianty szkicu: `scripts/warianty.sh` (256 px, 4 kroki, ziarna 1 2 3) | `plansza.png` | 2–4 min każdy, kolejno |
| 4 | Ocena: oko (Read na planszy, potem na każdym wariancie osobno) i miara: `scripts/ocena-edycji.sh` | tabela, wybór | 1–2 min |
| 5 | Jedna poprawka polecenia na tym samym ziarnie, jeśli wybrany wariant ma jedną wadę | nowy szkic | 2–4 min |
| 6 | Finał: wybrane ziarno i polecenie, 384–512 px, 8 kroków | `wynik.png` | 4–8 min |
| 7 | Ocena finału jak w kroku 4, zestawienie `scripts/porownanie.sh`, karta zmiany uzupełniona o ziarno | pakiet dla klienta | 2 min |

## Decyzje na każdym etapie

- **Po kroku 3.** Jeśli trzy warianty różnią się tylko szczegółem, a wszystkie mają tę samą wadę, to wada jest w poleceniu, nie w ziarnie. Zmień polecenie, nie generuj kolejnych ziaren.
- **Po kroku 4.** Wybierasz według pytań z `references/kryteria-jakosci.md` w podanej kolejności. Dwa kolejne nieudane szkice oznaczają zły wybór programu albo za dużą zmianę: rozbij ją na dwie
  edycje lub przejdź na maskę (`comfyui`, `iopaint`).
- **Przed krokiem 6.** Finał kosztuje 4–8 razy więcej niż szkic. Jeżeli oryginał jest mały (poniżej 512 px po dłuższym boku), finał w 512 px niczego nie wnosi poza czasem.
  Zdjęcie większe niż 512 px: edycja w 512 px i powiększenie `realesrgan` lub nałożenie zmiany maską na oryginał.
- **Seria edycji.** Wynik poprzedniej edycji jest wejściem następnej. Każdy krok ocenia się osobno; przy kolejnych edycjach drobne artefakty mogą się sumować, więc po każdej oglądaj wynik. Wracaj do oryginału
  i łącz zmiany w jednym poleceniu dopiero, gdy każda z osobna działa.

## Budżet i bezpieczeństwo serwera

Jeden proces to 12–14 GB RAM i do 16 wątków. Na zajętym serwerze zawsze `KONTEXT_WATKI=8`, `nice -n 10` i `free -g` przed startem (potrzeba co najmniej 16 GB dostępnych).
`scripts/warianty.sh` generuje kolejno, nie równolegle; równoległe szkice to kilka modeli naraz w pamięci i zabicie procesu przez brak pamięci.
Typowy budżet zlecenia: 3 szkice + 1 poprawka + 1 finał = 5 generowań, 15–30 minut.

## Co wynosisz z przepływu

Plik finalny, oryginał, zestawienie obok siebie, karta zmiany z ziarnem i poleceniem. Ten sam plik, parametry i ziarno dają ten sam wynik, więc klient może poprosić o wariant „to samo, ale…”.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flux-kontext` · danaco-id-0035 · plik `references/przeplyw-pracy.md`
