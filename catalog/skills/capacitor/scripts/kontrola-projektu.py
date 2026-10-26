#!/usr/bin/env python3
# skill: capacitor
# danaco-id: danaco-id-1248
# program: capacitor
# plik: scripts/kontrola-projektu.py
# Statyczna kontrola projektu Capacitor przed budową: konfiguracja, zgodność wersji, strona w webDir (viewport,
# obszary bezpieczne, tryb ciemny, adresy http, service worker), manifest Androida, ikona domyślna.
# Użycie: kontrola-projektu.py KATALOG_PROJEKTU [--wydanie]   Kod wyjścia: 0 bez błędów, 1 błędy, 2 błąd uruchomienia.
import hashlib
import json
import re
import subprocess
import sys
import tarfile
from pathlib import Path

CLI_ASSETS = Path("/danaco-nexus/danaco-programs/code/capacitor/program/node_modules/@capacitor/cli/assets/android-template.tar.gz")


def wczytaj_json(sciezka):
    return json.loads(sciezka.read_text(encoding="utf-8"))


def main():
    argumenty = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not argumenty:
        print("użycie: kontrola-projektu.py KATALOG_PROJEKTU [--wydanie]", file=sys.stderr)
        return 2
    wydanie = "--wydanie" in sys.argv
    korzen = Path(argumenty[0]).resolve()
    konfiguracja_plik = korzen / "capacitor.config.json"
    if not konfiguracja_plik.exists():
        print(f"brak {konfiguracja_plik} (capacitor.config.ts nie jest sprawdzany: użyj wersji json)", file=sys.stderr)
        return 2
    bledy, uwagi = [], []
    konfiguracja = wczytaj_json(konfiguracja_plik)
    pakiet = wczytaj_json(korzen / "package.json")
    zaleznosci = {**pakiet.get("dependencies", {}), **pakiet.get("devDependencies", {})}

    if not re.fullmatch(r"[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+", konfiguracja.get("appId", "")):
        bledy.append(f"appId {konfiguracja.get('appId')!r}: wymagana odwrócona domena małymi literami, bez myślników")
    web = korzen / konfiguracja.get("webDir", "")
    if not (web / "index.html").exists():
        bledy.append(f"webDir {web} bez index.html: zbuduj stronę przed sync")
    serwer = konfiguracja.get("server", {})
    if serwer.get("url"):
        (bledy if wydanie else uwagi).append(f"server.url={serwer['url']}: aplikacja ładuje stronę z sieci zamiast z pakietu (tylko do pracy z serwerem dev)")
    if serwer.get("cleartext"):
        (bledy if wydanie else uwagi).append("server.cleartext=true: ruch http dozwolony")
    if konfiguracja.get("android", {}).get("webContentsDebuggingEnabled"):
        (bledy if wydanie else uwagi).append("android.webContentsDebuggingEnabled=true: debugowanie WebView w wydaniu")

    rdzen = zaleznosci.get("@capacitor/core", "").lstrip("^~")
    for nazwa, wersja in sorted(zaleznosci.items()):
        if nazwa.startswith("@capacitor/") and nazwa not in ("@capacitor/cli", "@capacitor/assets"):
            if rdzen and wersja.lstrip("^~").split(".")[0] != rdzen.split(".")[0]:
                bledy.append(f"{nazwa} {wersja}: inna wersja główna niż @capacitor/core {rdzen}")
    android = zaleznosci.get("@capacitor/android", "").lstrip("^~")
    if rdzen and android and rdzen != android:
        bledy.append(f"@capacitor/core {rdzen} != @capacitor/android {android}")

    if (web / "index.html").exists():
        html = (web / "index.html").read_text(encoding="utf-8", errors="replace")
        css_js = "".join(p.read_text(encoding="utf-8", errors="replace") for p in web.rglob("*") if p.suffix in (".css", ".js", ".html"))
        if "viewport-fit=cover" not in html:
            uwagi.append("brak viewport-fit=cover: WebView dostaje własny margines pod paski systemowe, strona nie rysuje pod nimi")
        elif "safe-area-inset" not in css_js:
            bledy.append("viewport-fit=cover bez env(safe-area-inset-*): treść pod paskiem stanu i gestów")
        if "prefers-color-scheme" not in css_js:
            uwagi.append("brak prefers-color-scheme: aplikacja nie ma trybu ciemnego, a telefon go ustawi")
        if re.search(r"serviceWorker\.register", css_js):
            uwagi.append("service worker w WebView: pakiet już działa offline, a stary cache potrafi pokazać poprzednią wersję")
        http = sorted(set(re.findall(r"""['"(]http://(?!localhost|127\.0\.0\.1|www\.w3\.org)[^'")\s]+""", css_js)))
        if http:
            bledy.append(f"adresy http:// w stronie ({len(http)}), np. {http[0][1:60]}: WebView zablokuje je na https://localhost")
        if re.search(r"""(href|src)=["']/[^/]""", html):
            uwagi.append("ścieżki zaczynające się od / w index.html: poprawne w Capacitor, ale zepsują tę samą stronę pod podkatalogiem")

    manifest_plik = korzen / "android/app/src/main/AndroidManifest.xml"
    if manifest_plik.exists():
        manifest = manifest_plik.read_text(encoding="utf-8")
        if 'allowBackup="true"' in manifest:
            uwagi.append("allowBackup=true: dane aplikacji trafiają do kopii Google")
        zmienne = (korzen / "android/variables.gradle").read_text(encoding="utf-8")
        for nazwa, minimum in (("minSdkVersion", 24), ("targetSdkVersion", 35)):
            trafienie = re.search(nazwa + r"\s*=\s*(\d+)", zmienne)
            if trafienie and int(trafienie.group(1)) < minimum:
                bledy.append(f"{nazwa} {trafienie.group(1)} < {minimum}")
        ikona = korzen / "android/app/src/main/res/mipmap-xxxhdpi/ic_launcher.png"
        if ikona.exists() and CLI_ASSETS.exists():
            with tarfile.open(CLI_ASSETS) as archiwum:
                wzorzec = next((archiwum.extractfile(c).read() for c in archiwum if c.name.endswith("mipmap-xxxhdpi/ic_launcher.png")), None)
            if wzorzec and hashlib.sha256(wzorzec).digest() == hashlib.sha256(ikona.read_bytes()).digest():
                (bledy if wydanie else uwagi).append("ikona domyślna Capacitora: wygeneruj ikony z własnego znaku")
        gradle = (korzen / "android/app/build.gradle").read_text(encoding="utf-8")
        if wydanie and "signingConfig" not in gradle:
            bledy.append("build.gradle bez signingConfig: wydanie nie będzie podpisane kluczem")
    else:
        uwagi.append("brak katalogu android/: wykonaj capacitor add android")

    git = subprocess.run(["git", "-C", str(korzen), "ls-files", "--error-unmatch", "android/app/build"], capture_output=True)
    if git.returncode == 0:
        bledy.append("android/app/build jest w repozytorium")
    for plik in korzen.rglob("*"):
        if plik.suffix in (".jks", ".keystore", ".p12") and "node_modules" not in plik.parts:
            bledy.append(f"klucz podpisu w projekcie: {plik.relative_to(korzen)} (przenieś poza repozytorium)")

    for linia in bledy:
        print(f"BŁĄD: {linia}")
    for linia in uwagi:
        print(f"uwaga: {linia}")
    print(f"wynik: {len(bledy)} błędów, {len(uwagi)} uwag")
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `capacitor` · danaco-id-1248 · plik `scripts/kontrola-projektu.py`
