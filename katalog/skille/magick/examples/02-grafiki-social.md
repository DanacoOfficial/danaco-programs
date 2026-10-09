# Przykład 2: komplet grafik social z jednego zdjęcia, z kontrolą kontrastu

```bash
python3 /danaco-nexus/danaco-programs/katalog/skille/inkscape/scripts/warianty-logo.py logo-krzywe.svg war --jasne "#FFFFFF" --ciemne "#1E2A23" --detal "#FFFFFF"
LOGO_NEGATYW=war/logo-negatyw.svg bash scripts/social-grafiki.sh zdjecie.jpg logo-krzywe.svg \
  "Meble z litego drewna – projekt i wykonanie" social 62 55
```
**Wynik (02.10.2026):**
```
og     1200x630   kadr 2400x1260+0+90  | gradient 0.45 | tekst 4.9:1 OK | logo ~2.9:1 | 195568 B
ig     1080x1080  kadr 1350x1350+813+0 | gradient 0.55 | tekst 4.8:1 OK | logo ~3.5:1 | 289633 B
ig45   1080x1350  kadr 1080x1350+948+0 | gradient 0.55 | tekst 5.4:1 OK | logo ~3.1:1 | 343717 B
story  1080x1920  kadr 759x1350+1108+0 | gradient 0.55 | tekst 5.7:1 OK | logo ~3.9:1 | 364008 B
```
Przegląd: `social-przeglad.jpg`.

**Historia poprawek (co mierzyć).** Wersja 1: gradient stały 0,72, kontrast liczony średnio →
raport 2,5–4,3:1 ZA NISKI. Wersja 2: krycie podnoszone do 0,92 – nadal 2,9:1 w ig45/story, bo
liniowy gradient był przezroczysty przy górnych wierszach nagłówka. Wersja 3: przejście kończy się
nad tekstem, pełne krycie pod nim → 4,8–5,7:1 przy kryciu tylko 0,45–0,55.

**Do decyzji projektowej:** logo ~2,9:1 na jasnym niebie w formacie OG (< 3:1) – ciemne logo
pozytywowe na niebie; przesuń logo w ciemniejsze miejsce albo dodaj podkładkę.
