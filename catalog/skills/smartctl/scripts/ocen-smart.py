#!/usr/bin/env python3
# skill: smartctl
# danaco-id: danaco-id-1204
# program: smartctl
# plik: scripts/ocen-smart.py
# Ocena zdrowia dysku z wyniku smartctl -j (NVMe i ATA): werdykt OK, UWAGA, ALARM albo BRAK DANYCH z powodami.
# Kody wyjścia: 0 OK, 1 UWAGA, 2 ALARM, 3 BRAK DANYCH. Użycie: ocen-smart.py [--kod N] [PLIK.json ...]
import argparse
import json
import sys

BITY_OSTRZEZENIA = {
    0: "zapas bloków (Available Spare) poniżej progu",
    1: "temperatura poza progiem producenta",
    2: "obniżona niezawodność podsystemu NVM",
    3: "nośnik przełączony w tryb tylko do odczytu",
    4: "awaria podtrzymania pamięci ulotnej",
    5: "pamięć trwała w trybie tylko do odczytu",
}
BITY_KODU = {
    0: "błąd składni wiersza poleceń",
    1: "nie udało się otworzyć urządzenia (uprawnienia, brak urządzenia, uśpienie)",
    2: "polecenie SMART albo suma kontrolna nie powiodły się",
    3: "SMART zgłasza DISK FAILING",
    4: "atrybuty prefail na progu lub poniżej (ATA)",
    5: "atrybuty były w przeszłości na progu lub poniżej",
    6: "dziennik błędów urządzenia zawiera wpisy",
    7: "dziennik testów własnych zawiera błędy",
}
ATRYBUTY_ATA = {5: ("Reallocated_Sector_Ct", "uwaga"), 197: ("Current_Pending_Sector", "alarm"),
                198: ("Offline_Uncorrectable", "alarm")}
POZIOMY = ("OK", "UWAGA", "ALARM", "BRAK DANYCH")


def opisz_kod(kod):
    return [f"bit {bit}: {opis}" for bit, opis in BITY_KODU.items() if kod & (1 << bit)]


def ocen_nvme(dane, log, alarmy, uwagi, info):
    ostrzezenie = log.get("critical_warning", 0)
    for bit, opis in BITY_OSTRZEZENIA.items():
        if ostrzezenie & (1 << bit):
            alarmy.append(f"Critical Warning bit {bit}: {opis}")
    zuzycie = log.get("percentage_used", 0)
    if zuzycie >= 100:
        alarmy.append(f"Percentage Used {zuzycie}% - przekroczona deklarowana trwałość")
    elif zuzycie >= 80:
        uwagi.append(f"Percentage Used {zuzycie}% - zaplanuj wymianę dysku")
    info.append(f"zużycie (Percentage Used): {zuzycie}%")
    zapas, prog = log.get("available_spare"), log.get("available_spare_threshold")
    if zapas is not None and prog is not None:
        if zapas <= prog:
            alarmy.append(f"Available Spare {zapas}% nie wyżej niż próg {prog}%")
        elif zapas < 50:
            uwagi.append(f"Available Spare {zapas}% - zapas maleje")
        info.append(f"zapas bloków (Available Spare): {zapas}% (próg {prog}%)")
    bledy_nosnika = log.get("media_errors", 0)
    if bledy_nosnika > 0:
        alarmy.append(f"Media and Data Integrity Errors: {bledy_nosnika} - nienaprawione błędy danych")
    info.append(f"błędy nośnika (Media and Data Integrity Errors): {bledy_nosnika}")
    if log.get("num_err_log_entries", 0) > 0:
        uwagi.append(f"Error Information Log Entries: {log['num_err_log_entries']} - przejrzyj smartctl -l error")
    if log.get("critical_comp_time", 0) > 0:
        uwagi.append(f"Critical Comp. Temperature Time: {log['critical_comp_time']} min powyżej progu krytycznego")
    elif log.get("warning_temp_time", 0) > 0:
        uwagi.append(f"Warning Comp. Temperature Time: {log['warning_temp_time']} min powyżej progu ostrzegawczego")
    info.append(f"godziny pracy: {log.get('power_on_hours', '?')}, niebezpieczne wyłączenia: {log.get('unsafe_shutdowns', '?')}")


