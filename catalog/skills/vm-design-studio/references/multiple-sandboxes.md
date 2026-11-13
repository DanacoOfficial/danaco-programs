---
skill: vm-design-studio
danaco-id: danaco-id-1305
program: vm-design-studio
plik: references/multiple-sandboxes.md
temat: "Kilka piaskownic naraz"
---
<!-- Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official -->

# Kilka piaskownic naraz

Kiedy czytać ten plik: zadanie łączy rodzaje pracy (znak, jego animacja, zwiastun), deleguje część do podagentów albo masz otwartą
więcej niż jedną piaskownicę i polecenia odmawiają z komunikatem „masz kilka piaskownic”.

## Zasady

| Zasada | Szczegół |
|---|---|
| liczba | jedna praca (`--zadanie`) ma otwarte do trzech piaskownic naraz, najwyżej jedną z każdego rodzaju: grafika i strony, 3D i animacja, film |
| gniazda | każdy rodzaj ma 2 gniazda wspólne dla wszystkich ról; `danaco-official` zajmuje do 2; kolejka wedle priorytetu ról |
| ekran | każda piaskownica ma własny ekran, podgląd i limity czasu |
| identyfikacja | osobne `--zadanie` dla osobnych prac, zawsze w postaci `<8 znaków sesji>-<nazwa>` (hook zalicza tylko takie, `build-conventions.md`); przy dwóch piaskownicach jednego `--zadanie` każde polecenie dostaje `--profil` |
| ten sam rodzaj | `start` z tym samym `--zadanie` w tym samym rodzaju zwraca `juz_trwala` i niczego nie zmienia; narzędzie zmienia `zmien-profil` |
| inny rodzaj | zmiana profilu na profil innego rodzaju nie przenosi sesji; otwierasz obok drugą piaskownicę tego rodzaju |

## Przekazywanie wyników przez projekt

Piaskownice jednego agenta mogą dotyczyć tego samego projektu. Wynik jednej przekazujesz drugiej przez katalog projektu:

1. w pierwszej piaskownicy `pobierz znak.svg --do <katalog projektu>/wyniki`;
2. w drugiej plik jest w `/projekt/wyniki/znak.svg` od razu (ten sam katalog zamontowany tylko do odczytu);
3. druga piaskownica kopiuje go do `/praca` i pracuje dalej (`shell 'cp /projekt/wyniki/znak.svg /praca/'`).

`/projekt` nie jest zapisywalny, a piaskownice różnych projektów nie widzą się nawzajem, więc przekazywanie wyników między
projektami przechodzi tylko przez Twoje ręce (pobranie i ponowny `start` z innym projektem).

## Przykład: znak, animacja logo, zwiastun

| Krok | Piaskownica | Wynik w projekcie |
|---|---|---|
| 1 | `--zadanie <sesja>-marka-znak`, profil `grafika` (grafika i strony) | `wyniki/znak.svg`, warianty jednobarwne, plik roboczy |
| 2 | `--zadanie <sesja>-marka-ruch`, profil `animacja` (3D i animacja), równolegle po akceptacji znaku | kompozycja HyperFrames, `wyniki/logo-animacja.mp4` |
| 3 | `--zadanie <sesja>-marka-film`, profil `wideo` (film), z materiałem z kroku 2 w `/projekt` | projekt `.kdenlive`, `wyniki/zwiastun.mp4` |

Każda piaskownica kończy się własnym `stop`; wyniki z kroku 1 są w `/projekt` obu pozostałych od chwili `pobierz`.

## Podagenci

Podagent działa na tym samym koncie i ma ten sam identyfikator sesji, więc otwiera własną piaskownicę z własnym `--zadanie
<sesja>-<nazwa>` (ten sam przedrostek co koordynator, inna nazwa; ten sam limit gniazd roli).
Koordynator odpowiada za jakość całości: przed pokazaniem wyniku właścicielowi sam ogląda arkusz każdej piaskownicy
(`arkusz --do`, Read), nawet jeśli obejrzał go podagent. Stan obejrzeń arkuszy jest wspólny dla sesji, ale to koordynator
odpowiada za ocenę. Zleceniem dla podagenta jest piaskownica (profil, projekt, `--zadanie`), skill maszyny do przeczytania
i oczekiwany wynik w katalogu projektu; podagent nie zostawia otwartej piaskownicy po pracy.

## Zasoby

Piaskownice dzielą procesor i pamięć serwera z produkcją: przy ciszy sesja ma prawie całą moc maszyny, przy obciążeniu ustępuje
(wagi plastra). Rendery finalne idą w jednej kolejce poza gniazdem: w całym studiu liczy się naraz jeden, więc kilka zleceń
czeka jedno za drugim (`renderuj --lista` pokazuje pozycję). Zlecaj render operacją `renderuj` i oddaj gniazdo
(`build-conventions.md`), zamiast liczyć Cycles w piaskownicy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vm-design-studio` · danaco-id-1305 · plik `references/multiple-sandboxes.md`
