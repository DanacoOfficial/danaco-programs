# shellcheck shell=sh
# /danaco-nexus/danaco-programs/bin/.warstwa-zapisu.sh - warstwa zapisu na czas uruchomienia programu, ktory pisze we wlasnym
# katalogu instalacji. Wczytywany (.) przez nakladki bin/ PO .zapis-konta.sh (potrzebny $DANACO_KONTO).
#
# Zasada wlasciciela (2026-10-02): /danaco-nexus/danaco-programs jest tylko do odczytu (root, 0755/0644, bez ACL i zapisu grupy).
# Dane robocze ida wylacznie do pamieci konta, $TMPDIR albo katalogu projektu. Program, ktorego nie da sie
# przekierowac zmienna ani opcja, dostaje warstwe zapisu tylko na czas swojego uruchomienia:
#
#   warstwa_zapisu <nazwa> <punkt>... -- <program> [argumenty]
#
# <punkt> to katalog albo plik w /danaco-nexus/danaco-programs. W przestrzeni montowan tego uruchomienia (bwrap, bez roota):
#  - katalog: overlay - warstwa dolna to katalog programu tylko do odczytu, warstwa zapisu (gorna) to
#    $DANACO_KONTO/warstwy/<nazwa>/<sciezka punktu>/gora; program widzi swoja tresc i moze zakladac w punkcie
#    nowe pliki i katalogi (Gradle: .gradle, build, .kotlin obok zrodel wtyczki Fluttera);
#  - plik: podpiecie prywatnego pliku konta w miejsce pliku programu (blokada bin/cache/lockfile Fluttera).
# Oryginal w programach sie nie zmienia, inne procesy widza czysty program - jak obraz bazowy z warstwa kontenera,
# bez kopiowania programu. Warstwa jest trwala (pamiec konta) i nalezy do jednego uruchomienia naraz (flock);
# rownolegle uruchomienie tego samego konta dostaje jednorazowa warstwe w $TMPDIR. Usuniecie katalogu
# $DANACO_KONTO/warstwy/<nazwa> niczego nie psuje (program zbuduje swoje pliki od nowa).
# Procesy uruchomione w warstwie (demony Gradle i Kotlina) koncza sie razem z poleceniem (--unshare-pid
# i --die-with-parent: po wyjsciu polecenia bwrap konczy cala przestrzen procesow), zeby zaden proces nie
# trzymal warstwy po zakonczeniu polecenia. Demon z innej warstwy widzi INNA warstwe zapisu - nakladka
# programu z demonami musi je od siebie oddzielic: przed uruchomieniem helper wola funkcje
# warstwa_przed_uruchomieniem (o ile nakladka ja zdefiniowala) z WARSTWA_ZAPISU_INSTANCJA = katalog tej
# instancji warstwy (trwalej albo jednorazowej); tam nakladka kieruje rejestry demonow.
#
# Ograniczenie overlay bez roota: plik ani katalog nalezacy do roota nie zostanie skopiowany w gore - zapis
# DO ISTNIEJACEGO pliku albo podkatalogu programu konczy sie bledem EOVERFLOW ("Value too large for defined
# data type"), bo root nie jest odwzorowany w przestrzeni uzytkownika. Dlatego punktem jest katalog, w ktorym
# program zaklada NOWE wpisy, a plik zmieniany w miejscu dostaje podpiecie (proba 2026-10-02).
#
# Piaskownica Nexusa (bwrap, profil AppArmor unpriv_bwrap): zagniezdzony bwrap i unshare -m sa tam zabronione
# (brak CAP_SYS_ADMIN). Tam punkty podpina sam Nexus przy starcie piaskownicy (piaskownica.kopie_sdk), wiec
# sa juz zapisywalne i nakladka uruchamia program wprost. Gdy punkt nie jest zapisywalny, a bwrap nie dziala,
# program startuje bez warstwy (zapis w punkcie skonczy sie bledem tylko do odczytu) i na stderr idzie uwaga.
# Opis: /danaco-nexus/danaco-programs/README.md, rozdz. „Zapis przy pracy”.

