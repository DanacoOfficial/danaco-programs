---
skill: flux-kontext
danaco-id: danaco-id-0035
program: flux-kontext
plik: references/example-time-of-day-change.md
temat: "Rozpracowany przykład: słoik miodu na parapecie, zmiana pory dnia na wieczór; szkice, pomiary, błąd polecenia ogólnego i poprawka"
---

# Przykład: wieczór za oknem, słoik zostaje ciepły

## Kiedy czytać ten plik

Czytaj jako wzór pełnej pętli i jako dowód, że polecenie „zmień nastrój” psuje kadr. Wszystkie liczby z 10.10.2026, serwer obciążony (load 20–30), 8 wątków.

## Zlecenie i koncepcja

Zdjęcie słoika miodu na parapecie w świetle dnia (źródło: `assets/przyklady/zrodlo-256.png`, kadr z przykładu paczki `sd-cpp`). Rdzeń: „miód to lato zamknięte w słoiku”.
Zmiana: dzień gaśnie za oknem, a słoik zostaje jedynym ciepłym światłem. Zostaje: słoik i jego blask, parapet, okno po prawej, gładka ściana po lewej (miejsce na nagłówek).
Karta: `assets/karta-zmiany.yaml`.

## Próba 1: polecenie ogólne, 3 ziarna, 256×144, 4 kroki

`change the daylight outside the window to a deep blue evening, keep the glass jar, the warm glow inside it, the windowsill and the composition unchanged`

Plansza (oryginał i ziarna 1–3): `assets/przyklady/plansza-szkicow-ogolnych.jpg`. Czas 66–81 s na ziarno (trzy procesy naraz).

| Ziarno | zmienione% | stale_zmienione% (lewe 30% kadru) | ir | clip |
|---|---|---|---|---|
| 1 | 99,7 | 100,0 | −1,04 | 0,258 |
| 2 | 99,7 | 100,0 | −0,79 | 0,300 |
| 3 | 99,7 | 100,0 | −0,90 | 0,253 |

Oko (pytania z `quality-criteria.md`): we wszystkich trzech kadr jest zalany granatem, ściana i słoik ciemnieją do niemal jednolitej plamy, blask miodu zgasł. Pytanie 2 i 5: nie, to nie jest ten sam
obraz i światło nie jest spójne. CLIP wszystkich trzech jest w normie (0,25–0,30), bo napis „deep blue evening” się zgadza; miara zgodności z opisem **nie wykryła wady**, wykryło ją oko.
Wniosek: polecenie o nastroju bez wskazania, co zostaje oświetlone, przemalowuje całość.

## Próba 2: poprawione polecenie, guidance 2, 384×224, ziarno 2

`make it early evening: the sky outside the window turns dusky blue, the room stays softly lit and warm, the honey keeps glowing; keep the glass jar, the windowsill, the wall and the composition unchanged`
(`scripts/warianty.sh … --ziarna 2 --rozmiar 384x224 --opcje "--guidance 2"`, 114 s.)

Plansza: `assets/przyklady/plansza-poprawka-ziarno-2.png`. Okno jest granatowe, słoik i jego blask są wyraźnie ciepłe i zachowane (idea „jedyne ciepłe światło”), parapet jest. Wada: pokój zrobił się niemal czarny,
a ściana, którą miał zostać (miejsce na nagłówek), prawie zniknęła w ciemności. Miary: zmienione 99,7%, stałość lewej części 100% zmienione (po zmianie pory dnia to oczekiwane), ir −1,37, clip 0,296.
Ir spadło mimo lepszego obrazu: opis wyniku „warm lit room” nie zgadza się z ciemnym pokojem, więc **ir pokazuje tu rozbieżność z opisem, nie jakość**.

## Co z tego wynika

1. Zmiana pory dnia jest zmianą globalną: `zmienione%` i `--stale` są bezużyteczne i oceniasz okiem. Do ochrony miejsca na tekst używaj opisu („the wall stays softly lit by warm light”).
2. Dwie zmiany na raz w jednym poleceniu („za oknem granat” i „pokój ciepły”) model ważył w stronę ciemności. Następny krok: trzecia próba z jawnym światłem ściany albo wieczór nałożony maską okna
   na oryginał (`comfyui`, `iopaint`), gdy pokój ma zostać pikselowo.
3. Ocena zawsze dwuetapowa: oko znalazło obie wady, CLIP żadnej, ir tylko pośrednio.
4. Na zajętym serwerze 3 szkice równolegle to 66–81 s każdy; pojedynczy 384×224 przy guidance 2 to 114 s.
5. Obie próby: nie było potrzeby finału 512 px, dopóki nie zgadza się koncepcja.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flux-kontext` · danaco-id-0035 · plik `references/example-time-of-day-change.md`