def ocen_ata(dane, alarmy, uwagi, info):
    for wiersz in dane.get("ata_smart_attributes", {}).get("table", []):
        if wiersz.get("id") in ATRYBUTY_ATA:
            nazwa, waga = ATRYBUTY_ATA[wiersz["id"]]
            surowa = wiersz.get("raw", {}).get("value", 0)
            info.append(f"{nazwa}: {surowa}")
            if surowa > 0:
                (alarmy if waga == "alarm" else uwagi).append(f"{nazwa} = {surowa}")


def ocen(dane, nazwa_pliku):
    kod = dane.get("smartctl", {}).get("exit_status", 0)
    argumenty = dane.get("smartctl", {}).get("argv") or [nazwa_pliku]
    urzadzenie = dane.get("device", {}).get("name") or argumenty[-1]
    alarmy, uwagi, info = [], [], []
    komunikaty = [m.get("string", "") for m in dane.get("smartctl", {}).get("messages", [])]
    if kod & 0b11 or "smart_status" not in dane:
        powod = "; ".join(komunikaty) or "; ".join(opisz_kod(kod)) or "brak sekcji smart_status"
        if "Permission denied" in powod:
            powod += " - uruchom smartctl przez sudo"
        return 3, urzadzenie, [powod], []
    if not dane["smart_status"].get("passed", False):
        alarmy.append("SMART overall-health: FAILED")
    log = dane.get("nvme_smart_health_information_log")
    if log is not None:
        ocen_nvme(dane, log, alarmy, uwagi, info)
    else:
        ocen_ata(dane, alarmy, uwagi, info)
    temperatura = dane.get("temperature", {}).get("current")
    prog_temp = dane.get("nvme_composite_temperature_threshold", {}).get("warning", 70)
    if temperatura is not None:
        info.append(f"temperatura: {temperatura} °C (próg ostrzegawczy {prog_temp} °C)")
        if temperatura >= prog_temp:
            alarmy.append(f"temperatura {temperatura} °C na progu ostrzegawczym lub wyżej")
        elif temperatura >= prog_temp - 10:
            uwagi.append(f"temperatura {temperatura} °C blisko progu {prog_temp} °C")
    uwagi.extend(f"kod wyjścia smartctl, {opis}" for opis in opisz_kod(kod & ~0b111))
    poziom = 2 if alarmy else 1 if uwagi else 0
    return poziom, urzadzenie, alarmy + uwagi, info


def main():
    parser = argparse.ArgumentParser(description="Ocena wyniku smartctl -j")
    parser.add_argument("pliki", nargs="*", help="pliki JSON z smartctl -j; bez plików czyta wejście")
    parser.add_argument("--kod", type=int, help="tylko rozkoduj kod wyjścia smartctl")
    args = parser.parse_args()
    if args.kod is not None:
        opisy = opisz_kod(args.kod)
        print(f"kod {args.kod}: " + ("brak ustawionych bitów" if not opisy else "; ".join(opisy)))
        return 0
    zrodla = [(p, open(p, encoding="utf-8").read()) for p in args.pliki] or [("wejście", sys.stdin.read())]
    najgorszy = 0
    for nazwa, tekst in zrodla:
        try:
            dane = json.loads(tekst)
        except json.JSONDecodeError as blad:
            print(f"{nazwa}: to nie jest JSON z smartctl -j ({blad})", file=sys.stderr)
            najgorszy = max(najgorszy, 3)
            continue
        poziom, urzadzenie, powody, info = ocen(dane, nazwa)
        najgorszy = max(najgorszy, poziom)
        model = dane.get("model_name", "")
        print(f"urządzenie: {urzadzenie}" + (f" ({model})" if model else ""))
        print(f"werdykt: {POZIOMY[poziom]}")
        for powod in powody:
            print(f"  powód: {powod}")
        for wiersz in info:
            print(f"  {wiersz}")
    print(f"podsumowanie: {POZIOMY[najgorszy]}")
    return najgorszy


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `smartctl` · danaco-id-1204 · plik `scripts/ocen-smart.py`
