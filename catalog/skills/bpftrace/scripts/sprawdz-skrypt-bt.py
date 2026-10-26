# skill: bpftrace
# danaco-id: danaco-id-0252
# program: bpftrace
# plik: scripts/sprawdz-skrypt-bt.py
import argparse
import re
import sys

WYMAGANE_NAGLOWKI = ("Cel:", "Uruchom:", "Wynik:", "Narzut:")
CZESTE_SONDY = ("sys_enter_", "raw_syscalls", "vfs_read", "vfs_write")
POCZATEK_SONDY = re.compile(r"^(BEGIN|END|[a-z_]+:\S+)\s*(.*)$")
USUNIECIE_BEZ_PRZYPISANIA = re.compile(r"(^|[;{}]\s*)delete\(")
MAPA_CZASU = re.compile(r"@(\w+)\[[^\]]*\]\s*=\s*nsecs")


def kod_bez_komentarzy(tresc):
    return [wiersz for wiersz in tresc.splitlines() if not wiersz.lstrip().startswith("//")]


def sprawdz_naglowek(tresc, bledy):
    for naglowek in WYMAGANE_NAGLOWKI:
        if not re.search(rf"^\s*//\s*{re.escape(naglowek)}", tresc, re.MULTILINE):
            bledy.append(f"brak komentarza '// {naglowek}'")
    uruchom = re.search(r"^\s*//\s*Uruchom:(.*)$", tresc, re.MULTILINE)
    if uruchom and not all(slowo in uruchom.group(1) for slowo in ("sudo", "timeout", "bpftrace")):
        bledy.append("wiersz Uruchom: powinien zawierać sudo, timeout i bpftrace")


def sprawdz_bezpieczenstwo(tresc, kod, bledy):
    if "--unsafe" in tresc or re.search(r"\bsystem\(", "\n".join(kod)):
        bledy.append("użycie --unsafe lub system() jest zabronione w skrypcie diagnostycznym")
    for wiersz in kod:
        if USUNIECIE_BEZ_PRZYPISANIA.search(wiersz):
            bledy.append("delete() bez przypisania wyniku (użyj: $u = delete(@mapa, klucz);)")
            break
    for nazwa in set(MAPA_CZASU.findall("\n".join(kod))):
        if f"clear(@{nazwa})" not in "\n".join(kod):
            bledy.append(f"mapa @{nazwa} nie jest czyszczona w END (clear(@{nazwa}))")


def podziel_na_sondy(kod):
    bloki, biezacy = [], None
    for wiersz in kod:
        if POCZATEK_SONDY.match(wiersz):
            biezacy = [wiersz]
            bloki.append(biezacy)
        elif biezacy is not None:
            biezacy.append(wiersz)
    return bloki


def sprawdz_czeste_sondy(kod, ostrzezenia):
    for blok in podziel_na_sondy(kod):
        poczatek = POCZATEK_SONDY.match(blok[0])
        sonda, reszta = poczatek.group(1), poczatek.group(2)
        ma_filtr = "/" in reszta.split("{")[0]
        czesta = any(fragment in sonda for fragment in CZESTE_SONDY)
        if czesta and not ma_filtr and "printf(" in "\n".join(blok):
            ostrzezenia.append(f"sonda {sonda} wypisuje każde zdarzenie bez filtra")


def sprawdz_plik(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        tresc = plik.read()
    kod = kod_bez_komentarzy(tresc)
    bledy, ostrzezenia = [], []
    sprawdz_naglowek(tresc, bledy)
    sprawdz_bezpieczenstwo(tresc, kod, bledy)
    sprawdz_czeste_sondy(kod, ostrzezenia)
    return bledy, ostrzezenia


def main():
    parser = argparse.ArgumentParser(description="Statyczna kontrola skryptów bpftrace (.bt), bez uruchamiania")
    parser.add_argument("pliki", nargs="+")
    argumenty = parser.parse_args()
    liczba_bledow = liczba_ostrzezen = 0
    for sciezka in argumenty.pliki:
        bledy, ostrzezenia = sprawdz_plik(sciezka)
        print(f"{sciezka}: {'poprawny' if not bledy else 'BŁĄD'}")
        for opis in bledy:
            print(f"  BŁĄD: {opis}")
        for opis in ostrzezenia:
            print(f"  OSTRZEŻENIE: {opis}")
        liczba_bledow += len(bledy)
        liczba_ostrzezen += len(ostrzezenia)
    print(f"pliki: {len(argumenty.pliki)}, błędy: {liczba_bledow}, ostrzeżenia: {liczba_ostrzezen}")
    sys.exit(1 if liczba_bledow else 0)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bpftrace` · danaco-id-0252 · plik `scripts/sprawdz-skrypt-bt.py`
