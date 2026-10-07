#!/usr/bin/env python3
"""Generuje raport eksploracji danych (data_profiling) z pliku CSV.

Uzycie:
    python-analiza profil_csv.py dane.csv raport.html [--minimalny]

Bez sieci, bez okna - dziala wprost w piaskownicy agenta Nexusa. Pasek postepu jest
celowo wylaczony (progress_bar=False), zeby nie zalac stdout w run_program (limit 6000
znakow zwracanego wyjscia).
"""
import sys

import pandas as pd
from data_profiling import ProfileReport


def main() -> int:
    if len(sys.argv) < 3:
        print("Uzycie: profil_csv.py <wejscie.csv> <wyjscie.html> [--minimalny]", file=sys.stderr)
        return 1

    wejscie, wyjscie = sys.argv[1], sys.argv[2]
    minimalny = "--minimalny" in sys.argv[3:]

    df = pd.read_csv(wejscie)
    profil = ProfileReport(
        df,
        title=f"Nexus - eksploracja: {wejscie}",
        minimal=minimalny,
        explorative=not minimalny,
        progress_bar=False,
    )
    profil.to_file(wyjscie)
    print(f"Zapisano: {wyjscie} ({len(df)} wierszy, {len(df.columns)} kolumn, "
          f"tryb={'minimalny' if minimalny else 'pelny'})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
