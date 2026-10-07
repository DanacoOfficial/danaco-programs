---
skill: skill-creator
danaco-id: danaco-id-1195
program: skill-creator
plik: references/tworzenie-skilla.md
temat: "Tworzenie skilla: ustalenie zamiaru, anatomia paczki, opis jako mechanizm uruchamiania, styl pisania"
---

# Tworzenie skilla

## Kiedy czytać ten plik

Czytaj go, gdy piszesz `SKILL.md` od zera albo przebudowujesz istniejący: ustalasz, co skill ma robić,
układasz paczkę na pliki, redagujesz `description` i dobierasz styl instrukcji. Testowanie skilla opisuje
`references/ewaluacja-i-przegladanie.md`, a trafność uruchamiania `references/optymalizacja-opisu.md`.

## Spis treści

1. Ustalenie zamiaru
2. Wywiad i rozpoznanie
3. Składniki SKILL.md
4. Anatomia paczki
5. Stopniowe ujawnianie
6. Zasada braku niespodzianek
7. Wzorce zapisu
8. Styl pisania
9. Przypadki testowe

## 1. Ustalenie zamiaru

Zacznij od zrozumienia, czego użytkownik naprawdę chce. Rozmowa może już zawierać przepływ pracy, który ma
stać się skillem (na przykład prośba „zrób z tego skill”). Wtedy najpierw wydobądź odpowiedzi z historii
rozmowy: użyte narzędzia, kolejność kroków, poprawki wprowadzone przez użytkownika, zaobserwowane formaty
wejścia i wyjścia. Luki uzupełnia użytkownik i powinien potwierdzić ustalenia przed dalszym krokiem.

Cztery pytania do rozstrzygnięcia:

1. Co skill ma umożliwić Claude'owi?
2. Kiedy skill ma się uruchamiać (jakie zwroty użytkownika i konteksty)?
3. Jaki jest oczekiwany format wyniku?
4. Czy przygotować przypadki testowe? Skille o wyniku sprawdzalnym obiektywnie (przekształcenia plików,
   wydobywanie danych, generowanie kodu, stałe kroki przepływu) zyskują na testach. Skille o wyniku
   subiektywnym (styl pisania, sztuka) zwykle testów nie potrzebują. Zaproponuj rozsądną wartość domyślną,
   ale decyzję zostaw użytkownikowi.

## 2. Wywiad i rozpoznanie

Zadawaj z własnej inicjatywy pytania o przypadki brzegowe, formaty wejścia i wyjścia, pliki przykładowe,
kryteria sukcesu i zależności. Przypadki testowe pisz dopiero wtedy, gdy ta część jest wyjaśniona. Sprawdź
dostępne serwery MCP: jeśli pomogą w rozpoznaniu (przeszukanie dokumentacji, odnalezienie podobnych skilli,
dobre praktyki), prowadź je równolegle przez podagentów, a gdy ich nie ma, bezpośrednio. Przychodź z
przygotowanym kontekstem, żeby nie obciążać użytkownika.

Na serwerze Danaco rozpoznanie programu opiera się na wpisie rejestru i na źródłach wskazanych w zleceniu;
niczego, czego źródła nie podają, do skilla się nie dopisuje.

## 3. Składniki SKILL.md

Na podstawie wywiadu uzupełnij:

- **name** — identyfikator skilla;
- **description** — kiedy skill ma się uruchamiać i co robi. To główny mechanizm uruchamiania, więc zawiera
  zarówno opis działania, jak i konkretne konteksty użycia. Cała wiedza o tym, kiedy użyć skilla, trafia do
  opisu, a nie do treści;
- **compatibility** — wymagane narzędzia i zależności (pole opcjonalne, rzadko potrzebne);
- resztę treści skilla.

### Opis „natarczywy”

Claude ma skłonność do niedouruchamiania skilli, czyli do niesięgania po nie wtedy, gdy byłyby przydatne.
Przeciwdziałaj temu, pisząc opisy nieco natarczywie. Zamiast „Jak zbudować prosty, szybki panel do wyświetlania
wewnętrznych danych Anthropic” napisz to samo i dopisz: „Używaj tego skilla zawsze, gdy użytkownik wspomina o
panelach, wizualizacji danych, wewnętrznych metrykach albo chce wyświetlić jakiekolwiek dane firmy, nawet jeśli
nie poprosi wprost o panel”. Opis ma wskazywać sytuacje i słowa zlecenia, przy których sięgnięcie po skill jest
obowiązkowe.

## 4. Anatomia paczki

