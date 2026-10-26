# skill: carla
# danaco-id: danaco-id-0489
# program: carla
# plik: scripts/carla-lancuch.py
"""Łańcuch wtyczek LV2 w silniku Carli (tryb rack) bez okna: lista parametrów, ustawienie wartości, projekt .carxp.

Uruchamiaj SYSTEMOWYM Pythonem przy działającym JACK (jack-dummy.sh):
  /usr/bin/python3 carla-lancuch.py --wtyczka URI [--wtyczka URI ...] [--param N:INDEKS=WARTOŚĆ ...]
                                     [--lista] [--zapisz projekt.carxp]
N to numer wtyczki w łańcuchu (od 0), INDEKS — numer parametru z --lista.
"""

import argparse
import sys

sys.path.insert(0, "/usr/share/carla")
from carla_backend import (  # noqa: E402
    BINARY_NATIVE,
    ENGINE_OPTION_PATH_BINARIES,
    ENGINE_OPTION_PLUGIN_PATH,
    ENGINE_OPTION_PREFER_UI_BRIDGES,
    ENGINE_OPTION_PROCESS_MODE,
    ENGINE_OPTION_TRANSPORT_MODE,
    ENGINE_PROCESS_MODE_CONTINUOUS_RACK,
    ENGINE_TRANSPORT_MODE_INTERNAL,
    PLUGIN_LV2,
    CarlaHostDLL,
)

parser = argparse.ArgumentParser()
parser.add_argument("--wtyczka", action="append", required=True, help="URI wtyczki LV2 (z lv2ls)")
parser.add_argument("--param", action="append", default=[], help="N:INDEKS=WARTOŚĆ")
parser.add_argument("--lista", action="store_true", help="wypisz parametry każdej wtyczki")
parser.add_argument("--zapisz", help="zapisz projekt .carxp")
arg = parser.parse_args()

host = CarlaHostDLL("/usr/lib/carla/libcarla_standalone2.so", False)
host.set_engine_option(ENGINE_OPTION_PATH_BINARIES, 0, "/usr/lib/carla")
host.set_engine_option(ENGINE_OPTION_PLUGIN_PATH, PLUGIN_LV2, "/usr/lib/x86_64-linux-gnu/lv2:/usr/lib/lv2")
host.set_engine_option(ENGINE_OPTION_PROCESS_MODE, ENGINE_PROCESS_MODE_CONTINUOUS_RACK, "")
host.set_engine_option(ENGINE_OPTION_TRANSPORT_MODE, ENGINE_TRANSPORT_MODE_INTERNAL, "")
host.set_engine_option(ENGINE_OPTION_PREFER_UI_BRIDGES, 0, "")
if not host.engine_init("JACK", "danaco-lancuch"):
    sys.exit(f"silnik nie wystartował: {host.get_last_error()} (czy działa JACK z jack-dummy.sh?)")

try:
    for numer, uri in enumerate(arg.wtyczka):
        host.add_plugin(BINARY_NATIVE, PLUGIN_LV2, "", f"wtyczka{numer}", uri, 0, None, 0)
        if host.get_current_plugin_count() != numer + 1:
            sys.exit(f"nie załadowano {uri}: {host.get_last_error()}")
        print(f"[{numer}] {host.get_plugin_info(numer)['name']}: {host.get_parameter_count(numer)} parametrów")
    for wpis in arg.param:
        cel, wartosc = wpis.split("=")
        numer, indeks = (int(x) for x in cel.split(":"))
        host.set_parameter_value(numer, indeks, float(wartosc))
        print(f"ustawiono [{numer}] {host.get_parameter_info(numer, indeks)['name']} = {host.get_current_parameter_value(numer, indeks):g}")
    if arg.lista:
        for numer in range(host.get_current_plugin_count()):
            for indeks in range(host.get_parameter_count(numer)):
                info, zakres = host.get_parameter_info(numer, indeks), host.get_parameter_ranges(numer, indeks)
                print(f"  [{numer}] {indeks:2d} {info['name']} ({info['symbol']}): {zakres['min']:g}..{zakres['max']:g}, domyślnie {zakres['def']:g}")
    if arg.zapisz:
        if not host.save_project(arg.zapisz):
            sys.exit(f"zapis projektu nieudany: {host.get_last_error()}")
        print(f"zapisano {arg.zapisz}")
finally:
    host.engine_close()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `carla` · danaco-id-0489 · plik `scripts/carla-lancuch.py`
