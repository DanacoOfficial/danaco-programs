---
skill: skill-creator
danaco-id: danaco-id-1195
program: skill-creator
plik: references/ewaluacja-i-przegladanie.md
temat: "Po przebiegach testowych: przeglądarka wyników, uwagi użytkownika, poprawianie skilla, pętla iteracji, porównanie ślepe"
---

# Przeglądanie wyników i poprawianie skilla

## Kiedy czytać ten plik

Czytaj go, gdy przebiegi testowe (opisane w sekcji 5 pliku `SKILL.md`) są zakończone, benchmark zebrany, a
przeglądarka wyników uruchomiona: trzeba wyjaśnić użytkownikowi, co widzi, przeczytać jego uwagi, poprawić
skill i zdecydować, czy robić kolejną iterację. W pracy maszynowej Danaco pętlę z podagentami zwykle pomija się
(zlecenie określa, co wolno); ten plik opisuje metodę w całości, żeby można ją było zastosować tam, gdzie jest
dozwolona.

## Spis treści

1. Co widzi użytkownik w przeglądarce
2. Uwagi użytkownika
3. Poprawianie skilla
4. Pętla iteracji
5. Porównanie ślepe

## 1. Co widzi użytkownik w przeglądarce

Zakładka „Outputs” pokazuje jeden przypadek naraz:

- **Prompt** — zadanie, które zostało wykonane;
- **Output** — pliki wytworzone przez skill, wyświetlone w miarę możliwości w treści strony;
- **Previous Output** (od drugiej iteracji) — zwinięta sekcja z wynikiem poprzedniej iteracji;
- **Formal Grades** (jeśli przeprowadzono ocenę) — zwinięta sekcja z zaliczeniem asercji;
- **Feedback** — pole tekstowe z automatycznym zapisem w trakcie pisania;
- **Previous Feedback** (od drugiej iteracji) — uwagi z poprzedniego razu pod polem tekstowym.

Zakładka „Benchmark” pokazuje statystyki: odsetek zaliczeń, czas i zużycie tokenów dla każdej konfiguracji, z
podziałem na przypadki i uwagami analityka. Nawigacja odbywa się przyciskami następny/poprzedni albo
strzałkami. Po skończeniu użytkownik klika „Submit All Reviews”, co zapisuje wszystkie uwagi do `feedback.json`.

## 2. Uwagi użytkownika

Gdy użytkownik zgłosi koniec, przeczytaj `feedback.json`:

```json
{
  "reviews": [
    {"run_id": "eval-0-with_skill", "feedback": "na wykresie brakuje podpisów osi", "timestamp": "..."},
    {"run_id": "eval-1-with_skill", "feedback": "", "timestamp": "..."},
    {"run_id": "eval-2-with_skill", "feedback": "doskonałe", "timestamp": "..."}
  ],
  "status": "complete"
}
```

Puste uwagi oznaczają, że użytkownik uznał wynik za dobry. Poprawki koncentruj na przypadkach, w których
użytkownik zgłosił konkretne zastrzeżenia. Na koniec zatrzymaj serwer przeglądarki poleceniem
`kill $VIEWER_PID 2>/dev/null`.

## 3. Poprawianie skilla

To serce pętli. Cztery zasady:

1. **Uogólniaj z uwag.** Skille mają działać tysiące razy na wielu różnych zapytaniach. Użytkownik i autor
   rozwijają skill na kilku przykładach, bo to przyspiesza pracę. Gdyby skill działał tylko na nich, byłby
   bezużyteczny. Zamiast drobnych poprawek dopasowanych do przykładu albo opresyjnych nakazów, przy upartym
   problemie spróbuj innych metafor lub zaleć inny wzorzec pracy.
2. **Utrzymuj treść szczupłą.** Usuń to, co nie pracuje na wynik. Czytaj zapisy przebiegów, nie tylko wyniki
   końcowe: jeśli skill każe modelowi tracić czas na działania nieproduktywne, usuń odpowiedzialne za to
   fragmenty i sprawdź efekt.
3. **Wyjaśniaj dlaczego.** Dzisiejsze modele są mądre, mają dobrą teorię umysłu i potrafią wyjść poza
   mechaniczne polecenia. Jeśli piszesz WIELKIMI LITERAMI „ZAWSZE” albo „NIGDY” albo używasz bardzo sztywnych
   struktur, to sygnał ostrzegawczy: przeformułuj tak, by model rozumiał przyczynę.
4. **Szukaj powtarzanej pracy.** Jeśli w kilku przypadkach podagenci niezależnie pisali podobne skrypty
   pomocnicze (na przykład `create_docx.py`), skill powinien dołączyć taki skrypt: napisz go raz, umieść w
   `scripts/` i każ skillowi go używać. Oszczędza to każdemu kolejnemu uruchomieniu wymyślania koła od nowa.

## 4. Pętla iteracji

Po poprawkach:

1. zastosuj ulepszenia w skillu;
2. uruchom wszystkie przypadki w nowym katalogu `iteration-<N+1>/` razem z przebiegami bazowymi (dla nowego
   skilla baza zawsze zostaje `without_skill`; dla poprawianego skilla wybierz rozsądnie: wersję wyjściową
   albo poprzednią iterację);
3. uruchom przeglądarkę z `--previous-workspace` wskazującym poprzednią iterację;
4. poczekaj, aż użytkownik skończy przegląd;
5. przeczytaj nowe uwagi, popraw i powtórz.

Kończ, gdy użytkownik jest zadowolony, wszystkie uwagi są puste albo nie ma już znaczącego postępu.

## 5. Porównanie ślepe

Gdy potrzebne jest rygorystyczne porównanie dwóch wersji skilla (na przykład użytkownik pyta, czy nowa wersja
jest naprawdę lepsza), istnieje system porównania ślepego: niezależny podagent dostaje dwa wyniki bez
informacji, który jest którym, i ocenia jakość. Potem analizuje się, dlaczego wygrał zwycięzca. Szczegóły w
`agents/comparator.md` i `agents/analyzer.md`. To rozwiązanie opcjonalne i wymaga podagentów; zwykle
wystarcza pętla z oceną człowieka.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `skill-creator` · danaco-id-1195 · plik `references/ewaluacja-i-przegladanie.md`
