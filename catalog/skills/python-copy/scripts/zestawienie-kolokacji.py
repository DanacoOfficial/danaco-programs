# skill: python-copy · danaco-id: danaco-id-0437 · program: python-copy · plik: scripts/zestawienie-kolokacji.py
import argparse

from copylib.wspolne import baza

ZAPYTANIE = (
    "SELECT w1, n, logdice FROM kolokacja "
    "WHERE w2 = ? AND wzorzec = ? AND n >= ? ORDER BY logdice DESC LIMIT ?"
)


def zbuduj_parser():
    parser = argparse.ArgumentParser(
        description="Zestawienie kolokacji słowa z bazy kolokacje.sqlite, od najsilniej związanych."
    )
    parser.add_argument("slowo", help="lemat słowa w kolumnie w2, na przykład smak")
    parser.add_argument(
        "--wzorzec",
        default="przym+rzecz",
        help="wzorzec: przym+rzecz, rzecz+przym, czas+rzecz, czas+przysl, przysl+przym, przysl+czas",
    )
    parser.add_argument("--min-n", type=int, default=200, help="minimalna liczba wystąpień w korpusie")
    parser.add_argument("--limit", type=int, default=15, help="liczba wierszy wyniku")
    return parser


def main():
    argumenty = zbuduj_parser().parse_args()
    polaczenie = baza("kolokacje.sqlite")
    wiersze = polaczenie.execute(
        ZAPYTANIE, (argumenty.slowo, argumenty.wzorzec, argumenty.min_n, argumenty.limit)
    )
    for lemat, liczba, logdice in wiersze:
        print(f"{lemat}\t{liczba}\t{logdice:.2f}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-copy` · danaco-id-0437 · plik `scripts/zestawienie-kolokacji.py`
