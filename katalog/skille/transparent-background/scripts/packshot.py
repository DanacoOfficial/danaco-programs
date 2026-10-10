#!/danaco-nexus/danaco-programs/obraz/transparent-background/srodowisko/bin/python
# skill: transparent-background
# danaco-id: danaco-id-0996
# program: transparent-background
# plik: scripts/packshot.py
"""Partia zdjęć: maska alfa jako PNG i wersja na jednolitym tle, model wczytany raz.

Użycie: packshot.py ZDJĘCIE... [--tlo '#ffffff'] [--wyjscie KATALOG] [--tryb fast|base]
Wyniki: NAZWA-alfa.png (przezroczyste tło) i NAZWA-tlo.jpg (tło w wybranym kolorze).
Kod wyjścia: 0 sukces, 2 błąd użycia lub odczytu.
"""
import argparse
import os
import sys

KATALOG_WAG = "/danaco-nexus/danaco-programs/modele/obraz/inspyrenet"
WAGI = {"base": "ckpt_base.pth", "fast": "ckpt_fast.pth"}


def kolor_na_typ(zapis):
    """Zamienia #rrggbb na typ w formacie wymaganym przez Remover: [R, G, B]."""
    zapis = zapis.lstrip("#")
    if len(zapis) != 6:
        sys.exit("BŁĄD: kolor w formacie #rrggbb")
    skladowe = [int(zapis[i:i + 2], 16) for i in (0, 2, 4)]
    return "[{}, {}, {}]".format(*skladowe)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("zdjecia", nargs="+")
    parser.add_argument("--tlo", default="#ffffff", help="kolor tła w formacie #rrggbb")
    parser.add_argument("--wyjscie", default=".", help="katalog wyników")
    parser.add_argument("--tryb", choices=sorted(WAGI), default="base")
    argumenty = parser.parse_args()

    # Remover zapisuje konfigurację w katalogu domowym, który jest zamknięty do zapisu; nakładka polecenia kieruje ją do pamięci konta.
    os.environ.setdefault("TRANSPARENT_BACKGROUND_FILE_PATH", os.environ.get("DANACO_KONTO") or os.environ.get("TMPDIR") or "/tmp")
    from PIL import Image
    from transparent_background import Remover

    typ_tla = kolor_na_typ(argumenty.tlo)
    os.makedirs(argumenty.wyjscie, exist_ok=True)
    remover = Remover(mode=argumenty.tryb, ckpt=os.path.join(KATALOG_WAG, WAGI[argumenty.tryb]))

    for sciezka in argumenty.zdjecia:
        try:
            obraz = Image.open(sciezka).convert("RGB")
        except OSError as blad:
            print(f"BŁĄD: nie można odczytać {sciezka}: {blad}", file=sys.stderr)
            sys.exit(2)
        nazwa = os.path.splitext(os.path.basename(sciezka))[0]
        remover.process(obraz, type="rgba").save(os.path.join(argumenty.wyjscie, f"{nazwa}-alfa.png"))
        remover.process(obraz, type=typ_tla).save(os.path.join(argumenty.wyjscie, f"{nazwa}-tlo.jpg"), quality=92)
        print(f"zapisano {nazwa}-alfa.png i {nazwa}-tlo.jpg")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `transparent-background` · danaco-id-0996 · plik `scripts/packshot.py`
