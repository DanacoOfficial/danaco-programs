---
skill: perf
danaco-id: danaco-id-0812
program: perf
plik: references/przed-i-po.md
temat: "Dowód zysku: perf stat -r z rozrzutem, perf diff, hyperfine, istotność różnicy, ta sama praca przed i po"
---

# Przed i po: dowód zysku

## Kiedy czytać ten plik

Po każdej poprawce wydajności, zanim napiszesz „szybciej”. Zysk bez liczby, bez rozrzutu i bez sprawdzenia,
że wynik programu się nie zmienił, to opinia.

## Reguły

1. **Te same polecenie, dane i serwer** w pomiarze przed i po, kolejno, w krótkim odstępie.
2. **Co najmniej 5 powtórzeń** (`-r 5`); przy `task-clock` błąd rzędu 1–4%, przy zegarze nawet 28%.
3. **Wynik programu identyczny.** Szybszy program o innym wyniku jest błędny (próby wypisują ten sam wynik
   w obu wariantach: `suma=301989870`).
4. **Istotność:** różnica ma przekraczać dwukrotność łącznego błędu średnich. `porownaj-pomiary.py` oznacza
   wiersze „istotna”, „w granicach szumu” albo „bez zmiany” (stosunek 0,95–1,05).
5. **Wybierz miarę do rodzaju problemu:** procesor i pamięć — cykle, instrukcje, `task-clock`; czekanie —
   czas zegarowy (`references/off-cpu-i-czekanie.md`).

```bash przepis-bez-uruchomienia
# powód: wymaga sudo (perf_event_paranoid=4)
python3 "$SKILL_DIR/scripts/pomiar.py" -r 5 --json przed.json -- ./program wolny
python3 "$SKILL_DIR/scripts/pomiar.py" -r 5 --json po.json -- ./program szybki
python3 "$SKILL_DIR/scripts/porownaj-pomiary.py" przed.json po.json
```

Przykład wyniku (C, macierz; plik wzorcowy w `assets/`):

```text
metryka                                przed            po      zysk  werdykt
czas zegarowy                       788.5 ms      199.2 ms      4.0x  istotna
czas procesora                      574.9 ms       67.6 ms      8.5x  istotna
cykle                             2,640.4 mln      307.2 mln      8.6x  istotna
instrukcje                          875.4 mln      854.1 mln      1.0x  bez zmiany
chybienia pamięci podręcznej        101.3 mln        0.9 mln    109.3x  istotna
```

Czas zegarowy dał 4,0x przy błędzie 28%, a czas procesora 8,5x przy błędzie 3%: ten sam zysk,
dwie różne liczby; w raporcie podaj obie z wyjaśnieniem, że serwer miał obciążenie 100+.

## Co jeszcze porównać

- **Profil po poprawce**: gorąca funkcja zniknęła? `porownaj-profile.py przed.folded po.folded`
  (`[zniknęła]`). Jeżeli teraz dominuje inna funkcja, to jest następny krok, a nie błąd.
- **IPC spada po poprawce algorytmu** (Python: 3,74 → 1,63). To nie regresja.
- **Pamięć**: `/usr/bin/time -v` (szczytowy zestaw rezydentny) przed i po; zysk czasu kosztem pamięci
  zapisz w raporcie.

## perf diff

`sudo perf diff przed.data po.data` pokazuje zmianę udziałów funkcji między dwoma nagraniami; nagrania muszą
należeć do roota przy czytaniu przez `sudo` i działa dla funkcji o tych samych nazwach (przy zmianie nazw
funkcji skrypt paczki jest czytelniejszy). Opcje: `--compute delta`, `ratio`, `wdiff`.

## hyperfine

Dla czasu poleceń bez licznika sprzętowego i bez `sudo` (kiedy chcesz porównać wiele wariantów naraz):

```bash
hyperfine -N --warmup 1 --runs 5 './macierz wolny' './macierz szybki'
```

`-N` pomija powłokę (dla poleceń poniżej kilku ms). hyperfine daje tylko czas zegarowy, więc na
obciążonym serwerze potwierdź go licznikami `perf stat`.

## Gdy zysku nie ma

Raportuj to wprost: „różnica w granicach szumu, N powtórzeń, błąd X%”. Zmiana, która niczego nie przyspiesza,
nie wchodzi do kodu tylko dlatego, że wygląda na szybszą.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `perf` · danaco-id-0812 · plik `references/przed-i-po.md`
