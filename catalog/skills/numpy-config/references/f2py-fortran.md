---
skill: numpy-config
danaco-id: danaco-id-0804
program: numpy-config
plik: references/f2py-fortran.md
temat: "f2py: moduł Pythona z kodu Fortranu, backend meson, intent, diagnoza błędów gfortran"
---

# f2py — moduł Pythona z kodu Fortranu

Kiedy czytać ten plik: gdy trzeba wywołać podprogram Fortranu z Pythona. `f2py` jest częścią NumPy
(środowisko `wiedza`: `/danaco-nexus/danaco-programs/code/python/srodowiska/wiedza/bin/f2py`, polecenie `f2py` w PATH).

## Zasady

- `f2py -c PLIK.f90 -m NAZWA` kompiluje od razu gotowy moduł `.so`. Na Pythonie 3.12 i nowszym backend
  `distutils` nie istnieje, więc narzędzie samo przełącza się na `meson` i `ninja` (komunikat `Cannot use
  distutils backend with Python>=3.12, using meson backend instead` jest informacją, nie błędem).
  Starsze poradniki z flagami `distutils` mogą tu nie działać.
- `f2py PLIK.f90 -m NAZWA -h sygnatura.pyf --overwrite-signature` tworzy tylko plik sygnatury bez kompilacji,
  do ręcznej edycji (nazwy argumentów, opisy w `help()`); potem `f2py -c sygnatura.pyf PLIK.f90 -m NAZWA`.
- `intent(in)`, `intent(out)`, `intent(inout)` decydują, które argumenty są parametrami wywołania w Pythonie,
  a które wartością zwracaną. Najczęstsza pomyłka to argument, który miał być zwracany, a trafił na listę
  argumentów wejściowych.
- Kilka plików źródłowych łączy się w jeden moduł: `f2py -c a.f90 b.f90 -m modul`.
- Moduł `.so` jest przywiązany do wersji Pythona i architektury (`cpython-313-x86_64-linux-gnu`); import
  działa tylko w interpreterze z NumPy, czyli z środowiska `wiedza`, nie ze zwykłego `python3`
  (`ModuleNotFoundError: No module named 'numpy'`, potem `numpy._core.multiarray failed to import`).
- Po kompilacji usuń katalogi pośrednie (`build/`, `*.o`), jeśli powstały obok wyniku.

## Przepis: kompilacja i wywołanie (sprawdzone 10.10.2026)

```bash przepis
cat > dodaj.f90 <<'EOF2'
subroutine dodaj(a, b, wynik)
    real(8), intent(in) :: a, b
    real(8), intent(out) :: wynik
    wynik = a + b
end subroutine dodaj
EOF2
nice -n 10 f2py -c dodaj.f90 -m moj_modul > f2py.log 2>&1
python-wiedza -c "import moj_modul; print(moj_modul.dodaj(2.5, 3.5))"
# oczekiwane: 6.0
# limit: 120
```

Kompilacja trwa ok. 3 s (dominuje uruchomienie `meson` i `ninja`), plik wynikowy to
`moj_modul.cpython-313-x86_64-linux-gnu.so`.

## Przepis: sama sygnatura

```bash przepis
cat > dodaj.f90 <<'EOF2'
subroutine dodaj(a, b, wynik)
    real(8), intent(in) :: a, b
    real(8), intent(out) :: wynik
    wynik = a + b
end subroutine dodaj
EOF2
f2py dodaj.f90 -m moj_modul -h sygnatura.pyf --overwrite-signature > /dev/null 2>&1
grep -c 'intent(out) :: wynik' sygnatura.pyf
# oczekiwane: 1
# limit: 60
```

## Błąd składni w Fortranie widać dopiero w gfortran

Generator sygnatury f2py nie waliduje ciała procedury. Przy podprogramie z błędami (`reall(8)` zamiast
`real(8)`, `wynik = a +` bez operandu) f2py przechodzi `Reading fortran codes…` i `Post-processing…`,
wypisuje tylko łagodne ostrzeżenie `vars2fortran: No typespec for argument "wynik".`, a prawdziwy błąd
pojawia się dopiero w kroku `[4/7] Compiling Fortran object` jako komunikat gfortran (`Error: Malformed
type-spec at (1)`, `Error: Syntax error in expression at (1)`). Całość kończy się kodem 1 i śladem
`subprocess.CalledProcessError`. Czytaj log `-c` do końca; ostrzeżenie f2py nie przesądza o powodzeniu,
a diagnoza z numerem wiersza pochodzi od gfortran.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `numpy-config` · danaco-id-0804 · plik `references/f2py-fortran.md`
