#!/usr/bin/env python3
# skill: danaco-diagnostic
# danaco-id: danaco-id-1221
# program: danaco-diagnostic
# plik: scripts/porownaj-serwery.py
"""Tabela porównawcza serwerów z oceną każdego wskaźnika względem progów z dokumentu stanu.

Użycie: porownaj-serwery.py PLIK.json
Znak przy wartości: `!` próg ostrzeżenia, `!!` próg krytyczny. Serwery wyłączone są wymienione bez wartości.
"""
import json
import sys


def ocena(wartosc, progi, mniej_znaczy_gorzej=False):
    if wartosc is None or not progi:
        return ""
    gorzej = (lambda p: wartosc <= p) if mniej_znaczy_gorzej else (lambda p: wartosc >= p)
    if gorzej(progi[1]):
        return "!!"
    return "!" if gorzej(progi[0]) else ""


def wskazniki(serwer, progi):
    procesor = serwer.get("procesor") or {}
    psi = procesor.get("psi") or {}
    pamiec = serwer.get("pamiec") or {}
    watki = procesor.get("watki") or 1
    na_watek = (procesor.get("obciazenie") or [0])[0] / watki
    dostepna = 100.0 * pamiec.get("dostepne_b", 0) / pamiec["razem_b"] if pamiec.get("razem_b") else None
    swap = 100.0 * pamiec.get("swap_uzyte_b", 0) / pamiec["swap_razem_b"] if pamiec.get("swap_razem_b") else None
    dyski = [d.get("uzycie_proc") for d in serwer.get("dyski") or [] if d.get("uzycie_proc") is not None]
    alarmy = serwer.get("alarmy") or []
    liczba = lambda poziom: sum(1 for a in alarmy if a.get("poziom") == poziom)
    return [
        ("obciążenie na wątek", na_watek, "{:.2f}", ocena(na_watek, progi.get("obciazenie_na_watek"))),
        ("PSI procesor 10 s %", psi.get("cpu_some10"), "{:.1f}", ocena(psi.get("cpu_some10"), progi.get("psi_cpu_some10"))),
        ("pamięć dostępna %", dostepna, "{:.0f}", ocena(dostepna, progi.get("pamiec_dostepna_proc"), True)),
        ("swap zajęty %", swap, "{:.0f}", ocena(swap, progi.get("swap_proc"))),
        ("zapis wymiany str/s", pamiec.get("wymiana_wy_na_s"), "{:.0f}", ocena(pamiec.get("wymiana_wy_na_s"), progi.get("wymiana_strony_na_s"))),
        ("PSI pamięć full %", psi.get("pamiec_full10"), "{:.1f}", ocena(psi.get("pamiec_full10"), progi.get("psi_pamiec_full10"))),
        ("PSI dysk full %", psi.get("io_full10"), "{:.1f}", ocena(psi.get("io_full10"), progi.get("psi_io_full10"))),
        ("najpełniejszy dysk %", max(dyski) if dyski else None, "{:.1f}", ocena(max(dyski) if dyski else None, progi.get("dysk_proc"))),
        ("zamknięte z braku RAM", pamiec.get("oom_od_rozruchu"), "{:.0f}", ""),
        ("alarmy kryt/ostrz/inf", None, f"{liczba('krytyczny')}/{liczba('ostrzezenie')}/{liczba('informacja')}", ""),
    ]


def main():
    if len(sys.argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        sys.exit(2)
    zrodlo = sys.stdin if sys.argv[1] == "-" else open(sys.argv[1], encoding="utf-8")
    stan = json.load(zrodlo)
    progi = stan.get("progi") or {}
    osiagalne = {n: s for n, s in stan.get("serwery", {}).items() if s.get("osiagalny")}
    wylaczone = [n for n, s in stan.get("serwery", {}).items() if not s.get("osiagalny")]
    tabele = {n: wskazniki(s, progi) for n, s in osiagalne.items()}
    nazwy = list(tabele)
    print(f"{'wskaźnik':<24}" + "".join(f"{n:>18}" for n in nazwy))
    if nazwy:
        for i, wiersz in enumerate(tabele[nazwy[0]]):
            komorki = []
            for n in nazwy:
                _, wartosc, format_, znak = tabele[n][i]
                tekst = "brak" if wartosc is None and "/" not in format_ else (
                    format_ if wartosc is None else format_.format(wartosc))
                komorki.append(f"{tekst}{znak}".rjust(18))
            print(f"{wiersz[0]:<24}" + "".join(komorki))
    for nazwa in wylaczone:
        print(f"{nazwa}: wyłączony albo nieosiągalny, pominięty")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-diagnostic` · danaco-id-1221 · plik `scripts/porownaj-serwery.py`
