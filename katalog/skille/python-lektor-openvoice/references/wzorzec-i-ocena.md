---
skill: python-lektor-openvoice
danaco-id: danaco-id-0525
program: python-lektor-openvoice
plik: references/wzorzec-i-ocena.md
temat: "Dobór próbki wzorca barwy, kontrola wejścia i wyniku miarami, dobór parametru tau"
---

# Wzorzec barwy i ocena wyniku

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wybierasz próbkę głosu docelowego, gdy wynik brzmi inaczej niż wzorzec albo gdy zmieniasz barwę serii nagrań
i potrzebujesz kryterium, że wynik jest dobry.

## Koncepcja

Konwerter zmienia barwę, nie wymowę i nie rytm; wynik jest tak dobry, jak źródło i wzorzec. Zdecyduj:
1. **Jaka ma być barwa:** jedna próbka wzorca daje jej barwę, kilka próbek tego samego głosu daje barwę uśrednioną i stabilniejszą.
2. **Czy źródło jest gotowe:** błędy czytania i tempo zostają w wyniku, więc popraw źródło przed konwersją.
3. **Test:** jedno nagranie 8 s z parametrami domyślnymi, ocena, potem seria.

Banały do ominięcia: wzorzec z muzyką w tle, jedna próbka krótsza niż 5 s, `--tau` ustawione „na oko” bez porównania wyniku.

## Próbka wzorca

| Wymaganie | Powód |
|---|---|
| 5–30 s ciągłej mowy jednej osoby | krótsza daje niestabilną barwę, dłuższa nie poprawia |
| brak muzyki, pogłosu pomieszczenia i szumu | zakłócenia przechodzą do wyniku |
| poziom bez przesterowania, szczyt poniżej −1 dBFS | przesterowanie przenosi się jako chropowatość |
| mowa spokojna, jednolity styl | barwa zależy od sposobu mówienia |

Kontrola wzorca i źródła: `bash $SKILL_DIR/scripts/ocena-dzwieku.sh probka.wav mowa`. Uwaga o przesterowaniu, zbyt niskim RMS albo długiej ciszy
oznacza, że próbkę trzeba poprawić (przycięcie `sox probka.wav p.wav silence 1 0.05 0.3% reverse silence 1 0.05 0.3% reverse`,
normalizacja `sox ... norm -3`).

## Kontrola wyniku

1. `bash $SKILL_DIR/scripts/ocena-dzwieku.sh wynik.wav mowa` — poziom i cisza po konwersji.
2. Długość wyniku powinna równać się długości źródła: `soxi -D zrodlo.wav wynik.wav` (różnica powyżej 0,1 s oznacza błąd przetwarzania).
3. Jeśli potok wymaga innej częstotliwości: `sox wynik.wav -r 48000 wynik48.wav` (wynik konwertera ma 22,05 kHz).
4. Dla serii: wygeneruj wektor barwy (`--zapisz-wzor`) i użyj go dla każdego nagrania (`--wektor-wzoru`), żeby barwa była identyczna.

## Dobór tau

| Objaw | Zmiana |
|---|---|
| barwa za mało podobna do wzorca | `--tau` 0,2–0,3, drugi wzorzec tego samego głosu |
| artefakty, metaliczny dźwięk | `--tau` 0,5–0,7 |
| wynik poprawny | zostaw domyślne 0,3 |

Zmieniaj jeden parametr naraz i porównuj wyniki na tym samym 8-sekundowym fragmencie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-openvoice` · danaco-id-0525 · plik `references/wzorzec-i-ocena.md`