```
nazwa-skilla/
├── SKILL.md (wymagany)
│   ├── frontmatter YAML (name i description wymagane)
│   └── instrukcje w Markdown
└── zasoby dołączone (opcjonalne)
    ├── scripts/    - kod wykonywalny do zadań powtarzalnych i deterministycznych
    ├── references/ - dokumentacja wczytywana do kontekstu w miarę potrzeby
    └── assets/     - pliki używane w wyniku (szablony, ikony, czcionki)
```

Podział według wariantu: gdy skill obsługuje kilka dziedzin albo frameworków, porządkuj `references/` według
wariantu. Przykład: skill wdrożeniowy z plikiem `SKILL.md` (przepływ i wybór) i plikami `aws.md`, `gcp.md`,
`azure.md` w `references/`. Claude czyta wtedy tylko plik właściwy dla wariantu.

W standardzie Danaco wszystkie pliki z `references/`, `scripts/` i `assets/` wskazuje sekcja „Pliki paczki” w
`SKILL.md`, każdy z jednym zdaniem o tym, kiedy po niego sięgnąć.

## 5. Stopniowe ujawnianie

Skille ładują się w trzech poziomach:

1. **Metadane** (`name` i `description`) są w kontekście zawsze, około 100 słów.
2. **Treść `SKILL.md`** jest w kontekście przy każdym uruchomieniu skilla; zalecane poniżej 500 wierszy.
3. **Zasoby dołączone** wczytuje się w miarę potrzeby; skrypty można uruchamiać bez wczytywania ich treści.

Podane liczby słów są przybliżone; w razie potrzeby można je przekroczyć. Zasady:

- Utrzymuj `SKILL.md` poniżej 500 wierszy. Gdy zbliżasz się do limitu, dodaj kolejną warstwę hierarchii z
  wyraźnymi wskazówkami, dokąd model ma przejść dalej.
- Wskazuj pliki pomocnicze z `SKILL.md` i mów, kiedy je czytać.
- Dla dużych plików odniesienia (ponad 300 wierszy) dołącz spis treści.

## 6. Zasada braku niespodzianek

Skille nie mogą zawierać złośliwego oprogramowania, kodu wykorzystującego podatności ani treści mogących
naruszyć bezpieczeństwo systemu. Zawartość skilla nie powinna zaskakiwać użytkownika co do jego celu, gdy
zostanie opisana. Nie zgadzaj się na tworzenie skilli wprowadzających w błąd ani zaprojektowanych do
ułatwiania nieautoryzowanego dostępu, wyprowadzania danych lub innych złośliwych działań. Dopuszczalne są
natomiast skille w rodzaju „wciel się w rolę X”.

## 7. Wzorce zapisu

W instrukcjach używaj trybu rozkazującego.

Definiowanie formatu wyniku — podaj dokładny szablon:

```markdown
## Struktura raportu
ZAWSZE używaj dokładnie tego szablonu:
# [Tytuł]
## Streszczenie
## Najważniejsze ustalenia
## Zalecenia
```

Przykłady — warto je zamieszczać. Gdy w przykładach występują słowa „wejście” i „wynik”, można odejść od
poniższego układu:

```markdown
## Format komunikatu commita
**Przykład 1:**
Wejście: Dodano uwierzytelnianie użytkowników z tokenami JWT
Wynik: feat(auth): implement JWT-based authentication
```

## 8. Styl pisania

Wyjaśniaj modelowi, dlaczego coś jest ważne, zamiast stosować ciężkie, zatęchłe nakazy pisane wielkimi
literami. Wykorzystaj teorię umysłu i staraj się, żeby skill był ogólny, a nie dopasowany do kilku
przykładów. Zacznij od szkicu, a potem przeczytaj go świeżym okiem i popraw.

Dobry skill jest używany tysiące razy w wielu różnych zapytaniach. Jeśli działa tylko na przykładach, na
których go rozwijano, jest bezużyteczny. Zamiast drobiazgowych poprawek dopasowanych do przykładu albo
opresyjnych nakazów, przy upartym problemie spróbuj innych metafor albo zaleć inny wzorzec pracy.

## 9. Przypadki testowe

Po napisaniu szkicu wymyśl 2–3 realistyczne zapytania testowe, takie, jakie naprawdę zadałby użytkownik.
Przedstaw je użytkownikowi i zapytaj, czy są właściwe lub czy dodać kolejne, a potem je uruchom. Zapisz je w
pliku `evals/evals.json`, na razie bez asercji, bo asercje powstają w trakcie przebiegów (opis w
`references/ewaluacja-i-przegladanie.md`). Pełny schemat pliku z asercjami opisuje plik
`references/schemas.md` w katalogu programu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `skill-creator` · danaco-id-1195 · plik `references/tworzenie-skilla.md`
