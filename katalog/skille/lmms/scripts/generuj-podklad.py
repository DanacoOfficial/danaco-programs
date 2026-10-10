# skill: lmms
# danaco-id: danaco-id-0508
# program: lmms
# plik: scripts/generuj-podklad.py
import copy
import os
import sys
import xml.etree.ElementTree as ET

KATALOG_DANYCH = os.environ.get(
    "LMMS_DANE", "/danaco-nexus/danaco-programs/dzwiek/lmms/program/app/usr/share/lmms")
TAKT = 192
CWIERCNUTA = TAKT // 4
KLAWISZ_A4 = 57


def sciezka_z_presetu(plik_preset, nazwa, glosnosc):
    ustawienia = ET.parse(plik_preset).getroot().find("instrumenttracksettings/instrumenttrack")
    ustawienia.set("vol", str(glosnosc))
    sciezka = ET.Element("track", type="0", name=nazwa, muted="0", solo="0")
    sciezka.append(copy.deepcopy(ustawienia))
    return sciezka


def sciezka_sampla(plik_sampla, nazwa, glosnosc):
    sciezka = ET.Element("track", type="0", name=nazwa, muted="0", solo="0")
    instrument_track = ET.SubElement(
        sciezka, "instrumenttrack", vol=str(glosnosc), pan="0", fxch="0", pitch="0",
        basenote=str(KLAWISZ_A4), pitchrange="1", usemasterpitch="1")
    instrument = ET.SubElement(instrument_track, "instrument", name="audiofileprocessor")
    ET.SubElement(instrument, "audiofileprocessor", src=plik_sampla, sframe="0", eframe="1",
                  lframe="0", stutter="0", amp="100", reversed="0", looped="0", interp="1")
    ET.SubElement(instrument_track, "fxchain", numofeffects="0", enabled="0")
    return sciezka


def wzorzec(sciezka, pozycja, nuty, nazwa):
    element = ET.SubElement(sciezka, "pattern", pos=str(pozycja), name=nazwa,
                            muted="0", type="1", steps="16")
    for poz, klawisz, dlugosc, glosnosc in nuty:
        ET.SubElement(element, "note", pos=str(poz), key=str(klawisz),
                      len=str(dlugosc), vol=str(glosnosc), pan="0")


def zbuduj_projekt(tempo, preset, liczba_taktow):
    projekt = ET.Element("lmms-project", version="1.0", creator="LMMS",
                         creatorversion="1.2.2", type="song")
    ET.SubElement(projekt, "head", bpm=str(tempo), mastervol="100", masterpitch="0",
                  timesig_numerator="4", timesig_denominator="4")
    utwor = ET.SubElement(projekt, "song")
    kontener = ET.SubElement(utwor, "trackcontainer", type="song")

    melodia = sciezka_z_presetu(os.path.join(KATALOG_DANYCH, "presets", preset), "Melodia", 20)
    gama = [57, 59, 60, 62, 64, 62, 60, 59]
    for takt in range(liczba_taktow):
        nuty = [(i * (CWIERCNUTA // 2), gama[(i + takt * 4) % 8], CWIERCNUTA // 2, 100)
                for i in range(8)]
        wzorzec(melodia, takt * TAKT, nuty, "m%d" % takt)
    kontener.append(melodia)

    stopa = sciezka_sampla("drums/kick01.ogg", "Stopa", 40)
    wzorzec(stopa, 0, [(b * CWIERCNUTA, KLAWISZ_A4, CWIERCNUTA // 2, 100) for b in range(8)], "stopa")
    kontener.append(stopa)

    werbel = sciezka_sampla("drums/snare01.ogg", "Werbel", 60)
    wzorzec(werbel, 0, [(b * CWIERCNUTA, KLAWISZ_A4, CWIERCNUTA // 2, 100) for b in (1, 3, 5, 7)], "werbel")
    kontener.append(werbel)

    mikser = ET.SubElement(utwor, "fxmixer")
    mikser.append(ET.Element("fxchannel", num="0", name="Master", volume="1", muted="0", soloed="0"))
    ET.SubElement(utwor, "timeline", lp0pos="0", lp1pos=str(liczba_taktow * TAKT), lpstate="0")
    ET.SubElement(utwor, "controllers")
    ET.indent(projekt)
    return projekt


def main():
    if len(sys.argv) < 2:
        sys.exit("Użycie: generuj-podklad.py WYJSCIE.mmp [TEMPO] [PRESET.xpf] [LICZBA_TAKTOW]")
    wyjscie = sys.argv[1]
    tempo = int(sys.argv[2]) if len(sys.argv) > 2 else 110
    preset = sys.argv[3] if len(sys.argv) > 3 else "TripleOscillator/Bell.xpf"
    liczba_taktow = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    projekt = zbuduj_projekt(tempo, preset, liczba_taktow)
    with open(wyjscie, "w", encoding="utf-8") as plik:
        plik.write('<?xml version="1.0"?>\n<!DOCTYPE lmms-project>\n')
        plik.write(ET.tostring(projekt, encoding="unicode"))


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lmms` · danaco-id-0508 · plik `scripts/generuj-podklad.py`
