---
skill: benchstat
danaco-id: danaco-id-0641
program: benchstat
plik: references/pomiary-i-interpretacja.md
temat: "benchstat: jak zebrać pomiary go test -bench -count, co oznacza mediana, przedział i p-wartość, kiedy różnica jest istotna, warunki rzetelnego porównania przed i po"
---

# Pomiary i interpretacja wyników benchstat

**Kiedy czytać ten plik.** Sięgnij po niego, gdy zbierasz benchmarki do porównania, nie wiesz, czy różnica jest realna, czy jest szumem, albo wynik wygląda nieprzewidywalnie. Fakty z rejestru (benchstat z golang.org/x/perf v0.0.0-20260929162123-406019bb8b68, zweryfikowano 2026-10-02).

## Po co benchstat

- Jeden pomiar benchmarku nie wystarcza do wniosku o wydajności.
- `benchstat` bierze wiele powtórzeń tego samego benchmarku z dwóch przebiegów (przed i po zmianie).
- Liczy medianę i przedział oraz p-wartość, czyli ocenę, czy różnica między przebiegami jest istotna, czy mieści się w szumie pomiaru.

## Zbieranie pomiarów

```
go test -bench=. -count=10 ./pakiet > przed.txt
go test -bench=. -count=10 ./pakiet > po.txt
benchstat przed.txt po.txt
```

- Opcja `-count=10` daje dziesięć powtórzeń każdego benchmarku; więcej powtórzeń zawęża przedział.
- Ustal stały `count` dla obu przebiegów.
- Porównuj te same benchmarki w obu plikach; benchmark obecny tylko w jednym pliku nie ma pary.
- Zapisuj oba pliki w katalogu projektu lub w `$TMPDIR`.

## Warunki rzetelnego porównania

| Warunek | Powód |
|---|---|
| maszyna bez dodatkowego obciążenia | obciążenie fałszuje wynik |
| ten sam `count` w obu przebiegach | porównywalna liczba próbek |
| te same benchmarki | para do porównania |
| ta sama wersja toolchainu Go | zmiana kompilatora zmienia wydajność |
| ta sama konfiguracja `GOMAXPROCS` | wpływa na wynik |

## Czytanie wyniku

- Dla każdego benchmarku wynik zestawia wartość mediany z obu plików, szerokość przedziału i p-wartość.
- Mała p-wartość (zwykle poniżej 0,05) wskazuje różnicę istotną statystycznie.
- Przy braku istotnej różnicy program pokazuje znak tyldy zamiast procentowej zmiany: zmiana mieści się w szumie.
- Szeroki przedział oznacza niestabilne pomiary; zwiększ `count` albo odciąż maszynę.
- Wynik pokazuje różnicę procentową tylko dla zmian istotnych.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wynik zmienia się między uruchomieniami | maszyna pod obciążeniem | powtórz na wolnej maszynie |
| brak p-wartości lub bardzo szeroki przedział | zbyt mało powtórzeń | zwiększ `count` |
| benchmark bez pary | inna lista benchmarków w plikach | porównuj te same benchmarki |
| wniosek z jednego pomiaru | brak powtórzeń | `-count=10` |

## Zasady wyboru liczby powtórzeń

- Zacznij od `-count=10`, jak w przykładach rejestru.
- Gdy przedział jest szeroki, zwiększ liczbę powtórzeń zamiast uśredniać ręcznie.
- Dla benchmarków bardzo krótkich Go sam dobiera liczbę iteracji; liczba powtórzeń dotyczy całych przebiegów.
- Dla benchmarków długich zmniejsz liczbę benchmarków w jednym uruchomieniu (`-bench=Nazwa`), a nie liczbę powtórzeń.

## Profilowanie zamiast porównania

`benchstat` mówi, czy kod zmienił szybkość, a nie dlaczego. Przyczynę znajdziesz profilerem `pprof`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `benchstat` · danaco-id-0641 · plik `references/pomiary-i-interpretacja.md`