warstwa_zapisu() {
  _wz_nazwa=$1
  shift
  _wz_baza="$DANACO_KONTO/warstwy/$_wz_nazwa"
  _wz_montowania=
  _wz_bez_warstwy=
  _wz_jednorazowa=
  while [ $# -gt 0 ] && [ "$1" != -- ]; do
    _wz_punkt=$1
    shift
    if [ ! -e "$_wz_punkt" ]; then
      echo "warstwa zapisu ($_wz_nazwa): brak punktu $_wz_punkt - instalacja programu niepelna (zaklada go root)" >&2
      continue
    fi
    # Punkt zapisywalny: podpiety juz przez Nexusa (piaskownica) albo program uruchamia root (instalacja).
    [ -w "$_wz_punkt" ] && continue
    _wz_bez_warstwy="$_wz_bez_warstwy $_wz_punkt"
    if [ ! -d "$_wz_punkt" ]; then
      _wz_cel="$_wz_baza/pliki${_wz_punkt#/danaco-nexus/danaco-programs}"
      mkdir -p "${_wz_cel%/*}" || return 1
      [ -e "$_wz_cel" ] || : > "$_wz_cel" || return 1
      _wz_montowania="$_wz_montowania --bind $_wz_cel $_wz_punkt"
      continue
    fi
    if [ -z "$_wz_jednorazowa" ]; then
      mkdir -p "$_wz_baza" || return 1
      # Deskryptor 9 trzyma blokade warstwy trwalej przez cale uruchomienie (dziedziczy go bwrap).
      exec 9>>"$_wz_baza/.blokada"
      if flock -n 9; then
        _wz_jednorazowa=nie
      else
        _wz_jednorazowa=$(mktemp -d "${TMPDIR:-/tmp}/warstwa-$_wz_nazwa.XXXXXX") || return 1
      fi
    fi
    if [ "$_wz_jednorazowa" = nie ]; then
      _wz_cel="$_wz_baza/katalogi${_wz_punkt#/danaco-nexus/danaco-programs}"
    else
      _wz_cel="$_wz_jednorazowa${_wz_punkt#/danaco-nexus/danaco-programs}"
    fi
    mkdir -p "$_wz_cel/gora" "$_wz_cel/praca" || return 1
    _wz_montowania="$_wz_montowania --overlay-src $_wz_punkt --overlay $_wz_cel/gora $_wz_cel/praca $_wz_punkt"
  done
  [ "${1:-}" = -- ] && shift
  if [ -n "$_wz_montowania" ] && command -v warstwa_przed_uruchomieniem >/dev/null 2>&1; then
    if [ "$_wz_jednorazowa" = nie ] || [ -z "$_wz_jednorazowa" ]; then
      WARSTWA_ZAPISU_INSTANCJA=$_wz_baza
    else
      WARSTWA_ZAPISU_INSTANCJA=$_wz_jednorazowa
    fi
    export WARSTWA_ZAPISU_INSTANCJA
    warstwa_przed_uruchomieniem
  fi
  if [ -z "$_wz_montowania" ]; then
    unset _wz_nazwa _wz_baza _wz_punkt _wz_cel _wz_montowania _wz_bez_warstwy _wz_jednorazowa
    exec "$@"
  fi
  if /usr/bin/bwrap --dev-bind / / -- /usr/bin/true 2>/dev/null; then
    # Sciezki punktow i katalogu konta nie zawieraja spacji (kontroluje je instalacja i .zapis-konta.sh).
    set -f
    _wz_ifs=$IFS
    IFS=' '
    # shellcheck disable=SC2086
    set -- /usr/bin/bwrap --dev-bind / / --unshare-pid --die-with-parent $_wz_montowania -- "$@"
    IFS=$_wz_ifs
    set +f
    unset _wz_nazwa _wz_baza _wz_punkt _wz_cel _wz_montowania _wz_bez_warstwy _wz_jednorazowa _wz_ifs
    exec "$@"
  fi
  echo "warstwa zapisu ($_wz_nazwa): bwrap niedostepny (piaskownica bez wlasnej przestrzeni montowan?);" \
    "tylko do odczytu:$_wz_bez_warstwy" >&2
  unset _wz_nazwa _wz_baza _wz_punkt _wz_cel _wz_montowania _wz_bez_warstwy _wz_jednorazowa
  exec 9>&-
  exec "$@"
}

# Android SDK: katalog cieniowy dla Android CLI (sdkmanager, android sdk). Android CLI przy kazdym wywolaniu
# (takze --list_installed) otwiera do zapisu <sdk>/.sdk/lock i odswieza indeks repozytorium w <sdk>/.sdk/refs
# i .sdk/objects. Katalog cieniowy w pamieci konta ma wlasne .sdk, .temp i .knownPackages, a pozostale wpisy
# SDK (build-tools, platforms, ndk, platform-tools, cmdline-tools, licenses...) to dowiazania do programu
# tylko do odczytu. Android CLI odtwarza w nim liste zainstalowanych pakietow z ich package.xml.
# Instalacja nowego skladnika przez katalog cieniowy konczy sie bledem zapisu w programach - skladniki SDK
# instaluje root (sudo sdkmanager --sdk_root=/danaco-nexus/danaco-programs/code/android/sdk ...), przy instalacji programu.
# Wypisuje sciezke katalogu cieniowego.
android_sdk_cien() {
  _as_sdk=${1:-/danaco-nexus/danaco-programs/code/android/sdk}
  _as_cien="$DANACO_KONTO/android-sdk-cien"
  mkdir -p "$_as_cien/.sdk" "$_as_cien/.temp" || return 1
  for _as_wpis in "$_as_sdk"/* "$_as_sdk"/.[!.]*; do
    [ -e "$_as_wpis" ] || continue
    _as_n=${_as_wpis##*/}
    case "$_as_n" in .sdk|.temp|.knownPackages) continue ;; esac
    [ -L "$_as_cien/$_as_n" ] && [ "$(readlink "$_as_cien/$_as_n")" = "$_as_wpis" ] && continue
    ln -sfn "$_as_wpis" "$_as_cien/$_as_n" || return 1
  done
  # Dowiazanie do skladnika usunietego z programu zostaje martwe i Android CLI je pomija.
  echo "$_as_cien"
  unset _as_sdk _as_cien _as_wpis _as_n
}
